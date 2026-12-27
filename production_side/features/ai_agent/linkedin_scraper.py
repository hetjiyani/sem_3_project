import html
import threading
import time
from typing import Callable, Optional
from urllib.parse import quote_plus

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def build_chrome_options(headless: bool = True) -> Options:
    options = Options()
    # Keep startup fast and avoid waiting on third-party images/trackers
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


def build_search_url(role_title: str, location: str) -> str:
    params = f"keywords={quote_plus(role_title)}"
    if (location or "").strip():
        params += f"&location={quote_plus(location.strip())}"
    return f"https://www.linkedin.com/jobs/search?{params}"


def parse_job_cards_from_html(page_html: str, role_title: str) -> list[dict]:
    """Parse real LinkedIn public job cards into clean dicts."""
    soup = BeautifulSoup(page_html or "", "html.parser")
    job_cards = soup.select("div.base-card.job-search-card")
    jobs: list[dict] = []
    seen_ids: set[str] = set()

    for card in job_cards:
        urn = card.get("data-entity-urn", "")
        job_id = urn.split(":")[-1].strip() if urn else ""
        if not job_id or job_id in seen_ids:
            continue
        seen_ids.add(job_id)

        title_tag = card.select_one("h3.base-search-card__title")
        job_title = title_tag.get_text(strip=True) if title_tag else ""

        company_tag = card.select_one("h4.base-search-card__subtitle a")
        if not company_tag:
            company_tag = card.select_one("h4.base-search-card__subtitle")
        company_name = company_tag.get_text(strip=True) if company_tag else ""
        company_url = company_tag.get("href") if company_tag and company_tag.name == "a" else None

        location_tag = card.select_one("span.job-search-card__location")
        location = location_tag.get_text(strip=True) if location_tag else ""

        date_tag = card.select_one("time.job-search-card__listdate")
        if not date_tag:
            date_tag = card.select_one("time.job-search-card__listdate--new")
        posted_date = date_tag.get("datetime") if date_tag else None
        posted_text = date_tag.get_text(strip=True) if date_tag else ""

        job_link_tag = card.select_one("a.base-card__full-link")
        job_url = job_link_tag.get("href") if job_link_tag else None

        logo_tag = card.select_one("img.artdeco-entity-image")
        company_logo = None
        if logo_tag:
            src = logo_tag.get("src") or ""
            delayed = logo_tag.get("data-delayed-url") or ""
            company_logo = src if src.startswith("http") else (delayed or src or None)

        jobs.append({
            "job_id": job_id,
            "job_title": job_title or "Untitled Role",
            "search_keyword": role_title,
            "company_name": company_name or "Unknown Company",
            "company_url": html.unescape(company_url) if company_url else "",
            "location": location or "Unspecified",
            "posted_date": posted_date or None,
            "posted_text": posted_text or "",
            "job_url": html.unescape(job_url) if job_url else "",
            "company_logo": html.unescape(company_logo) if company_logo else "",
        })

    return jobs


def scrape_single_title(
    role_title: str,
    location: str = "",
    scroll_limit: int = 8,
    headless: bool = True,
    stop_event: Optional[threading.Event] = None,
    log_fn: Optional[Callable[[str, str], None]] = None,
) -> list[dict]:
    """
    Scrape public LinkedIn Jobs for ONE role title and area only.
    Does not touch developer_side files or bypass login/verification prompts.
    """
    def report(step: str, message: str):
        if log_fn:
            log_fn(step, message)
        else:
            print(f"[AI Agent] {message}")

    clean_title = (role_title or "").strip()
    if not clean_title:
        raise ValueError("Please enter a single job title.")
    if "," in clean_title or "\n" in clean_title:
        raise ValueError("Please enter only ONE job title at a time (remove commas).")

    safe_scrolls = max(1, min(30, int(scroll_limit or 8)))
    mode_label = "hidden" if headless else "visible"
    report("Starting Chrome", f"Launching Chrome ({mode_label}) for '{clean_title}'...")

    driver = webdriver.Chrome(options=build_chrome_options(headless=headless))
    wait = WebDriverWait(driver, 20)
    page_html = ""

    try:
        if stop_event and stop_event.is_set():
            report("Stopped", "Run stopped before opening LinkedIn.")
            return []

        def check_authwall():
            current_url = (driver.current_url or "").lower()
            if any(marker in current_url for marker in ("authwall", "/checkpoint/", "/login", "uas/login")):
                raise RuntimeError(
                    "LinkedIn redirected to a login or verification page. "
                    "Turn off 'Run Chrome hidden' to complete the check directly in Chrome, or try again later."
                )

        # STEP 1: Open LinkedIn homepage
        report("Opening LinkedIn", "Step 1: Opening https://www.linkedin.com/ ...")
        driver.get("https://www.linkedin.com/")
        time.sleep(2.5)
        check_authwall()

        if stop_event and stop_event.is_set():
            report("Stopped", "Run stopped after opening LinkedIn homepage.")
            return []

        # STEP 2: Click on Jobs link
        report("Opening LinkedIn", "Step 2: Clicking Jobs on LinkedIn...")
        try:
            jobs_link = wait.until(
                EC.presence_of_element_located((By.XPATH, "//a[contains(@href, '/jobs/search')]"))
            )
            try:
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", jobs_link)
                jobs_link.click()
            except (ElementClickInterceptedException, Exception):
                driver.execute_script("arguments[0].click();", jobs_link)
        except TimeoutException as exc:
            check_authwall()
            raise RuntimeError(
                "Could not find the Jobs button on LinkedIn homepage. "
                "Try turning off 'Run Chrome hidden' to inspect Chrome."
            ) from exc

        time.sleep(3)
        check_authwall()

        if stop_event and stop_event.is_set():
            report("Stopped", "Run stopped before entering job title.")
            return []

        # STEP 3: Enter single job title keyword
        report("Opening LinkedIn", f"Step 3: Typing job title '{clean_title}'...")
        try:
            job_input = wait.until(
                EC.element_to_be_clickable((By.ID, "job-search-bar-keywords"))
            )
        except TimeoutException as exc:
            check_authwall()
            raise RuntimeError(
                "Timed out waiting for LinkedIn job search box. "
                "LinkedIn may be slow or showing a verification page."
            ) from exc

        job_input.clear()
        job_input.send_keys(clean_title)

        # STEP 4: Enter location / area and press Enter
        area_label = location.strip() or ""
        location_input = wait.until(
            EC.element_to_be_clickable((By.ID, "job-search-bar-location"))
        )
        location_input.clear()
        if area_label:
            report("Opening LinkedIn", f"Step 4: Typing location '{area_label}' and searching...")
            location_input.send_keys(area_label)
        else:
            report("Opening LinkedIn", "Step 4: Submitting job search...")
        location_input.send_keys(Keys.ENTER)

        time.sleep(3.5)
        check_authwall()

        try:
            wait.until(
                lambda d: d.find_elements(By.CSS_SELECTOR, "div.base-card.job-search-card")
                or d.find_elements(By.CSS_SELECTOR, ".see-more-jobs__viewed-all")
            )
        except TimeoutException as exc:
            check_authwall()
            raise RuntimeError(
                "Timed out waiting for LinkedIn job results to load. "
                "LinkedIn may be slow or showing a login/verification page."
            ) from exc

        report("Scrolling LinkedIn", "Job search started! Loading postings...")
        time.sleep(1.0)

        def all_jobs_viewed():
            msg = driver.find_elements(By.CSS_SELECTOR, ".see-more-jobs__viewed-all")
            return len(msg) > 0 and msg[0].is_displayed()

        for i in range(safe_scrolls):
            if stop_event and stop_event.is_set():
                report("Extracting jobs", "Stop requested — extracting jobs loaded so far...")
                break

            report("Scrolling LinkedIn", f"Loading postings (scroll {i + 1} / {safe_scrolls})...")
            if all_jobs_viewed():
                report("Scrolling LinkedIn", "All available postings on LinkedIn have been loaded.")
                break

            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2.5)

            if all_jobs_viewed():
                report("Scrolling LinkedIn", "All available postings on LinkedIn have been loaded.")
                break

            buttons = driver.find_elements(By.XPATH, "//button[@aria-label='See more jobs']")
            if buttons and buttons[0].is_displayed():
                report("Scrolling LinkedIn", "Clicking 'See more jobs'...")
                try:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", buttons[0])
                    buttons[0].click()
                except ElementClickInterceptedException:
                    driver.execute_script("arguments[0].click();", buttons[0])
                time.sleep(3.5)

        page_html = driver.page_source
    finally:
        driver.quit()

    report("Extracting jobs", "Parsing real LinkedIn job cards...")
    jobs = parse_job_cards_from_html(page_html, clean_title)
    report("Extracting jobs", f"Extracted {len(jobs)} unique LinkedIn job posting(s).")
    return jobs
