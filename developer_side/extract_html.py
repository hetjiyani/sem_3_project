import threading
import time
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import quote_plus

from selenium import webdriver
from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import extract_jobs

BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "linkedin.html"


def build_chrome_options(headless: bool = False) -> Options:
    options = Options()
    # Keep startup fast and avoid waiting for slow third-party images/trackers
    options.page_load_strategy = "eager"
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-notifications")
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option(
        "prefs",
        {
            "profile.managed_default_content_settings.images": 2,
            "profile.default_content_setting_values.notifications": 2,
        },
    )
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-dev-shm-usage")
    return options


def create_driver(headless: bool = False) -> webdriver.Chrome:
    return webdriver.Chrome(options=build_chrome_options(headless=headless))


def build_search_url(job: str, location: str) -> str:
    return (
        "https://www.linkedin.com/jobs/search"
        f"?keywords={quote_plus(job)}&location={quote_plus(location)}"
    )


def start_scraping(
    JOB: str,
    LOCATION: str,
    SCROLL_LIMIT: int,
    FOLDER: str,
    auto_sync_db: bool = True,
    headless: bool = False,
    stop_event: Optional[threading.Event] = None,
    log_fn: Optional[Callable[[str], None]] = None,
    driver: Optional[webdriver.Chrome] = None,
) -> dict:
    def log(msg: str):
        if log_fn:
            log_fn(msg)
        else:
            print(msg)

    owns_driver = driver is None
    if owns_driver:
        driver = create_driver(headless=headless)
    wait = WebDriverWait(driver, 20)
    html_saved = False

    try:
        if stop_event and stop_event.is_set():
            log("Scrape stopped before searching.")
            return {}

        # Open public LinkedIn job search directly:
        # 1) Faster (skips homepage + clicking Jobs + typing keywords)
        # 2) Fixes headless timeout where 800x600 collapses the homepage navbar link
        search_url = build_search_url(JOB, LOCATION)
        mode_label = "hidden" if headless else "visible"
        log(f"Opening LinkedIn Jobs ({mode_label}) for '{JOB}' in '{LOCATION}'...")
        driver.get(search_url)

        current_url = (driver.current_url or "").lower()
        if any(marker in current_url for marker in ("authwall", "/checkpoint/", "/login", "uas/login")):
            raise RuntimeError(
                "LinkedIn redirected to a login or verification page. "
                "Turn off 'Run Chrome hidden' and complete the prompt directly in Chrome."
            )

        try:
            wait.until(
                lambda d: d.find_elements(By.CSS_SELECTOR, "div.base-card.job-search-card")
                or d.find_elements(By.ID, "job-search-bar-keywords")
            )
        except TimeoutException as exc:
            raise RuntimeError(
                "Timed out waiting for LinkedIn job results to load. "
                "LinkedIn may be slow or showing a login/verification page."
            ) from exc

        time.sleep(1.5)
        log("Job search started!")

        def all_jobs_viewed():
            message = driver.find_elements(By.CSS_SELECTOR, ".see-more-jobs__viewed-all")
            return len(message) > 0 and message[0].is_displayed()

        # Scroll and load jobs
        for i in range(SCROLL_LIMIT):
            if stop_event and stop_event.is_set():
                log("Stop requested — saving collected HTML so far...")
                break

            log(f"Scroll number: {i + 1} / {SCROLL_LIMIT}")

            if all_jobs_viewed():
                log("All jobs have been viewed!")
                break

            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2.5)

            if all_jobs_viewed():
                log("All jobs have been viewed!")
                break

            buttons = driver.find_elements(By.XPATH, "//button[@aria-label='See more jobs']")
            if buttons and buttons[0].is_displayed():
                log("See more jobs button found! Clicking...")
                try:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", buttons[0])
                    buttons[0].click()
                except ElementClickInterceptedException:
                    driver.execute_script("arguments[0].click();", buttons[0])
                time.sleep(3.5)
            else:
                log("No See more jobs button. Scrolling again.")
        else:
            log("Scrolling limit reached.")

        # Save final HTML
        HTML_FILE.write_text(driver.page_source, encoding="utf-8")
        html_saved = True
        log("HTML saved successfully!")
    finally:
        if owns_driver:
            driver.quit()
        if html_saved:
            return extract_jobs.extract_job_to_json(
                JOB,
                FOLDER,
                auto_sync_db=auto_sync_db,
                log_fn=log_fn,
            )
    return {}
