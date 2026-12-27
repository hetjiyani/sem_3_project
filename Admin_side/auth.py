import base64
import hashlib
import hmac
import json
import os
from typing import Optional

from fastapi import HTTPException, Request, Response

COOKIE_NAME = "job360_admin_session"
_SECRET_KEY = os.getenv("JOB360_ADMIN_SECRET", "job360-admin-dev-secret-change-me")


def _sign(payload_b64: str) -> str:
    return hmac.new(
        _SECRET_KEY.encode("utf-8"),
        payload_b64.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def set_admin_cookie(response: Response, admin: dict) -> None:
    payload = json.dumps(
        {"admin_id": admin["admin_id"], "email": admin["email"], "full_name": admin["full_name"]}
    ).encode("utf-8")
    b64 = base64.urlsafe_b64encode(payload).decode("ascii")
    response.set_cookie(
        key=COOKIE_NAME,
        value=f"{b64}.{_sign(b64)}",
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 3,
        path="/",
    )


def clear_admin_cookie(response: Response) -> None:
    response.delete_cookie(key=COOKIE_NAME, path="/")


def get_admin_session(request: Request) -> Optional[dict]:
    token = request.cookies.get(COOKIE_NAME)
    if not token or "." not in token:
        return None
    b64, sig = token.rsplit(".", 1)
    if not hmac.compare_digest(_sign(b64), sig):
        return None
    try:
        data = json.loads(base64.urlsafe_b64decode(b64.encode("ascii")).decode("utf-8"))
        if "admin_id" in data:
            return data
    except Exception:
        return None
    return None


def require_admin_api(request: Request) -> dict:
    session = get_admin_session(request)
    if not session:
        raise HTTPException(status_code=401, detail="Admin sign-in required.")
    return session
