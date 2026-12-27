import asyncio
import datetime
import threading
from pathlib import Path
from typing import Optional

import pymysql
from fastapi import APIRouter, Body, HTTPException, Query, Request
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from auth.session import get_current_user_id, get_nav_profile
from database import queries
from features.ai_agent.linkedin_scraper import scrape_single_title

router = APIRouter(tags=["ai_agent"])

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parents[1]

templates = Jinja2Templates(directory=[str(BASE_DIR), str(ROOT_DIR / "templates")])

SCHEDULER_TICK_SECONDS = 30
DEFAULT_SCROLL_LIMIT = 6

# Global single-process scraper coordination (only ONE Chrome scrape at a time)
_state_lock = threading.Lock()
_busy_user_id: Optional[int] = None
_busy_role_title: str = ""
_user_statuses: dict[int, dict] = {}
_stop_events: dict[int, threading.Event] = {}


# ==========================================
# SCHEMAS
# ==========================================

class AgentRulePayload(BaseModel):
    role_title: str
    area: str = ""
    category: str = "all"
    interval_minutes: int = 60
    is_active: bool = True


class AgentRuleTogglePayload(BaseModel):
    is_active: bool


class LiveRunPayload(BaseModel):
    role_title: str
    area: str = ""
    scroll_limit: int = DEFAULT_SCROLL_LIMIT
    headless: bool = True
    rule_id: Optional[int] = None


# ==========================================
# HELPERS
# ==========================================

def _require_user(request: Request) -> int:
    uid = get_current_user_id(request)
    if not uid:
        raise HTTPException(status_code=401, detail="Please sign in to manage AI Agent alerts.")
    return uid


def _to_http(exc: Exception) -> HTTPException:
    if isinstance(exc, ValueError):
        return HTTPException(status_code=400, detail=str(exc))
    if isinstance(exc, pymysql.err.OperationalError):
        return HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL. Start XAMPP MySQL and try again.",
        )
    return HTTPException(status_code=500, detail=str(exc))


def _validate_single_title(role_title: str) -> str:
    clean = (role_title or "").strip()
    if not clean:
        raise ValueError("Please enter a job title.")
    if "," in clean or "\n" in clean or ";" in clean:
        raise ValueError("Enter only ONE job title at a time (e.g. Python Developer).")
    if len(clean) > 180:
        raise ValueError("Job title must be 180 characters or fewer.")
    return clean


def _idle_status() -> dict:
    return {
        "status": "idle",
        "step": "Idle",
        "role_title": "",
        "area": "",
        "rule_id": None,
        "source": "manual",
        "started_at": None,
        "finished_at": None,
        "extracted": 0,
        "new_saved": 0,
        "updated_saved": 0,
        "new_notifications": 0,
        "error": "",
        "logs": [],
        "busy_other_user": False,
    }


def _get_user_status(user_id: int) -> dict:
    with _state_lock:
        base = dict(_user_statuses.get(user_id) or _idle_status())
        base["logs"] = list(base.get("logs") or [])
        base["busy_other_user"] = _busy_user_id is not None and _busy_user_id != user_id
        return base


def _append_log(user_id: int, step: str, message: str) -> None:
    stamp = datetime.datetime.now().strftime("%H:%M:%S")
    with _state_lock:
        st = _user_statuses.get(user_id)
        if not st:
            return
        st["step"] = step
        logs = st.setdefault("logs", [])
        logs.append(f"[{stamp}] {message}")
        if len(logs) > 40:
            del logs[:-40]


def _start_live_scrape_job(
    user_id: int,
    role_title: str,
    area: str = "",
    scroll_limit: int = DEFAULT_SCROLL_LIMIT,
    headless: bool = True,
    rule_id: Optional[int] = None,
    interval_minutes: Optional[int] = None,
    is_active: bool = True,
    source: str = "manual",
) -> dict:
    global _busy_user_id, _busy_role_title

    clean_title = _validate_single_title(role_title)
    clean_area = (area or "").strip()
    safe_scrolls = max(1, min(30, int(scroll_limit or DEFAULT_SCROLL_LIMIT)))

    with _state_lock:
        if _busy_user_id is not None:
            if _busy_user_id == user_id:
                raise HTTPException(
                    status_code=409,
                    detail=f"Agent is already in work finding '{_busy_role_title}'. Wait for it to finish or click Stop.",
                )
            raise HTTPException(
                status_code=409,
                detail="Another live LinkedIn search is currently in work. Please try again shortly.",
            )

        stop_event = threading.Event()
        _busy_user_id = user_id
        _busy_role_title = clean_title
        _stop_events[user_id] = stop_event
        now_str = datetime.datetime.now().isoformat(timespec="seconds")
        _user_statuses[user_id] = {
            "status": "in_work",
            "step": "Starting Chrome",
            "role_title": clean_title,
            "area": clean_area or "Any area",
            "rule_id": rule_id,
            "source": source,
            "started_at": now_str,
            "finished_at": None,
            "extracted": 0,
            "new_saved": 0,
            "updated_saved": 0,
            "new_notifications": 0,
            "error": "",
            "logs": [f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Started live LinkedIn search for '{clean_title}' ({clean_area or 'Any area'})."],
            "busy_other_user": False,
        }

    def worker():
        global _busy_user_id, _busy_role_title
        try:
            jobs = scrape_single_title(
                role_title=clean_title,
                location=clean_area,
                scroll_limit=safe_scrolls,
                headless=headless,
                stop_event=stop_event,
                log_fn=lambda step, msg: _append_log(user_id, step, msg),
            )

            _append_log(user_id, "Saving results", f"Saving {len(jobs)} job(s) to your account...")
            summary = queries.save_agent_user_jobs_and_alerts(
                user_id=user_id,
                role_title=clean_title,
                jobs=jobs,
                area=clean_area,
                rule_id=rule_id,
                interval_minutes=interval_minutes,
                is_active=is_active,
            )

            final_status = "stopped" if stop_event.is_set() else "completed"
            final_msg = (
                f"Stopped cleanly — saved {summary['new_saved']} new and updated {summary['updated_saved']} job(s)."
                if final_status == "stopped"
                else f"Done! Saved {summary['new_saved']} new job(s) ({summary['updated_saved']} already saved), {summary['new_notifications']} new alert(s)."
            )
            with _state_lock:
                st = _user_statuses.get(user_id)
                if st:
                    st["status"] = final_status
                    st["step"] = "Stopped" if final_status == "stopped" else "Completed"
                    st["finished_at"] = datetime.datetime.now().isoformat(timespec="seconds")
                    st["extracted"] = summary["extracted"]
                    st["new_saved"] = summary["new_saved"]
                    st["updated_saved"] = summary["updated_saved"]
                    st["new_notifications"] = summary["new_notifications"]
                    st["logs"].append(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {final_msg}")
                    if len(st["logs"]) > 40:
                        del st["logs"][:-40]
            print(f"[AI Agent] User #{user_id} {final_status}: '{clean_title}' -> {final_msg}")
        except Exception as exc:
            err_msg = str(exc)
            with _state_lock:
                st = _user_statuses.get(user_id)
                if st:
                    st["status"] = "failed"
                    st["step"] = "Failed"
                    st["error"] = err_msg
                    st["finished_at"] = datetime.datetime.now().isoformat(timespec="seconds")
                    st["logs"].append(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] ERROR: {err_msg}")
                    if len(st["logs"]) > 40:
                        del st["logs"][:-40]
            print(f"[AI Agent] User #{user_id} failed for '{clean_title}': {err_msg}")
        finally:
            with _state_lock:
                if _busy_user_id == user_id:
                    _busy_user_id = None
                    _busy_role_title = ""
                _stop_events.pop(user_id, None)

    thread = threading.Thread(target=worker, daemon=True, name=f"ai-agent-u{user_id}")
    thread.start()
    return _get_user_status(user_id)


# ==========================================
# BACKGROUND TIME-TRIGGER SCHEDULER
# ==========================================

async def agent_scheduler_loop():
    """Periodically triggers ONE due watch rule at a time to search LinkedIn live."""
    await asyncio.sleep(8)
    while True:
        try:
            with _state_lock:
                is_busy = _busy_user_id is not None

            if not is_busy:
                due_rules = await asyncio.to_thread(queries.get_due_agent_rules)
                for rule in due_rules:
                    title = (rule.get("role_title") or "").strip()
                    if not title or "," in title or "\n" in title or ";" in title:
                        continue
                    try:
                        _start_live_scrape_job(
                            user_id=int(rule["user_id"]),
                            role_title=title,
                            area=rule.get("area") or "",
                            scroll_limit=DEFAULT_SCROLL_LIMIT,
                            headless=True,
                            rule_id=int(rule["rule_id"]),
                            interval_minutes=int(rule.get("interval_minutes") or 60),
                            is_active=bool(rule.get("is_active", True)),
                            source="scheduled",
                        )
                        break  # Only one live LinkedIn title at a time
                    except HTTPException:
                        break
        except pymysql.err.OperationalError:
            pass
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            print(f"[AI Agent] Scheduler tick error: {exc}")

        await asyncio.sleep(SCHEDULER_TICK_SECONDS)


# ==========================================
# AI AGENT HTML PAGE
# ==========================================

@router.get("/agent")
def agent_page(request: Request):
    uid = get_current_user_id(request)
    rules = []
    notif_data = {"unread_count": 0, "items": []}
    total_saved_jobs = 0
    options = {"locations": [], "categories": []}
    run_status = _idle_status()
    db_error = None

    if uid:
        run_status = _get_user_status(uid)
        try:
            options = queries.get_linkedin_filter_options()
        except Exception:
            pass
        try:
            rules = queries.get_agent_rules(uid)
            notif_data = queries.get_agent_notifications(uid, unread_only=False, limit=100)
            jobs_summary = queries.get_agent_user_jobs(uid, page=1, page_size=5)
            total_saved_jobs = jobs_summary["total_saved"]
        except pymysql.err.OperationalError:
            db_error = "Cannot connect to MySQL database 'job360'. Start XAMPP MySQL and refresh."
        except Exception as exc:
            db_error = str(exc)

    return templates.TemplateResponse(
        request=request,
        name="agent.html",
        context={
            "active_page": "agent",
            "is_authenticated": bool(uid),
            "auth_required": not bool(uid),
            "rules": rules,
            "notifications": notif_data["items"],
            "unread_count": notif_data["unread_count"],
            "total_saved_jobs": total_saved_jobs,
            "run_status": run_status,
            "locations": options["locations"],
            "tick_seconds": SCHEDULER_TICK_SECONDS,
            "db_error": db_error,
            "nav_profile": get_nav_profile(request) if uid else None,
        },
    )


@router.get("/agent/jobs")
def agent_jobs_page(
    request: Request,
    q: str = Query(default=""),
    keyword: str = Query(default="all"),
    location: str = Query(default="all"),
    experience: str = Query(default="all"),
    days: int = Query(default=0),
    company: str = Query(default=""),
    remote: bool = Query(default=False),
    sort: str = Query(default="openings"),
    page: int = Query(default=1),
):
    uid = get_current_user_id(request)
    data = None
    db_error = None
    if uid:
        try:
            data = queries.get_agent_user_jobs(
                uid,
                q=q,
                keyword=keyword,
                location=location,
                experience=experience,
                days=days,
                company=company,
                remote_only=remote,
                sort=sort,
                page=page,
                page_size=20,
            )
        except pymysql.err.OperationalError:
            db_error = "Cannot connect to MySQL database 'job360'. Start XAMPP MySQL and refresh."
        except Exception as exc:
            db_error = str(exc)

    return templates.TemplateResponse(
        request=request,
        name="agent_jobs.html",
        context={
            "active_page": "agent",
            "auth_required": not bool(uid),
            "result": data,
            "db_error": db_error,
            "nav_profile": get_nav_profile(request) if uid else None,
        },
    )


# ==========================================
# LIVE LINKEDIN RUN & STATUS API
# ==========================================

@router.post("/api/agent/run")
def api_run_live(request: Request, payload: LiveRunPayload):
    uid = _require_user(request)
    try:
        rule_interval = None
        rule_active = True
        if payload.rule_id is not None:
            rule = queries.get_agent_rule(uid, payload.rule_id)
            if rule:
                rule_interval = rule["interval_minutes"]
                rule_active = rule["is_active"]
        status = _start_live_scrape_job(
            user_id=uid,
            role_title=payload.role_title,
            area=payload.area,
            scroll_limit=payload.scroll_limit,
            headless=payload.headless,
            rule_id=payload.rule_id,
            interval_minutes=rule_interval,
            is_active=rule_active,
            source="manual",
        )
        try:
            queries.record_user_activity(uid, f"Ran AI Agent: {payload.role_title.strip()}", "/agent")
        except Exception:
            pass
        return {"ok": True, "run_status": status}
    except HTTPException:
        raise
    except Exception as exc:
        raise _to_http(exc) from exc


@router.post("/api/agent/rules/{rule_id}/run")
def api_run_single_rule(
    request: Request,
    rule_id: int,
    payload: Optional[dict] = Body(default=None),
):
    uid = _require_user(request)
    try:
        rule = queries.get_agent_rule(uid, rule_id)
        if not rule:
            raise HTTPException(status_code=404, detail="Alert rule not found.")
        body = payload or {}
        scroll_limit = int(body.get("scroll_limit") or DEFAULT_SCROLL_LIMIT)
        headless = bool(body.get("headless", True))
        status = _start_live_scrape_job(
            user_id=uid,
            role_title=rule["role_title"],
            area=rule.get("area") or "",
            scroll_limit=scroll_limit,
            headless=headless,
            rule_id=rule_id,
            interval_minutes=rule["interval_minutes"],
            is_active=rule["is_active"],
            source="manual",
        )
        return {"ok": True, "run_status": status}
    except HTTPException:
        raise
    except Exception as exc:
        raise _to_http(exc) from exc


@router.post("/api/agent/stop")
def api_stop_live(request: Request):
    uid = _require_user(request)
    with _state_lock:
        ev = _stop_events.get(uid)
        if not ev:
            return {"ok": True, "stopping": False, "run_status": _user_statuses.get(uid) or _idle_status()}
        ev.set()
        st = _user_statuses.get(uid)
        if st:
            st["step"] = "Stopping after current scroll..."
    return {"ok": True, "stopping": True, "run_status": _get_user_status(uid)}


@router.get("/api/agent/status")
def api_get_status(request: Request):
    uid = _require_user(request)
    return _get_user_status(uid)


# ==========================================
# PRIVATE USER JOBS API (agent_user_jobs)
# ==========================================

@router.get("/api/agent/jobs")
def api_get_user_jobs(
    request: Request,
    q: str = Query(default=""),
    keyword: str = Query(default="all"),
    location: str = Query(default="all"),
    experience: str = Query(default="all"),
    days: int = Query(default=0),
    company: str = Query(default=""),
    remote: bool = Query(default=False),
    sort: str = Query(default="openings"),
    page: int = Query(default=1),
    page_size: int = Query(default=20),
):
    uid = _require_user(request)
    try:
        return queries.get_agent_user_jobs(
            uid,
            q=q,
            keyword=keyword,
            location=location,
            experience=experience,
            days=days,
            company=company,
            remote_only=remote,
            sort=sort,
            page=page,
            page_size=page_size,
        )
    except Exception as exc:
        raise _to_http(exc) from exc


@router.delete("/api/agent/jobs/{job_id}")
def api_delete_user_job(request: Request, job_id: str):
    uid = _require_user(request)
    try:
        deleted = queries.delete_agent_user_job(uid, job_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Saved job not found.")
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise _to_http(exc) from exc


# ==========================================
# RULES API
# ==========================================

@router.get("/api/agent/rules")
def api_list_rules(request: Request):
    uid = _require_user(request)
    try:
        return {"rules": queries.get_agent_rules(uid)}
    except Exception as exc:
        raise _to_http(exc) from exc


@router.post("/api/agent/rules")
def api_create_rule(request: Request, payload: AgentRulePayload):
    uid = _require_user(request)
    try:
        rule = queries.create_agent_rule(
            user_id=uid,
            role_title=payload.role_title,
            area=payload.area,
            category=payload.category,
            interval_minutes=payload.interval_minutes,
            is_active=payload.is_active,
        )
        return {"ok": True, "rule": rule}
    except Exception as exc:
        raise _to_http(exc) from exc


@router.put("/api/agent/rules/{rule_id}")
def api_update_rule(request: Request, rule_id: int, payload: AgentRulePayload):
    uid = _require_user(request)
    try:
        rule = queries.update_agent_rule(
            user_id=uid,
            rule_id=rule_id,
            role_title=payload.role_title,
            area=payload.area,
            category=payload.category,
            interval_minutes=payload.interval_minutes,
            is_active=payload.is_active,
        )
        if not rule:
            raise HTTPException(status_code=404, detail="Alert rule not found.")
        return {"ok": True, "rule": rule}
    except HTTPException:
        raise
    except Exception as exc:
        raise _to_http(exc) from exc


@router.patch("/api/agent/rules/{rule_id}")
def api_toggle_rule(request: Request, rule_id: int, payload: AgentRuleTogglePayload):
    uid = _require_user(request)
    try:
        rule = queries.toggle_agent_rule(uid, rule_id, payload.is_active)
        if not rule:
            raise HTTPException(status_code=404, detail="Alert rule not found.")
        return {"ok": True, "rule": rule}
    except HTTPException:
        raise
    except Exception as exc:
        raise _to_http(exc) from exc


@router.delete("/api/agent/rules/{rule_id}")
def api_delete_rule(request: Request, rule_id: int):
    uid = _require_user(request)
    try:
        deleted = queries.delete_agent_rule(uid, rule_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Alert rule not found.")
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise _to_http(exc) from exc


# ==========================================
# NOTIFICATIONS API (also powers navbar bell)
# ==========================================

@router.get("/api/agent/notifications")
def api_get_notifications(
    request: Request,
    unread_only: bool = Query(default=False),
    limit: int = Query(default=100),
):
    uid = _require_user(request)
    try:
        agent_data = queries.get_agent_notifications(uid, unread_only=unread_only, limit=limit)
        admin_data = queries.get_user_admin_notifications(uid, limit=min(50, limit))
        merged = []
        for a in admin_data["items"]:
            if unread_only and a["is_read"]:
                continue
            merged.append({
                "source": "admin",
                "notif_id": a["notif_id"],
                "notification_id": None,
                "job_title": a["title"],
                "company_name": "Admin Message",
                "location": a["message"],
                "severity": a["severity"],
                "job_url": "",
                "message": a["message"],
                "is_read": a["is_read"],
                "created_at": a["created_at"],
            })
        for item in agent_data["items"]:
            item_copy = dict(item)
            item_copy["source"] = "agent"
            item_copy["severity"] = "info"
            merged.append(item_copy)
        merged.sort(key=lambda x: (1 if x.get("is_read") else 0, x.get("created_at") or ""), reverse=False)
        # Keep unread first, then newest created_at descending
        unread_items = sorted([m for m in merged if not m.get("is_read")], key=lambda x: x.get("created_at") or "", reverse=True)
        read_items = sorted([m for m in merged if m.get("is_read")], key=lambda x: x.get("created_at") or "", reverse=True)
        combined = (unread_items + read_items)[:limit]
        return {
            "authenticated": True,
            "unread_count": agent_data["unread_count"] + admin_data["unread_count"],
            "agent_unread_count": agent_data["unread_count"],
            "admin_unread_count": admin_data["unread_count"],
            "items": combined,
        }
    except pymysql.err.OperationalError:
        return {"authenticated": True, "unread_count": 0, "items": [], "db_offline": True}
    except Exception as exc:
        raise _to_http(exc) from exc


@router.post("/api/agent/notifications/{notification_id}/read")
def api_mark_read(request: Request, notification_id: int):
    uid = _require_user(request)
    try:
        queries.mark_agent_notification_read(uid, notification_id)
        data = queries.get_agent_notifications(uid, unread_only=False, limit=100)
        return {"ok": True, "unread_count": data["unread_count"], "items": data["items"]}
    except Exception as exc:
        raise _to_http(exc) from exc


@router.post("/api/agent/notifications/read-all")
def api_mark_all_read(request: Request):
    uid = _require_user(request)
    try:
        count = queries.mark_all_agent_notifications_read(uid)
        count += queries.mark_all_admin_notifications_read(uid)
        data = queries.get_agent_notifications(uid, unread_only=False, limit=100)
        return {"ok": True, "marked": count, "unread_count": 0, "items": data["items"]}
    except Exception as exc:
        raise _to_http(exc) from exc


@router.delete("/api/agent/notifications")
def api_clear_notifications(request: Request):
    uid = _require_user(request)
    try:
        deleted = queries.clear_agent_notifications(uid)
        return {"ok": True, "deleted": deleted, "unread_count": 0, "items": []}
    except Exception as exc:
        raise _to_http(exc) from exc
