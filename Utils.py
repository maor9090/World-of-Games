import os

# returned when something fails; a score is never negative,
# so -1 can't be mistaken for a real score
BAD_RETURN_CODE = -1


def test_mode():
    """Fixed random values and exchange rates are allowed only in the test environment."""
    return os.environ.get("WOG_TEST_MODE") == "1"


def Screen_cleaner():
    os.system("cls" if os.name == "nt" else "clear")
