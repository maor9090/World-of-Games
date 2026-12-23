import os
import random
import time

from Utils import Screen_cleaner, test_mode

MIN_VALUE = 1
MAX_VALUE = 101


def generate_sequence(difficulty):
    if test_mode() and os.environ.get("WOG_TEST_MEMORY"):
        values = [int(part) for part in os.environ["WOG_TEST_MEMORY"].split(",")]
        if len(values) < difficulty:
            raise ValueError("WOG_TEST_MEMORY must contain at least difficulty numbers")
        return values[:difficulty]
    return [random.randint(MIN_VALUE, MAX_VALUE) for _ in range(difficulty)]


def display_sequence(sequence):
    print("Memorize this sequence:")
    print(" ".join(str(n) for n in sequence), flush=True)
    time.sleep(0.7)
    Screen_cleaner()


def parse_sequence(raw, difficulty):
    parts = (raw or "").split()
    if len(parts) != difficulty:
        return None, f"Please enter exactly {difficulty} number(s)."
    if not all(part.isascii() and part.isdigit() for part in parts):
        return None, "Whole numbers only, separated by spaces."
    numbers = [int(part) for part in parts]
    if not all(MIN_VALUE <= number <= MAX_VALUE for number in numbers):
        return None, f"Each number must be between {MIN_VALUE} and {MAX_VALUE}."
    return numbers, None


def get_list_from_user(difficulty):
    while True:
        numbers, error = parse_sequence(
            input(f"Enter the {difficulty} number(s) you saw, separated by spaces: "),
            difficulty,
        )
        if error:
            print(error)
            continue
        return numbers


def is_list_equal(list1, list2):
    return list1 == list2


def play(difficulty):
    sequence = generate_sequence(difficulty)
    display_sequence(sequence)
    answer = get_list_from_user(difficulty)
    return is_list_equal(sequence, answer)
