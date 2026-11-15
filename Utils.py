import os

SCORES_FILE_NAME = "Scores.txt"

# full path of the score file, Docker overrides it with SCORES_FILE_PATH
SCORES_FILE_PATH = os.environ.get(
    "SCORES_FILE_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), SCORES_FILE_NAME),
)

# returned when something fails; a score is never negative,
# so -1 can't be mistaken for a real score
BAD_RETURN_CODE = -1


def Screen_cleaner():
    os.system("cls" if os.name == "nt" else "clear")
