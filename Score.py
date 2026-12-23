from db import DatabaseError, connect
from Utils import BAD_RETURN_CODE

SCORE_ROW_ID = 1


class ScoreError(Exception):
    pass


def points_for_win(difficulty):
    return (difficulty * 3) + 5


def read_score():
    connection = None
    try:
        connection = connect()
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT score FROM users_scores WHERE id = %s",
                (SCORE_ROW_ID,),
            )
            row = cursor.fetchone()
    except DatabaseError as e:
        raise ScoreError(str(e)) from e
    finally:
        if connection is not None:
            connection.close()

    if row is None:
        raise ScoreError("the score row was not found")
    return int(row["score"])


def add_score(difficulty):
    """Add the win points with one atomic increment inside a transaction."""
    points = points_for_win(difficulty)
    connection = None
    try:
        connection = connect()
        with connection.cursor() as cursor:
            cursor.execute(
                "UPDATE users_scores SET score = score + %s WHERE id = %s",
                (points, SCORE_ROW_ID),
            )
            if cursor.rowcount != 1:
                connection.rollback()
                raise ScoreError("the score row was not updated")
            cursor.execute(
                "SELECT score FROM users_scores WHERE id = %s",
                (SCORE_ROW_ID,),
            )
            row = cursor.fetchone()
        connection.commit()
    except ScoreError:
        raise
    except DatabaseError as e:
        if connection is not None:
            connection.rollback()
        print(f"Score not saved: {e}.")
        return BAD_RETURN_CODE
    except Exception as e:
        if connection is not None:
            connection.rollback()
        print(f"Score not saved: {e}.")
        return BAD_RETURN_CODE
    finally:
        if connection is not None:
            connection.close()

    if row is None:
        return BAD_RETURN_CODE
    return int(row["score"])
