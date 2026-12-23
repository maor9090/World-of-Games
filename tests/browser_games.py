import os
import sys

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from e2e import chrome_driver

GAME_URL = os.environ.get("GAME_URL", "http://localhost:8080").rstrip("/")
SCORE_URL = os.environ.get("SCORE_URL", "http://localhost:8777").rstrip("/")


class CheckFailed(Exception):
    pass


def wait(driver, by, value, timeout=10):
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((by, value)))


def read_score(driver):
    driver.get(SCORE_URL)
    text = wait(driver, By.ID, "score").text.strip()
    if not (text.isascii() and text.isdigit()):
        raise CheckFailed(f"score page did not show a whole number: {text}")
    return int(text)


def choose_game(driver, game, difficulty):
    driver.get(GAME_URL + "/gamepicker")
    wait(driver, By.CSS_SELECTOR, f"input[value='{game}']").click()
    field = driver.find_element(By.ID, "difficulty")
    field.clear()
    field.send_keys(str(difficulty))
    driver.find_element(By.ID, "play").click()


def submit(driver, field_id, button_id, value):
    field = wait(driver, By.ID, field_id)
    field.clear()
    field.send_keys(value)
    driver.find_element(By.ID, button_id).click()


def expect_result(driver, won):
    text = wait(driver, By.ID, "result").text.strip()
    expected = "You won!" if won else "You lost."
    if text != expected:
        raise CheckFailed(f"expected {expected!r}, got {text!r}")


def run():
    driver = chrome_driver()
    try:
        driver.get(GAME_URL + "/")
        wait(driver, By.ID, "start")

        driver.get(GAME_URL + "/gamepicker")
        wait(driver, By.ID, "play")
        driver.find_element(By.CSS_SELECTOR, "input[value='guess']").click()
        driver.find_element(By.ID, "difficulty").send_keys("9")
        driver.find_element(By.ID, "play").click()
        error = wait(driver, By.ID, "error").text
        if "difficulty" not in error.lower() and "between" not in error.lower():
            raise CheckFailed(f"invalid difficulty was not rejected: {error}")

        start_score = read_score(driver)

        choose_game(driver, "guess", 3)
        wait(driver, By.ID, "guess")
        submit(driver, "guess", "submit-guess", "9")
        error = wait(driver, By.ID, "error").text
        if "between" not in error.lower() and "whole number" not in error.lower():
            raise CheckFailed(f"invalid guess was not rejected: {error}")

        submit(driver, "guess", "submit-guess", "2")
        expect_result(driver, True)
        after_win = read_score(driver)
        if after_win != start_score + 14:
            raise CheckFailed(f"guess win score {after_win}, expected {start_score + 14}")

        driver.get(driver.current_url)
        driver.get(SCORE_URL)
        if read_score(driver) != after_win:
            raise CheckFailed("refreshing the score page changed the score")

        result_url = None
        choose_game(driver, "guess", 3)
        wait(driver, By.ID, "guess")
        submit(driver, "guess", "submit-guess", "2")
        expect_result(driver, True)
        result_url = driver.current_url
        scored = read_score(driver)
        driver.get(result_url)
        expect_result(driver, True)
        if read_score(driver) != scored:
            raise CheckFailed("refreshing a result page awarded points again")

        choose_game(driver, "guess", 3)
        wait(driver, By.ID, "guess")
        submit(driver, "guess", "submit-guess", "1")
        expect_result(driver, False)
        if read_score(driver) != scored:
            raise CheckFailed("a loss changed the score")

        choose_game(driver, "memory", 5)
        wait(driver, By.ID, "sequence")
        wait(driver, By.ID, "answer", timeout=5)
        if driver.find_elements(By.ID, "sequence"):
            raise CheckFailed("memory sequence was still on the answer page")
        submit(driver, "answer", "submit-memory", "12 7")
        error = wait(driver, By.ID, "error").text
        if "exactly" not in error.lower():
            raise CheckFailed(f"wrong memory length was not rejected: {error}")
        submit(driver, "answer", "submit-memory", "12 7 12 4 9")
        expect_result(driver, True)
        memory_score = read_score(driver)
        if memory_score != scored + 20:
            raise CheckFailed(f"memory win score {memory_score}, expected {scored + 20}")

        choose_game(driver, "memory", 1)
        wait(driver, By.ID, "answer", timeout=5)
        submit(driver, "answer", "submit-memory", "7")
        expect_result(driver, False)
        if read_score(driver) != memory_score:
            raise CheckFailed("memory loss changed the score")

        choose_game(driver, "currency", 2)
        amount = wait(driver, By.ID, "amount").text
        if "10 USD" not in amount:
            raise CheckFailed(f"currency page did not show the test amount: {amount}")
        visible = driver.find_element(By.TAG_NAME, "main").text
        if "3.60" in visible or "36.00" in visible:
            raise CheckFailed("currency page revealed the rate or the correct answer")
        submit(driver, "guess", "submit-currency", "abc")
        error = wait(driver, By.ID, "error").text
        if "non-negative" not in error.lower():
            raise CheckFailed(f"invalid currency input was not rejected: {error}")
        submit(driver, "guess", "submit-currency", "33")
        expect_result(driver, True)
        final_score = read_score(driver)
        if final_score != memory_score + 11:
            raise CheckFailed(f"currency win score {final_score}, expected {memory_score + 11}")

        print("PASS")
        return 0
    except Exception as e:
        print(f"FAIL: {e}")
        return 1
    finally:
        driver.quit()


if __name__ == "__main__":
    sys.exit(run())
