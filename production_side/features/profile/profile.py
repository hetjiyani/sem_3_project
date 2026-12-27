import uuid
from pathlib import Path
from typing import Optional

import pymysql
from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from auth.session import get_current_user_id, get_nav_profile
from database import queries

router = APIRouter(tags=["profile"])

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parents[1]

UPLOAD_ROOT = BASE_DIR / "uploads"
PROFILE_IMG_DIR = UPLOAD_ROOT / "profile_images"
RESUME_IMG_DIR = UPLOAD_ROOT / "resumes"
PROFILE_IMG_DIR.mkdir(parents=True, exist_ok=True)
RESUME_IMG_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_IMAGE_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
}

templates = Jinja2Templates(directory=[str(BASE_DIR), str(ROOT_DIR / "templates")])


# ==========================================
# SCHEMAS
# ==========================================

class ProfileUpdatePayload(BaseModel):
    full_name: str = ""
    phone_number: str = ""
    location: str = ""
    professional_headline: str = ""
    about_me: str = ""


class EducationPayload(BaseModel):
    edu_school: str
    edu_degree: str
    edu_field_of_study: str = ""
    edu_start_date: str
    edu_end_date: Optional[str] = None
    edu_grade: str = ""


class EducationKey(BaseModel):
    edu_school: str
    edu_degree: str
    edu_start_date: str


class EducationUpdatePayload(BaseModel):
    original: EducationKey
    data: EducationPayload


class ExperiencePayload(BaseModel):
    exp_job_title: str
    exp_organization: str
    exp_location: str = ""
    exp_start_date: str
    exp_end_date: Optional[str] = None
    exp_is_current: bool = False
    exp_description: str = ""


class ExperienceKey(BaseModel):
    exp_job_title: str
    exp_organization: str
    exp_start_date: str


class ExperienceUpdatePayload(BaseModel):
    original: ExperienceKey
    data: ExperiencePayload


class SkillPayload(BaseModel):
    skill_name: str
    skill_level: str = "Intermediate"


class SkillUpdatePayload(BaseModel):
    original_skill_name: str
    skill_name: str
    skill_level: str = "Intermediate"


class SkillDeletePayload(BaseModel):
    skill_name: str


class LanguagePayload(BaseModel):
    language_name: str
    language_proficiency: str = "Professional Working"


class LanguageUpdatePayload(BaseModel):
    original_language_name: str
    language_name: str
    language_proficiency: str = "Professional Working"


class LanguageDeletePayload(BaseModel):
    language_name: str


class ResumeDeletePayload(BaseModel):
    resume_image_path: str


# ==========================================
# HELPERS
# ==========================================

def _require_user(request: Request) -> tuple[int, dict]:
    uid = get_current_user_id(request)
    if not uid:
        raise HTTPException(status_code=401, detail="Please sign in first.")
    try:
        profile = queries.ensure_profile(uid)
    except pymysql.err.OperationalError as exc:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL. Please make sure XAMPP MySQL is running.",
        ) from exc
    if not profile:
        raise HTTPException(status_code=401, detail="Account not found. Please sign in again.")
    return uid, profile


def _db_error_to_http(exc: Exception) -> HTTPException:
    if isinstance(exc, ValueError):
        msg = str(exc)
        code = 409 if "already" in msg.lower() else 400
        return HTTPException(status_code=code, detail=msg)
    if isinstance(exc, pymysql.err.OperationalError):
        return HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL. Please make sure XAMPP MySQL is running.",
        )
    return HTTPException(status_code=500, detail=str(exc))


def _save_upload_image(file: UploadFile, target_dir: Path, url_prefix: str) -> tuple[str, str, str]:
    ext = Path(file.filename or "").suffix.lower()
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_IMAGE_TYPES and ext not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise HTTPException(
            status_code=400,
            detail="Only PNG, JPG, JPEG, and WEBP images are supported.",
        )
    if not ext or ext not in {".png", ".jpg", ".jpeg", ".webp"}:
        ext = ALLOWED_IMAGE_TYPES.get(content_type, ".png")
    if not content_type:
        content_type = "image/jpeg" if ext in {".jpg", ".jpeg"} else f"image/{ext.lstrip('.')}"

    stored_name = f"{uuid.uuid4().hex}{ext}"
    dest = target_dir / stored_name
    data = file.file.read()
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image must be 10 MB or smaller.")
    dest.write_bytes(data)

    public_path = f"{url_prefix}/{stored_name}"
    return public_path, (file.filename or stored_name), content_type


def _safe_delete_upload(public_path: Optional[str]) -> None:
    if not public_path or not public_path.startswith("/uploads/"):
        return
    rel = public_path.removeprefix("/uploads/")
    candidate = (UPLOAD_ROOT / rel).resolve()
    try:
        candidate.relative_to(UPLOAD_ROOT.resolve())
    except ValueError:
        return
    if candidate.is_file():
        candidate.unlink(missing_ok=True)


# ==========================================
# PROFILE HTML PAGE
# ==========================================

@router.get("/profile")
def profile_page(request: Request):
    empty_profile = {
        "user_id": 0,
        "full_name": "",
        "email": "",
        "phone_number": "",
        "location": "",
        "professional_headline": "",
        "about_me": "",
        "profile_image_path": "",
        "education": [],
        "experience": [],
        "skills": [],
        "languages": [],
        "resume": None,
    }
    uid = get_current_user_id(request)
    if not uid:
        return templates.TemplateResponse(
            request=request,
            name="profile.html",
            context={
                "active_page": "profile",
                "user": empty_profile,
                "db_error": None,
                "auth_required": True,
                "nav_profile": None,
            },
        )

    db_error = None
    profile_data = None
    try:
        profile_data = queries.get_full_profile(uid)
    except pymysql.err.OperationalError:
        db_error = "Cannot connect to XAMPP MySQL right now. Start MySQL and refresh."

    if profile_data is None and db_error is None:
        return templates.TemplateResponse(
            request=request,
            name="profile.html",
            context={
                "active_page": "profile",
                "user": empty_profile,
                "db_error": None,
                "auth_required": True,
                "nav_profile": None,
            },
        )

    if profile_data is None:
        profile_data = dict(empty_profile, user_id=uid)

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "active_page": "profile",
            "user": profile_data,
            "db_error": db_error,
            "auth_required": False,
            "nav_profile": get_nav_profile(request, profile_data),
        },
    )


# ==========================================
# PROFILE API
# ==========================================

@router.get("/api/profile")
def api_get_profile(request: Request):
    uid, _ = _require_user(request)
    try:
        return queries.get_full_profile(uid)
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.put("/api/profile")
def api_update_profile(request: Request, payload: ProfileUpdatePayload):
    uid, _ = _require_user(request)
    try:
        updated = queries.update_profile(
            uid=uid,
            full_name=payload.full_name,
            phone_number=payload.phone_number,
            location=payload.location,
            professional_headline=payload.professional_headline,
            about_me=payload.about_me,
        )
        try:
            queries.record_user_activity(uid, "Updated profile details", "/profile")
        except Exception:
            pass
        return {
            "ok": True,
            "profile": {
                "user_id": updated["user_id"],
                "full_name": updated.get("full_name") or "",
                "email": updated.get("email") or "",
                "phone_number": updated.get("phone_number") or "",
                "location": updated.get("location") or "",
                "professional_headline": updated.get("professional_headline") or "",
                "about_me": updated.get("about_me") or "",
                "profile_image_path": updated.get("profile_image_path") or "",
            },
        }
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.post("/api/profile/avatar")
def api_upload_avatar(request: Request, file: UploadFile = File(...)):
    uid, profile = _require_user(request)
    old_path = profile.get("profile_image_path")
    public_path, _, _ = _save_upload_image(file, PROFILE_IMG_DIR, "/uploads/profile_images")
    try:
        queries.update_profile_image(uid, public_path)
    except Exception as exc:
        _safe_delete_upload(public_path)
        raise _db_error_to_http(exc) from exc

    if old_path and old_path != public_path:
        _safe_delete_upload(old_path)
    return {"ok": True, "profile_image_path": public_path}


# ==========================================
# EDUCATION API
# ==========================================

@router.post("/api/profile/education")
def api_add_education(request: Request, payload: EducationPayload):
    uid, _ = _require_user(request)
    try:
        row = queries.add_education(
            user_id=uid,
            edu_school=payload.edu_school,
            edu_degree=payload.edu_degree,
            edu_field_of_study=payload.edu_field_of_study,
            edu_start_date=payload.edu_start_date,
            edu_end_date=payload.edu_end_date,
            edu_grade=payload.edu_grade,
        )
        return {"ok": True, "item": row}
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.put("/api/profile/education")
def api_update_education(request: Request, payload: EducationUpdatePayload):
    uid, _ = _require_user(request)
    try:
        row = queries.update_education(
            user_id=uid,
            orig_school=payload.original.edu_school,
            orig_degree=payload.original.edu_degree,
            orig_start_date=payload.original.edu_start_date,
            edu_school=payload.data.edu_school,
            edu_degree=payload.data.edu_degree,
            edu_field_of_study=payload.data.edu_field_of_study,
            edu_start_date=payload.data.edu_start_date,
            edu_end_date=payload.data.edu_end_date,
            edu_grade=payload.data.edu_grade,
        )
        if not row:
            raise HTTPException(status_code=404, detail="Education record not found.")
        return {"ok": True, "item": row}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.delete("/api/profile/education")
def api_delete_education(request: Request, payload: EducationKey):
    uid, _ = _require_user(request)
    try:
        deleted = queries.delete_education(
            user_id=uid,
            edu_school=payload.edu_school,
            edu_degree=payload.edu_degree,
            edu_start_date=payload.edu_start_date,
        )
        if not deleted:
            raise HTTPException(status_code=404, detail="Education record not found.")
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


# ==========================================
# EXPERIENCE API
# ==========================================

@router.post("/api/profile/experience")
def api_add_experience(request: Request, payload: ExperiencePayload):
    uid, _ = _require_user(request)
    try:
        row = queries.add_experience(
            user_id=uid,
            exp_job_title=payload.exp_job_title,
            exp_organization=payload.exp_organization,
            exp_location=payload.exp_location,
            exp_start_date=payload.exp_start_date,
            exp_end_date=payload.exp_end_date,
            exp_is_current=payload.exp_is_current,
            exp_description=payload.exp_description,
        )
        return {"ok": True, "item": row}
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.put("/api/profile/experience")
def api_update_experience(request: Request, payload: ExperienceUpdatePayload):
    uid, _ = _require_user(request)
    try:
        row = queries.update_experience(
            user_id=uid,
            orig_job_title=payload.original.exp_job_title,
            orig_organization=payload.original.exp_organization,
            orig_start_date=payload.original.exp_start_date,
            exp_job_title=payload.data.exp_job_title,
            exp_organization=payload.data.exp_organization,
            exp_location=payload.data.exp_location,
            exp_start_date=payload.data.exp_start_date,
            exp_end_date=payload.data.exp_end_date,
            exp_is_current=payload.data.exp_is_current,
            exp_description=payload.data.exp_description,
        )
        if not row:
            raise HTTPException(status_code=404, detail="Experience record not found.")
        return {"ok": True, "item": row}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.delete("/api/profile/experience")
def api_delete_experience(request: Request, payload: ExperienceKey):
    uid, _ = _require_user(request)
    try:
        deleted = queries.delete_experience(
            user_id=uid,
            exp_job_title=payload.exp_job_title,
            exp_organization=payload.exp_organization,
            exp_start_date=payload.exp_start_date,
        )
        if not deleted:
            raise HTTPException(status_code=404, detail="Experience record not found.")
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


# ==========================================
# SKILLS API
# ==========================================

@router.post("/api/profile/skills")
def api_add_skill(request: Request, payload: SkillPayload):
    uid, _ = _require_user(request)
    try:
        row = queries.add_skill(uid, payload.skill_name, payload.skill_level)
        return {"ok": True, "item": row}
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.put("/api/profile/skills")
def api_update_skill(request: Request, payload: SkillUpdatePayload):
    uid, _ = _require_user(request)
    try:
        row = queries.update_skill(
            uid,
            payload.original_skill_name,
            payload.skill_name,
            payload.skill_level,
        )
        if not row:
            raise HTTPException(status_code=404, detail="Skill not found.")
        return {"ok": True, "item": row}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.delete("/api/profile/skills")
def api_delete_skill(request: Request, payload: SkillDeletePayload):
    uid, _ = _require_user(request)
    try:
        deleted = queries.delete_skill(uid, payload.skill_name)
        if not deleted:
            raise HTTPException(status_code=404, detail="Skill not found.")
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


# ==========================================
# LANGUAGES API
# ==========================================

@router.post("/api/profile/languages")
def api_add_language(request: Request, payload: LanguagePayload):
    uid, _ = _require_user(request)
    try:
        row = queries.add_language(uid, payload.language_name, payload.language_proficiency)
        return {"ok": True, "item": row}
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.put("/api/profile/languages")
def api_update_language(request: Request, payload: LanguageUpdatePayload):
    uid, _ = _require_user(request)
    try:
        row = queries.update_language(
            uid,
            payload.original_language_name,
            payload.language_name,
            payload.language_proficiency,
        )
        if not row:
            raise HTTPException(status_code=404, detail="Language not found.")
        return {"ok": True, "item": row}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


@router.delete("/api/profile/languages")
def api_delete_language(request: Request, payload: LanguageDeletePayload):
    uid, _ = _require_user(request)
    try:
        deleted = queries.delete_language(uid, payload.language_name)
        if not deleted:
            raise HTTPException(status_code=404, detail="Language not found.")
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_error_to_http(exc) from exc


# ==========================================
# RESUME IMAGE API
# ==========================================

@router.post("/api/profile/resume")
def api_upload_resume(request: Request, file: UploadFile = File(...)):
    uid, _ = _require_user(request)
    try:
        old_resumes = queries.get_resumes(uid)
    except Exception as exc:
        raise _db_error_to_http(exc) from exc

    public_path, original_name, mime_type = _save_upload_image(
        file, RESUME_IMG_DIR, "/uploads/resumes"
    )
    try:
        row = queries.add_resume(
            user_id=uid,
            resume_image_path=public_path,
            resume_file_name=original_name,
            resume_mime_type=mime_type,
        )
    except Exception as exc:
        _safe_delete_upload(public_path)
        raise _db_error_to_http(exc) from exc

    for old in old_resumes:
        old_path = old.get("resume_image_path")
        if old_path and old_path != public_path:
            _safe_delete_upload(old_path)
    return {"ok": True, "item": row}


@router.delete("/api/profile/resume")
def api_delete_resume(request: Request, payload: ResumeDeletePayload):
    uid, _ = _require_user(request)
    try:
        deleted = queries.delete_resume(uid, payload.resume_image_path)
        if not deleted:
            raise HTTPException(status_code=404, detail="Resume not found.")
        _safe_delete_upload(deleted.get("resume_image_path"))
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise _db_error_to_http(exc) from exc
