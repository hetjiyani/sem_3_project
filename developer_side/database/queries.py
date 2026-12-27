import datetime
import json
from pathlib import Path
from typing import Any, Optional

from database.connection import get_db_connection
from database.models import ALL_JOB_TABLES, resolve_table_name


def _normalize_date(value: Any) -> Optional[str]:
    if not value:
        return None
    text = str(value).strip()
    if not text:
        return None
    if len(text) >= 10 and text[4] == "-" and text[7] == "-":
        return text[:10]
    return None


def _safe_table(table_name: str) -> str:
    resolved = resolve_table_name(table_name)
    if resolved not in ALL_JOB_TABLES:
        raise ValueError(f"Table not allowed: {table_name}")
    return resolved


# ==========================================
# LOCATIONS
# ==========================================

def _get_or_create_location_id_with_cursor(cursor, location_text: Optional[str]) -> Optional[int]:
    if not location_text:
        return None
    clean = str(location_text).strip()[:255]
    if not clean:
        return None

    cursor.execute(
        "SELECT location_id FROM locations WHERE location = %s LIMIT 1",
        (clean,),
    )
    existing = cursor.fetchone()
    if existing:
        return existing["location_id"]

    cursor.execute(
        "INSERT IGNORE INTO locations (location) VALUES (%s)",
        (clean,),
    )
    if cursor.lastrowid:
        return cursor.lastrowid

    cursor.execute(
        "SELECT location_id FROM locations WHERE location = %s LIMIT 1",
        (clean,),
    )
    row = cursor.fetchone()
    return row["location_id"] if row else None


def get_locations() -> list[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT location_id, location FROM locations ORDER BY location ASC"
            )
            return cursor.fetchall()


# ==========================================
# SAVE / UPSERT JOBS
# ==========================================

def save_jobs_batch(category_or_table: str, jobs: list[dict], update_existing: bool = True) -> dict:
    """
    Insert a batch of extracted LinkedIn job dicts into locations + target category table.
    Returns counts: {table, total, inserted, updated, skipped}.
    """
    table = _safe_table(category_or_table)
    inserted = 0
    updated = 0
    skipped = 0
    location_cache: dict[str, int] = {}

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            for job in jobs:
                job_id = str(job.get("job_id") or "").strip()[:50]
                if not job_id:
                    skipped += 1
                    continue

                loc_raw = (job.get("location") or "").strip()[:255]
                location_id = None
                if loc_raw:
                    if loc_raw in location_cache:
                        location_id = location_cache[loc_raw]
                    else:
                        location_id = _get_or_create_location_id_with_cursor(cursor, loc_raw)
                        if location_id is not None:
                            location_cache[loc_raw] = location_id

                posted_date = _normalize_date(job.get("posted_date"))
                values = (
                    job_id,
                    (job.get("job_title") or None),
                    (job.get("search_keyword") or None),
                    (job.get("company_name") or None),
                    (job.get("company_url") or None),
                    location_id,
                    posted_date,
                    (job.get("posted_text") or None),
                    (job.get("job_url") or None),
                    (job.get("company_logo") or None),
                )

                if update_existing:
                    affected = cursor.execute(
                        f"""
                        INSERT INTO `{table}` (
                            job_id, job_title, search_keyword, company_name,
                            company_url, location_id, posted_date, posted_text,
                            job_url, company_logo
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON DUPLICATE KEY UPDATE
                            job_title = VALUES(job_title),
                            search_keyword = VALUES(search_keyword),
                            company_name = VALUES(company_name),
                            company_url = VALUES(company_url),
                            location_id = VALUES(location_id),
                            posted_date = VALUES(posted_date),
                            posted_text = VALUES(posted_text),
                            job_url = VALUES(job_url),
                            company_logo = VALUES(company_logo)
                        """,
                        values,
                    )
                    # MySQL rowcount: 1 = inserted, 2 = updated, 0 = unchanged duplicate
                    if affected == 1:
                        inserted += 1
                    elif affected == 2:
                        updated += 1
                    else:
                        skipped += 1
                else:
                    affected = cursor.execute(
                        f"""
                        INSERT IGNORE INTO `{table}` (
                            job_id, job_title, search_keyword, company_name,
                            company_url, location_id, posted_date, posted_text,
                            job_url, company_logo
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        values,
                    )
                    if affected == 1:
                        inserted += 1
                    else:
                        skipped += 1

    return {
        "table": table,
        "total": len(jobs),
        "inserted": inserted,
        "updated": updated,
        "skipped": skipped,
    }


def import_json_file(file_path: Path, update_existing: bool = True) -> dict:
    """Import a single linkedin_json/*.json file into its matching MySQL table."""
    if not file_path.exists():
        raise FileNotFoundError(f"JSON file not found: {file_path}")
    table = resolve_table_name(file_path.name)
    raw = file_path.read_text(encoding="utf-8").strip()
    jobs = json.loads(raw) if raw else []
    if not isinstance(jobs, list):
        raise ValueError(f"Expected a JSON array in {file_path.name}")
    summary = save_jobs_batch(table, jobs, update_existing=update_existing)
    summary["file"] = file_path.name
    return summary


def import_linkedin_json_folder(folder_path: Path, update_existing: bool = True) -> dict:
    """Import all recognized *.json files inside linkedin_json/ into linkedin_jobs."""
    if not folder_path.exists():
        return {"files_processed": 0, "inserted": 0, "updated": 0, "skipped": 0, "results": [], "errors": []}

    results = []
    errors = []
    total_inserted = 0
    total_updated = 0
    total_skipped = 0

    for fp in sorted(folder_path.glob("*.json")):
        try:
            res = import_json_file(fp, update_existing=update_existing)
            results.append(res)
            total_inserted += res["inserted"]
            total_updated += res["updated"]
            total_skipped += res["skipped"]
        except Exception as exc:
            errors.append({"file": fp.name, "error": str(exc)})

    return {
        "files_processed": len(results),
        "inserted": total_inserted,
        "updated": total_updated,
        "skipped": total_skipped,
        "results": results,
        "errors": errors,
    }


# ==========================================
# BROWSE / STATS / DELETE
# ==========================================

def get_table_counts() -> dict:
    counts = {}
    total_jobs = 0
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS cnt FROM locations")
            locations_count = cursor.fetchone()["cnt"]
            for table in ALL_JOB_TABLES:
                cursor.execute(f"SELECT COUNT(*) AS cnt FROM `{table}`")
                c = cursor.fetchone()["cnt"]
                counts[table] = c
                total_jobs += c
    return {
        "locations": locations_count,
        "total_jobs": total_jobs,
        "tables": counts,
    }


def get_jobs(
    table_name: str,
    search: str = "",
    location: str = "",
    limit: int = 50,
    offset: int = 0,
) -> dict:
    table = _safe_table(table_name)
    limit = max(1, min(int(limit), 200))
    offset = max(0, int(offset))

    where_clauses = []
    params: list[Any] = []

    if search.strip():
        like = f"%{search.strip()}%"
        where_clauses.append(
            "(j.job_title LIKE %s OR j.company_name LIKE %s OR j.search_keyword LIKE %s)"
        )
        params.extend([like, like, like])

    if location.strip():
        where_clauses.append("l.location LIKE %s")
        params.append(f"%{location.strip()}%")

    where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                f"""
                SELECT COUNT(*) AS cnt
                FROM `{table}` j
                LEFT JOIN locations l ON l.location_id = j.location_id
                {where_sql}
                """,
                tuple(params),
            )
            total = cursor.fetchone()["cnt"]

            cursor.execute(
                f"""
                SELECT j.job_id, j.job_title, j.search_keyword, j.company_name,
                       j.company_url, j.location_id, l.location, j.posted_date,
                       j.posted_text, j.job_url, j.company_logo
                FROM `{table}` j
                LEFT JOIN locations l ON l.location_id = j.location_id
                {where_sql}
                ORDER BY j.posted_date DESC, j.job_id DESC
                LIMIT %s OFFSET %s
                """,
                tuple([*params, limit, offset]),
            )
            rows = cursor.fetchall()

    formatted = []
    for r in rows:
        pd = r.get("posted_date")
        formatted.append({
            **r,
            "posted_date": pd.isoformat() if isinstance(pd, (datetime.date, datetime.datetime)) else (str(pd) if pd else None),
        })

    return {
        "table": table,
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": formatted,
    }


def delete_job(table_name: str, job_id: str) -> bool:
    table = _safe_table(table_name)
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                f"DELETE FROM `{table}` WHERE job_id = %s",
                (str(job_id),),
            )
            return affected > 0
