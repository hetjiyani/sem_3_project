from pathlib import Path

import pymysql
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.templating import Jinja2Templates

from auth.session import get_nav_profile, is_authenticated, require_auth_api
from database import queries

router = APIRouter(tags=["jobs"])

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parents[1]

templates = Jinja2Templates(directory=[str(BASE_DIR), str(ROOT_DIR / "templates")])


def _parse_saved_ids(saved_only: bool, saved_ids_raw: str):
    if not saved_only:
        return None
    return [part.strip() for part in (saved_ids_raw or "").split(",") if part.strip()]


@router.get("/jobs")
def jobs_page(
    request: Request,
    q: str = Query(default=""),
    category: str = Query(default="all"),
    location: str = Query(default="all"),
    experience: str = Query(default="all"),
    days: int = Query(default=0),
    keyword: str = Query(default="all"),
    company: str = Query(default=""),
    remote: bool = Query(default=False),
    sort: str = Query(default="openings"),
    page: int = Query(default=1),
):
    authed = is_authenticated(request)
    data = None
    db_error = None
    if authed:
        try:
            data = queries.search_jobs(
                q=q,
                category=category,
                location=location,
                experience=experience,
                days=days,
                keyword=keyword,
                company=company,
                remote_only=remote,
                sort=sort,
                page=page,
                page_size=20,
            )
        except pymysql.err.OperationalError:
            db_error = "Cannot connect to MySQL database 'linkedin_jobs'. Start XAMPP MySQL and refresh."
        except Exception as exc:
            db_error = str(exc)

    return templates.TemplateResponse(
        request=request,
        name="jobs.html",
        context={
            "active_page": "jobs",
            "result": data,
            "db_error": db_error,
            "auth_required": not authed,
            "nav_profile": get_nav_profile(request) if authed else None,
        },
    )


@router.get("/api/jobs")
def api_search_jobs(
    request: Request,
    q: str = Query(default=""),
    category: str = Query(default="all"),
    location: str = Query(default="all"),
    experience: str = Query(default="all"),
    days: int = Query(default=0),
    keyword: str = Query(default="all"),
    company: str = Query(default=""),
    remote: bool = Query(default=False),
    sort: str = Query(default="openings"),
    saved_only: bool = Query(default=False),
    saved_ids: str = Query(default=""),
    page: int = Query(default=1),
    page_size: int = Query(default=20),
):
    require_auth_api(request)
    try:
        return queries.search_jobs(
            q=q,
            category=category,
            location=location,
            experience=experience,
            days=days,
            keyword=keyword,
            company=company,
            remote_only=remote,
            sort=sort,
            saved_ids=_parse_saved_ids(saved_only, saved_ids),
            page=page,
            page_size=page_size,
        )
    except pymysql.err.OperationalError as exc:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL database 'linkedin_jobs'. Start XAMPP MySQL and try again.",
        ) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
