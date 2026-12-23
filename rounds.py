import json
import uuid

from db import DatabaseError, connect
from Score import SCORE_ROW_ID, ScoreError, points_for_win


class RoundError(Exception):
    pass


def create_round(game, difficulty, secret):
    round_id = str(uuid.uuid4())
    connection = None
    try:
        connection = connect()
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO rounds (id, game, difficulty, secret_json, status, sequence_shown, points_awarded)
                VALUES (%s, %s, %s, %s, 'open', 0, 0)
                """,
                (round_id, game, difficulty, json.dumps(secret)),
            )
        connection.commit()
    except DatabaseError as e:
        raise RoundError(str(e)) from e
    except Exception as e:
        if connection is not None:
            connection.rollback()
        raise RoundError(f"cannot start the round ({e})") from e
    finally:
        if connection is not None:
            connection.close()
    return round_id


def get_round(round_id):
    connection = None
    try:
        connection = connect()
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM rounds WHERE id = %s", (round_id,))
            row = cursor.fetchone()
    except DatabaseError as e:
        raise RoundError(str(e)) from e
    finally:
        if connection is not None:
            connection.close()
    if row is None:
        return None
    row["secret"] = json.loads(row["secret_json"])
    return row


def mark_sequence_shown(round_id):
    connection = None
    try:
        connection = connect()
        with connection.cursor() as cursor:
            cursor.execute(
                "UPDATE rounds SET sequence_shown = 1 WHERE id = %s AND game = 'memory'",
                (round_id,),
            )
        connection.commit()
    except DatabaseError as e:
        raise RoundError(str(e)) from e
    finally:
        if connection is not None:
            connection.close()


def complete_round(round_id, won):
    """Finish a round once. A win adds points in the same transaction."""
    connection = None
    try:
        connection = connect()
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM rounds WHERE id = %s FOR UPDATE", (round_id,))
            row = cursor.fetchone()
            if row is None:
                connection.rollback()
                raise RoundError("the round was not found")
            if row["status"] != "open":
                connection.commit()
                row["secret"] = json.loads(row["secret_json"])
                row["already_finished"] = True
                return row

            points = points_for_win(row["difficulty"]) if won else 0
            if won:
                cursor.execute(
                    "UPDATE users_scores SET score = score + %s WHERE id = %s",
                    (points, SCORE_ROW_ID),
                )
                if cursor.rowcount != 1:
                    connection.rollback()
                    raise ScoreError("the score row was not updated")

            status = "won" if won else "lost"
            cursor.execute(
                """
                UPDATE rounds
                SET status = %s, points_awarded = %s
                WHERE id = %s AND status = 'open'
                """,
                (status, points, round_id),
            )
            if cursor.rowcount != 1:
                connection.rollback()
                raise RoundError("the round could not be finished")
            cursor.execute("SELECT * FROM rounds WHERE id = %s", (round_id,))
            finished = cursor.fetchone()
        connection.commit()
    except (RoundError, ScoreError):
        raise
    except DatabaseError as e:
        if connection is not None:
            connection.rollback()
        raise RoundError(str(e)) from e
    except Exception as e:
        if connection is not None:
            connection.rollback()
        raise RoundError(f"cannot finish the round ({e})") from e
    finally:
        if connection is not None:
            connection.close()

    finished["secret"] = json.loads(finished["secret_json"])
    finished["already_finished"] = False
    return finished
