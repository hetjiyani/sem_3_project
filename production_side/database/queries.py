import datetime
import hmac
import json
import re
from typing import Any, Optional

import pymysql

from database.connection import get_db_connection, get_jobs_db_connection

# ==========================================
# EMAIL & DATE HELPERS
# ==========================================

_LOCAL_PART_RE = re.compile(r"^[a-z0-9](?:[a-z0-9._+-]{0,62}[a-z0-9])?$")
_DOMAIN_LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
_TLD_RE = re.compile(r"^[a-z]{2,24}$")


def validate_email(email: str) -> str:
    """Strictly validate and normalize an email address. Raises ValueError if invalid."""
    clean = (email or "").strip().lower()
    if not clean:
        raise ValueError("Please enter your email address.")
    if len(clean) > 254:
        raise ValueError("Email address is too long (max 254 characters).")
    if any(ch.isspace() for ch in clean):
        raise ValueError("Email address cannot contain spaces.")
    if clean.count("@") != 1:
        raise ValueError("Email address must contain exactly one '@' symbol.")

    local, domain = clean.split("@", 1)
    if not local or len(local) > 64:
        raise ValueError("The part before '@' must be between 1 and 64 characters.")
    if ".." in local or not _LOCAL_PART_RE.fullmatch(local):
        raise ValueError(
            "Invalid email username. Use letters, numbers, '.', '_', '+', or '-', "
            "without leading/trailing symbols or consecutive dots."
        )

    if not domain or len(domain) > 253 or "." not in domain:
        raise ValueError("Email domain must include a valid extension (e.g. gmail.com).")
    if ".." in domain:
        raise ValueError("Email domain cannot contain consecutive dots.")

    labels = domain.split(".")
    for label in labels:
        if not _DOMAIN_LABEL_RE.fullmatch(label):
            raise ValueError("Email domain contains invalid characters or misplaced hyphens.")
    if not _TLD_RE.fullmatch(labels[-1]):
        raise ValueError("Email domain extension must be at least 2 letters (e.g. .com, .in, .org).")

    return clean


def to_sql_date(value: Optional[str]) -> Optional[str]:
    """Convert 'YYYY-MM' or 'YYYY-MM-DD' input strings into MySQL DATE format."""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if len(text) == 7 and text[4] == "-":
        return f"{text}-01"
    if len(text) >= 10 and text[4] == "-" and text[7] == "-":
        return text[:10]
    raise ValueError(f"Invalid date format: {value}. Expected YYYY-MM or YYYY-MM-DD.")


def to_month_str(value: Any) -> str:
    """Format a MySQL DATE value back to 'YYYY-MM' for HTML month inputs."""
    if not value:
        return ""
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.strftime("%Y-%m")
    text = str(value)
    return text[:7] if len(text) >= 7 else text


def _iso_str(value: Any) -> Optional[str]:
    if not value:
        return None
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    return str(value)


def _parse_json_field(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (dict, list)):
        return value
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return value


# ==========================================
# 1. USERS (AND INITIAL PROFILE)
# ==========================================

def create_user(email: str, password: str) -> dict:
    """
    Create a new account in users and an initial row in profiles in one transaction.
    Raises ValueError if the email is invalid or already registered.
    """
    clean_email = validate_email(email)
    if not password or len(password) < 6:
        raise ValueError("Password must be at least 6 characters.")

    default_name = clean_email.split("@")[0].replace(".", " ").replace("_", " ").title()

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO users (email, password) VALUES (%s, %s)",
                    (clean_email, password),
                )
                uid = cursor.lastrowid

                cursor.execute(
                    """
                    INSERT INTO profiles (user_id, full_name, email)
                    VALUES (%s, %s, %s)
                    """,
                    (uid, default_name, clean_email),
                )
    except pymysql.err.IntegrityError as exc:
        if exc.args and exc.args[0] == 1062:
            raise ValueError("An account with this email already exists.") from exc
        raise

    return {
        "user_id": uid,
        "email": clean_email,
    }


def authenticate_user(email: str, password: str) -> Optional[dict]:
    """Validate login credentials and return {user_id, email} or None."""
    clean_email = email.strip().lower()
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT user_id, email, password FROM users WHERE email = %s",
                (clean_email,),
            )
            row = cursor.fetchone()

    if not row or not hmac.compare_digest(row["password"] or "", password):
        return None

    return {
        "user_id": row["user_id"],
        "email": row["email"],
    }


def get_user_by_email(email: str) -> Optional[dict]:
    clean_email = email.strip().lower()
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT user_id, email, created_at, updated_at FROM users WHERE email = %s",
                (clean_email,),
            )
            return cursor.fetchone()


def get_user_by_id(uid: int) -> Optional[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT user_id, email, created_at, updated_at FROM users WHERE user_id = %s",
                (uid,),
            )
            return cursor.fetchone()


def update_user_password(email: str, new_password: str) -> bool:
    clean_email = email.strip().lower()
    if len(new_password) < 6:
        raise ValueError("Password must be at least 6 characters.")
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                "UPDATE users SET password = %s WHERE email = %s",
                (new_password, clean_email),
            )
            return affected > 0


def delete_user(user_id: int) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                "DELETE FROM users WHERE user_id = %s",
                (user_id,),
            )
            return affected > 0


# ==========================================
# 2. PROFILES (PK = user_id)
# ==========================================

def ensure_profile(uid: int) -> Optional[dict]:
    """Return the user's profile row, creating an initial row if missing."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM profiles WHERE user_id = %s", (uid,))
            profile = cursor.fetchone()
            if profile:
                return profile

            cursor.execute("SELECT email FROM users WHERE user_id = %s", (uid,))
            user_row = cursor.fetchone()
            if not user_row:
                return None

            email = user_row["email"]
            default_name = email.split("@")[0].replace(".", " ").replace("_", " ").title()
            cursor.execute(
                "INSERT INTO profiles (user_id, full_name, email) VALUES (%s, %s, %s)",
                (uid, default_name, email),
            )
            cursor.execute("SELECT * FROM profiles WHERE user_id = %s", (uid,))
            return cursor.fetchone()


def get_profile_by_user_id(uid: int) -> Optional[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM profiles WHERE user_id = %s", (uid,))
            return cursor.fetchone()


def update_profile(
    uid: int,
    full_name: str,
    phone_number: str = "",
    location: str = "",
    professional_headline: str = "",
    about_me: str = "",
) -> Optional[dict]:
    """Update editable personal & professional details in profiles."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                UPDATE profiles
                SET full_name = %s,
                    phone_number = %s,
                    location = %s,
                    professional_headline = %s,
                    about_me = %s
                WHERE user_id = %s
                """,
                (
                    full_name.strip(),
                    phone_number.strip(),
                    location.strip(),
                    professional_headline.strip(),
                    about_me.strip(),
                    uid,
                ),
            )
            cursor.execute("SELECT * FROM profiles WHERE user_id = %s", (uid,))
            return cursor.fetchone()


def update_profile_image(uid: int, profile_image_path: str) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                "UPDATE profiles SET profile_image_path = %s WHERE user_id = %s",
                (profile_image_path, uid),
            )
            return affected > 0


# ==========================================
# 3. EDUCATION (keyed by user_id)
# ==========================================

def _format_education(row: dict) -> dict:
    return {
        "user_id": row["user_id"],
        "edu_school": row["edu_school"],
        "edu_degree": row["edu_degree"],
        "edu_field_of_study": row.get("edu_field_of_study") or "",
        "edu_start_date": to_month_str(row.get("edu_start_date")),
        "edu_end_date": to_month_str(row.get("edu_end_date")),
        "edu_grade": row.get("edu_grade") or "",
        "created_at": _iso_str(row.get("created_at")),
    }


def get_education(user_id: int) -> list[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM education
                WHERE user_id = %s
                ORDER BY edu_start_date DESC
                """,
                (user_id,),
            )
            return [_format_education(r) for r in cursor.fetchall()]


def add_education(
    user_id: int,
    edu_school: str,
    edu_degree: str,
    edu_field_of_study: str,
    edu_start_date: str,
    edu_end_date: Optional[str],
    edu_grade: str,
) -> dict:
    start_sql = to_sql_date(edu_start_date)
    if not start_sql:
        raise ValueError("Start date is required.")
    end_sql = to_sql_date(edu_end_date)

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO education (
                    user_id, edu_school, edu_degree, edu_field_of_study,
                    edu_start_date, edu_end_date, edu_grade
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    user_id,
                    edu_school.strip(),
                    edu_degree.strip(),
                    edu_field_of_study.strip(),
                    start_sql,
                    end_sql,
                    edu_grade.strip(),
                ),
            )
    return {
        "user_id": user_id,
        "edu_school": edu_school.strip(),
        "edu_degree": edu_degree.strip(),
        "edu_field_of_study": edu_field_of_study.strip(),
        "edu_start_date": to_month_str(start_sql),
        "edu_end_date": to_month_str(end_sql),
        "edu_grade": edu_grade.strip(),
    }


def update_education(
    user_id: int,
    orig_school: str,
    orig_degree: str,
    orig_start_date: str,
    edu_school: str,
    edu_degree: str,
    edu_field_of_study: str,
    edu_start_date: str,
    edu_end_date: Optional[str],
    edu_grade: str,
) -> Optional[dict]:
    orig_start_sql = to_sql_date(orig_start_date)
    start_sql = to_sql_date(edu_start_date)
    if not start_sql:
        raise ValueError("Start date is required.")
    end_sql = to_sql_date(edu_end_date)

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                """
                UPDATE education
                SET edu_school = %s,
                    edu_degree = %s,
                    edu_field_of_study = %s,
                    edu_start_date = %s,
                    edu_end_date = %s,
                    edu_grade = %s
                WHERE user_id = %s
                  AND edu_school = %s
                  AND edu_degree = %s
                  AND edu_start_date = %s
                LIMIT 1
                """,
                (
                    edu_school.strip(),
                    edu_degree.strip(),
                    edu_field_of_study.strip(),
                    start_sql,
                    end_sql,
                    edu_grade.strip(),
                    user_id,
                    orig_school.strip(),
                    orig_degree.strip(),
                    orig_start_sql,
                ),
            )
            if affected == 0:
                return None

    return {
        "user_id": user_id,
        "edu_school": edu_school.strip(),
        "edu_degree": edu_degree.strip(),
        "edu_field_of_study": edu_field_of_study.strip(),
        "edu_start_date": to_month_str(start_sql),
        "edu_end_date": to_month_str(end_sql),
        "edu_grade": edu_grade.strip(),
    }


def delete_education(
    user_id: int,
    edu_school: str,
    edu_degree: str,
    edu_start_date: str,
) -> bool:
    start_sql = to_sql_date(edu_start_date)
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                """
                DELETE FROM education
                WHERE user_id = %s
                  AND edu_school = %s
                  AND edu_degree = %s
                  AND edu_start_date = %s
                LIMIT 1
                """,
                (user_id, edu_school.strip(), edu_degree.strip(), start_sql),
            )
            return affected > 0


# ==========================================
# 4. EXPERIENCE (keyed by user_id)
# ==========================================

def _format_experience(row: dict) -> dict:
    return {
        "user_id": row["user_id"],
        "exp_job_title": row["exp_job_title"],
        "exp_organization": row["exp_organization"],
        "exp_location": row.get("exp_location") or "",
        "exp_start_date": to_month_str(row.get("exp_start_date")),
        "exp_end_date": to_month_str(row.get("exp_end_date")),
        "exp_is_current": bool(row.get("exp_is_current")),
        "exp_description": row.get("exp_description") or "",
        "created_at": _iso_str(row.get("created_at")),
    }


def get_experience(user_id: int) -> list[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM experience
                WHERE user_id = %s
                ORDER BY exp_is_current DESC, exp_start_date DESC
                """,
                (user_id,),
            )
            return [_format_experience(r) for r in cursor.fetchall()]


def add_experience(
    user_id: int,
    exp_job_title: str,
    exp_organization: str,
    exp_location: str,
    exp_start_date: str,
    exp_end_date: Optional[str],
    exp_is_current: bool,
    exp_description: str,
) -> dict:
    start_sql = to_sql_date(exp_start_date)
    if not start_sql:
        raise ValueError("Start date is required.")
    end_sql = None if exp_is_current else to_sql_date(exp_end_date)

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO experience (
                    user_id, exp_job_title, exp_organization, exp_location,
                    exp_start_date, exp_end_date, exp_is_current, exp_description
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    user_id,
                    exp_job_title.strip(),
                    exp_organization.strip(),
                    exp_location.strip(),
                    start_sql,
                    end_sql,
                    bool(exp_is_current),
                    exp_description.strip(),
                ),
            )
    return {
        "user_id": user_id,
        "exp_job_title": exp_job_title.strip(),
        "exp_organization": exp_organization.strip(),
        "exp_location": exp_location.strip(),
        "exp_start_date": to_month_str(start_sql),
        "exp_end_date": to_month_str(end_sql),
        "exp_is_current": bool(exp_is_current),
        "exp_description": exp_description.strip(),
    }


def update_experience(
    user_id: int,
    orig_job_title: str,
    orig_organization: str,
    orig_start_date: str,
    exp_job_title: str,
    exp_organization: str,
    exp_location: str,
    exp_start_date: str,
    exp_end_date: Optional[str],
    exp_is_current: bool,
    exp_description: str,
) -> Optional[dict]:
    orig_start_sql = to_sql_date(orig_start_date)
    start_sql = to_sql_date(exp_start_date)
    if not start_sql:
        raise ValueError("Start date is required.")
    end_sql = None if exp_is_current else to_sql_date(exp_end_date)

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                """
                UPDATE experience
                SET exp_job_title = %s,
                    exp_organization = %s,
                    exp_location = %s,
                    exp_start_date = %s,
                    exp_end_date = %s,
                    exp_is_current = %s,
                    exp_description = %s
                WHERE user_id = %s
                  AND exp_job_title = %s
                  AND exp_organization = %s
                  AND exp_start_date = %s
                LIMIT 1
                """,
                (
                    exp_job_title.strip(),
                    exp_organization.strip(),
                    exp_location.strip(),
                    start_sql,
                    end_sql,
                    bool(exp_is_current),
                    exp_description.strip(),
                    user_id,
                    orig_job_title.strip(),
                    orig_organization.strip(),
                    orig_start_sql,
                ),
            )
            if affected == 0:
                return None

    return {
        "user_id": user_id,
        "exp_job_title": exp_job_title.strip(),
        "exp_organization": exp_organization.strip(),
        "exp_location": exp_location.strip(),
        "exp_start_date": to_month_str(start_sql),
        "exp_end_date": to_month_str(end_sql),
        "exp_is_current": bool(exp_is_current),
        "exp_description": exp_description.strip(),
    }


def delete_experience(
    user_id: int,
    exp_job_title: str,
    exp_organization: str,
    exp_start_date: str,
) -> bool:
    start_sql = to_sql_date(exp_start_date)
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                """
                DELETE FROM experience
                WHERE user_id = %s
                  AND exp_job_title = %s
                  AND exp_organization = %s
                  AND exp_start_date = %s
                LIMIT 1
                """,
                (user_id, exp_job_title.strip(), exp_organization.strip(), start_sql),
            )
            return affected > 0


# ==========================================
# 5. SKILLS (keyed by user_id)
# ==========================================

def _format_skill(row: dict) -> dict:
    return {
        "user_id": row["user_id"],
        "skill_name": row["skill_name"],
        "skill_level": row.get("skill_level") or "Intermediate",
        "created_at": _iso_str(row.get("created_at")),
    }


def get_skills(user_id: int) -> list[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM skills WHERE user_id = %s ORDER BY created_at ASC",
                (user_id,),
            )
            return [_format_skill(r) for r in cursor.fetchall()]


def add_skill(user_id: int, skill_name: str, skill_level: str) -> dict:
    clean_name = skill_name.strip()
    clean_level = skill_level.strip() or "Intermediate"
    if not clean_name:
        raise ValueError("Skill name is required.")
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM skills WHERE user_id = %s AND LOWER(skill_name) = LOWER(%s) LIMIT 1",
                    (user_id, clean_name),
                )
                if cursor.fetchone():
                    raise ValueError("That skill is already listed.")
                cursor.execute(
                    "INSERT INTO skills (user_id, skill_name, skill_level) VALUES (%s, %s, %s)",
                    (user_id, clean_name, clean_level),
                )
    except pymysql.err.IntegrityError as exc:
        if exc.args and exc.args[0] == 1062:
            raise ValueError("That skill is already listed.") from exc
        raise
    return {"user_id": user_id, "skill_name": clean_name, "skill_level": clean_level}


def update_skill(
    user_id: int,
    orig_skill_name: str,
    skill_name: str,
    skill_level: str,
) -> Optional[dict]:
    clean_orig = orig_skill_name.strip()
    clean_name = skill_name.strip()
    clean_level = skill_level.strip() or "Intermediate"
    if not clean_name:
        raise ValueError("Skill name is required.")
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                if clean_orig.lower() != clean_name.lower():
                    cursor.execute(
                        "SELECT 1 FROM skills WHERE user_id = %s AND LOWER(skill_name) = LOWER(%s) LIMIT 1",
                        (user_id, clean_name),
                    )
                    if cursor.fetchone():
                        raise ValueError("That skill is already listed.")
                affected = cursor.execute(
                    """
                    UPDATE skills
                    SET skill_name = %s, skill_level = %s
                    WHERE user_id = %s AND skill_name = %s
                    LIMIT 1
                    """,
                    (clean_name, clean_level, user_id, clean_orig),
                )
                if affected == 0:
                    return None
    except pymysql.err.IntegrityError as exc:
        if exc.args and exc.args[0] == 1062:
            raise ValueError("That skill is already listed.") from exc
        raise
    return {"user_id": user_id, "skill_name": clean_name, "skill_level": clean_level}


def delete_skill(user_id: int, skill_name: str) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                "DELETE FROM skills WHERE user_id = %s AND skill_name = %s LIMIT 1",
                (user_id, skill_name.strip()),
            )
            return affected > 0


# ==========================================
# 6. LANGUAGES (keyed by user_id)
# ==========================================

def _format_language(row: dict) -> dict:
    return {
        "user_id": row["user_id"],
        "language_name": row["language_name"],
        "language_proficiency": row.get("language_proficiency") or "Professional Working",
        "created_at": _iso_str(row.get("created_at")),
    }


def get_languages(user_id: int) -> list[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM languages WHERE user_id = %s ORDER BY created_at ASC",
                (user_id,),
            )
            return [_format_language(r) for r in cursor.fetchall()]


def add_language(user_id: int, language_name: str, language_proficiency: str) -> dict:
    clean_name = language_name.strip()
    clean_prof = language_proficiency.strip() or "Professional Working"
    if not clean_name:
        raise ValueError("Language name is required.")
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM languages WHERE user_id = %s AND LOWER(language_name) = LOWER(%s) LIMIT 1",
                    (user_id, clean_name),
                )
                if cursor.fetchone():
                    raise ValueError("That language is already listed.")
                cursor.execute(
                    "INSERT INTO languages (user_id, language_name, language_proficiency) VALUES (%s, %s, %s)",
                    (user_id, clean_name, clean_prof),
                )
    except pymysql.err.IntegrityError as exc:
        if exc.args and exc.args[0] == 1062:
            raise ValueError("That language is already listed.") from exc
        raise
    return {"user_id": user_id, "language_name": clean_name, "language_proficiency": clean_prof}


def update_language(
    user_id: int,
    orig_language_name: str,
    language_name: str,
    language_proficiency: str,
) -> Optional[dict]:
    clean_orig = orig_language_name.strip()
    clean_name = language_name.strip()
    clean_prof = language_proficiency.strip() or "Professional Working"
    if not clean_name:
        raise ValueError("Language name is required.")
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                if clean_orig.lower() != clean_name.lower():
                    cursor.execute(
                        "SELECT 1 FROM languages WHERE user_id = %s AND LOWER(language_name) = LOWER(%s) LIMIT 1",
                        (user_id, clean_name),
                    )
                    if cursor.fetchone():
                        raise ValueError("That language is already listed.")
                affected = cursor.execute(
                    """
                    UPDATE languages
                    SET language_name = %s, language_proficiency = %s
                    WHERE user_id = %s AND language_name = %s
                    LIMIT 1
                    """,
                    (clean_name, clean_prof, user_id, clean_orig),
                )
                if affected == 0:
                    return None
    except pymysql.err.IntegrityError as exc:
        if exc.args and exc.args[0] == 1062:
            raise ValueError("That language is already listed.") from exc
        raise
    return {"user_id": user_id, "language_name": clean_name, "language_proficiency": clean_prof}


def delete_language(user_id: int, language_name: str) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                "DELETE FROM languages WHERE user_id = %s AND language_name = %s LIMIT 1",
                (user_id, language_name.strip()),
            )
            return affected > 0


# ==========================================
# 7. RESUMES (keyed by user_id)
# ==========================================

def _format_resume(row: dict) -> dict:
    return {
        "user_id": row["user_id"],
        "resume_image_path": row["resume_image_path"],
        "resume_file_name": row["resume_file_name"],
        "resume_mime_type": row["resume_mime_type"],
        "resume_uploaded_at": _iso_str(row.get("resume_uploaded_at")),
        "resume_extracted_data": _parse_json_field(row.get("resume_extracted_data")),
        "created_at": _iso_str(row.get("created_at")),
    }


def get_resumes(user_id: int) -> list[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM resumes
                WHERE user_id = %s
                ORDER BY resume_uploaded_at DESC, created_at DESC
                """,
                (user_id,),
            )
            return [_format_resume(r) for r in cursor.fetchall()]


def get_latest_resume(user_id: int) -> Optional[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM resumes
                WHERE user_id = %s
                ORDER BY resume_uploaded_at DESC, created_at DESC
                LIMIT 1
                """,
                (user_id,),
            )
            row = cursor.fetchone()
            return _format_resume(row) if row else None


def add_resume(
    user_id: int,
    resume_image_path: str,
    resume_file_name: str,
    resume_mime_type: str,
    resume_extracted_data: Any = None,
) -> dict:
    """
    1-to-1 upsert: if a resume already exists for user_id, update that row;
    otherwise insert a new row. Also clears any legacy duplicate rows for user_id.
    """
    json_payload = (
        json.dumps(resume_extracted_data, ensure_ascii=False)
        if resume_extracted_data is not None
        else None
    )
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS cnt FROM resumes WHERE user_id = %s",
                (user_id,),
            )
            existing_count = cursor.fetchone()["cnt"]

            if existing_count == 1:
                cursor.execute(
                    """
                    UPDATE resumes
                    SET resume_image_path = %s,
                        resume_file_name = %s,
                        resume_mime_type = %s,
                        resume_uploaded_at = CURRENT_TIMESTAMP,
                        resume_extracted_data = %s
                    WHERE user_id = %s
                    """,
                    (
                        resume_image_path,
                        resume_file_name,
                        resume_mime_type,
                        json_payload,
                        user_id,
                    ),
                )
            else:
                if existing_count > 1:
                    cursor.execute("DELETE FROM resumes WHERE user_id = %s", (user_id,))
                cursor.execute(
                    """
                    INSERT INTO resumes (
                        user_id, resume_image_path, resume_file_name,
                        resume_mime_type, resume_uploaded_at, resume_extracted_data
                    )
                    VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP, %s)
                    ON DUPLICATE KEY UPDATE
                        resume_image_path = VALUES(resume_image_path),
                        resume_file_name = VALUES(resume_file_name),
                        resume_mime_type = VALUES(resume_mime_type),
                        resume_uploaded_at = CURRENT_TIMESTAMP,
                        resume_extracted_data = VALUES(resume_extracted_data)
                    """,
                    (
                        user_id,
                        resume_image_path,
                        resume_file_name,
                        resume_mime_type,
                        json_payload,
                    ),
                )

            cursor.execute(
                "SELECT * FROM resumes WHERE user_id = %s LIMIT 1",
                (user_id,),
            )
            row = cursor.fetchone()
            if row:
                return _format_resume(row)
    return {
        "user_id": user_id,
        "resume_image_path": resume_image_path,
        "resume_file_name": resume_file_name,
        "resume_mime_type": resume_mime_type,
        "resume_extracted_data": resume_extracted_data,
    }


def update_resume_extracted_data(
    user_id: int,
    resume_image_path: str,
    extracted_data: Any,
) -> Optional[dict]:
    json_payload = json.dumps(extracted_data, ensure_ascii=False)
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                """
                UPDATE resumes
                SET resume_extracted_data = %s
                WHERE user_id = %s AND resume_image_path = %s
                LIMIT 1
                """,
                (json_payload, user_id, resume_image_path),
            )
            if affected == 0:
                return None
            cursor.execute(
                "SELECT * FROM resumes WHERE user_id = %s AND resume_image_path = %s LIMIT 1",
                (user_id, resume_image_path),
            )
            row = cursor.fetchone()
            return _format_resume(row) if row else None


def delete_resume(user_id: int, resume_image_path: str) -> Optional[dict]:
    """Delete a resume row owned by user_id and return its previous data."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM resumes WHERE user_id = %s AND resume_image_path = %s LIMIT 1",
                (user_id, resume_image_path),
            )
            existing = cursor.fetchone()
            if not existing:
                return None
            cursor.execute(
                "DELETE FROM resumes WHERE user_id = %s AND resume_image_path = %s LIMIT 1",
                (user_id, resume_image_path),
            )
            return _format_resume(existing)


# ==========================================
# AGGREGATED PROFILE LOADER
# ==========================================

def get_full_profile(uid: int) -> Optional[dict]:
    """Fetch profile + education + experience + skills + languages + latest resume."""
    profile = ensure_profile(uid)
    if not profile:
        return None
    return {
        "user_id": profile["user_id"],
        "full_name": profile.get("full_name") or "",
        "email": profile.get("email") or "",
        "phone_number": profile.get("phone_number") or "",
        "location": profile.get("location") or "",
        "professional_headline": profile.get("professional_headline") or "",
        "about_me": profile.get("about_me") or "",
        "profile_image_path": profile.get("profile_image_path") or "",
        "created_at": _iso_str(profile.get("created_at")),
        "updated_at": _iso_str(profile.get("updated_at")),
        "education": get_education(uid),
        "experience": get_experience(uid),
        "skills": get_skills(uid),
        "languages": get_languages(uid),
        "resume": get_latest_resume(uid),
    }


# ==========================================
# 8. MARKET ANALYSIS (from linkedin_jobs DB)
# ==========================================

JOB_CATEGORY_TABLES = {
    "ai_ml": "AI / ML",
    "software_development": "Software Development",
    "data": "Data",
    "web_development": "Web Development",
    "backend_development": "Backend Development",
    "frontend_development": "Frontend Development",
    "mobile_development": "Mobile Development",
    "cloud_devops": "Cloud / DevOps",
    "cybersecurity": "Cybersecurity",
    "database_jobs": "Database",
    "testing_qa": "Testing / QA",
    "research": "Research",
    "product": "Product",
    "ui_ux_design": "UI / UX Design",
    "embedded_systems": "Embedded Systems",
    "blockchain": "Blockchain",
    "it_support": "IT / Support",
}

_SENIORITY_PATTERNS = [
    ("Senior / Lead / Principal", re.compile(r"\b(senior|sr\.?|lead|principal|staff|architect|head|manager|director)\b", re.I)),
    ("Junior / Intern / Associate", re.compile(r"\b(junior|jr\.?|intern|internship|trainee|fresher|associate|entry)\b", re.I)),
]


def _classify_seniority(title: str) -> str:
    text = title or ""
    for label, pattern in _SENIORITY_PATTERNS:
        if pattern.search(text):
            return label
    return "Mid-Level / General"


_TITLE_TERM_PATTERNS = [
    ("AI / GenAI", re.compile(r"\b(ai|artificial intelligence|genai|gen ai|llm|llms|nlp|gpt|rag|agentic)\b", re.I)),
    ("Machine Learning", re.compile(r"\b(machine learning|ml|mlops|deep learning|cv|computer vision)\b", re.I)),
    ("Data Science", re.compile(r"\b(data scientist|data science|statistician|modeller|modeling)\b", re.I)),
    ("Data Engineering", re.compile(r"\b(data engineer|etl|spark|databricks|snowflake|airflow|warehouse|pipeline)\b", re.I)),
    ("Data Analytics / BI", re.compile(r"\b(data analyst|analytics|power bi|tableau|looker|bi|business intelligence)\b", re.I)),
    ("Python", re.compile(r"\bpython\b", re.I)),
    ("SQL", re.compile(r"\b(sql|mysql|postgres|postgresql|oracle|database|dba)\b", re.I)),
    ("Full Stack", re.compile(r"\b(full[\s-]?stack|mern|mean)\b", re.I)),
    ("Frontend / React", re.compile(r"\b(frontend|front[\s-]?end|react|angular|vue|next\.?js|ui)\b", re.I)),
    ("Backend / API", re.compile(r"\b(backend|back[\s-]?end|fastapi|django|flask|node\.?js|spring|api)\b", re.I)),
    ("Java", re.compile(r"\bjava\b", re.I)),
    ("JavaScript / TS", re.compile(r"\b(javascript|typescript|js|ts)\b", re.I)),
    ("Cloud / DevOps", re.compile(r"\b(aws|azure|gcp|cloud|devops|kubernetes|docker|sre|terraform)\b", re.I)),
    ("PHP / Laravel / .NET", re.compile(r"\b(php|laravel|\.net|dotnet|c#)\b", re.I)),
    ("Mobile", re.compile(r"\b(android|ios|flutter|react native|mobile)\b", re.I)),
    ("QA / Testing", re.compile(r"\b(qa|test|testing|automation|selenium)\b", re.I)),
    ("Remote Mentioned", re.compile(r"\b(remote|wfh|work from home)\b", re.I)),
]


def _month_label(ym: str) -> str:
    try:
        dt = datetime.datetime.strptime(ym, "%Y-%m")
        return dt.strftime("%b '%y")
    except ValueError:
        return ym


def get_market_analysis(
    category: str = "all",
    location: str = "all",
    days: int = 0,
) -> dict:
    """
    Compute detailed live market analysis directly from linkedin_jobs MySQL database.
    Zero dummy data — every metric is aggregated from actual scraped rows.
    """
    selected_cat = (category or "all").strip().lower()
    if selected_cat != "all" and selected_cat not in JOB_CATEGORY_TABLES:
        selected_cat = "all"

    selected_loc = (location or "all").strip()
    if not selected_loc:
        selected_loc = "all"

    try:
        days_window = int(days or 0)
    except (TypeError, ValueError):
        days_window = 0
    if days_window not in {0, 7, 30, 90, 180}:
        days_window = 0

    today = datetime.date.today()
    cutoff_7 = today - datetime.timedelta(days=7)
    cutoff_30 = today - datetime.timedelta(days=30)
    cutoff_90 = today - datetime.timedelta(days=90)
    cutoff_180 = today - datetime.timedelta(days=180)
    filter_cutoff = today - datetime.timedelta(days=days_window) if days_window > 0 else None

    with get_jobs_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            existing_tables = {list(row.values())[0] for row in cursor.fetchall()}

            available_tables = [t for t in JOB_CATEGORY_TABLES if t in existing_tables]
            category_counts = []
            for tbl in available_tables:
                cursor.execute(f"SELECT COUNT(*) AS cnt FROM `{tbl}`")
                cnt = int(cursor.fetchone()["cnt"])
                category_counts.append({
                    "key": tbl,
                    "label": JOB_CATEGORY_TABLES[tbl],
                    "count": cnt,
                })

            all_locations_rows = []
            if "locations" in existing_tables:
                cursor.execute("SELECT location FROM locations ORDER BY location ASC")
                all_locations_rows = [r["location"] for r in cursor.fetchall() if r.get("location")]

            target_tables = (
                available_tables
                if selected_cat == "all"
                else [t for t in [selected_cat] if t in existing_tables]
            )

            raw_rows = []
            for tbl in target_tables:
                cursor.execute(
                    f"""
                    SELECT j.job_id, j.job_title, j.search_keyword, j.company_name,
                           j.company_url, j.company_logo, j.posted_date, j.posted_text,
                           j.job_url, l.location
                    FROM `{tbl}` j
                    LEFT JOIN locations l ON l.location_id = j.location_id
                    """
                )
                for row in cursor.fetchall():
                    row["category_key"] = tbl
                    row["category_label"] = JOB_CATEGORY_TABLES[tbl]
                    raw_rows.append(row)

    # Apply location + timeframe filters consistently
    all_rows = []
    for row in raw_rows:
        loc_val = (row.get("location") or "").strip() or "Unspecified"
        if selected_loc != "all" and loc_val != selected_loc:
            continue
        pdate = row.get("posted_date")
        date_obj = None
        if isinstance(pdate, (datetime.date, datetime.datetime)):
            date_obj = pdate.date() if isinstance(pdate, datetime.datetime) else pdate
        if filter_cutoff is not None:
            if date_obj is None or date_obj < filter_cutoff:
                continue
        row["_date_obj"] = date_obj
        row["_loc"] = loc_val
        all_rows.append(row)

    total_jobs = len(all_rows)
    grand_total = sum(c["count"] for c in category_counts)

    companies_map: dict[str, dict] = {}
    location_stats: dict[str, dict] = {}
    keyword_counts: dict[str, int] = {}
    title_term_counts: dict[str, int] = {name: 0 for name, _ in _TITLE_TERM_PATTERNS}
    seniority_counts: dict[str, int] = {
        "Senior / Lead / Principal": 0,
        "Mid-Level / General": 0,
        "Junior / Intern / Associate": 0,
    }
    freshness = {
        "0–7 days": 0,
        "8–30 days": 0,
        "31–90 days": 0,
        "91–180 days": 0,
        "180+ days": 0,
        "Undated": 0,
    }
    weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    weekday_counts = {d: 0 for d in weekday_names}
    monthly_counts: dict[str, int] = {}
    recent_7_days = 0
    recent_30_days = 0
    dated_jobs = 0
    remote_mentions = 0
    filtered_cat_counts: dict[str, int] = {}

    for row in all_rows:
        title = (row.get("job_title") or "").strip()
        company = (row.get("company_name") or "").strip()
        loc = row["_loc"]
        kw = (row.get("search_keyword") or "").strip() or "Unspecified"
        d = row["_date_obj"]
        cat_label = row["category_label"]
        filtered_cat_counts[cat_label] = filtered_cat_counts.get(cat_label, 0) + 1

        if "remote" in title.lower() or "remote" in loc.lower():
            remote_mentions += 1

        seniority_counts[_classify_seniority(title)] += 1
        keyword_counts[kw] = keyword_counts.get(kw, 0) + 1

        for term_label, pattern in _TITLE_TERM_PATTERNS:
            if pattern.search(title):
                title_term_counts[term_label] += 1

        loc_entry = location_stats.setdefault(loc, {"name": loc, "count": 0, "companies": set()})
        loc_entry["count"] += 1
        if company:
            loc_entry["companies"].add(company)

        if d is not None:
            dated_jobs += 1
            if d >= cutoff_7:
                recent_7_days += 1
                freshness["0–7 days"] += 1
            elif d >= cutoff_30:
                freshness["8–30 days"] += 1
            elif d >= cutoff_90:
                freshness["31–90 days"] += 1
            elif d >= cutoff_180:
                freshness["91–180 days"] += 1
            else:
                freshness["180+ days"] += 1

            if d >= cutoff_30:
                recent_30_days += 1
            ym = d.strftime("%Y-%m")
            monthly_counts[ym] = monthly_counts.get(ym, 0) + 1
            weekday_counts[weekday_names[d.weekday()]] += 1
        else:
            freshness["Undated"] += 1

        if company:
            entry = companies_map.setdefault(company, {
                "name": company,
                "company_url": row.get("company_url") or "",
                "company_logo": row.get("company_logo") or "",
                "openings": 0,
                "locations": {},
                "latest_date": None,
                "latest_text": row.get("posted_text") or "",
                "categories": set(),
            })
            entry["openings"] += 1
            entry["locations"][loc] = entry["locations"].get(loc, 0) + 1
            entry["categories"].add(cat_label)
            if not entry["company_url"] and row.get("company_url"):
                entry["company_url"] = row["company_url"]
            if not entry["company_logo"] and row.get("company_logo"):
                entry["company_logo"] = row["company_logo"]
            if d is not None and (entry["latest_date"] is None or d > entry["latest_date"]):
                entry["latest_date"] = d
                entry["latest_text"] = row.get("posted_text") or d.isoformat()

    # Monthly trend (up to last 12 active months)
    sorted_months = sorted(monthly_counts.keys())[-12:]
    monthly_trend = [
        {"month": ym, "label": _month_label(ym), "count": monthly_counts[ym]}
        for ym in sorted_months
    ]
    mom_change_pct = None
    if len(monthly_trend) >= 2 and monthly_trend[-2]["count"] > 0:
        prev_c = monthly_trend[-2]["count"]
        curr_c = monthly_trend[-1]["count"]
        mom_change_pct = round(((curr_c - prev_c) / prev_c) * 100)

    # Category breakdown (click-to-filter uses unfiltered active counts when viewing all)
    category_breakdown = sorted(
        [c for c in category_counts if c["count"] > 0],
        key=lambda c: (-c["count"], c["label"]),
    )

    # Top search keywords (real search_keyword counts)
    top_keywords = [
        {
            "name": name,
            "count": count,
            "pct": round((count / total_jobs) * 100) if total_jobs else 0,
        }
        for name, count in sorted(keyword_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    ]

    # Top domain / tech terms parsed from real job_title values
    top_title_terms = [
        {
            "name": name,
            "count": count,
            "pct": round((count / total_jobs) * 100) if total_jobs else 0,
        }
        for name, count in sorted(title_term_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        if count > 0
    ][:12]

    # Locations breakdown with unique company counts
    top_locations = [
        {
            "name": entry["name"],
            "count": entry["count"],
            "companies": len(entry["companies"]),
            "pct": round((entry["count"] / total_jobs) * 100) if total_jobs else 0,
        }
        for entry in sorted(location_stats.values(), key=lambda e: (-e["count"], e["name"]))
    ]

    # Seniority breakdown
    seniority_breakdown = [
        {
            "name": label,
            "count": count,
            "pct": round((count / total_jobs) * 100) if total_jobs else 0,
        }
        for label, count in seniority_counts.items()
    ]

    # Freshness buckets
    freshness_buckets = [
        {"label": label, "count": count}
        for label, count in freshness.items()
    ]

    # Weekday distribution
    weekday_distribution = [
        {"day": day, "count": weekday_counts[day]}
        for day in weekday_names
    ]

    # Top hiring companies (top 30 with sortable ISO date)
    top_companies = []
    for entry in sorted(companies_map.values(), key=lambda c: (-c["openings"], c["name"].lower()))[:30]:
        primary_loc = max(entry["locations"].items(), key=lambda kv: kv[1])[0] if entry["locations"] else "Unspecified"
        openings = entry["openings"]
        signal = "Hiring Fast" if openings >= 5 else ("Active" if openings >= 2 else "Hiring")
        latest_iso = entry["latest_date"].isoformat() if entry["latest_date"] else ""
        top_companies.append({
            "name": entry["name"],
            "company_url": entry["company_url"],
            "company_logo": entry["company_logo"],
            "location": primary_loc,
            "location_count": len(entry["locations"]),
            "openings": openings,
            "share_pct": round((openings / total_jobs) * 100, 1) if total_jobs else 0,
            "categories": ", ".join(sorted(entry["categories"])),
            "latest_posted": entry["latest_text"] or latest_iso or "—",
            "latest_date_iso": latest_iso,
            "signal": signal,
        })

    # Recent real job listings (newest 20)
    sorted_recent = sorted(
        all_rows,
        key=lambda r: (r["_date_obj"] or datetime.date.min, str(r.get("job_id") or "")),
        reverse=True,
    )[:20]
    recent_jobs = [
        {
            "job_id": r.get("job_id"),
            "job_title": r.get("job_title") or "Untitled Role",
            "company_name": r.get("company_name") or "—",
            "company_logo": r.get("company_logo") or "",
            "location": r["_loc"],
            "category": r["category_label"],
            "search_keyword": r.get("search_keyword") or "—",
            "posted_date": r["_date_obj"].isoformat() if r["_date_obj"] else "",
            "posted_text": r.get("posted_text") or (r["_date_obj"].isoformat() if r["_date_obj"] else "—"),
            "job_url": r.get("job_url") or "",
        }
        for r in sorted_recent
    ]

    junior_count = seniority_counts["Junior / Intern / Associate"]
    unique_companies = len(companies_map)

    return {
        "selected_category": selected_cat,
        "selected_label": "All Categories" if selected_cat == "all" else JOB_CATEGORY_TABLES[selected_cat],
        "selected_location": selected_loc,
        "selected_days": days_window,
        "grand_total_jobs": grand_total,
        "total_jobs": total_jobs,
        "db_share_pct": round((total_jobs / grand_total) * 100, 1) if grand_total else 0,
        "unique_companies": unique_companies,
        "avg_roles_per_company": round(total_jobs / unique_companies, 2) if unique_companies else 0,
        "unique_locations": len([k for k in location_stats if k != "Unspecified"]),
        "dated_jobs": dated_jobs,
        "recent_7_days": recent_7_days,
        "recent_30_days": recent_30_days,
        "recent_share_pct": round((recent_30_days / dated_jobs) * 100) if dated_jobs else 0,
        "remote_mentions": remote_mentions,
        "remote_share_pct": round((remote_mentions / total_jobs) * 100, 1) if total_jobs else 0,
        "junior_friendly_count": junior_count,
        "junior_friendly_pct": round((junior_count / total_jobs) * 100, 1) if total_jobs else 0,
        "mom_change_pct": mom_change_pct,
        "all_locations": all_locations_rows,
        "categories": category_counts,
        "category_breakdown": category_breakdown,
        "monthly_trend": monthly_trend,
        "top_keywords": top_keywords,
        "top_title_terms": top_title_terms,
        "top_locations": top_locations,
        "seniority": seniority_breakdown,
        "freshness": freshness_buckets,
        "weekday_distribution": weekday_distribution,
        "top_companies": top_companies,
        "recent_jobs": recent_jobs,
    }


# ==========================================
# 9. REAL JOB SEARCH (from linkedin_jobs DB)
# ==========================================

_SENIORITY_FILTER_LABELS = {
    "all": "All Levels",
    "junior": "Junior / Intern / Associate",
    "mid": "Mid-Level / General",
    "senior": "Senior / Lead / Principal",
}

_SENIORITY_SHORT_LABELS = {
    "Junior / Intern / Associate": ("junior", "Junior / Intern"),
    "Mid-Level / General": ("mid", "Mid-Level"),
    "Senior / Lead / Principal": ("senior", "Senior / Lead"),
}


def _extract_title_terms(title: str) -> list[str]:
    text = title or ""
    return [label for label, pattern in _TITLE_TERM_PATTERNS if pattern.search(text)]


def search_jobs(
    q: str = "",
    category: str = "all",
    location: str = "all",
    experience: str = "all",
    days: int = 0,
    keyword: str = "all",
    company: str = "",
    remote_only: bool = False,
    sort: str = "openings",
    saved_ids: Optional[list[str]] = None,
    page: int = 1,
    page_size: int = 20,
) -> dict:
    """
    Query and filter real LinkedIn job listings directly from linkedin_jobs MySQL DB.
    Zero dummy data — every job card, facet count, and link comes from live scraped rows.
    """
    search_text = (q or "").strip().lower()
    selected_cat = (category or "all").strip().lower()
    if selected_cat != "all" and selected_cat not in JOB_CATEGORY_TABLES:
        selected_cat = "all"

    selected_loc = (location or "all").strip() or "all"
    selected_exp = (experience or "all").strip().lower()
    if selected_exp not in _SENIORITY_FILTER_LABELS:
        selected_exp = "all"

    selected_kw = (keyword or "all").strip() or "all"
    company_filter = (company or "").strip().lower()

    try:
        days_window = int(days or 0)
    except (TypeError, ValueError):
        days_window = 0
    if days_window not in {0, 1, 7, 30, 90, 180}:
        days_window = 0

    sort_by = (sort or "openings").strip().lower()
    if sort_by not in {"openings", "newest", "oldest", "title", "company"}:
        sort_by = "openings"

    try:
        page_num = max(1, int(page or 1))
    except (TypeError, ValueError):
        page_num = 1

    try:
        limit = min(50, max(5, int(page_size or 20)))
    except (TypeError, ValueError):
        limit = 20

    saved_id_set = {str(item).strip() for item in (saved_ids or []) if str(item).strip()}
    filter_by_saved = saved_ids is not None

    today = datetime.date.today()
    filter_cutoff = today - datetime.timedelta(days=days_window) if days_window > 0 else None

    with get_jobs_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            existing_tables = {list(row.values())[0] for row in cursor.fetchall()}

            available_tables = [t for t in JOB_CATEGORY_TABLES if t in existing_tables]
            category_counts = []
            for tbl in available_tables:
                cursor.execute(f"SELECT COUNT(*) AS cnt FROM `{tbl}`")
                cnt = int(cursor.fetchone()["cnt"])
                category_counts.append({
                    "key": tbl,
                    "label": JOB_CATEGORY_TABLES[tbl],
                    "count": cnt,
                })

            all_locations = []
            if "locations" in existing_tables:
                cursor.execute("SELECT location FROM locations ORDER BY location ASC")
                all_locations = [r["location"] for r in cursor.fetchall() if r.get("location")]

            raw_rows = []
            for tbl in available_tables:
                cursor.execute(
                    f"""
                    SELECT j.job_id, j.job_title, j.search_keyword, j.company_name,
                           j.company_url, j.company_logo, j.posted_date, j.posted_text,
                           j.job_url, l.location
                    FROM `{tbl}` j
                    LEFT JOIN locations l ON l.location_id = j.location_id
                    """
                )
                for row in cursor.fetchall():
                    row["category_key"] = tbl
                    row["category_label"] = JOB_CATEGORY_TABLES[tbl]
                    raw_rows.append(row)

    # Collect keyword, location, and real per-company opening counts
    keyword_counts: dict[str, int] = {}
    location_counts: dict[str, int] = {}
    company_opening_counts: dict[str, int] = {}
    has_remote_rows = 0

    for row in raw_rows:
        loc_val = (row.get("location") or "").strip() or "Unspecified"
        title_val = (row.get("job_title") or "").strip()
        company_key = (row.get("company_name") or "").strip().lower()
        if company_key:
            company_opening_counts[company_key] = company_opening_counts.get(company_key, 0) + 1
        if selected_cat == "all" or row["category_key"] == selected_cat:
            kw_val = (row.get("search_keyword") or "").strip()
            if kw_val:
                keyword_counts[kw_val] = keyword_counts.get(kw_val, 0) + 1
            location_counts[loc_val] = location_counts.get(loc_val, 0) + 1
        if "remote" in title_val.lower() or "wfh" in title_val.lower() or "remote" in loc_val.lower():
            has_remote_rows += 1

    # Filter rows cleanly against all selected criteria
    matched = []
    for row in raw_rows:
        job_id = str(row.get("job_id") or "").strip()
        if filter_by_saved and job_id not in saved_id_set:
            continue

        if selected_cat != "all" and row["category_key"] != selected_cat:
            continue

        loc_val = (row.get("location") or "").strip() or "Unspecified"
        if selected_loc != "all" and loc_val != selected_loc:
            continue

        kw_val = (row.get("search_keyword") or "").strip()
        if selected_kw != "all" and kw_val != selected_kw:
            continue

        title_val = (row.get("job_title") or "").strip() or "Untitled Role"
        company_val = (row.get("company_name") or "").strip() or "Unknown Company"

        if company_filter and company_filter not in company_val.lower():
            continue

        is_remote = bool(
            re.search(r"\b(remote|wfh|work from home)\b", f"{title_val} {loc_val}", re.I)
        )
        if remote_only and not is_remote:
            continue

        full_seniority = _classify_seniority(title_val)
        exp_key, exp_short = _SENIORITY_SHORT_LABELS.get(full_seniority, ("mid", "Mid-Level"))
        if selected_exp != "all" and exp_key != selected_exp:
            continue

        pdate = row.get("posted_date")
        date_obj = None
        if isinstance(pdate, (datetime.date, datetime.datetime)):
            date_obj = pdate.date() if isinstance(pdate, datetime.datetime) else pdate
        if filter_cutoff is not None:
            if date_obj is None or date_obj < filter_cutoff:
                continue

        if search_text:
            haystack = " ".join([
                title_val,
                company_val,
                loc_val,
                kw_val,
                row["category_label"],
            ]).lower()
            if not all(token in haystack for token in search_text.split()):
                continue

        openings = company_opening_counts.get(company_val.lower(), 1)
        company_status = (
            "Hiring Fast" if openings >= 5 else ("Active" if openings >= 2 else "Hiring")
        )

        matched.append({
            "job_id": job_id,
            "job_title": title_val,
            "company_name": company_val,
            "company_openings": openings,
            "company_status": company_status,
            "company_url": (row.get("company_url") or "").strip(),
            "company_logo": (row.get("company_logo") or "").strip(),
            "location": loc_val,
            "category_key": row["category_key"],
            "category_label": row["category_label"],
            "search_keyword": kw_val or "—",
            "experience_key": exp_key,
            "experience_label": exp_short,
            "is_remote": is_remote,
            "posted_date": date_obj.isoformat() if date_obj else "",
            "posted_text": (row.get("posted_text") or "").strip() or (date_obj.isoformat() if date_obj else "—"),
            "job_url": (row.get("job_url") or "").strip(),
            "title_terms": _extract_title_terms(title_val),
            "_sort_date": date_obj or datetime.date.min,
        })

    if sort_by == "openings":
        matched.sort(
            key=lambda r: (
                -r["company_openings"],
                r["company_name"].lower(),
                -r["_sort_date"].toordinal(),
                r["job_id"],
            )
        )
    elif sort_by == "oldest":
        matched.sort(key=lambda r: (r["_sort_date"] if r["_sort_date"] != datetime.date.min else datetime.date.max, r["job_id"]))
    elif sort_by == "title":
        matched.sort(key=lambda r: (r["job_title"].lower(), r["company_name"].lower()))
    elif sort_by == "company":
        matched.sort(key=lambda r: (r["company_name"].lower(), r["job_title"].lower()))
    else:
        matched.sort(key=lambda r: (r["_sort_date"], r["job_id"]), reverse=True)

    total_matches = len(matched)
    grand_total = sum(c["count"] for c in category_counts)
    total_pages = max(1, (total_matches + limit - 1) // limit)
    if page_num > total_pages:
        page_num = total_pages
    start_idx = (page_num - 1) * limit
    page_items = []
    for item in matched[start_idx:start_idx + limit]:
        clean = dict(item)
        clean.pop("_sort_date", None)
        page_items.append(clean)

    # Active category & keyword facet lists sorted cleanly
    active_categories = sorted(
        [c for c in category_counts if c["count"] > 0],
        key=lambda c: (-c["count"], c["label"]),
    )
    keyword_options = [
        {"name": name, "count": cnt}
        for name, cnt in sorted(keyword_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ]
    location_options = [
        {"name": loc, "count": location_counts.get(loc, 0)}
        for loc in all_locations
    ]
    if "Unspecified" in location_counts and "Unspecified" not in all_locations:
        location_options.append({"name": "Unspecified", "count": location_counts["Unspecified"]})

    return {
        "jobs": page_items,
        "total_matches": total_matches,
        "grand_total_jobs": grand_total,
        "page": page_num,
        "page_size": limit,
        "total_pages": total_pages,
        "has_remote_rows": has_remote_rows > 0,
        "remote_mentions_total": has_remote_rows,
        "filters": {
            "q": (q or "").strip(),
            "category": selected_cat,
            "location": selected_loc,
            "experience": selected_exp,
            "days": days_window,
            "keyword": selected_kw,
            "company": (company or "").strip(),
            "remote_only": bool(remote_only),
            "sort": sort_by,
        },
        "facets": {
            "categories": active_categories,
            "locations": location_options,
            "keywords": keyword_options,
        },
    }


# ==========================================
# 10. AI JOB ALERT AGENT & NOTIFICATIONS
# ==========================================

def _format_agent_rule(row: dict) -> dict:
    return {
        "rule_id": int(row["rule_id"]),
        "user_id": int(row["user_id"]),
        "role_title": row.get("role_title") or "",
        "area": row.get("area") or "",
        "category": row.get("category") or "all",
        "category_label": (
            "All Categories"
            if (row.get("category") or "all") == "all"
            else JOB_CATEGORY_TABLES.get(row.get("category"), row.get("category"))
        ),
        "interval_minutes": int(row.get("interval_minutes") or 60),
        "is_active": bool(row.get("is_active")),
        "last_run_at": _iso_str(row.get("last_run_at")),
        "next_run_at": _iso_str(row.get("next_run_at")),
        "last_found_count": int(row.get("last_found_count") or 0),
        "created_at": _iso_str(row.get("created_at")),
        "updated_at": _iso_str(row.get("updated_at")),
    }


def _format_agent_notification(row: dict) -> dict:
    return {
        "notification_id": int(row["notification_id"]),
        "user_id": int(row["user_id"]),
        "rule_id": int(row["rule_id"]) if row.get("rule_id") is not None else None,
        "job_id": str(row.get("job_id") or ""),
        "job_title": row.get("job_title") or "",
        "company_name": row.get("company_name") or "",
        "location": row.get("location") or "",
        "category_label": row.get("category_label") or "",
        "job_url": row.get("job_url") or "",
        "posted_text": row.get("posted_text") or "",
        "message": row.get("message") or "",
        "is_read": bool(row.get("is_read")),
        "created_at": _iso_str(row.get("created_at")),
    }


def get_agent_rules(user_id: int) -> list[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM agent_rules
                WHERE user_id = %s
                ORDER BY created_at DESC, rule_id DESC
                """,
                (user_id,),
            )
            return [_format_agent_rule(r) for r in cursor.fetchall()]


def get_agent_rule(user_id: int, rule_id: int) -> Optional[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM agent_rules WHERE user_id = %s AND rule_id = %s LIMIT 1",
                (user_id, rule_id),
            )
            row = cursor.fetchone()
            return _format_agent_rule(row) if row else None


def get_due_agent_rules() -> list[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM agent_rules
                WHERE is_active = TRUE
                  AND (next_run_at IS NULL OR next_run_at <= NOW())
                ORDER BY next_run_at ASC
                LIMIT 50
                """
            )
            return [_format_agent_rule(r) for r in cursor.fetchall()]


def _normalize_agent_rule_inputs(
    role_title: str,
    area: str,
    category: str,
    interval_minutes: int,
) -> tuple[str, str, str, int]:
    clean_role = (role_title or "").strip()
    if not clean_role:
        raise ValueError("Please enter a target job title.")
    if "," in clean_role or "\n" in clean_role or ";" in clean_role:
        raise ValueError("Please enter only ONE job title at a time (e.g. Python Developer).")
    if len(clean_role) > 180:
        raise ValueError("Role title must be 180 characters or fewer.")

    clean_area = (area or "").strip()
    if len(clean_area) > 180:
        raise ValueError("Area / city must be 180 characters or fewer.")

    clean_cat = (category or "all").strip().lower()
    if clean_cat != "all" and clean_cat not in JOB_CATEGORY_TABLES:
        clean_cat = "all"

    try:
        interval = int(interval_minutes or 60)
    except (TypeError, ValueError):
        interval = 60
    interval = max(1, min(10080, interval))
    return clean_role, clean_area, clean_cat, interval


def create_agent_rule(
    user_id: int,
    role_title: str,
    area: str = "",
    category: str = "all",
    interval_minutes: int = 60,
    is_active: bool = True,
) -> dict:
    clean_role, clean_area, clean_cat, interval = _normalize_agent_rule_inputs(
        role_title, area, category, interval_minutes
    )
    now = datetime.datetime.now()
    next_run = now + datetime.timedelta(minutes=interval) if is_active else None

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO agent_rules (
                    user_id, role_title, area, category,
                    interval_minutes, is_active, next_run_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (user_id, clean_role, clean_area, clean_cat, interval, bool(is_active), next_run),
            )
            rule_id = cursor.lastrowid
            cursor.execute("SELECT * FROM agent_rules WHERE rule_id = %s", (rule_id,))
            return _format_agent_rule(cursor.fetchone())


def update_agent_rule(
    user_id: int,
    rule_id: int,
    role_title: str,
    area: str = "",
    category: str = "all",
    interval_minutes: int = 60,
    is_active: bool = True,
) -> Optional[dict]:
    clean_role, clean_area, clean_cat, interval = _normalize_agent_rule_inputs(
        role_title, area, category, interval_minutes
    )
    now = datetime.datetime.now()
    next_run = now + datetime.timedelta(minutes=interval) if is_active else None

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                """
                UPDATE agent_rules
                SET role_title = %s,
                    area = %s,
                    category = %s,
                    interval_minutes = %s,
                    is_active = %s,
                    next_run_at = %s
                WHERE user_id = %s AND rule_id = %s
                LIMIT 1
                """,
                (clean_role, clean_area, clean_cat, interval, bool(is_active), next_run, user_id, rule_id),
            )
            if affected == 0:
                return None
            cursor.execute(
                "SELECT * FROM agent_rules WHERE user_id = %s AND rule_id = %s LIMIT 1",
                (user_id, rule_id),
            )
            row = cursor.fetchone()
            return _format_agent_rule(row) if row else None


def toggle_agent_rule(user_id: int, rule_id: int, is_active: bool) -> Optional[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT interval_minutes FROM agent_rules WHERE user_id = %s AND rule_id = %s LIMIT 1",
                (user_id, rule_id),
            )
            existing = cursor.fetchone()
            if not existing:
                return None
            interval = int(existing["interval_minutes"] or 60)
            next_run = (
                datetime.datetime.now() + datetime.timedelta(minutes=interval)
                if is_active
                else None
            )
            cursor.execute(
                """
                UPDATE agent_rules
                SET is_active = %s, next_run_at = %s
                WHERE user_id = %s AND rule_id = %s
                LIMIT 1
                """,
                (bool(is_active), next_run, user_id, rule_id),
            )
            cursor.execute(
                "SELECT * FROM agent_rules WHERE user_id = %s AND rule_id = %s LIMIT 1",
                (user_id, rule_id),
            )
            row = cursor.fetchone()
            return _format_agent_rule(row) if row else None


def delete_agent_rule(user_id: int, rule_id: int) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                "DELETE FROM agent_rules WHERE user_id = %s AND rule_id = %s LIMIT 1",
                (user_id, rule_id),
            )
            return affected > 0


def _matches_role_phrase(role_query: str, haystack: str) -> bool:
    """
    Match comma-separated role alternatives; each alternative matches when all of its
    words appear inside the job title / keyword / category text.
    """
    phrases = [p.strip().lower() for p in (role_query or "").split(",") if p.strip()]
    if not phrases:
        return True
    target = (haystack or "").lower()
    for phrase in phrases:
        tokens = [t for t in re.split(r"[\s/,]+", phrase) if t]
        if tokens and all(tok in target for tok in tokens):
            return True
    return False


def get_linkedin_filter_options() -> dict:
    """Lightweight helper to populate Area datalist and Category dropdown on /agent."""
    locations: list[str] = []
    categories: list[dict] = []
    with get_jobs_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            existing_tables = {list(row.values())[0] for row in cursor.fetchall()}
            if "locations" in existing_tables:
                cursor.execute("SELECT location FROM locations ORDER BY location ASC")
                locations = [r["location"] for r in cursor.fetchall() if r.get("location")]
            for tbl, label in JOB_CATEGORY_TABLES.items():
                if tbl in existing_tables:
                    cursor.execute(f"SELECT COUNT(*) AS cnt FROM `{tbl}`")
                    cnt = int(cursor.fetchone()["cnt"])
                    categories.append({"key": tbl, "label": label, "count": cnt})
    categories.sort(key=lambda c: (-c["count"], c["label"]))
    return {"locations": locations, "categories": categories}


def run_agent_rule(rule: dict) -> dict:
    """
    Scan live linkedin_jobs DB for real listings matching a watch rule.
    Inserts deduplicated notifications into job360.agent_notifications and updates rule schedule.
    """
    user_id = int(rule["user_id"])
    rule_id = int(rule["rule_id"])
    role_title = (rule.get("role_title") or "").strip()
    area = (rule.get("area") or "").strip().lower()
    category = (rule.get("category") or "all").strip().lower()
    interval = max(1, int(rule.get("interval_minutes") or 60))
    is_active = bool(rule.get("is_active", True))

    matched_jobs = []
    checked_jobs = 0

    with get_jobs_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            existing_tables = {list(row.values())[0] for row in cursor.fetchall()}
            target_tables = (
                [t for t in JOB_CATEGORY_TABLES if t in existing_tables]
                if category == "all" or category not in JOB_CATEGORY_TABLES
                else ([category] if category in existing_tables else [])
            )

            for tbl in target_tables:
                cursor.execute(
                    f"""
                    SELECT j.job_id, j.job_title, j.search_keyword, j.company_name,
                           j.posted_date, j.posted_text, j.job_url, l.location
                    FROM `{tbl}` j
                    LEFT JOIN locations l ON l.location_id = j.location_id
                    """
                )
                cat_label = JOB_CATEGORY_TABLES[tbl]
                for row in cursor.fetchall():
                    checked_jobs += 1
                    loc_val = (row.get("location") or "").strip() or "Unspecified"
                    if area and area not in loc_val.lower():
                        continue
                    title_val = (row.get("job_title") or "").strip()
                    kw_val = (row.get("search_keyword") or "").strip()
                    haystack = f"{title_val} {kw_val} {cat_label}"
                    if not _matches_role_phrase(role_title, haystack):
                        continue
                    pdate = row.get("posted_date")
                    date_obj = (
                        pdate.date()
                        if isinstance(pdate, datetime.datetime)
                        else (pdate if isinstance(pdate, datetime.date) else datetime.date.min)
                    )
                    matched_jobs.append({
                        "job_id": str(row.get("job_id") or "").strip(),
                        "job_title": title_val or "Untitled Role",
                        "company_name": (row.get("company_name") or "").strip() or "Unknown Company",
                        "location": loc_val,
                        "category_label": cat_label,
                        "job_url": (row.get("job_url") or "").strip(),
                        "posted_text": (row.get("posted_text") or "").strip(),
                        "_date": date_obj,
                    })

    # Prefer newest matched opportunities first when inserting alerts
    matched_jobs.sort(key=lambda j: (j["_date"], j["job_id"]), reverse=True)

    new_count = 0
    now = datetime.datetime.now()
    next_run = now + datetime.timedelta(minutes=interval) if is_active else None

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            for job in matched_jobs:
                if not job["job_id"]:
                    continue
                area_note = f" in {job['location']}" if job["location"] else ""
                msg = (
                    f"Opportunity found on LinkedIn: {job['job_title']} at "
                    f"{job['company_name']}{area_note} (matches '{role_title}')."
                )[:490]
                inserted = cursor.execute(
                    """
                    INSERT IGNORE INTO agent_notifications (
                        user_id, rule_id, job_id, job_title, company_name,
                        location, category_label, job_url, posted_text, message
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        user_id,
                        rule_id,
                        job["job_id"],
                        job["job_title"][:250],
                        job["company_name"][:250],
                        job["location"][:250],
                        job["category_label"][:95],
                        job["job_url"],
                        job["posted_text"][:95],
                        msg,
                    ),
                )
                if inserted > 0:
                    new_count += 1

            cursor.execute(
                """
                UPDATE agent_rules
                SET last_run_at = %s,
                    next_run_at = %s,
                    last_found_count = %s
                WHERE rule_id = %s
                """,
                (now, next_run, new_count, rule_id),
            )

    return {
        "rule_id": rule_id,
        "role_title": role_title,
        "area": rule.get("area") or "Any area",
        "checked_jobs": checked_jobs,
        "matched_total": len(matched_jobs),
        "new_notifications": new_count,
        "last_run_at": now.isoformat(timespec="seconds"),
        "next_run_at": next_run.isoformat(timespec="seconds") if next_run else None,
    }


def get_agent_notifications(
    user_id: int,
    unread_only: bool = False,
    limit: int = 100,
) -> dict:
    safe_limit = min(200, max(1, int(limit or 100)))
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS cnt FROM agent_notifications WHERE user_id = %s AND is_read = FALSE",
                (user_id,),
            )
            unread_count = int(cursor.fetchone()["cnt"])

            where_sql = "WHERE user_id = %s" + (" AND is_read = FALSE" if unread_only else "")
            cursor.execute(
                f"""
                SELECT * FROM agent_notifications
                {where_sql}
                ORDER BY is_read ASC, created_at DESC, notification_id DESC
                LIMIT %s
                """,
                (user_id, safe_limit),
            )
            items = [_format_agent_notification(r) for r in cursor.fetchall()]

    return {
        "unread_count": unread_count,
        "items": items,
    }


def mark_agent_notification_read(user_id: int, notification_id: int) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                """
                UPDATE agent_notifications
                SET is_read = TRUE
                WHERE user_id = %s AND notification_id = %s
                LIMIT 1
                """,
                (user_id, notification_id),
            )
            return affected > 0


def mark_all_agent_notifications_read(user_id: int) -> int:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            return int(
                cursor.execute(
                    "UPDATE agent_notifications SET is_read = TRUE WHERE user_id = %s AND is_read = FALSE",
                    (user_id,),
                )
            )


def clear_agent_notifications(user_id: int) -> int:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            return int(
                cursor.execute(
                    "DELETE FROM agent_notifications WHERE user_id = %s",
                    (user_id,),
                )
            )


def _format_agent_user_job(row: dict) -> dict:
    pdate = row.get("posted_date")
    if isinstance(pdate, (datetime.date, datetime.datetime)):
        posted_date = pdate.strftime("%Y-%m-%d")
    else:
        posted_date = str(pdate) if pdate else ""
    return {
        "user_id": int(row["user_id"]),
        "job_id": str(row.get("job_id") or ""),
        "rule_id": int(row["rule_id"]) if row.get("rule_id") is not None else None,
        "job_title": row.get("job_title") or "",
        "search_keyword": row.get("search_keyword") or "",
        "company_name": row.get("company_name") or "",
        "company_url": row.get("company_url") or "",
        "company_logo": row.get("company_logo") or "",
        "location": row.get("location") or "",
        "posted_date": posted_date,
        "posted_text": row.get("posted_text") or posted_date or "—",
        "job_url": row.get("job_url") or "",
        "found_at": _iso_str(row.get("found_at")),
        "updated_at": _iso_str(row.get("updated_at")),
    }


def save_agent_user_jobs_and_alerts(
    user_id: int,
    role_title: str,
    jobs: list[dict],
    area: str = "",
    rule_id: Optional[int] = None,
    interval_minutes: Optional[int] = None,
    is_active: bool = True,
) -> dict:
    """
    Persist live-scraped LinkedIn jobs privately for user_id in job360.agent_user_jobs
    and create deduplicated alerts in job360.agent_notifications for newly found jobs.
    """
    new_saved = 0
    updated_saved = 0
    new_notifications = 0
    now = datetime.datetime.now()
    next_run = (
        now + datetime.timedelta(minutes=max(1, int(interval_minutes)))
        if (rule_id is not None and interval_minutes is not None and is_active)
        else None
    )

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            for job in jobs:
                job_id = str(job.get("job_id") or "").strip()
                if not job_id:
                    continue
                job_title = (job.get("job_title") or "Untitled Role").strip()[:250]
                keyword = (job.get("search_keyword") or role_title).strip()[:175]
                company_name = (job.get("company_name") or "Unknown Company").strip()[:250]
                company_url = (job.get("company_url") or "").strip()
                company_logo = (job.get("company_logo") or "").strip()
                location = (job.get("location") or area or "Unspecified").strip()[:250]
                posted_sql = to_sql_date(job.get("posted_date"))
                posted_text = (job.get("posted_text") or "").strip()[:95]
                job_url = (job.get("job_url") or "").strip()

                cursor.execute(
                    "SELECT 1 FROM agent_user_jobs WHERE user_id = %s AND job_id = %s LIMIT 1",
                    (user_id, job_id),
                )
                existed = cursor.fetchone() is not None

                cursor.execute(
                    """
                    INSERT INTO agent_user_jobs (
                        user_id, job_id, rule_id, job_title, search_keyword,
                        company_name, company_url, company_logo, location,
                        posted_date, posted_text, job_url
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        rule_id = VALUES(rule_id),
                        job_title = VALUES(job_title),
                        search_keyword = VALUES(search_keyword),
                        company_name = VALUES(company_name),
                        company_url = VALUES(company_url),
                        company_logo = VALUES(company_logo),
                        location = VALUES(location),
                        posted_date = COALESCE(VALUES(posted_date), posted_date),
                        posted_text = CASE WHEN VALUES(posted_text) <> '' THEN VALUES(posted_text) ELSE posted_text END,
                        job_url = CASE WHEN VALUES(job_url) <> '' THEN VALUES(job_url) ELSE job_url END
                    """,
                    (
                        user_id,
                        job_id,
                        rule_id,
                        job_title,
                        keyword,
                        company_name,
                        company_url,
                        company_logo,
                        location,
                        posted_sql,
                        posted_text,
                        job_url,
                    ),
                )

                if existed:
                    updated_saved += 1
                else:
                    new_saved += 1

                msg = (
                    f"Live LinkedIn opportunity found: {job_title} at {company_name} "
                    f"in {location} (search: '{keyword}')."
                )[:490]
                inserted_alert = cursor.execute(
                    """
                    INSERT IGNORE INTO agent_notifications (
                        user_id, rule_id, job_id, job_title, company_name,
                        location, category_label, job_url, posted_text, message
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        user_id,
                        rule_id,
                        job_id,
                        job_title,
                        company_name,
                        location,
                        "LinkedIn Live",
                        job_url,
                        posted_text,
                        msg,
                    ),
                )
                if inserted_alert > 0:
                    new_notifications += 1

            if rule_id is not None:
                cursor.execute(
                    """
                    UPDATE agent_rules
                    SET last_run_at = %s,
                        next_run_at = %s,
                        last_found_count = %s
                    WHERE user_id = %s AND rule_id = %s
                    LIMIT 1
                    """,
                    (now, next_run, new_saved, user_id, rule_id),
                )

    return {
        "extracted": len(jobs),
        "new_saved": new_saved,
        "updated_saved": updated_saved,
        "new_notifications": new_notifications,
        "last_run_at": now.isoformat(timespec="seconds"),
        "next_run_at": next_run.isoformat(timespec="seconds") if next_run else None,
    }


def get_agent_user_jobs(
    user_id: int,
    q: str = "",
    keyword: str = "all",
    location: str = "all",
    experience: str = "all",
    days: int = 0,
    company: str = "",
    remote_only: bool = False,
    sort: str = "openings",
    page: int = 1,
    page_size: int = 20,
    limit: Optional[int] = None,
) -> dict:
    """
    Query and filter a user's private live-scraped LinkedIn jobs (job360.agent_user_jobs)
    with facets, company opening counts/status, sorting, and pagination.
    """
    search_text = (q or "").strip().lower()
    clean_kw = (keyword or "all").strip() or "all"
    clean_loc = (location or "all").strip() or "all"
    clean_exp = (experience or "all").strip().lower()
    if clean_exp not in _SENIORITY_FILTER_LABELS:
        clean_exp = "all"
    company_filter = (company or "").strip().lower()

    try:
        days_window = int(days or 0)
    except (TypeError, ValueError):
        days_window = 0
    if days_window not in {0, 1, 7, 30, 90, 180}:
        days_window = 0

    sort_by = (sort or "openings").strip().lower()
    if sort_by not in {"openings", "found", "newest", "oldest", "title", "company"}:
        sort_by = "openings"

    try:
        page_num = max(1, int(page or 1))
    except (TypeError, ValueError):
        page_num = 1

    try:
        size = min(50, max(5, int(limit or page_size or 20)))
    except (TypeError, ValueError):
        size = 20

    today = datetime.date.today()
    filter_cutoff = today - datetime.timedelta(days=days_window) if days_window > 0 else None

    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM agent_user_jobs
                WHERE user_id = %s
                ORDER BY found_at DESC, posted_date DESC
                """,
                (user_id,),
            )
            raw_rows = cursor.fetchall()

    total_saved = len(raw_rows)
    keyword_counts: dict[str, int] = {}
    location_counts: dict[str, int] = {}
    company_opening_counts: dict[str, int] = {}
    remote_total = 0

    for row in raw_rows:
        kw_val = (row.get("search_keyword") or "").strip()
        loc_val = (row.get("location") or "").strip() or "Unspecified"
        title_val = (row.get("job_title") or "").strip()
        co_key = (row.get("company_name") or "").strip().lower()
        if kw_val:
            keyword_counts[kw_val] = keyword_counts.get(kw_val, 0) + 1
        location_counts[loc_val] = location_counts.get(loc_val, 0) + 1
        if co_key:
            company_opening_counts[co_key] = company_opening_counts.get(co_key, 0) + 1
        if re.search(r"\b(remote|wfh|work from home)\b", f"{title_val} {loc_val}", re.I):
            remote_total += 1

    matched = []
    for row in raw_rows:
        item = _format_agent_user_job(row)
        loc_val = item["location"] or "Unspecified"
        kw_val = item["search_keyword"]
        title_val = item["job_title"]
        co_val = item["company_name"]

        if clean_kw != "all" and kw_val != clean_kw:
            continue
        if clean_loc != "all" and loc_val != clean_loc:
            continue
        if company_filter and company_filter not in co_val.lower():
            continue

        is_remote = bool(re.search(r"\b(remote|wfh|work from home)\b", f"{title_val} {loc_val}", re.I))
        if remote_only and not is_remote:
            continue

        full_sen = _classify_seniority(title_val)
        exp_key, exp_short = _SENIORITY_SHORT_LABELS.get(full_sen, ("mid", "Mid-Level"))
        if clean_exp != "all" and exp_key != clean_exp:
            continue

        pdate = row.get("posted_date")
        date_obj = (
            pdate.date()
            if isinstance(pdate, datetime.datetime)
            else (pdate if isinstance(pdate, datetime.date) else None)
        )
        if filter_cutoff is not None and (date_obj is None or date_obj < filter_cutoff):
            continue

        if search_text:
            haystack = f"{title_val} {co_val} {loc_val} {kw_val}".lower()
            if not all(tok in haystack for tok in search_text.split()):
                continue

        openings = company_opening_counts.get(co_val.lower(), 1)
        status = "Hiring Fast" if openings >= 5 else ("Active" if openings >= 2 else "Hiring")

        item.update({
            "location": loc_val,
            "experience_key": exp_key,
            "experience_label": exp_short,
            "is_remote": is_remote,
            "company_openings": openings,
            "company_status": status,
            "title_terms": _extract_title_terms(title_val),
            "_sort_date": date_obj or datetime.date.min,
        })
        matched.append(item)

    if sort_by == "found":
        matched.sort(key=lambda r: (r["found_at"] or "", r["job_id"]), reverse=True)
    elif sort_by == "newest":
        matched.sort(key=lambda r: (r["_sort_date"], r["job_id"]), reverse=True)
    elif sort_by == "oldest":
        matched.sort(
            key=lambda r: (
                r["_sort_date"] if r["_sort_date"] != datetime.date.min else datetime.date.max,
                r["job_id"],
            )
        )
    elif sort_by == "title":
        matched.sort(key=lambda r: (r["job_title"].lower(), r["company_name"].lower()))
    elif sort_by == "company":
        matched.sort(key=lambda r: (r["company_name"].lower(), r["job_title"].lower()))
    else:
        matched.sort(
            key=lambda r: (
                -r["company_openings"],
                r["company_name"].lower(),
                -r["_sort_date"].toordinal(),
                r["job_id"],
            )
        )

    total_matches = len(matched)
    total_pages = max(1, (total_matches + size - 1) // size)
    if page_num > total_pages:
        page_num = total_pages
    start_idx = (page_num - 1) * size
    page_items = []
    for entry in matched[start_idx:start_idx + size]:
        clean = dict(entry)
        clean.pop("_sort_date", None)
        page_items.append(clean)

    keyword_facets = [
        {"name": name, "count": cnt}
        for name, cnt in sorted(keyword_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ]
    location_facets = [
        {"name": name, "count": cnt}
        for name, cnt in sorted(location_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ]

    return {
        "total_saved": total_saved,
        "total_matches": total_matches,
        "page": page_num,
        "page_size": size,
        "total_pages": total_pages,
        "remote_mentions_total": remote_total,
        "items": page_items,
        "keywords": keyword_facets,
        "filters": {
            "q": (q or "").strip(),
            "keyword": clean_kw,
            "location": clean_loc,
            "experience": clean_exp,
            "days": days_window,
            "company": (company or "").strip(),
            "remote_only": bool(remote_only),
            "sort": sort_by,
        },
        "facets": {
            "keywords": keyword_facets,
            "locations": location_facets,
        },
    }


def delete_agent_user_job(user_id: int, job_id: str) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                "DELETE FROM agent_user_jobs WHERE user_id = %s AND job_id = %s LIMIT 1",
                (user_id, str(job_id).strip()),
            )
            return affected > 0


# ==========================================
# 11. USER ACCESS CONTROL, ACTIVITY & ADMIN ALERTS
# ==========================================

def check_email_blocked(email: str) -> Optional[dict]:
    clean = (email or "").strip().lower()
    if not clean:
        return None
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT email, reason, blocked_at FROM blocked_emails WHERE LOWER(email) = %s LIMIT 1",
                (clean,),
            )
            return cursor.fetchone()


def get_user_access_state(user_id: int) -> dict:
    """
    Verify live account status in job360 DB: exists, not suspended, email not blocked.
    Returns {'allowed': bool, 'reason': str, 'code': str}.
    """
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT u.user_id, u.email,
                       COALESCE(s.is_suspended, FALSE) AS is_suspended,
                       COALESCE(s.suspend_reason, '') AS suspend_reason,
                       b.reason AS block_reason
                FROM users u
                LEFT JOIN user_status s ON s.user_id = u.user_id
                LEFT JOIN blocked_emails b ON LOWER(b.email) COLLATE utf8mb4_unicode_ci = LOWER(u.email) COLLATE utf8mb4_unicode_ci
                WHERE u.user_id = %s
                LIMIT 1
                """,
                (user_id,),
            )
            row = cursor.fetchone()
    if not row:
        return {"allowed": False, "code": "deleted", "reason": "Account no longer exists."}
    if row.get("block_reason") is not None:
        detail = f" Reason: {row['block_reason']}" if row.get("block_reason") else ""
        return {
            "allowed": False,
            "code": "blocked",
            "reason": f"Your email address has been blocked by the administrator.{detail}",
        }
    if bool(row.get("is_suspended")):
        detail = f" Reason: {row['suspend_reason']}" if row.get("suspend_reason") else ""
        return {
            "allowed": False,
            "code": "suspended",
            "reason": f"Your account has been suspended by the administrator.{detail}",
        }
    return {"allowed": True, "code": "ok", "reason": ""}


def record_user_activity(user_id: int, action: str, page_path: str = "") -> None:
    clean_action = (action or "").strip()[:115]
    if not clean_action:
        return
    clean_path = (page_path or "").strip()[:250]
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO user_activity_logs (user_id, action, page_path)
                VALUES (%s, %s, %s)
                """,
                (user_id, clean_action, clean_path),
            )


def record_user_login(user_id: int) -> None:
    now = datetime.datetime.now()
    today = now.date()
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO user_sessions (user_id, total_seconds, today_seconds, today_date, last_page, last_seen_at, login_count, last_login_at)
                VALUES (%s, 0, 0, %s, '/dashboard', %s, 1, %s)
                ON DUPLICATE KEY UPDATE
                    login_count = login_count + 1,
                    last_login_at = VALUES(last_login_at),
                    last_seen_at = VALUES(last_seen_at)
                """,
                (user_id, today, now, now),
            )
            cursor.execute(
                "INSERT INTO user_activity_logs (user_id, action, page_path) VALUES (%s, 'Signed in', '/login')",
                (user_id,),
            )


def record_user_heartbeat(user_id: int, page_path: str = "", add_seconds: int = 0, log_visit: bool = False) -> None:
    now = datetime.datetime.now()
    today = now.date()
    safe_sec = max(0, min(120, int(add_seconds or 0)))
    clean_page = (page_path or "").strip()[:250]
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT today_date, today_seconds FROM user_sessions WHERE user_id = %s LIMIT 1",
                (user_id,),
            )
            existing = cursor.fetchone()
            if not existing:
                cursor.execute(
                    """
                    INSERT INTO user_sessions (user_id, total_seconds, today_seconds, today_date, last_page, last_seen_at, login_count)
                    VALUES (%s, %s, %s, %s, %s, %s, 0)
                    """,
                    (user_id, safe_sec, safe_sec, today, clean_page, now),
                )
            else:
                prev_date = existing.get("today_date")
                new_today = (int(existing.get("today_seconds") or 0) + safe_sec) if prev_date == today else safe_sec
                cursor.execute(
                    """
                    UPDATE user_sessions
                    SET total_seconds = total_seconds + %s,
                        today_seconds = %s,
                        today_date = %s,
                        last_page = CASE WHEN %s <> '' THEN %s ELSE last_page END,
                        last_seen_at = %s
                    WHERE user_id = %s
                    """,
                    (safe_sec, new_today, today, clean_page, clean_page, now, user_id),
                )
            if log_visit and clean_page:
                cursor.execute(
                    """
                    INSERT INTO user_activity_logs (user_id, action, page_path)
                    VALUES (%s, %s, %s)
                    """,
                    (user_id, f"Opened {clean_page}"[:115], clean_page),
                )


def get_user_admin_notifications(user_id: int, limit: int = 30) -> dict:
    safe_limit = min(100, max(1, int(limit or 30)))
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) AS cnt FROM admin_notifications WHERE user_id = %s AND is_read = FALSE",
                (user_id,),
            )
            unread_count = int(cursor.fetchone()["cnt"])
            cursor.execute(
                """
                SELECT notif_id, title, message, severity, is_read, created_at
                FROM admin_notifications
                WHERE user_id = %s
                ORDER BY is_read ASC, created_at DESC, notif_id DESC
                LIMIT %s
                """,
                (user_id, safe_limit),
            )
            rows = cursor.fetchall()
    return {
        "unread_count": unread_count,
        "items": [
            {
                "notif_id": int(r["notif_id"]),
                "title": r.get("title") or "",
                "message": r.get("message") or "",
                "severity": r.get("severity") or "info",
                "is_read": bool(r.get("is_read")),
                "created_at": _iso_str(r.get("created_at")),
            }
            for r in rows
        ],
    }


def mark_admin_notification_read(user_id: int, notif_id: int) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                "UPDATE admin_notifications SET is_read = TRUE WHERE user_id = %s AND notif_id = %s LIMIT 1",
                (user_id, notif_id),
            )
            return affected > 0


def mark_all_admin_notifications_read(user_id: int) -> int:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            return int(
                cursor.execute(
                    "UPDATE admin_notifications SET is_read = TRUE WHERE user_id = %s AND is_read = FALSE",
                    (user_id,),
                )
            )


# ==========================================
# 11. CAREER ROADMAPS (Ollama Personalized)
# ==========================================

def _format_career_roadmap(row: dict) -> dict:
    data = _parse_json_field(row.get("roadmap_json")) or {}
    if not isinstance(data, dict):
        data = {}
    steps = data.get("steps") if isinstance(data.get("steps"), list) else []
    total_steps = len(steps)
    completed_steps = sum(1 for s in steps if isinstance(s, dict) and s.get("done"))
    return {
        "roadmap_id": row["roadmap_id"],
        "user_id": row["user_id"],
        "target_role": row.get("target_role") or data.get("target_role") or "",
        "summary": data.get("summary") or "",
        "estimated_duration": data.get("estimated_duration") or "",
        "experience_level": data.get("experience_level") or "auto",
        "known_skills": data.get("known_skills") if isinstance(data.get("known_skills"), list) else [],
        "priority_gaps": data.get("priority_gaps") if isinstance(data.get("priority_gaps"), list) else [],
        "steps": steps,
        "completed_steps": completed_steps,
        "total_steps": total_steps,
        "progress_pct": round((completed_steps / total_steps) * 100) if total_steps else 0,
        "created_at": _iso_str(row.get("created_at")),
        "updated_at": _iso_str(row.get("updated_at")),
    }


def save_career_roadmap(user_id: int, target_role: str, roadmap_data: dict) -> dict:
    steps = roadmap_data.get("steps") if isinstance(roadmap_data.get("steps"), list) else []
    total_steps = len(steps)
    completed_steps = sum(1 for s in steps if isinstance(s, dict) and s.get("done"))
    payload = json.dumps(roadmap_data, ensure_ascii=False)
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO career_roadmaps
                    (user_id, target_role, roadmap_json, completed_steps, total_steps)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (user_id, target_role.strip()[:180], payload, completed_steps, total_steps),
            )
            roadmap_id = cursor.lastrowid
            cursor.execute(
                "SELECT * FROM career_roadmaps WHERE roadmap_id = %s AND user_id = %s LIMIT 1",
                (roadmap_id, user_id),
            )
            row = cursor.fetchone()
    return _format_career_roadmap(row)


def get_career_roadmaps(user_id: int, limit: int = 12) -> list[dict]:
    safe_limit = max(1, min(int(limit or 12), 50))
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM career_roadmaps
                WHERE user_id = %s
                ORDER BY updated_at DESC, roadmap_id DESC
                LIMIT %s
                """,
                (user_id, safe_limit),
            )
            rows = cursor.fetchall()
    return [_format_career_roadmap(r) for r in rows]


def get_career_roadmap(user_id: int, roadmap_id: int) -> Optional[dict]:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM career_roadmaps WHERE roadmap_id = %s AND user_id = %s LIMIT 1",
                (roadmap_id, user_id),
            )
            row = cursor.fetchone()
    return _format_career_roadmap(row) if row else None


def update_career_roadmap_progress(user_id: int, roadmap_id: int, roadmap_data: dict) -> Optional[dict]:
    steps = roadmap_data.get("steps") if isinstance(roadmap_data.get("steps"), list) else []
    total_steps = len(steps)
    completed_steps = sum(1 for s in steps if isinstance(s, dict) and s.get("done"))
    payload = json.dumps(roadmap_data, ensure_ascii=False)
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                UPDATE career_roadmaps
                SET roadmap_json = %s,
                    completed_steps = %s,
                    total_steps = %s
                WHERE roadmap_id = %s AND user_id = %s
                LIMIT 1
                """,
                (payload, completed_steps, total_steps, roadmap_id, user_id),
            )
            cursor.execute(
                "SELECT * FROM career_roadmaps WHERE roadmap_id = %s AND user_id = %s LIMIT 1",
                (roadmap_id, user_id),
            )
            row = cursor.fetchone()
    return _format_career_roadmap(row) if row else None


def delete_career_roadmap(user_id: int, roadmap_id: int) -> bool:
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            affected = cursor.execute(
                "DELETE FROM career_roadmaps WHERE roadmap_id = %s AND user_id = %s LIMIT 1",
                (roadmap_id, user_id),
            )
            return affected > 0
