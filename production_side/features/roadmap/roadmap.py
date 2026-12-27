import json
from pathlib import Path
from typing import Optional

import pymysql
import requests
from fastapi import APIRouter, HTTPException, Request
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from auth.session import get_current_user_id, get_nav_profile, is_authenticated, require_auth_api
from database import queries
from features.resume_ats.resume import MODEL, OLLAMA_URL, _parse_json_response, ensure_ollama_ready

router = APIRouter(tags=["roadmap"])

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parents[1]

templates = Jinja2Templates(directory=[str(BASE_DIR), str(ROOT_DIR / "templates")])

SUGGESTED_ROLES = [
    "AI / ML Engineer",
    "Python Backend Developer",
    "Data Scientist",
    "Data Analyst",
    "Full-Stack Developer",
    "Frontend Developer",
    "Cloud / DevOps Engineer",
    "Cybersecurity Analyst",
]

ROADMAP_SYSTEM_PROMPT = """You are a senior career mentor and curriculum architect.
Your job is to create a clear, STRICTLY SEQUENTIAL, step-by-step learning roadmap for the user's target job role, personalized to their real profile data.

Think like a connected visual learning line:
Step 1 -> Step 2 -> Step 3 -> ... -> Final Step
Example for AI / ML Engineer:
1. Python Fundamentals -> 2. NumPy & Pandas -> 3. SQL & Data Handling -> 4. Statistics & Math -> 5. Machine Learning (Scikit-learn) -> 6. Deep Learning (PyTorch) -> 7. NLP & LLMs -> 8. FastAPI Model Serving -> 9. Docker & Deployment -> 10. Portfolio & Interview Prep.

RULES:
1. Generate between 8 and 10 ordered sequential steps from foundational prerequisite to job-ready mastery.
2. Each step MUST logically build on the previous step (learn step 1 first, then step 2, then step 3...).
3. Carefully check the user's profile skills, education, experience, and resume:
   - If the user ALREADY knows a foundational step well, STILL include it early in the line so the chain is complete, and set "known": true and "done": true.
   - Do NOT mark missing or advanced skills as known.
4. Keep every title concise and crisp (2-5 words, e.g. "NumPy & Pandas", "SQL & Databases").
5. Keep each step's "topics" list short (3-5 concrete concepts/tools to learn, 2-5 words each).
6. Keep "why" to ONE short practical sentence.
7. Keep "project" to ONE short hands-on mini-project or task (max 12 words).
8. List "known_skills" (matching skills already in the profile relevant to the target role) and "priority_gaps" (3-6 most important missing skills for the target role).
9. Return VALID JSON ONLY — no markdown fences, no commentary, no chat prose.

EXACT JSON FORMAT:
{
  "target_role": "Role Name",
  "summary": "One or two short sentences comparing the user's profile to the target role.",
  "estimated_duration": "14 Weeks",
  "known_skills": ["Skill 1", "Skill 2"],
  "priority_gaps": ["Gap 1", "Gap 2", "Gap 3"],
  "steps": [
    {
      "step": 1,
      "title": "Python Fundamentals",
      "duration": "1-2 Weeks",
      "known": true,
      "done": true,
      "topics": ["Variables & Functions", "OOP", "File Handling", "Virtual Envs"],
      "why": "Core programming language needed for every next step.",
      "project": "Build a CLI expense tracker"
    }
  ]
}
"""


class GenerateRoadmapPayload(BaseModel):
    target_role: str
    experience_level: str = "auto"


class ToggleStepPayload(BaseModel):
    step: int
    done: bool


def _summarize_profile(profile: Optional[dict]) -> dict:
    if not profile:
        return {
            "has_data": False,
            "headline": "",
            "skills_count": 0,
            "skills_preview": [],
            "education_count": 0,
            "experience_count": 0,
            "has_resume": False,
        }
    skills = [
        str(s.get("skill_name") or "").strip()
        for s in (profile.get("skills") or [])
        if str(s.get("skill_name") or "").strip()
    ]
    edu = profile.get("education") or []
    exp = profile.get("experience") or []
    resume = profile.get("resume") or {}
    return {
        "has_data": bool(skills or edu or exp or profile.get("about_me") or profile.get("professional_headline") or resume),
        "headline": profile.get("professional_headline") or "",
        "skills_count": len(skills),
        "skills_preview": skills[:10],
        "education_count": len(edu),
        "experience_count": len(exp),
        "has_resume": bool(resume and resume.get("resume_image_path")),
    }


def _build_profile_context(profile: Optional[dict]) -> str:
    if not profile:
        return "Profile: Empty (no profile details entered yet; assume beginner / fresher)."

    lines = []
    if profile.get("full_name"):
        lines.append(f"Name: {profile['full_name']}")
    if profile.get("professional_headline"):
        lines.append(f"Headline: {profile['professional_headline']}")
    if profile.get("location"):
        lines.append(f"Location: {profile['location']}")
    if profile.get("about_me"):
        lines.append(f"About: {str(profile['about_me'])[:500]}")

    edu_list = profile.get("education") or []
    if edu_list:
        edu_strs = []
        for e in edu_list[:5]:
            parts = [e.get("edu_degree"), e.get("edu_field_of_study"), e.get("edu_school")]
            text = " - ".join(str(p).strip() for p in parts if p)
            if e.get("edu_grade"):
                text += f" (Grade: {e['edu_grade']})"
            if text:
                edu_strs.append(text)
        if edu_strs:
            lines.append("Education: " + "; ".join(edu_strs))

    exp_list = profile.get("experience") or []
    if exp_list:
        exp_strs = []
        for x in exp_list[:6]:
            title = x.get("exp_job_title") or ""
            org = x.get("exp_organization") or ""
            desc = str(x.get("exp_description") or "").strip()[:180]
            piece = f"{title} at {org}".strip(" at")
            if desc:
                piece += f" ({desc})"
            if piece:
                exp_strs.append(piece)
        if exp_strs:
            lines.append("Experience: " + "; ".join(exp_strs))

    skills = profile.get("skills") or []
    if skills:
        skill_strs = [
            f"{s.get('skill_name')} ({s.get('skill_level') or 'Intermediate'})"
            for s in skills[:30]
            if s.get("skill_name")
        ]
        if skill_strs:
            lines.append("Skills: " + ", ".join(skill_strs))

    langs = profile.get("languages") or []
    if langs:
        lang_strs = [
            str(l.get("language_name"))
            for l in langs[:10]
            if l.get("language_name")
        ]
        if lang_strs:
            lines.append("Languages: " + ", ".join(lang_strs))

    resume = profile.get("resume") or {}
    extracted = resume.get("resume_extracted_data")
    if isinstance(extracted, dict) and extracted:
        summary_bits = []
        for key in ("candidate_summary", "summary", "skills_detected", "extracted_skills", "feedback"):
            val = extracted.get(key)
            if val:
                summary_bits.append(f"{key}: {json.dumps(val, ensure_ascii=False)[:260]}")
        if summary_bits:
            lines.append("Resume AI Notes: " + " | ".join(summary_bits))

    return "\n".join(lines) if lines else "Profile: Empty (assume beginner / fresher)."


def _recompute_step_statuses(steps: list[dict]) -> list[dict]:
    """Ensure the first incomplete step is always marked 'next'."""
    next_assigned = False
    for idx, step in enumerate(steps, start=1):
        step["step"] = idx
        done = bool(step.get("done"))
        step["done"] = done
        if done:
            step["status"] = "known" if step.get("known") else "done"
        elif not next_assigned:
            step["status"] = "next"
            next_assigned = True
        else:
            step["status"] = "learn"
    return steps


def _normalize_roadmap(raw: dict, target_role: str, experience_level: str) -> dict:
    if not isinstance(raw, dict):
        raise ValueError("Ollama returned invalid roadmap format.")
    raw_steps = raw.get("steps")
    if not isinstance(raw_steps, list) or not raw_steps:
        raise ValueError("Ollama did not return any roadmap steps. Please try again.")

    steps = []
    for item in raw_steps[:12]:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()
        if not title:
            continue
        raw_topics = item.get("topics")
        if isinstance(raw_topics, list):
            topics = [str(t).strip()[:60] for t in raw_topics if str(t).strip()][:6]
        elif isinstance(raw_topics, str) and raw_topics.strip():
            topics = [t.strip()[:60] for t in raw_topics.split(",") if t.strip()][:6]
        else:
            topics = []
        known = bool(item.get("known", False))
        done = bool(item.get("done", known))
        steps.append(
            {
                "step": len(steps) + 1,
                "title": title[:90],
                "duration": str(item.get("duration") or "1-2 Weeks").strip()[:36],
                "known": known,
                "done": done,
                "status": "learn",
                "topics": topics,
                "why": str(item.get("why") or "").strip()[:220],
                "project": str(item.get("project") or "").strip()[:160],
            }
        )

    if len(steps) < 3:
        raise ValueError("Ollama returned too few roadmap steps. Please try again.")

    steps = _recompute_step_statuses(steps)

    def _clean_str_list(value, limit=10):
        if not isinstance(value, list):
            return []
        seen = set()
        out = []
        for entry in value:
            s = str(entry).strip()[:60]
            low = s.lower()
            if s and low not in seen:
                seen.add(low)
                out.append(s)
            if len(out) >= limit:
                break
        return out

    return {
        "target_role": str(raw.get("target_role") or target_role).strip()[:120] or target_role,
        "summary": str(raw.get("summary") or "").strip()[:360],
        "estimated_duration": str(raw.get("estimated_duration") or f"{len(steps) * 2} Weeks").strip()[:40],
        "experience_level": experience_level,
        "known_skills": _clean_str_list(raw.get("known_skills"), 12),
        "priority_gaps": _clean_str_list(raw.get("priority_gaps"), 8),
        "steps": steps,
    }


def generate_roadmap_with_ollama(
    target_role: str,
    profile_context: str,
    experience_level: str = "auto",
) -> dict:
    ensure_ollama_ready()

    level_hint = {
        "fresher": "Candidate prefers a beginner / fresher-friendly pace.",
        "intermediate": "Candidate wants an intermediate pace skipping basic syntax.",
        "switch": "Candidate is switching careers into this role; bridge fundamentals carefully.",
    }.get(experience_level, "Infer the best starting level from the user's profile data.")

    user_prompt = (
        f"TARGET JOB ROLE: {target_role}\n"
        f"LEVEL GUIDANCE: {level_hint}\n\n"
        f"USER PROFILE DATA:\n{profile_context}\n\n"
        "Create the sequential step-by-step visual learning roadmap (8-10 ordered steps) "
        "in JSON format only. Start with prerequisites and chain each step cleanly to the next."
    )

    payload = {
        "model": MODEL,
        "stream": False,
        "format": "json",
        "think": False,
        "messages": [
            {"role": "system", "content": ROADMAP_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "options": {
            "temperature": 0.25,
            "num_predict": 2200,
        },
    }

    response = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=600)
    if not response.ok:
        raise RuntimeError(f"Ollama error {response.status_code}: {response.text[:600]}")

    content = (response.json().get("message") or {}).get("content", "")
    if not content.strip():
        raise ValueError("Ollama returned an empty response.")

    parsed = _parse_json_response(content)
    return _normalize_roadmap(parsed, target_role, experience_level)


# =====================================
# PAGE & API ROUTES
# =====================================

@router.get("/roadmap")
def roadmap_page(request: Request):
    authed = is_authenticated(request)
    profile_summary = _summarize_profile(None)
    saved_roadmaps = []
    db_error = None

    if authed:
        uid = get_current_user_id(request)
        try:
            profile = queries.get_full_profile(uid)
            profile_summary = _summarize_profile(profile)
            saved_roadmaps = queries.get_career_roadmaps(uid, limit=12)
        except pymysql.MySQLError as exc:
            db_error = str(exc)

    return templates.TemplateResponse(
        request=request,
        name="roadmap.html",
        context={
            "active_page": "roadmap",
            "model_name": MODEL,
            "suggested_roles": SUGGESTED_ROLES,
            "profile_summary": profile_summary,
            "saved_roadmaps": saved_roadmaps,
            "db_error": db_error,
            "auth_required": not authed,
            "nav_profile": get_nav_profile(request) if authed else None,
        },
    )


@router.get("/api/roadmap/health")
def api_roadmap_health(request: Request):
    require_auth_api(request)
    try:
        r = requests.get(OLLAMA_URL, timeout=2)
        online = r.ok
    except requests.exceptions.RequestException:
        online = False
    return {"ollama_online": online, "model": MODEL}


@router.get("/api/roadmap/list")
def api_list_roadmaps(request: Request):
    uid = require_auth_api(request)
    try:
        return {"items": queries.get_career_roadmaps(uid, limit=20)}
    except pymysql.MySQLError as exc:
        raise HTTPException(status_code=503, detail=f"Database error: {exc}") from exc


@router.get("/api/roadmap/{roadmap_id}")
def api_get_roadmap(request: Request, roadmap_id: int):
    uid = require_auth_api(request)
    try:
        item = queries.get_career_roadmap(uid, roadmap_id)
    except pymysql.MySQLError as exc:
        raise HTTPException(status_code=503, detail=f"Database error: {exc}") from exc
    if not item:
        raise HTTPException(status_code=404, detail="Roadmap not found.")
    return {"roadmap": item}


@router.post("/api/roadmap/generate")
def api_generate_roadmap(request: Request, payload: GenerateRoadmapPayload):
    uid = require_auth_api(request)
    target_role = (payload.target_role or "").strip()
    if len(target_role) < 2:
        raise HTTPException(status_code=400, detail="Please enter a target job role.")
    if len(target_role) > 120:
        raise HTTPException(status_code=400, detail="Target role must be 120 characters or fewer.")

    level = (payload.experience_level or "auto").strip().lower()
    if level not in {"auto", "fresher", "intermediate", "switch"}:
        level = "auto"

    try:
        profile = queries.get_full_profile(uid)
    except pymysql.MySQLError as exc:
        raise HTTPException(status_code=503, detail=f"Cannot read profile from MySQL: {exc}") from exc

    profile_context = _build_profile_context(profile)

    try:
        roadmap_data = generate_roadmap_with_ollama(target_role, profile_context, level)
    except requests.exceptions.ConnectionError as exc:
        raise HTTPException(status_code=503, detail="Cannot connect to Ollama. Make sure Ollama is installed and running.") from exc
    except requests.exceptions.Timeout as exc:
        raise HTTPException(status_code=504, detail="Ollama took too long to respond. Please try again.") from exc
    except (ValueError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    try:
        saved = queries.save_career_roadmap(uid, target_role, roadmap_data)
        queries.record_user_activity(uid, f"Generated career roadmap: {target_role}", "/roadmap")
        all_items = queries.get_career_roadmaps(uid, limit=12)
    except pymysql.MySQLError as exc:
        raise HTTPException(status_code=503, detail=f"Roadmap generated, but failed to save to MySQL: {exc}") from exc

    return {
        "roadmap": saved,
        "saved_roadmaps": all_items,
    }


@router.patch("/api/roadmap/{roadmap_id}/step")
def api_toggle_roadmap_step(request: Request, roadmap_id: int, payload: ToggleStepPayload):
    uid = require_auth_api(request)
    try:
        existing = queries.get_career_roadmap(uid, roadmap_id)
    except pymysql.MySQLError as exc:
        raise HTTPException(status_code=503, detail=f"Database error: {exc}") from exc
    if not existing:
        raise HTTPException(status_code=404, detail="Roadmap not found.")

    steps = existing.get("steps") or []
    found = False
    for step in steps:
        if int(step.get("step", -1)) == int(payload.step):
            step["done"] = bool(payload.done)
            found = True
            break
    if not found:
        raise HTTPException(status_code=404, detail="Step not found.")

    steps = _recompute_step_statuses(steps)
    updated_data = {
        "target_role": existing["target_role"],
        "summary": existing["summary"],
        "estimated_duration": existing["estimated_duration"],
        "experience_level": existing["experience_level"],
        "known_skills": existing["known_skills"],
        "priority_gaps": existing["priority_gaps"],
        "steps": steps,
    }

    try:
        saved = queries.update_career_roadmap_progress(uid, roadmap_id, updated_data)
    except pymysql.MySQLError as exc:
        raise HTTPException(status_code=503, detail=f"Database error: {exc}") from exc

    return {"roadmap": saved}


@router.delete("/api/roadmap/{roadmap_id}")
def api_delete_roadmap(request: Request, roadmap_id: int):
    uid = require_auth_api(request)
    try:
        deleted = queries.delete_career_roadmap(uid, roadmap_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Roadmap not found.")
        return {"ok": True, "items": queries.get_career_roadmaps(uid, limit=12)}
    except HTTPException:
        raise
    except pymysql.MySQLError as exc:
        raise HTTPException(status_code=503, detail=f"Database error: {exc}") from exc
