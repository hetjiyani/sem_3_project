from database.connection import ensure_database_exists, get_db_connection

# ==========================================
# CATEGORY -> MYSQL TABLE ALLOWLIST
# ==========================================

CATEGORY_TO_TABLE = {
    "AI / ML": "ai_ml",
    "Software Development": "software_development",
    "Data": "data",
    "Web Development": "web_development",
    "Backend Development": "backend_development",
    "Frontend Development": "frontend_development",
    "Mobile Development": "mobile_development",
    "Cloud / DevOps": "cloud_devops",
    "Cybersecurity": "cybersecurity",
    "Database": "database_jobs",
    "Testing / QA": "testing_qa",
    "Research": "research",
    "Product": "product",
    "UI / UX Design": "ui_ux_design",
    "Embedded Systems": "embedded_systems",
    "Blockchain": "blockchain",
    "IT / Support": "it_support",
}

ALL_JOB_TABLES = list(CATEGORY_TO_TABLE.values())

# Exact normalized stem -> table mapping for linkedin_json/*.json imports
_STEM_TO_TABLE = {
    "ai_ml": "ai_ml",
    "software_development": "software_development",
    "data": "data",
    "web_development": "web_development",
    "backend_development": "backend_development",
    "frontend_development": "frontend_development",
    "mobile_development": "mobile_development",
    "cloud_devops": "cloud_devops",
    "cybersecurity": "cybersecurity",
    "database": "database_jobs",
    "database_jobs": "database_jobs",
    "testing_qa": "testing_qa",
    "research": "research",
    "product": "product",
    "ui_ux_design": "ui_ux_design",
    "embedded_systems": "embedded_systems",
    "blockchain": "blockchain",
    "it_support": "it_support",
}


def resolve_table_name(category_or_filename: str) -> str:
    """Resolve a category label, JSON filename/stem, or table name to a valid table."""
    if category_or_filename in CATEGORY_TO_TABLE:
        return CATEGORY_TO_TABLE[category_or_filename]
    if category_or_filename in ALL_JOB_TABLES:
        return category_or_filename

    import re

    stem = category_or_filename
    if stem.lower().endswith(".json"):
        stem = stem[:-5]
    normalized = re.sub(r"[^a-zA-Z0-9]+", "_", stem).strip("_").lower()
    if normalized in _STEM_TO_TABLE:
        return _STEM_TO_TABLE[normalized]
    raise ValueError(f"Unknown job category or table: {category_or_filename}")


# ==========================================
# EXACT MYSQL DDL (locations + 17 tables)
# ==========================================

LOCATIONS_DDL = """
CREATE TABLE IF NOT EXISTS locations (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    location VARCHAR(255) UNIQUE NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
"""


def _job_table_ddl(table_name: str) -> str:
    return f"""
CREATE TABLE IF NOT EXISTS `{table_name}` (
    job_id VARCHAR(50) PRIMARY KEY,
    job_title VARCHAR(255),
    search_keyword VARCHAR(255),
    company_name VARCHAR(255),
    company_url TEXT,
    location_id INT,
    posted_date DATE,
    posted_text VARCHAR(100),
    job_url TEXT,
    company_logo TEXT,
    FOREIGN KEY (location_id) REFERENCES locations(location_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
"""


def init_jobs_db():
    """Ensure linkedin_jobs database, locations, and all 17 job category tables exist."""
    ensure_database_exists()
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(LOCATIONS_DDL)
            for table in ALL_JOB_TABLES:
                cursor.execute(_job_table_ddl(table))
