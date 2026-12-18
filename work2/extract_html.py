# Start Chrome
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import extract_jobs
from selenium.webdriver.chrome.options import Options

def start_scraping(JOB,LOCATION,SCROLL_LIMIT):

    options = Options()

    options.add_argument("--disable-extensions")
    options.add_argument("--disable-notifications")

    driver = webdriver.Chrome(options=options)

# Start Chrome
    # driver = webdriver.Chrome()
    wait = WebDriverWait(driver, 20)


    try:

        # STEP 1: Open LinkedIn homepage
        driver.get("https://www.linkedin.com/")

        time.sleep(3)

        # STEP 2: Click on Jobs
        jobs_link = wait.until(
            EC.element_to_be_clickable((
                By.CSS_SELECTOR,
                'a[data-tracking-control-name="guest_homepage-basic_guest_nav_menu_jobs"]'
            ))
        )

        jobs_link.click()

        time.sleep(5)

        # STEP 3: Enter job keyword
        job_input = wait.until(
            EC.element_to_be_clickable((By.ID, "job-search-bar-keywords"))
        )

        job_input.clear()
        job_input.send_keys(JOB)

        # STEP 4: Enter location
        location_input = driver.find_element(
            By.ID, "job-search-bar-location"
        )

        location_input.clear()
        location_input.send_keys(LOCATION)

        # STEP 5: Press Enter to search
        location_input.send_keys(Keys.ENTER)

        time.sleep(5)

        print("Job search started!")


        # Check whether all jobs are viewed
        def all_jobs_viewed():

            message = driver.find_elements(
                By.CSS_SELECTOR,
                ".see-more-jobs__viewed-all"
            )

            return len(message) > 0 and message[0].is_displayed()


        # STEP 6: Scroll and load jobs
        for i in range(SCROLL_LIMIT):

            print("Scroll number:", i + 1)

            # Check ending message
            if all_jobs_viewed():
                print("All jobs have been viewed!")
                break

            # Scroll to bottom
            driver.execute_script(
                "window.scrollTo(0, document.body.scrollHeight);"
            )

            time.sleep(3)

            # Check ending message again
            if all_jobs_viewed():
                print("All jobs have been viewed!")
                break

            # Find See more jobs button
            buttons = driver.find_elements(
                By.CSS_SELECTOR,
                "button.infinite-scroller__show-more-button"
            )

            if buttons and buttons[0].is_displayed():

                print("See more jobs button found!")

                buttons[0].click()

                time.sleep(5)

            else:
                print("No See more jobs button. Scrolling again.")

        else:
            print("Scrolling limit reached.")


        # STEP 7: Save final HTML
        html = driver.page_source

        with open("linkedin.html", "w", encoding="utf-8") as file:
            file.write(html)

        print("HTML saved successfully!")


    finally:
        driver.quit()
        extract_jobs.extract_job_to_json()
