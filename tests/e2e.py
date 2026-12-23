import os
import sys

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def chrome_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    chrome_bin = os.environ.get("CHROME_BIN")
    if chrome_bin:
        options.binary_location = chrome_bin
    driver_path = os.environ.get("CHROMEDRIVER")
    if driver_path:
        return webdriver.Chrome(service=Service(driver_path), options=options)
    return webdriver.Chrome(options=options)


def test_scores_service(application_url):
    driver = None
    try:
        driver = chrome_driver()
        driver.get(application_url)
        element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "score"))
        )
        text = element.text.strip()
        if not (text.isascii() and text.isdigit()):
            return False
        score = int(text)
        expected = os.environ.get("EXPECTED_SCORE")
        if expected is not None:
            return score == int(expected)
        return 1 <= score <= 1000
    except Exception as e:
        print(f"score test error: {e}")
        return False
    finally:
        if driver is not None:
            driver.quit()


def main_function():
    url = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SCORE_URL", "http://localhost:8777")
    if test_scores_service(url):
        print("PASS")
        sys.exit(0)
    print("FAIL")
    sys.exit(1)


if __name__ == "__main__":
    main_function()
