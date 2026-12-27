import copy
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "scraper_config.json"

DEFAULT_CONFIG = {
    "LOCATION": "Ahmedabad",
    "SCROLL_LIMIT": 300,
    "AUTO_SYNC_DB": True,
    "HEADLESS": False,
    "JOB_CATEGORIES": {
        "AI / ML": [
            "AI Engineer",
            "Machine Learning Engineer",
            "AI Developer",
        ],
        "Software Development": [
            "Software Engineer",
            "Software Developer",
            "SDE",
        ],
        "Data": [
            "Data Scientist",
            "Data Analyst",
            "Data Engineer",
        ],
        "Web Development": [
            "Web Developer",
            "Full Stack Developer",
            "Web Engineer",
        ],
        "Backend Development": [
            "Backend Developer",
            "Backend Engineer",
        ],
        "Frontend Development": [
            "Frontend Developer",
            "UI Developer",
        ],
        "Mobile Development": [
            "Mobile App Developer",
            "Android Developer",
            "iOS Developer",
        ],
        "Cloud / DevOps": [
            "Cloud Engineer",
            "DevOps Engineer",
            "Site Reliability Engineer",
        ],
        "Cybersecurity": [
            "Security Engineer",
            "Cybersecurity Analyst",
        ],
        "Database": [
            "Database Engineer",
            "Database Administrator",
        ],
        "Testing / QA": [
            "QA Engineer",
            "Software Test Engineer",
            "Automation Engineer",
        ],
        "Research": [
            "Research Engineer",
            "Research Scientist",
        ],
        "Product": [
            "Product Manager",
            "Associate Product Manager",
        ],
        "UI / UX Design": [
            "UI Designer",
            "UX Designer",
            "Product Designer",
        ],
        "Embedded Systems": [
            "Embedded Engineer",
            "Firmware Engineer",
        ],
        "Blockchain": [
            "Blockchain Developer",
            "Web3 Developer",
        ],
        "IT / Support": [
            "IT Support Engineer",
            "System Administrator",
        ],
    },
}


def load_config() -> dict:
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG)
        return copy.deepcopy(DEFAULT_CONFIG)
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        merged = copy.deepcopy(DEFAULT_CONFIG)
        if isinstance(data.get("LOCATION"), str):
            merged["LOCATION"] = data["LOCATION"].strip() or DEFAULT_CONFIG["LOCATION"]
        if isinstance(data.get("SCROLL_LIMIT"), int) and data["SCROLL_LIMIT"] >= 1:
            merged["SCROLL_LIMIT"] = data["SCROLL_LIMIT"]
        if isinstance(data.get("AUTO_SYNC_DB"), bool):
            merged["AUTO_SYNC_DB"] = data["AUTO_SYNC_DB"]
        if isinstance(data.get("HEADLESS"), bool):
            merged["HEADLESS"] = data["HEADLESS"]
        if isinstance(data.get("JOB_CATEGORIES"), dict):
            cleaned_cats = {}
            for cat, titles in data["JOB_CATEGORIES"].items():
                if not isinstance(titles, list):
                    continue
                cleaned_cats[str(cat)] = [str(t).strip() for t in titles if str(t).strip()]
            merged["JOB_CATEGORIES"] = cleaned_cats
        return merged
    except Exception:
        return copy.deepcopy(DEFAULT_CONFIG)


def save_config(cfg: dict) -> dict:
    location = str(cfg.get("LOCATION", "Ahmedabad")).strip()
    if not location:
        raise ValueError("Location cannot be empty.")

    try:
        scroll_limit = int(cfg.get("SCROLL_LIMIT", 300))
    except (TypeError, ValueError) as exc:
        raise ValueError("Scroll limit must be a positive integer.") from exc
    if scroll_limit < 1 or scroll_limit > 2000:
        raise ValueError("Scroll limit must be between 1 and 2000.")

    raw_cats = cfg.get("JOB_CATEGORIES")
    if not isinstance(raw_cats, dict):
        raise ValueError("JOB_CATEGORIES must be a dictionary.")

    cleaned_cats = {}
    for cat, titles in raw_cats.items():
        cat_name = str(cat).strip()
        if not cat_name:
            continue
        if not isinstance(titles, list):
            raise ValueError(f"Keywords for '{cat_name}' must be a list.")
        deduped = []
        seen = set()
        for t in titles:
            title = str(t).strip()
            if title and title.lower() not in seen:
                deduped.append(title)
                seen.add(title.lower())
        cleaned_cats[cat_name] = deduped

    normalized = {
        "LOCATION": location,
        "SCROLL_LIMIT": scroll_limit,
        "AUTO_SYNC_DB": bool(cfg.get("AUTO_SYNC_DB", True)),
        "HEADLESS": bool(cfg.get("HEADLESS", False)),
        "JOB_CATEGORIES": cleaned_cats,
    }
    CONFIG_FILE.write_text(
        json.dumps(normalized, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )
    return normalized


def reset_config() -> dict:
    return save_config(DEFAULT_CONFIG)
