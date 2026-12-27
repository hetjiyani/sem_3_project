import html
import json
import re
from pathlib import Path
from typing import Callable, Optional

from bs4 import BeautifulSoup

from database import models, queries

BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "linkedin.html"
OUTPUT_FOLDER = BASE_DIR / "linkedin_json"


def extract_job_to_json(
    JOB: str,
    FOLDER: str,
    auto_sync_db: bool = True,
    log_fn: Optional[Callable[[str], None]] = None,
) -> dict:
    def log(msg: str):
        if log_fn:
            log_fn(msg)
        else:
            print(msg)

    OUTPUT_FOLDER.mkdir(exist_ok=True)

    # Category-based filename
    filename = re.sub(r"[^a-zA-Z0-9]+", "_", FOLDER).strip("_")
    output_file = OUTPUT_FOLDER / f"{filename}.json"

    # Load existing JSON
    existing_jobs = []
    if output_file.exists():
        content = output_file.read_text(encoding="utf-8").strip()
        if content:
            existing_jobs = json.loads(content)

    existing_ids = {
        str(job["job_id"])
        for job in existing_jobs
        if job.get("job_id")
    }

    if not HTML_FILE.exists():
        log("HTML file not found!")
        return {"found": 0, "new": 0, "duplicates": 0, "total": len(existing_jobs)}

    soup = BeautifulSoup(HTML_FILE.read_text(encoding="utf-8"), "html.parser")
    job_cards = soup.select("div.base-card.job-search-card")
    log(f"Total job cards found: {len(job_cards)}")

    new_jobs = []
    duplicates = 0

    for card in job_cards:
        job_id = card.get("data-entity-urn", "")
        job_id = job_id.split(":")[-1] if job_id else None
        if not job_id:
            continue

        if str(job_id) in existing_ids:
            duplicates += 1
            continue

        title_tag = card.select_one("h3.base-search-card__title")
        job_title = title_tag.get_text(strip=True) if title_tag else None

        company_tag = card.select_one("h4.base-search-card__subtitle a")
        company_name = company_tag.get_text(strip=True) if company_tag else None
        company_url = company_tag.get("href") if company_tag else None

        location_tag = card.select_one("span.job-search-card__location")
        location = location_tag.get_text(strip=True) if location_tag else None

        date_tag = card.select_one("time.job-search-card__listdate")
        posted_date = date_tag.get("datetime") if date_tag else None
        posted_text = date_tag.get_text(strip=True) if date_tag else None

        job_link_tag = card.select_one("a.base-card__full-link")
        job_url = job_link_tag.get("href") if job_link_tag else None

        logo_tag = card.select_one("img.artdeco-entity-image")
        company_logo = None
        if logo_tag:
            src = logo_tag.get("src") or ""
            delayed = logo_tag.get("data-delayed-url") or ""
            company_logo = src if src.startswith("http") else (delayed or src or None)

        job = {
            "job_id": str(job_id),
            "job_title": job_title,
            "search_keyword": JOB,
            "company_name": company_name,
            "company_url": html.unescape(company_url) if company_url else None,
            "location": location,
            "posted_date": posted_date,
            "posted_text": posted_text,
            "job_url": html.unescape(job_url) if job_url else None,
            "company_logo": html.unescape(company_logo) if company_logo else None,
        }
        new_jobs.append(job)
        existing_ids.add(str(job_id))

    all_jobs = existing_jobs + new_jobs
    output_file.write_text(
        json.dumps(all_jobs, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    log(
        f"Extraction summary [{FOLDER} / {JOB}]: "
        f"cards={len(job_cards)}, new={len(new_jobs)}, "
        f"duplicates={duplicates}, total={len(all_jobs)} -> {output_file.name}"
    )

    db_summary = None
    if auto_sync_db and all_jobs:
        try:
            models.init_jobs_db()
            db_summary = queries.save_jobs_batch(FOLDER, all_jobs, update_existing=True)
            log(
                f"MySQL synced [{db_summary['table']}]: "
                f"inserted={db_summary['inserted']}, updated={db_summary['updated']}, "
                f"skipped={db_summary['skipped']}"
            )
        except Exception as exc:
            log(f"[WARNING] JSON saved, but MySQL sync failed: {exc}")

    return {
        "file": output_file.name,
        "category": FOLDER,
        "keyword": JOB,
        "found": len(job_cards),
        "new": len(new_jobs),
        "duplicates": duplicates,
        "total": len(all_jobs),
        "db_summary": db_summary,
    }
