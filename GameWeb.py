import os
from decimal import Decimal

from flask import Flask, redirect, render_template, request, url_for

import CurrencyRouletteGame
import GuessGame
import MemoryGame
from Score import ScoreError
from db import DatabaseError, connect
from rounds import RoundError, complete_round, create_round, get_round, mark_sequence_shown

app = Flask(__name__)
app.config["SCORE_URL"] = os.environ.get("SCORE_URL", "http://127.0.0.1:8777")

GAMES = {
    "memory": "Memory Game",
    "guess": "Guess Game",
    "currency": "Currency Roulette",
}


@app.context_processor
def inject_score_url():
    return {"score_url": app.config["SCORE_URL"]}


def page_error(message, status=400):
    return render_template("error.html", message=message), status


def load_open_round(round_id, game):
    if not round_id:
        return None, redirect(url_for("gamepicker"))
    try:
        current = get_round(round_id)
    except RoundError as e:
        return None, page_error(str(e), 503)
    if current is None or current["game"] != game:
        return None, page_error("That round was not found.", 404)
    if current["status"] != "open":
        return None, redirect(url_for("savegame", round=round_id))
    return current, None


@app.route("/health")
def health():
    connection = None
    try:
        connection = connect()
        with connection.cursor() as cursor:
            cursor.execute("SELECT score FROM users_scores WHERE id = 1")
            if cursor.fetchone() is None:
                raise DatabaseError("the score row was not found")
        return {"status": "ok"}, 200
    except DatabaseError as e:
        return {"status": "error", "message": str(e)}, 503
    finally:
        if connection is not None:
            connection.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/gamepicker", methods=["GET", "POST"])
def gamepicker():
    error = None
    if request.method == "POST":
        game = (request.form.get("game") or "").strip()
        raw_difficulty = (request.form.get("difficulty") or "").strip()
        if game not in GAMES:
            error = "Choose Memory Game, Guess Game, or Currency Roulette."
        elif not (raw_difficulty.isascii() and raw_difficulty.isdigit()):
            error = "Please enter a whole number difficulty from 1 to 5."
        else:
            difficulty = int(raw_difficulty)
            if not 1 <= difficulty <= 5:
                error = "The difficulty must be between 1 and 5."
            else:
                try:
                    round_id = start_round(game, difficulty)
                except CurrencyRouletteGame.RateError as e:
                    return render_template(
                        "error.html",
                        message=f"Round cancelled: {e}. No points were added.",
                    ), 503
                except (RoundError, ValueError) as e:
                    return page_error(str(e), 503)
                endpoint = {"memory": "memory", "guess": "guess", "currency": "currency"}[game]
                return redirect(url_for(endpoint, round=round_id))
    return render_template("gamepicker.html", error=error)


def start_round(game, difficulty):
    if game == "guess":
        secret = {"secret_number": GuessGame.generate_number(difficulty)}
    elif game == "memory":
        secret = {"sequence": MemoryGame.generate_sequence(difficulty)}
    else:
        amount = CurrencyRouletteGame.generate_amount()
        rate = CurrencyRouletteGame.get_exchange_rate()
        total = CurrencyRouletteGame.calculate_ils(amount, rate)
        lower, upper = CurrencyRouletteGame.get_money_interval(difficulty, total)
        secret = {
            "amount_usd": amount,
            "rate": str(rate),
            "total": str(total),
            "lower": str(lower),
            "upper": str(upper),
        }
    return create_round(game, difficulty, secret)


@app.route("/guessgame", methods=["GET", "POST"])
def guess():
    round_id = request.values.get("round")
    current, response = load_open_round(round_id, "guess")
    if response is not None:
        return response

    error = None
    if request.method == "POST":
        guess_value, error = GuessGame.parse_guess(
            request.form.get("guess"),
            current["difficulty"],
        )
        if error is None:
            won = GuessGame.compare_results(guess_value, current["secret"]["secret_number"])
            return finish_and_redirect(round_id, won)
    return render_template(
        "guess.html",
        round_id=round_id,
        difficulty=current["difficulty"],
        error=error,
    )


@app.route("/memorygame")
def memory():
    round_id = request.args.get("round")
    current, response = load_open_round(round_id, "memory")
    if response is not None:
        return response
    if current["sequence_shown"]:
        return redirect(url_for("memory_answer", round=round_id))
    sequence = " ".join(str(number) for number in current["secret"]["sequence"])
    return render_template("memory_show.html", round_id=round_id, sequence=sequence)


@app.route("/memorygame/answer", methods=["GET", "POST"])
def memory_answer():
    round_id = request.values.get("round")
    current, response = load_open_round(round_id, "memory")
    if response is not None:
        return response
    try:
        mark_sequence_shown(round_id)
    except RoundError as e:
        return page_error(str(e), 503)

    error = None
    if request.method == "POST":
        answer, error = MemoryGame.parse_sequence(
            request.form.get("answer"),
            current["difficulty"],
        )
        if error is None:
            won = MemoryGame.is_list_equal(current["secret"]["sequence"], answer)
            return finish_and_redirect(round_id, won)
    return render_template(
        "memory_answer.html",
        round_id=round_id,
        difficulty=current["difficulty"],
        error=error,
    )


@app.route("/currencygame", methods=["GET", "POST"])
def currency():
    round_id = request.values.get("round")
    current, response = load_open_round(round_id, "currency")
    if response is not None:
        return response

    error = None
    if request.method == "POST":
        guess_value, error = CurrencyRouletteGame.parse_guess(request.form.get("guess"))
        if error is None:
            lower = Decimal(current["secret"]["lower"])
            upper = Decimal(current["secret"]["upper"])
            won = CurrencyRouletteGame.is_within_interval(guess_value, lower, upper)
            return finish_and_redirect(round_id, won)
    return render_template(
        "currency.html",
        round_id=round_id,
        amount_usd=current["secret"]["amount_usd"],
        error=error,
    )


def finish_and_redirect(round_id, won):
    try:
        complete_round(round_id, won)
    except (RoundError, ScoreError) as e:
        return page_error(
            f"The result could not be saved: {e}. No points were added.",
            503,
        )
    return redirect(url_for("savegame", round=round_id))


@app.route("/savegame")
def savegame():
    round_id = request.args.get("round")
    try:
        current = get_round(round_id) if round_id else None
    except RoundError as e:
        return page_error(str(e), 503)
    if current is None:
        return page_error("That round was not found.", 404)
    if current["status"] == "open":
        endpoint = {"memory": "memory_answer", "guess": "guess", "currency": "currency"}[current["game"]]
        return redirect(url_for(endpoint, round=round_id))
    return render_template(
        "result.html",
        won=current["status"] == "won",
        points=current["points_awarded"],
        game_name=GAMES[current["game"]],
    )


if __name__ == "__main__":
    app.run(
        host=os.environ.get("GAMES_HOST", "127.0.0.1"),
        port=int(os.environ.get("GAMES_PORT", "8080")),
        debug=False,
    )
