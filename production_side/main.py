import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from auth.login import router as login_router
from auth.session import get_nav_profile, is_authenticated, require_auth_api
from auth.signup import router as signup_router
from database import queries
from database.models import init_db
from features.ai_agent.agent import agent_scheduler_loop, router as agent_router
from features.interview.interview import router as interview_router
from features.job_search.jobs import router as jobs_router
from features.market_analysis.market import router as market_router
from features.profile.profile import router as profile_router
from features.resume_ats.resume import router as resume_router
from features.roadmap.roadmap import router as roadmap_router

BASE_DIR = Path(__file__).resolve().parent
UPLOADS_DIR = BASE_DIR / "features" / "profile" / "uploads"
(UPLOADS_DIR / "profile_images").mkdir(parents=True, exist_ok=True)
(UPLOADS_DIR / "resumes").mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        init_db()
        print("Job360 MySQL database is ready.")
    except Exception as exc:
        print(
            f"[WARNING] Could not initialize MySQL database on startup: {exc}\n"
            "Make sure XAMPP MySQL is started and DB_* env vars match your setup."
        )
    scheduler_task = asyncio.create_task(agent_scheduler_loop())
    try:
        yield
    finally:
        scheduler_task.cancel()
        try:
            await scheduler_task
        except asyncio.CancelledError:
            pass


# ==============================
# BASIC CONFIGURATION
# ==============================

app = FastAPI(title="Job360", lifespan=lifespan)

@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


# Static files
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static",
)


# Protected uploaded files (authentication + ownership check)
@app.get("/uploads/{folder}/{filename}")
def serve_protected_upload(request: Request, folder: str, filename: str):
    uid = require_auth_api(request)
    if folder not in {"profile_images", "resumes"}:
        raise HTTPException(status_code=404, detail="Not found.")
    if not filename or "/" in filename or "\\" in filename or ".." in filename:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    target_dir = (UPLOADS_DIR / folder).resolve()
    target_file = (target_dir / filename).resolve()
    try:
        target_file.relative_to(target_dir)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid file path.") from exc

    public_path = f"/uploads/{folder}/{filename}"
    try:
        if folder == "resumes":
            latest = queries.get_latest_resume(uid)
            if not latest or latest.get("resume_image_path") != public_path:
                raise HTTPException(status_code=403, detail="Access denied.")
        else:
            profile = queries.ensure_profile(uid)
            if not profile or profile.get("profile_image_path") != public_path:
                raise HTTPException(status_code=403, detail="Access denied.")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to verify file access.") from exc

    if not target_file.is_file():
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(target_file)

# HTML templates
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Feature & Auth Routers
app.include_router(login_router)
app.include_router(signup_router)
app.include_router(profile_router)
app.include_router(resume_router)
app.include_router(jobs_router)
app.include_router(roadmap_router)
app.include_router(interview_router)
app.include_router(market_router)
app.include_router(agent_router)


# ==============================
# HOME / LANDING PAGE
# ==============================

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="landing.html",
        context={},
    )


# ==============================
# HEALTH CHECK
# ==============================

@app.get("/health")
def health():
    return {"status": "ok", "app": "Job360"}


# ==============================
# ACTIVITY, TIME SPENT & ADMIN NOTIFICATIONS
# ==============================

class HeartbeatPayload(BaseModel):
    page: str = ""
    seconds: int = 0
    log_visit: bool = False


@app.post("/api/activity/heartbeat")
def api_activity_heartbeat(request: Request, payload: HeartbeatPayload):
    uid = require_auth_api(request)
    try:
        queries.record_user_heartbeat(
            user_id=uid,
            page_path=payload.page,
            add_seconds=payload.seconds,
            log_visit=payload.log_visit,
        )
    except Exception:
        pass
    return {"ok": True}


@app.post("/api/notifications/admin/{notif_id}/read")
def api_mark_admin_notif_read(request: Request, notif_id: int):
    uid = require_auth_api(request)
    try:
        queries.mark_admin_notification_read(uid, notif_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return {"ok": True}


# ==============================
# DASHBOARD
# ==============================

@app.get("/dashboard")
def dashboard(request: Request):
    authed = is_authenticated(request)
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "active_page": "dashboard",
            "auth_required": not authed,
            "nav_profile": get_nav_profile(request) if authed else None,
        },
    )
