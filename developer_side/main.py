import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

import pymysql
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

import config_store
import extract_jobs
import start
from database import connection, models, queries

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(_app: FastAPI):
    config_store.load_config()
    extract_jobs.OUTPUT_FOLDER.mkdir(exist_ok=True)
    try:
        models.init_jobs_db()
        print(f"Developer DB '{connection.DB_NAME}' is ready.")
    except Exception as exc:
        print(
            f"[WARNING] Could not initialize '{connection.DB_NAME}' on startup: {exc}\n"
            "Make sure XAMPP MySQL is running."
        )
    yield


app = FastAPI(title="Job360 Developer Console", lifespan=lifespan)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


# ==========================================
# SCHEMAS
# ==========================================

class ConfigPayload(BaseModel):
    LOCATION: str
    SCROLL_LIMIT: int
    AUTO_SYNC_DB: bool = True
    HEADLESS: bool = False
    JOB_CATEGORIES: dict[str, list[str]]


class StartScrapePayload(BaseModel):
    selected_categories: Optional[list[str]] = None
    single_category: Optional[str] = None
    single_keyword: Optional[str] = None


class ImportJsonPayload(BaseModel):
    file_name: Optional[str] = None
    update_existing: bool = True


def _db_http_error(exc: Exception) -> HTTPException:
    if isinstance(exc, ValueError):
        return HTTPException(status_code=400, detail=str(exc))
    if isinstance(exc, FileNotFoundError):
        return HTTPException(status_code=404, detail=str(exc))
    if isinstance(exc, pymysql.err.OperationalError):
        return HTTPException(
            status_code=503,
            detail=f"Cannot connect to MySQL database '{connection.DB_NAME}'. Ensure XAMPP MySQL is running.",
        )
    return HTTPException(status_code=500, detail=str(exc))


# ==========================================
# FRONTEND PAGE
# ==========================================

@app.get("/")
def dev_home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "db_name": connection.DB_NAME,
            "category_to_table": models.CATEGORY_TO_TABLE,
            "tables": models.ALL_JOB_TABLES,
        },
    )


# ==========================================
# HEALTH
# ==========================================

@app.get("/api/health")
def api_health():
    connected = False
    err = None
    try:
        with connection.get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
        connected = True
    except Exception as exc:
        err = str(exc)

    return {
        "status": "ok",
        "database": connection.DB_NAME,
        "db_connected": connected,
        "error": err,
    }


# ==========================================
# CONFIG (MANAGES start.py SETTINGS)
# ==========================================

@app.get("/api/config")
def api_get_config():
    return {
        "config": config_store.load_config(),
        "category_to_table": models.CATEGORY_TO_TABLE,
    }


@app.put("/api/config")
def api_save_config(payload: ConfigPayload):
    try:
        saved = config_store.save_config(payload.model_dump())
        return {"ok": True, "config": saved}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/config/reset")
def api_reset_config():
    return {"ok": True, "config": config_store.reset_config()}


# ==========================================
# SCRAPER RUNNER
# ==========================================

@app.post("/api/scraper/start")
def api_start_scraper(payload: StartScrapePayload):
    try:
        state = start.start_background_scrape(
            selected_categories=payload.selected_categories,
            single_category=payload.single_category,
            single_keyword=payload.single_keyword,
        )
        return {"ok": True, "state": state}
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/scraper/stop")
def api_stop_scraper():
    stopped = start.stop_scrape()
    return {"ok": stopped, "state": start.get_runner_state()}


@app.get("/api/scraper/status")
def api_scraper_status():
    return start.get_runner_state()


# ==========================================
# JSON FILES -> MYSQL SYNC
# ==========================================

@app.get("/api/json-files")
def api_list_json_files():
    folder = extract_jobs.OUTPUT_FOLDER
    folder.mkdir(exist_ok=True)
    files = []
    for fp in sorted(folder.glob("*.json")):
        count = 0
        error = None
        mapped_table = None
        try:
            mapped_table = models.resolve_table_name(fp.name)
        except ValueError:
            mapped_table = None

        try:
            raw = fp.read_text(encoding="utf-8").strip()
            parsed = json.loads(raw) if raw else []
            count = len(parsed) if isinstance(parsed, list) else 0
        except Exception as exc:
            error = str(exc)

        files.append({
            "file_name": fp.name,
            "table_name": mapped_table,
            "job_count": count,
            "size_kb": round(fp.stat().st_size / 1024, 1),
            "error": error,
        })
    return {"folder": str(folder), "files": files}


@app.post("/api/db/import-json")
def api_import_json(payload: ImportJsonPayload):
    folder = extract_jobs.OUTPUT_FOLDER
    folder.mkdir(exist_ok=True)
    try:
        models.init_jobs_db()
        if payload.file_name:
            safe_name = Path(payload.file_name).name
            if safe_name != payload.file_name:
                raise HTTPException(status_code=400, detail="Invalid filename.")
            target = (folder / safe_name).resolve()
            if target.parent != folder.resolve():
                raise HTTPException(status_code=400, detail="Invalid file path.")
            summary = queries.import_json_file(target, update_existing=payload.update_existing)
            return {"ok": True, "mode": "single", "summary": summary}

        summary = queries.import_linkedin_json_folder(
            folder,
            update_existing=payload.update_existing,
        )
        return {"ok": True, "mode": "all", "summary": summary}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_http_error(exc) from exc


# ==========================================
# DATABASE BROWSER (linkedin_jobs)
# ==========================================

@app.get("/api/db/stats")
def api_db_stats():
    try:
        return queries.get_table_counts()
    except Exception as exc:
        raise _db_http_error(exc) from exc


@app.get("/api/db/jobs")
def api_db_jobs(
    table: str = "ai_ml",
    search: str = "",
    location: str = "",
    limit: int = 50,
    offset: int = 0,
):
    try:
        return queries.get_jobs(
            table_name=table,
            search=search,
            location=location,
            limit=limit,
            offset=offset,
        )
    except Exception as exc:
        raise _db_http_error(exc) from exc


@app.delete("/api/db/jobs/{table_name}/{job_id}")
def api_delete_job(table_name: str, job_id: str):
    try:
        deleted = queries.delete_job(table_name, job_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Job not found.")
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_http_error(exc) from exc
