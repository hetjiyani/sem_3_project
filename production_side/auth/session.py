import base64
import hashlib
import hmac
import json
import os
from typing import Optional

from fastapi import Request, Response

COOKIE_NAME = "job360_session"
_SECRET_KEY = os.getenv("JOB360_SECRET_KEY", "job360-local-dev-secret-change-me")


def _sign(payload_b64: str) -> str:
    return hmac.new(
        _SECRET_KEY.encode("utf-8"),
        payload_b64.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def set_session_cookie(response: Response, user_id: int, email: str) -> None:
    payload = json.dumps({"user_id": user_id, "email": email}).encode("utf-8")
    payload_b64 = base64.urlsafe_b64encode(payload).decode("ascii")
    token = f"{payload_b64}.{_sign(payload_b64)}"
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 7,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(key=COOKIE_NAME, path="/")


def get_session(request: Request) -> Optional[dict]:
    token = request.cookies.get(COOKIE_NAME)
    if not token or "." not in token:
        return None
    payload_b64, sig = token.rsplit(".", 1)
    if not hmac.compare_digest(_sign(payload_b64), sig):
        return None
    try:
        data = json.loads(base64.urlsafe_b64decode(payload_b64.encode("ascii")).decode("utf-8"))
        if "user_id" in data:
            return data
    except Exception:
        return None
    return None


def get_current_user_id(request: Request) -> Optional[int]:
    session = get_session(request)
    if not session:
        return None
    uid = int(session["user_id"])
    # Enforce live suspension, email block, and deletion status immediately
    try:
        from database import queries

        state = queries.get_user_access_state(uid)
        if not state.get("allowed"):
            return None
    except Exception:
        pass
    return uid


def get_blocked_reason(request: Request) -> str:
    """Return suspension/block reason if cookie belongs to a blocked/suspended account."""
    session = get_session(request)
    if not session:
        return ""
    try:
        from database import queries

        state = queries.get_user_access_state(int(session["user_id"]))
        if not state.get("allowed") and state.get("code") in {"suspended", "blocked"}:
            return state.get("reason") or ""
    except Exception:
        pass
    return ""


def is_authenticated(request: Request) -> bool:
    return get_current_user_id(request) is not None


def require_auth_api(request: Request) -> int:
    from fastapi import HTTPException

    session = get_session(request)
    if not session:
        raise HTTPException(
            status_code=401,
            detail="Authentication required. Please sign in first.",
        )
    uid = int(session["user_id"])
    try:
        from database import queries

        state = queries.get_user_access_state(uid)
        if not state.get("allowed"):
            code = 403 if state.get("code") in {"suspended", "blocked"} else 401
            raise HTTPException(status_code=code, detail=state.get("reason") or "Access denied.")
    except HTTPException:
        raise
    except Exception:
        pass
    return uid


def safe_next_url(value: Optional[str], fallback: str = "/dashboard") -> str:
    clean = (value or "").strip()
    if clean.startswith("/") and not clean.startswith("//") and "\\" not in clean:
        return clean
    return fallback


DEFAULT_AVATAR = "/static/images/default-avatar.svg"


def format_nav_profile(profile: Optional[dict], fallback_email: str = "") -> dict:
    p = profile or {}
    email = (p.get("email") or fallback_email or "").strip()
    full_name = (p.get("full_name") or "").strip()
    headline = (p.get("professional_headline") or "").strip()
    avatar = (p.get("profile_image_path") or "").strip() or DEFAULT_AVATAR

    name = full_name or (email.split("@")[0] if "@" in email else email) or "My Profile"
    subtitle = headline or email or "Job360 Member"
    return {
        "name": name,
        "subtitle": subtitle,
        "avatar": avatar,
    }


def get_nav_profile(request: Request, profile: Optional[dict] = None) -> dict:
    session = get_session(request)
    fallback_email = (session.get("email") or "") if session else ""
    if profile is not None:
        return format_nav_profile(profile, fallback_email)

    if not session:
        return format_nav_profile(None)

    try:
        from database import queries

        row = queries.ensure_profile(int(session["user_id"]))
        return format_nav_profile(row, fallback_email)
    except Exception:
        return format_nav_profile(None, fallback_email)
