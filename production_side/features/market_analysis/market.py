from pathlib import Path

import pymysql
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.templating import Jinja2Templates

from auth.session import is_authenticated, require_auth_api
from database import queries

router = APIRouter(tags=["market_analysis"])

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parents[1]

templates = Jinja2Templates(directory=[str(BASE_DIR), str(ROOT_DIR / "templates")])


@router.get("/market-analysis")
def market_page(
    request: Request,
    category: str = Query(default="all"),
    location: str = Query(default="all"),
    days: int = Query(default=0),
):
    authed = is_authenticated(request)
    analysis = None
    db_error = None
    if authed:
        try:
            analysis = queries.get_market_analysis(category=category, location=location, days=days)
        except pymysql.err.OperationalError:
            db_error = "Cannot connect to MySQL database 'linkedin_jobs'. Start XAMPP MySQL and refresh."
        except Exception as exc:
            db_error = str(exc)

    return templates.TemplateResponse(
        request=request,
        name="market.html",
        context={
            "analysis": analysis,
            "db_error": db_error,
            "auth_required": not authed,
        },
    )


@router.get("/api/market-analysis")
def api_market_analysis(
    request: Request,
    category: str = Query(default="all"),
    location: str = Query(default="all"),
    days: int = Query(default=0),
):
    require_auth_api(request)
    try:
        return queries.get_market_analysis(category=category, location=location, days=days)
    except pymysql.err.OperationalError as exc:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL database 'linkedin_jobs'. Start XAMPP MySQL and try again.",
        ) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
