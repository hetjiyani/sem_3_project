import base64
import datetime
import json
import os
import shutil
import subprocess
import time
from io import BytesIO
from pathlib import Path
from typing import Optional

import pymysql
import requests
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.templating import Jinja2Templates
from PIL import Image, ImageOps, UnidentifiedImageError

from auth.session import get_current_user_id, get_nav_profile, require_auth_api
from database import queries
from features.profile.profile import RESUME_IMG_DIR, _safe_delete_upload, _save_upload_image
from features.resume_ats.ats_prompt import ATS_PROMPT

router = APIRouter(tags=["resume"])

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parents[1]

templates = Jinja2Templates(directory=[str(BASE_DIR), str(ROOT_DIR / "templates")])

MODEL = "qwen3.5:4b"
OLLAMA_URL = "http://localhost:11434"

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_IMAGE_SIZE = (1800, 1800)

ATS_CATEGORIES = [
    ("file_format_and_parsing", "File Format & Parsing", 25),
    ("work_experience", "Work Experience / Projects", 20),
    ("skills", "Skills", 15),
    ("summary_or_objective", "Summary or Objective", 15),
    ("education", "Education", 10),
    ("contact_details", "Contact Details", 10),
    ("language_and_consistency", "Language & Consistency", 5),
]


# =====================================
# START OLLAMA (lazy — never blocks startup)
# =====================================

def start_ollama():
    try:
        requests.get(OLLAMA_URL, timeout=2)
        print("Ollama already running.")
        return
    except requests.exceptions.RequestException:
        print("Starting Ollama...")

    ollama = shutil.which("ollama")
    if not ollama:
        raise RuntimeError("Ollama is not installed or not on PATH.")

    options = {}
    if os.name == "nt":
        options["creationflags"] = subprocess.CREATE_NO_WINDOW

    subprocess.Popen(
        [ollama, "serve"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        **options,
    )

    for _ in range(30):
        try:
            requests.get(OLLAMA_URL, timeout=2)
            print("Ollama started.")
            return
        except requests.exceptions.RequestException:
            time.sleep(1)

    raise RuntimeError("Ollama could not start.")


# =====================================
# CHECK MODEL
# =====================================

def check_model():
    response = requests.post(
        f"{OLLAMA_URL}/api/show",
        json={"name": MODEL},
        timeout=30,
    )
    if response.status_code == 404:
        raise RuntimeError(
            f"Ollama model '{MODEL}' is not installed. Run: ollama pull {MODEL}"
        )
    response.raise_for_status()
    print("Qwen model found.")


def ensure_ollama_ready():
    start_ollama()
    check_model()


# =====================================
# IMAGE PREPROCESSING
# =====================================

def preprocess_image(image_bytes: bytes) -> bytes:
    try:
        image = Image.open(BytesIO(image_bytes))
        image = ImageOps.exif_transpose(image)

        if getattr(image, "is_animated", False):
            image.seek(0)

        image = image.convert("RGB")
        image.thumbnail(MAX_IMAGE_SIZE, Image.Resampling.LANCZOS)

        output = BytesIO()
        image.save(output, format="JPEG", quality=90)
        print("Image processed:", image.size)
        return output.getvalue()
    except UnidentifiedImageError:
        raise ValueError("Invalid image file.")
    except Exception as exc:
        raise ValueError(f"Image error: {str(exc)}")


# =====================================
# JSON EXTRACTION
# =====================================

def _parse_json_response(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        cleaned = content.strip().replace("```json", "").replace("```", "").strip()
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start == -1 or end == -1:
            raise ValueError("Qwen returned invalid JSON.")
        return json.loads(cleaned[start : end + 1])


# =====================================
# ANALYZE RESUME WITH OLLAMA
# =====================================

def analyze_resume(
    image_bytes: bytes,
    target_role: str = "",
    job_description: str = "",
) -> dict:
    processed_image = preprocess_image(image_bytes)
    encoded_image = base64.b64encode(processed_image).decode("utf-8")

    user_prompt = (
        "Analyze this complete resume image. "
        "Extract all readable information and "
        "evaluate it using the ATS scoring rules."
    )
    clean_role = (target_role or "").strip()
    clean_jd = (job_description or "").strip()
    if clean_role:
        user_prompt += f"\n\nTarget Role: {clean_role}"
    if clean_jd:
        user_prompt += f"\n\nJob Description:\n{clean_jd}"

    payload = {
        "model": MODEL,
        "stream": False,
        "format": "json",
        "think": False,
        "messages": [
            {"role": "system", "content": ATS_PROMPT},
            {
                "role": "user",
                "content": user_prompt,
                "images": [encoded_image],
            },
        ],
        "options": {
            "temperature": 0.1,
            "num_predict": 1800,
        },
    }

    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json=payload,
        timeout=600,
    )

    if not response.ok:
        print("OLLAMA ERROR:", response.text)
        raise RuntimeError(
            f"Ollama error {response.status_code}: {response.text[:1000]}"
        )

    result = response.json()
    content = result.get("message", {}).get("content", "")
    if not content:
        raise ValueError("Qwen returned empty response.")

    return _parse_json_response(content)


def _validate_and_normalize_result(result: dict, target_role: str = "") -> dict:
    if result.get("resume_valid") is True:
        breakdown = result.get("score_breakdown", {})
        if not isinstance(breakdown, dict):
            raise ValueError("Invalid score_breakdown returned by Qwen.")

        total = 0
        for category, _label, maximum in ATS_CATEGORIES:
            entry = breakdown.get(category, {})
            if isinstance(entry, dict):
                score = entry.get("score")
            else:
                raise ValueError(f"Invalid score entry for {category}")

            if (
                not isinstance(score, (int, float))
                or isinstance(score, bool)
                or not 0 <= score <= maximum
            ):
                raise ValueError(f"Invalid score for {category}")

            entry["max"] = maximum
            if "feedback" not in entry:
                entry["feedback"] = ""
            total += score

        result["overall_score"] = round(total) if isinstance(total, float) and total.is_integer() else round(total, 1)

    result["model"] = MODEL
    result["analyzed_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    if target_role.strip():
        result["target_role"] = target_role.strip()
    return result


def _load_saved_resume_bytes(public_path: str) -> Optional[bytes]:
    if not public_path or not public_path.startswith("/uploads/resumes/"):
        return None
    filename = Path(public_path).name
    target = (RESUME_IMG_DIR / filename).resolve()
    if target.parent != RESUME_IMG_DIR.resolve() or not target.exists():
        return None
    return target.read_bytes()


# =====================================
# RESUME OPTIMIZER PAGE
# =====================================

@router.get("/resume")
def resume_page(request: Request):
    latest_resume = None
    saved_analysis = None
    uid = get_current_user_id(request)
    if uid:
        try:
            latest_resume = queries.get_latest_resume(uid)
            if latest_resume and isinstance(latest_resume.get("resume_extracted_data"), dict):
                ext = latest_resume["resume_extracted_data"]
                if "resume_valid" in ext:
                    saved_analysis = ext
        except pymysql.err.OperationalError:
            latest_resume = None

    return templates.TemplateResponse(
        request=request,
        name="resume.html",
        context={
            "active_page": "resume",
            "latest_resume": latest_resume,
            "saved_analysis": saved_analysis,
            "ats_categories": [
                {"key": key, "label": label, "max": maximum}
                for key, label, maximum in ATS_CATEGORIES
            ],
            "model_name": MODEL,
            "auth_required": not bool(uid),
            "nav_profile": get_nav_profile(request) if uid else None,
        },
    )


# =====================================
# UPLOAD RESUME IMAGE (1-to-1 MySQL)
# =====================================

@router.post("/api/resume/upload")
def api_resume_upload(request: Request, file: UploadFile = File(...)):
    uid = get_current_user_id(request)
    if not uid:
        raise HTTPException(status_code=401, detail="Please sign in to save your resume image.")

    try:
        profile = queries.ensure_profile(uid)
    except pymysql.err.OperationalError as exc:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to MySQL. Please make sure XAMPP MySQL is running.",
        ) from exc

    if not profile:
        raise HTTPException(status_code=401, detail="Account not found. Please sign in again.")

    try:
        old_resumes = queries.get_resumes(uid)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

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
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    for old in old_resumes:
        old_path = old.get("resume_image_path")
        if old_path and old_path != public_path:
            _safe_delete_upload(old_path)
    return {"ok": True, "item": row}


# =====================================
# ANALYZE RESUME WITH OLLAMA
# =====================================

@router.post("/analyze")
async def analyze(
    request: Request,
    file: Optional[UploadFile] = File(default=None),
    target_role: str = Form(default=""),
    job_description: str = Form(default=""),
):
    uid = require_auth_api(request)
    try:
        image_bytes = None
        latest_resume = None

        try:
            latest_resume = queries.get_latest_resume(uid)
        except pymysql.err.OperationalError:
            latest_resume = None

        if file is not None and file.filename:
            print("\nNew resume:", file.filename)
            image_bytes = await file.read()
        elif latest_resume and latest_resume.get("resume_image_path"):
            image_bytes = _load_saved_resume_bytes(latest_resume["resume_image_path"])
            print("\nAnalyzing saved resume:", latest_resume.get("resume_file_name"))

        if not image_bytes:
            return {"error": "Please upload a resume image first."}

        if len(image_bytes) > MAX_FILE_SIZE:
            return {"error": "Image must be smaller than 10 MB."}

        ensure_ollama_ready()
        result = analyze_resume(
            image_bytes,
            target_role=target_role,
            job_description=job_description,
        )
        result = _validate_and_normalize_result(result, target_role=target_role)

        # Persist real ATS result in job360.resumes.resume_extracted_data if logged in
        if uid and latest_resume and latest_resume.get("resume_image_path"):
            try:
                queries.update_resume_extracted_data(
                    uid,
                    latest_resume["resume_image_path"],
                    result,
                )
            except Exception as db_exc:
                print("WARNING: Could not persist ATS result to DB:", repr(db_exc))

        print("Analysis completed.")
        try:
            queries.record_user_activity(uid, "Analyzed resume with AI", "/resume")
        except Exception:
            pass
        return result

    except requests.exceptions.ConnectionError:
        return {"error": "Cannot connect to Ollama."}
    except requests.exceptions.Timeout:
        return {"error": "Qwen took too long to respond."}
    except (ValueError, json.JSONDecodeError) as exc:
        return {"error": str(exc)}
    except Exception as exc:
        print("ERROR:", repr(exc))
        return {"error": str(exc)}
    finally:
        if file is not None:
            await file.close()


@router.get("/resume/health")
def resume_health(request: Request):
    require_auth_api(request)
    ollama_running = False
    try:
        requests.get(OLLAMA_URL, timeout=1.5)
        ollama_running = True
    except requests.exceptions.RequestException:
        pass
    return {
        "status": "running",
        "model": MODEL,
        "ollama_running": ollama_running,
    }
