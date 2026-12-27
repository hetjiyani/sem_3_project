from pathlib import Path

import pymysql
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from auth.session import safe_next_url, set_session_cookie
from database import queries

router = APIRouter(tags=["auth"])

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class SignupPayload(BaseModel):
    email: str
    password: str
    next: str = ""


@router.get("/signup")
def signup_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="signup.html",
        context={"page_title": "Create Account"},
    )


@router.post("/api/signup")
def api_signup(payload: SignupPayload):
    try:
        email = queries.validate_email(payload.email)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        blocked = queries.check_email_blocked(email)
    except pymysql.err.OperationalError as exc:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL. Please make sure XAMPP MySQL is running.",
        ) from exc

    if blocked:
        reason = (blocked.get("reason") or "").strip()
        detail = f" Reason: {reason}" if reason else ""
        raise HTTPException(
            status_code=403,
            detail=f"This email address has been blocked by the administrator.{detail}",
        )

    try:
        user = queries.create_user(email, payload.password)
    except ValueError as exc:
        msg = str(exc)
        status = 409 if "already exists" in msg.lower() else 400
        raise HTTPException(status_code=status, detail=msg) from exc
    except pymysql.err.OperationalError as exc:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL. Please make sure XAMPP MySQL is running.",
        ) from exc

    try:
        queries.record_user_login(user["user_id"])
        queries.record_user_activity(user["user_id"], "Created account", "/signup")
    except Exception:
        pass

    response = JSONResponse(
        status_code=201,
        content={
            "ok": True,
            "redirect": safe_next_url(payload.next),
            "user_id": user["user_id"],
            "email": user["email"],
        },
    )
    set_session_cookie(response, user["user_id"], user["email"])
    return response
