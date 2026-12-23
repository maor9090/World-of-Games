import os
import random

from Utils import test_mode


def generate_number(difficulty):
    if test_mode() and os.environ.get("WOG_TEST_GUESS"):
        secret = int(os.environ["WOG_TEST_GUESS"])
        if 1 <= secret <= difficulty:
            return secret
        return difficulty
    return random.randint(1, difficulty)


def parse_guess(raw, difficulty):
    text = (raw or "").strip()
    if not (text.isascii() and text.isdigit()):
        return None, f"Please enter a whole number from 1 to {difficulty}."
    guess = int(text)
    if not 1 <= guess <= difficulty:
        return None, f"The number must be between 1 and {difficulty}."
    return guess, None


def get_guess_from_user(difficulty):
    while True:
        guess, error = parse_guess(
            input(f"Guess the secret number (1 to {difficulty}): "),
            difficulty,
        )
        if error:
            print(error)
            continue
        return guess


def compare_results(guess, secret_number):
    return guess == secret_number


def play(difficulty):
    secret_number = generate_number(difficulty)
    guess = get_guess_from_user(difficulty)
    return compare_results(guess, secret_number)
