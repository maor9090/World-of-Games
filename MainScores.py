import os
from html import escape

from flask import Flask

from Score import ScoreError, read_score
from db import DatabaseError, connect

app = Flask(__name__)


def error_page(message):
    return f"""<html>
<head><title>Scores Game</title></head>
<body>
<h1>Error: <span id="score" style="color: red;">{escape(message)}</span></h1>
</body>
</html>"""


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
def home():
    try:
        score = read_score()
    except ScoreError as e:
        return error_page(str(e)), 500
    return f"""<html>
<head><title>Scores Game</title></head>
<body>
<h1>The score is <span id="score">{score}</span></h1>
</body>
</html>"""


def score_server(host="127.0.0.1", port=5000):
    app.run(host=host, port=port, debug=False)


if __name__ == "__main__":
    score_server(
        host=os.environ.get("SCORES_HOST", "127.0.0.1"),
        port=int(os.environ.get("SCORES_PORT", "5000")),
    )
