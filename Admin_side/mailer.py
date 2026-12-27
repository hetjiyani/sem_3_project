import html
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _load_local_env() -> None:
    """Load key=value pairs from Admin_side/.env without extra dependencies."""
    env_file = BASE_DIR / ".env"
    if not env_file.is_file():
        return
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_local_env()

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "hetjiyanipro@gmail.com")


def _get_smtp_password() -> str:
    _load_local_env()
    return (os.getenv("SMTP_PASSWORD") or "").replace(" ", "").strip()


def get_email_status() -> dict:
    return {
        "configured": bool(_get_smtp_password()),
        "sender": os.getenv("SMTP_USER", SMTP_USER),
        "host": os.getenv("SMTP_HOST", SMTP_HOST),
        "port": int(os.getenv("SMTP_PORT", str(SMTP_PORT))),
    }


def _severity_color(severity: str) -> str:
    return {
        "danger": "#dc2626",
        "warning": "#d97706",
        "success": "#16a34a",
        "info": "#0f766e",
    }.get((severity or "info").lower(), "#0f766e")


def send_notification_email(
    recipients: list[str],
    title: str,
    message: str,
    severity: str = "info",
) -> dict:
    """
    Send a clean HTML + plain-text email from hetjiyanipro@gmail.com via Gmail SMTP.
    Requires a Google App Password in SMTP_PASSWORD (env var or Admin_side/.env).
    """
    sender = (os.getenv("SMTP_USER", SMTP_USER) or "").strip()
    password = _get_smtp_password()
    host = os.getenv("SMTP_HOST", SMTP_HOST)
    port = int(os.getenv("SMTP_PORT", str(SMTP_PORT)))

    clean_recipients = [r.strip() for r in recipients if r and "@" in r]
    if not clean_recipients:
        return {"sent": 0, "failed": 0, "configured": bool(password), "error": "No valid recipient email."}
    if not password:
        return {
            "sent": 0,
            "failed": len(clean_recipients),
            "configured": False,
            "error": (
                f"Gmail App Password not set. Add SMTP_PASSWORD=<16-char app password> "
                f"to Admin_side/.env (or env vars) to send from {sender}."
            ),
        }

    accent = _severity_color(severity)
    safe_title = html.escape(title)
    safe_msg = html.escape(message).replace("\n", "<br>")
    safe_sev = html.escape((severity or "info").upper())

    html_body = f"""\
<!DOCTYPE html>
<html>
<body style="margin:0;padding:24px;background:#dfe5ee;font-family:'Segoe UI',Arial,sans-serif;color:#1e293b;">
  <div style="max-width:560px;margin:0 auto;background:#edf1f6;border:1px solid #c6d0de;border-radius:14px;overflow:hidden;">
    <div style="background:#141c2b;padding:18px 24px;color:#e8eef6;">
      <strong style="font-size:16px;">Job360</strong>
      <span style="color:#5eead4;font-size:13px;margin-left:8px;">Notification</span>
    </div>
    <div style="padding:24px;">
      <span style="display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;background:{accent};color:#ffffff;">{safe_sev}</span>
      <h2 style="margin:12px 0 8px;font-size:20px;color:#0f172a;">{safe_title}</h2>
      <p style="margin:0 0 18px;font-size:14.5px;line-height:1.6;color:#334155;">{safe_msg}</p>
      <div style="border-top:1px solid #c6d0de;padding-top:14px;font-size:12px;color:#526074;">
        Sent from Job360 Administration ({html.escape(sender)})
      </div>
    </div>
  </div>
</body>
</html>
"""

    sent = 0
    errors: list[str] = []

    try:
        with smtplib.SMTP(host, port, timeout=20) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.ehlo()
            smtp.login(sender, password)

            for recipient in clean_recipients:
                msg = EmailMessage()
                msg["Subject"] = f"[Job360] {title}"
                msg["From"] = f"Job360 Admin <{sender}>"
                msg["To"] = recipient
                msg.set_content(f"{title}\n\n{message}\n\n— Job360 Administration ({sender})")
                msg.add_alternative(html_body, subtype="html")
                try:
                    smtp.send_message(msg)
                    sent += 1
                except Exception as exc:
                    errors.append(f"{recipient}: {exc}")
    except smtplib.SMTPAuthenticationError:
        return {
            "sent": sent,
            "failed": len(clean_recipients) - sent,
            "configured": True,
            "error": (
                f"Gmail rejected login for {sender}. Make sure 2-Step Verification is enabled "
                "and SMTP_PASSWORD is a 16-character Google App Password (not your regular password)."
            ),
        }
    except Exception as exc:
        return {
            "sent": sent,
            "failed": len(clean_recipients) - sent,
            "configured": True,
            "error": str(exc),
        }

    return {
        "sent": sent,
        "failed": len(errors),
        "configured": True,
        "error": "; ".join(errors[:3]) if errors else "",
    }
