from pathlib import Path

import pymysql
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from auth.session import clear_session_cookie, safe_next_url, set_session_cookie
from database import queries

router = APIRouter(tags=["auth"])

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class LoginPayload(BaseModel):
    email: str
    password: str
    next: str = ""


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"page_title": "Sign In"},
    )


@router.post("/api/login")
def api_login(payload: LoginPayload):
    try:
        email = queries.validate_email(payload.email)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not payload.password:
        raise HTTPException(status_code=400, detail="Please enter your password.")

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
        user = queries.authenticate_user(email, payload.password)
    except pymysql.err.OperationalError as exc:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL. Please make sure XAMPP MySQL is running.",
        ) from exc

    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    try:
        state = queries.get_user_access_state(user["user_id"])
    except Exception:
        state = {"allowed": True}
    if not state.get("allowed"):
        raise HTTPException(
            status_code=403,
            detail=state.get("reason") or "Your account is currently disabled.",
        )

    try:
        queries.record_user_login(user["user_id"])
    except Exception:
        pass

    response = JSONResponse(
        content={
            "ok": True,
            "redirect": safe_next_url(payload.next),
            "user_id": user["user_id"],
            "email": user["email"],
        }
    )
    set_session_cookie(response, user["user_id"], user["email"])
    return response


@router.post("/api/logout")
def api_logout():
    response = JSONResponse(content={"ok": True, "redirect": "/login"})
    clear_session_cookie(response)
    return response


@router.get("/logout")
def logout_redirect():
    response = RedirectResponse(url="/login", status_code=302)
    clear_session_cookie(response)
    return response
