import datetime
import hmac
from typing import Optional

from database.connection import get_db_connection


def _iso(val) -> str:
    if isinstance(val, datetime.datetime):
        return val.isoformat(timespec="seconds")
    if isinstance(val, datetime.date):
        return val.isoformat()
    return str(val) if val else ""


def format_duration(seconds: int) -> str:
    s = max(0, int(seconds or 0))
    if s < 60:
        return f"{s}s"
    mins, rem_s = divmod(s, 60)
    if mins < 60:
        return f"{mins}m {rem_s}s" if rem_s else f"{mins}m"
    hrs, rem_m = divmod(mins, 60)
    return f"{hrs}h {rem_m}m" if rem_m else f"{hrs}h"


# ==========================================
# ADMIN AUTH
# ==========================================

def authenticate_admin(email: str, password: str) -> Optional[dict]:
    clean = (email or "").strip().lower()
    if not clean or not password:
        return None
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT admin_id, email, password, full_name FROM admin_accounts WHERE LOWER(email) = %s LIMIT 1",
                (clean,),
            )
            row = cursor.fetchone()
    if not row:
        return None
    if not hmac.compare_digest(row["password"], password):
        return None
    return {
        "admin_id": int(row["admin_id"]),
        "email": row["email"],
        "full_name": row.get("full_name") or "Administrator",
    }


# ==========================================
# OVERVIEW METRICS
# ==========================================

def get_overview() -> dict:
    now = datetime.datetime.now()
    today = now.date()
    online_cutoff = now - datetime.timedelta(minutes=5)

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS cnt FROM users")
            total_users = int(cursor.fetchone()["cnt"])

            cursor.execute("SELECT COUNT(*) AS cnt FROM user_status WHERE is_suspended = TRUE")
            suspended_users = int(cursor.fetchone()["cnt"])

            cursor.execute("SELECT COUNT(*) AS cnt FROM blocked_emails")
            blocked_emails_count = int(cursor.fetchone()["cnt"])

            cursor.execute("SELECT COUNT(*) AS cnt FROM admin_notifications")
            sent_notifications = int(cursor.fetchone()["cnt"])

            cursor.execute(
                "SELECT COALESCE(SUM(total_seconds), 0) AS tot FROM user_sessions"
            )
            total_time_seconds = int(cursor.fetchone()["tot"] or 0)

            cursor.execute(
                "SELECT COALESCE(SUM(today_seconds), 0) AS tot FROM user_sessions WHERE today_date = %s",
                (today,),
            )
            today_time_seconds = int(cursor.fetchone()["tot"] or 0)

            cursor.execute(
                "SELECT COUNT(*) AS cnt FROM user_sessions WHERE last_seen_at >= %s",
                (online_cutoff,),
            )
            active_now = int(cursor.fetchone()["cnt"])

            cursor.execute(
                """
                SELECT u.user_id, u.email, COALESCE(p.full_name, '') AS full_name,
                       COALESCE(s.total_seconds, 0) AS total_seconds,
                       CASE WHEN s.today_date = %s THEN COALESCE(s.today_seconds, 0) ELSE 0 END AS today_seconds,
                       s.last_page, s.last_seen_at
                FROM users u
                LEFT JOIN profiles p ON p.user_id = u.user_id
                LEFT JOIN user_sessions s ON s.user_id = u.user_id
                ORDER BY total_seconds DESC, u.user_id ASC
                LIMIT 6
                """,
                (today,),
            )
            top_users = [
                {
                    "user_id": int(r["user_id"]),
                    "name": (r["full_name"] or "").strip() or r["email"].split("@")[0],
                    "email": r["email"],
                    "total_seconds": int(r["total_seconds"] or 0),
                    "total_formatted": format_duration(int(r["total_seconds"] or 0)),
                    "today_formatted": format_duration(int(r["today_seconds"] or 0)),
                    "last_page": r.get("last_page") or "—",
                    "last_seen_at": _iso(r.get("last_seen_at")),
                }
                for r in cursor.fetchall()
            ]

            cursor.execute(
                """
                SELECT a.activity_id, a.user_id, a.action, a.page_path, a.created_at,
                       u.email, COALESCE(p.full_name, '') AS full_name
                FROM user_activity_logs a
                JOIN users u ON u.user_id = a.user_id
                LEFT JOIN profiles p ON p.user_id = u.user_id
                ORDER BY a.created_at DESC, a.activity_id DESC
                LIMIT 12
                """
            )
            recent_activity = [
                {
                    "activity_id": int(r["activity_id"]),
                    "user_id": int(r["user_id"]),
                    "name": (r["full_name"] or "").strip() or r["email"].split("@")[0],
                    "email": r["email"],
                    "action": r["action"],
                    "page_path": r.get("page_path") or "",
                    "created_at": _iso(r.get("created_at")),
                }
                for r in cursor.fetchall()
            ]

    return {
        "total_users": total_users,
        "active_now": active_now,
        "suspended_users": suspended_users,
        "blocked_emails": blocked_emails_count,
        "sent_notifications": sent_notifications,
        "total_time_seconds": total_time_seconds,
        "total_time_formatted": format_duration(total_time_seconds),
        "today_time_formatted": format_duration(today_time_seconds),
        "top_users": top_users,
        "recent_activity": recent_activity,
    }


# ==========================================
# USERS LIST & DETAILS
# ==========================================

def list_users(q: str = "", status_filter: str = "all") -> list[dict]:
    now = datetime.datetime.now()
    today = now.date()
    online_cutoff = now - datetime.timedelta(minutes=5)
    search = (q or "").strip().lower()
    sf = (status_filter or "all").strip().lower()

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT u.user_id, u.email, u.created_at,
                       COALESCE(p.full_name, '') AS full_name,
                       COALESCE(p.professional_headline, '') AS headline,
                       COALESCE(p.location, '') AS location,
                       COALESCE(p.profile_image_path, '') AS avatar,
                       COALESCE(st.is_suspended, FALSE) AS is_suspended,
                       COALESCE(st.suspend_reason, '') AS suspend_reason,
                       st.suspended_at,
                       b.email AS blocked_email,
                       COALESCE(b.reason, '') AS block_reason,
                       COALESCE(ss.total_seconds, 0) AS total_seconds,
                       CASE WHEN ss.today_date = %s THEN COALESCE(ss.today_seconds, 0) ELSE 0 END AS today_seconds,
                       COALESCE(ss.login_count, 0) AS login_count,
                       COALESCE(ss.last_page, '') AS last_page,
                       ss.last_seen_at,
                       ss.last_login_at,
                       (SELECT COUNT(*) FROM agent_rules r WHERE r.user_id = u.user_id) AS rules_count,
                       (SELECT COUNT(*) FROM agent_user_jobs j WHERE j.user_id = u.user_id) AS saved_jobs_count,
                       (SELECT COUNT(*) FROM resumes rm WHERE rm.user_id = u.user_id) AS has_resume
                FROM users u
                LEFT JOIN profiles p ON p.user_id = u.user_id
                LEFT JOIN user_status st ON st.user_id = u.user_id
                LEFT JOIN blocked_emails b ON LOWER(b.email) COLLATE utf8mb4_unicode_ci = LOWER(u.email) COLLATE utf8mb4_unicode_ci
                LEFT JOIN user_sessions ss ON ss.user_id = u.user_id
                ORDER BY u.created_at DESC, u.user_id DESC
                """,
                (today,),
            )
            rows = cursor.fetchall()

    users = []
    for r in rows:
        is_blocked = r.get("blocked_email") is not None
        is_suspended = bool(r.get("is_suspended"))
        status = "blocked" if is_blocked else ("suspended" if is_suspended else "active")
        name = (r["full_name"] or "").strip() or r["email"].split("@")[0]

        if sf in {"active", "suspended", "blocked"} and status != sf:
            continue
        if search:
            hay = f"{name} {r['email']} {r['headline']} {r['location']}".lower()
            if search not in hay:
                continue

        last_seen = r.get("last_seen_at")
        is_online = bool(last_seen and isinstance(last_seen, datetime.datetime) and last_seen >= online_cutoff)
        tot_sec = int(r["total_seconds"] or 0)
        tod_sec = int(r["today_seconds"] or 0)

        users.append({
            "user_id": int(r["user_id"]),
            "email": r["email"],
            "name": name,
            "headline": r.get("headline") or "",
            "location": r.get("location") or "",
            "avatar": r.get("avatar") or "",
            "status": status,
            "is_suspended": is_suspended,
            "suspend_reason": r.get("suspend_reason") or "",
            "suspended_at": _iso(r.get("suspended_at")),
            "is_blocked": is_blocked,
            "block_reason": r.get("block_reason") or "",
            "is_online": is_online,
            "total_seconds": tot_sec,
            "total_formatted": format_duration(tot_sec),
            "today_seconds": tod_sec,
            "today_formatted": format_duration(tod_sec),
            "login_count": int(r.get("login_count") or 0),
            "last_page": r.get("last_page") or "—",
            "last_seen_at": _iso(last_seen),
            "last_login_at": _iso(r.get("last_login_at")),
            "rules_count": int(r.get("rules_count") or 0),
            "saved_jobs_count": int(r.get("saved_jobs_count") or 0),
            "has_resume": bool(r.get("has_resume")),
            "created_at": _iso(r.get("created_at")),
        })
    return users


def get_user_detail(user_id: int) -> Optional[dict]:
    matches = [u for u in list_users() if u["user_id"] == user_id]
    if not matches:
        return None
    user = matches[0]
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT activity_id, action, page_path, created_at
                FROM user_activity_logs
                WHERE user_id = %s
                ORDER BY created_at DESC, activity_id DESC
                LIMIT 60
                """,
                (user_id,),
            )
            activity = [
                {
                    "activity_id": int(a["activity_id"]),
                    "action": a["action"],
                    "page_path": a.get("page_path") or "",
                    "created_at": _iso(a.get("created_at")),
                }
                for a in cursor.fetchall()
            ]
            cursor.execute(
                """
                SELECT notif_id, title, message, severity, is_read, created_at
                FROM admin_notifications
                WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT 20
                """,
                (user_id,),
            )
            notifications = [
                {
                    "notif_id": int(n["notif_id"]),
                    "title": n["title"],
                    "message": n["message"],
                    "severity": n["severity"],
                    "is_read": bool(n["is_read"]),
                    "created_at": _iso(n.get("created_at")),
                }
                for n in cursor.fetchall()
            ]
    return {"user": user, "activity": activity, "notifications": notifications}


# ==========================================
# USER ACTIONS: SUSPEND / BLOCK / DELETE
# ==========================================

def set_user_suspended(user_id: int, suspended: bool, reason: str = "") -> bool:
    clean_reason = (reason or "").strip()[:490]
    now = datetime.datetime.now() if suspended else None
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1 FROM users WHERE user_id = %s LIMIT 1", (user_id,))
            if not cursor.fetchone():
                return False
            cursor.execute(
                """
                INSERT INTO user_status (user_id, is_suspended, suspend_reason, suspended_at)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    is_suspended = VALUES(is_suspended),
                    suspend_reason = VALUES(suspend_reason),
                    suspended_at = VALUES(suspended_at)
                """,
                (user_id, bool(suspended), clean_reason if suspended else "", now),
            )
            cursor.execute(
                "INSERT INTO user_activity_logs (user_id, action, page_path) VALUES (%s, %s, '/admin')",
                (user_id, "Account suspended by admin" if suspended else "Account unsuspended by admin"),
            )
            return True


def delete_user_account(user_id: int, also_block_email: bool = False, reason: str = "") -> Optional[str]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT email FROM users WHERE user_id = %s LIMIT 1", (user_id,))
            row = cursor.fetchone()
            if not row:
                return None
            email = row["email"]
            if also_block_email:
                cursor.execute(
                    """
                    INSERT INTO blocked_emails (email, reason)
                    VALUES (%s, %s)
                    ON DUPLICATE KEY UPDATE reason = VALUES(reason), blocked_at = CURRENT_TIMESTAMP
                    """,
                    (email.strip().lower(), (reason or "Deleted & blocked by admin").strip()[:490]),
                )
            cursor.execute("DELETE FROM users WHERE user_id = %s LIMIT 1", (user_id,))
            return email


def list_blocked_emails() -> list[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT email, reason, blocked_at FROM blocked_emails ORDER BY blocked_at DESC")
            return [
                {
                    "email": r["email"],
                    "reason": r.get("reason") or "",
                    "blocked_at": _iso(r.get("blocked_at")),
                }
                for r in cursor.fetchall()
            ]


def block_email(email: str, reason: str = "") -> dict:
    clean_email = (email or "").strip().lower()
    if not clean_email or "@" not in clean_email or "." not in clean_email:
        raise ValueError("Please enter a valid email address.")
    clean_reason = (reason or "").strip()[:490]
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO blocked_emails (email, reason)
                VALUES (%s, %s)
                ON DUPLICATE KEY UPDATE reason = VALUES(reason), blocked_at = CURRENT_TIMESTAMP
                """,
                (clean_email, clean_reason),
            )
            cursor.execute("SELECT email, reason, blocked_at FROM blocked_emails WHERE email = %s", (clean_email,))
            r = cursor.fetchone()
    return {"email": r["email"], "reason": r.get("reason") or "", "blocked_at": _iso(r.get("blocked_at"))}


def unblock_email(email: str) -> bool:
    clean = (email or "").strip().lower()
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute("DELETE FROM blocked_emails WHERE LOWER(email) = %s", (clean,))
            return affected > 0


# ==========================================
# NOTIFICATIONS
# ==========================================

def send_notification(
    title: str,
    message: str,
    severity: str = "info",
    user_id: Optional[int] = None,
    broadcast: bool = False,
) -> int:
    clean_title = (title or "").strip()[:175]
    clean_msg = (message or "").strip()[:990]
    sev = (severity or "info").strip().lower()
    if sev not in {"info", "success", "warning", "danger"}:
        sev = "info"
    if not clean_title or not clean_msg:
        raise ValueError("Both title and message are required.")

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            if broadcast:
                cursor.execute("SELECT user_id FROM users")
                targets = [int(r["user_id"]) for r in cursor.fetchall()]
            else:
                if user_id is None:
                    raise ValueError("Select a user or choose Broadcast to all users.")
                cursor.execute("SELECT user_id FROM users WHERE user_id = %s LIMIT 1", (int(user_id),))
                row = cursor.fetchone()
                if not row:
                    raise ValueError("Selected user does not exist.")
                targets = [int(row["user_id"])]

            count = 0
            for tid in targets:
                cursor.execute(
                    """
                    INSERT INTO admin_notifications (user_id, title, message, severity)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (tid, clean_title, clean_msg, sev),
                )
                count += 1
            return count


def list_sent_notifications(limit: int = 100) -> list[dict]:
    safe_limit = min(300, max(1, int(limit or 100)))
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT n.notif_id, n.user_id, n.title, n.message, n.severity, n.is_read, n.created_at,
                       u.email, COALESCE(p.full_name, '') AS full_name
                FROM admin_notifications n
                JOIN users u ON u.user_id = n.user_id
                LEFT JOIN profiles p ON p.user_id = u.user_id
                ORDER BY n.created_at DESC, n.notif_id DESC
                LIMIT %s
                """,
                (safe_limit,),
            )
            return [
                {
                    "notif_id": int(r["notif_id"]),
                    "user_id": int(r["user_id"]),
                    "name": (r["full_name"] or "").strip() or r["email"].split("@")[0],
                    "email": r["email"],
                    "title": r["title"],
                    "message": r["message"],
                    "severity": r["severity"],
                    "is_read": bool(r["is_read"]),
                    "created_at": _iso(r.get("created_at")),
                }
                for r in cursor.fetchall()
            ]


def delete_notification(notif_id: int) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute("DELETE FROM admin_notifications WHERE notif_id = %s LIMIT 1", (notif_id,))
            return affected > 0


# ==========================================
# GLOBAL ACTIVITY LOG
# ==========================================

def list_activity_logs(q: str = "", limit: int = 150) -> list[dict]:
    safe_limit = min(400, max(1, int(limit or 150)))
    search = (q or "").strip().lower()
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            if search:
                like = f"%{search}%"
                cursor.execute(
                    """
                    SELECT a.activity_id, a.user_id, a.action, a.page_path, a.created_at,
                           u.email, COALESCE(p.full_name, '') AS full_name
                    FROM user_activity_logs a
                    JOIN users u ON u.user_id = a.user_id
                    LEFT JOIN profiles p ON p.user_id = u.user_id
                    WHERE LOWER(u.email) LIKE %s OR LOWER(COALESCE(p.full_name, '')) LIKE %s
                       OR LOWER(a.action) LIKE %s OR LOWER(a.page_path) LIKE %s
                    ORDER BY a.created_at DESC, a.activity_id DESC
                    LIMIT %s
                    """,
                    (like, like, like, like, safe_limit),
                )
            else:
                cursor.execute(
                    """
                    SELECT a.activity_id, a.user_id, a.action, a.page_path, a.created_at,
                           u.email, COALESCE(p.full_name, '') AS full_name
                    FROM user_activity_logs a
                    JOIN users u ON u.user_id = a.user_id
                    LEFT JOIN profiles p ON p.user_id = u.user_id
                    ORDER BY a.created_at DESC, a.activity_id DESC
                    LIMIT %s
                    """,
                    (safe_limit,),
                )
            return [
                {
                    "activity_id": int(r["activity_id"]),
                    "user_id": int(r["user_id"]),
                    "name": (r["full_name"] or "").strip() or r["email"].split("@")[0],
                    "email": r["email"],
                    "action": r["action"],
                    "page_path": r.get("page_path") or "",
                    "created_at": _iso(r.get("created_at")),
                }
                for r in cursor.fetchall()
            ]
