import sys

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_scores_service(application_url):
    driver = None
    try:
        options = Options()
        options.add_argument("--headless=new")
        driver = webdriver.Chrome(options=options)
        driver.get(application_url)
        element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "score"))
        )
        text = element.text.strip()
        if not (text.isascii() and text.isdigit()):
            return False
        return 1 <= int(text) <= 1000
    except Exception:
        return False
    finally:
        if driver is not None:
            driver.quit()


def main_function():
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8777"
    if test_scores_service(url):
        print("PASS")
        sys.exit(0)
    print("FAIL")
    sys.exit(-1)


if __name__ == "__main__":
    main_function()
