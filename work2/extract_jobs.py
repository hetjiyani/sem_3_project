
from bs4 import BeautifulSoup
from pathlib import Path
import json
import html

def extract_job_to_json():
    # File paths
    html_file = Path("linkedin.html")

    output_folder = Path("linkedin_json")
    output_folder.mkdir(exist_ok=True)

    output_file = output_folder / "jobs.json"


    # Load existing JSON data
    existing_jobs = []

    if output_file.exists():
        with open(output_file, "r", encoding="utf-8") as file:
            content = file.read().strip()

            if content:
                existing_jobs = json.loads(content)


    # Get existing job IDs
    existing_ids = {
        str(job["job_id"])
        for job in existing_jobs
        if job.get("job_id")
    }


    # Check HTML file
    if not html_file.exists():
        print("HTML file not found!")
        raise SystemExit


    # Read HTML
    with open(html_file, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")


    # Find job cards
    job_cards = soup.select("div.base-card.job-search-card")

    print("Total job cards found:", len(job_cards))


    # Extract jobs
    new_jobs = []
    duplicates = 0

    for card in job_cards:

        # Job ID
        job_id = card.get("data-entity-urn", "")
        job_id = job_id.split(":")[-1] if job_id else None

        # Skip missing IDs
        if not job_id:
            continue

        # Skip duplicates
        if str(job_id) in existing_ids:
            duplicates += 1
            continue

        # Job title
        title_tag = card.select_one("h3.base-search-card__title")
        job_title = title_tag.get_text(strip=True) if title_tag else None

        # Company details
        company_tag = card.select_one(
            "h4.base-search-card__subtitle a"
        )

        company_name = company_tag.get_text(strip=True) if company_tag else None
        company_url = company_tag.get("href") if company_tag else None

        # Location
        location_tag = card.select_one(
            "span.job-search-card__location"
        )

        location = location_tag.get_text(strip=True) if location_tag else None

        # Posted date
        date_tag = card.select_one(
            "time.job-search-card__listdate"
        )

        posted_date = date_tag.get("datetime") if date_tag else None
        posted_text = date_tag.get_text(strip=True) if date_tag else None

        # Job URL
        job_link_tag = card.select_one("a.base-card__full-link")
        job_url = job_link_tag.get("href") if job_link_tag else None

        # Company logo
        logo_tag = card.select_one("img.artdeco-entity-image")
        company_logo = logo_tag.get("src") if logo_tag else None

        # Store job
        job = {
            "job_id": str(job_id),
            "job_title": job_title,
            "company_name": company_name,
            "company_url": html.unescape(company_url) if company_url else None,
            "location": location,
            "posted_date": posted_date,
            "posted_text": posted_text,
            "job_url": html.unescape(job_url) if job_url else None,
            "company_logo": html.unescape(company_logo) if company_logo else None
        }

        new_jobs.append(job)
        existing_ids.add(str(job_id))


    # Combine old and new jobs
    all_jobs = existing_jobs + new_jobs


    # Save JSON
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(all_jobs, file, indent=4, ensure_ascii=False)


    # Extraction summary
    print("\n========== EXTRACTION SUMMARY ==========")
    print("HTML file processed:", html_file.name)
    print("Total job cards found:", len(job_cards))
    print("New jobs added:", len(new_jobs))
    print("Duplicate jobs skipped:", duplicates)
    print("Total jobs in JSON:", len(all_jobs))
    print("JSON saved at:", output_file.resolve())
