from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

import pymysql
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from auth import clear_admin_cookie, get_admin_session, require_admin_api, set_admin_cookie
from database import queries
from database.models import DEFAULT_ADMIN_EMAIL, init_admin_db
import mailer

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        init_admin_db()
        print(f"Job360 Admin Panel ready! Default admin login: {DEFAULT_ADMIN_EMAIL}")
    except Exception as exc:
        print(f"[WARNING] Admin DB init failed: {exc}")
    yield


app = FastAPI(title="Job360 Admin Panel", lifespan=lifespan)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


# ==========================================
# SCHEMAS
# ==========================================

class AdminLoginPayload(BaseModel):
    email: str
    password: str


class SuspendPayload(BaseModel):
    suspended: bool
    reason: str = ""


class BlockEmailPayload(BaseModel):
    email: str
    reason: str = ""


class DeleteUserPayload(BaseModel):
    block_email: bool = False
    reason: str = ""


class NotificationPayload(BaseModel):
    title: str
    message: str
    severity: str = "info"
    user_id: Optional[int] = None
    broadcast: bool = False
    send_email: bool = False


def _to_http(exc: Exception) -> HTTPException:
    if isinstance(exc, ValueError):
        return HTTPException(status_code=400, detail=str(exc))
    if isinstance(exc, pymysql.err.OperationalError):
        return HTTPException(status_code=503, detail="Cannot connect to MySQL 'job360'. Start XAMPP MySQL.")
    return HTTPException(status_code=500, detail=str(exc))


# ==========================================
# PAGES
# ==========================================

@app.get("/health")
def health():
    return {"status": "ok", "app": "Job360 Admin Panel"}


@app.get("/login")
def admin_login_page(request: Request):
    if get_admin_session(request):
        return RedirectResponse(url="/", status_code=302)
    return templates.TemplateResponse(request=request, name="login.html", context={})


@app.post("/api/admin/login")
def api_admin_login(payload: AdminLoginPayload):
    try:
        admin = queries.authenticate_admin(payload.email, payload.password)
    except Exception as exc:
        raise _to_http(exc) from exc
    if not admin:
        raise HTTPException(status_code=401, detail="Invalid admin email or password.")
    res = JSONResponse(content={"ok": True, "redirect": "/", "admin": admin})
    set_admin_cookie(res, admin)
    return res


@app.get("/logout")
def admin_logout():
    res = RedirectResponse(url="/login", status_code=302)
    clear_admin_cookie(res)
    return res


@app.get("/")
def admin_dashboard(request: Request):
    session = get_admin_session(request)
    if not session:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"admin": session},
    )


# ==========================================
# ADMIN DATA APIs
# ==========================================

@app.get("/api/admin/overview")
def api_overview(request: Request):
    require_admin_api(request)
    try:
        return queries.get_overview()
    except Exception as exc:
        raise _to_http(exc) from exc


@app.get("/api/admin/users")
def api_users(
    request: Request,
    q: str = Query(default=""),
    status: str = Query(default="all"),
):
    require_admin_api(request)
    try:
        return {"users": queries.list_users(q=q, status_filter=status)}
    except Exception as exc:
        raise _to_http(exc) from exc


@app.get("/api/admin/users/{user_id}")
def api_user_detail(request: Request, user_id: int):
    require_admin_api(request)
    try:
        data = queries.get_user_detail(user_id)
        if not data:
            raise HTTPException(status_code=404, detail="User not found.")
        return data
    except HTTPException:
        raise
    except Exception as exc:
        raise _to_http(exc) from exc


@app.post("/api/admin/users/{user_id}/suspend")
def api_suspend_user(request: Request, user_id: int, payload: SuspendPayload):
    require_admin_api(request)
    try:
        ok = queries.set_user_suspended(user_id, payload.suspended, payload.reason)
        if not ok:
            raise HTTPException(status_code=404, detail="User not found.")
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise _to_http(exc) from exc


@app.delete("/api/admin/users/{user_id}")
def api_delete_user(request: Request, user_id: int, payload: DeleteUserPayload):
    require_admin_api(request)
    try:
        email = queries.delete_user_account(user_id, also_block_email=payload.block_email, reason=payload.reason)
        if not email:
            raise HTTPException(status_code=404, detail="User not found.")
        return {"ok": True, "deleted_email": email}
    except HTTPException:
        raise
    except Exception as exc:
        raise _to_http(exc) from exc


@app.get("/api/admin/blocked-emails")
def api_list_blocked(request: Request):
    require_admin_api(request)
    try:
        return {"items": queries.list_blocked_emails()}
    except Exception as exc:
        raise _to_http(exc) from exc


@app.post("/api/admin/blocked-emails")
def api_block_email(request: Request, payload: BlockEmailPayload):
    require_admin_api(request)
    try:
        item = queries.block_email(payload.email, payload.reason)
        return {"ok": True, "item": item}
    except Exception as exc:
        raise _to_http(exc) from exc


@app.delete("/api/admin/blocked-emails")
def api_unblock_email(request: Request, email: str = Query(...)):
    require_admin_api(request)
    try:
        queries.unblock_email(email)
        return {"ok": True}
    except Exception as exc:
        raise _to_http(exc) from exc


@app.get("/api/admin/notifications")
def api_list_notifications(request: Request):
    require_admin_api(request)
    try:
        return {"items": queries.list_sent_notifications(limit=150)}
    except Exception as exc:
        raise _to_http(exc) from exc


@app.get("/api/admin/email-status")
def api_email_status(request: Request):
    require_admin_api(request)
    return mailer.get_email_status()


@app.post("/api/admin/notifications")
def api_send_notification(request: Request, payload: NotificationPayload):
    require_admin_api(request)
    try:
        sent = queries.send_notification(
            title=payload.title,
            message=payload.message,
            severity=payload.severity,
            user_id=payload.user_id,
            broadcast=payload.broadcast,
        )
        email_result = None
        if payload.send_email:
            if payload.broadcast:
                recipients = [u["email"] for u in queries.list_users() if u.get("email")]
            else:
                detail = queries.get_user_detail(int(payload.user_id)) if payload.user_id is not None else None
                recipients = [detail["user"]["email"]] if detail and detail.get("user") else []
            email_result = mailer.send_notification_email(
                recipients=recipients,
                title=payload.title,
                message=payload.message,
                severity=payload.severity,
            )
        return {"ok": True, "sent_count": sent, "email_result": email_result}
    except Exception as exc:
        raise _to_http(exc) from exc


@app.delete("/api/admin/notifications/{notif_id}")
def api_delete_notification(request: Request, notif_id: int):
    require_admin_api(request)
    try:
        queries.delete_notification(notif_id)
        return {"ok": True}
    except Exception as exc:
        raise _to_http(exc) from exc


@app.get("/api/admin/activity")
def api_activity(request: Request, q: str = Query(default=""), limit: int = Query(default=150)):
    require_admin_api(request)
    try:
        return {"items": queries.list_activity_logs(q=q, limit=limit)}
    except Exception as exc:
        raise _to_http(exc) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8002)
