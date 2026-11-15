import os

from Utils import BAD_RETURN_CODE, SCORES_FILE_PATH


class ScoreError(Exception):
    pass


def read_score(missing_ok=True):
    try:
        with open(SCORES_FILE_PATH) as f:
            text = f.read().strip()
    except FileNotFoundError:
        if missing_ok:
            return 0
        raise ScoreError("the scores file was not found")
    except UnicodeDecodeError:
        raise ScoreError("the scores file does not contain a valid score")
    except OSError as e:
        raise ScoreError(f"cannot read the scores file ({e.strerror})") from e

    if not text:
        raise ScoreError("the scores file is empty")
    if not (text.isascii() and text.isdigit()):
        raise ScoreError("the scores file does not contain a valid score")
    return int(text)


def write_score(score):
    tmp_path = SCORES_FILE_PATH + ".tmp"
    try:
        with open(tmp_path, "w") as f:
            f.write(str(score))
        os.replace(tmp_path, SCORES_FILE_PATH)
    except OSError as e:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        raise ScoreError(f"cannot write the scores file ({e.strerror})") from e


def add_score(difficulty):
    POINTS_OF_WINNING = (difficulty * 3) + 5
    try:
        new_score = read_score() + POINTS_OF_WINNING
        write_score(new_score)
    except ScoreError as e:
        print(f"Score not saved: {e}.")
        return BAD_RETURN_CODE
    return new_score
