import os
from contextlib import contextmanager

import pymysql
from pymysql.cursors import DictCursor

# ==========================================
# XAMPP MYSQL CONFIGURATION
# Override any value with environment variables
# ==========================================

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "job360")
JOBS_DB_NAME = os.getenv("JOBS_DB_NAME", "linkedin_jobs")


def get_raw_connection(include_db: bool = True, db_name: str | None = None):
    """Create and return a PyMySQL connection using XAMPP defaults."""
    kwargs = {
        "host": DB_HOST,
        "port": DB_PORT,
        "user": DB_USER,
        "password": DB_PASSWORD,
        "charset": "utf8mb4",
        "cursorclass": DictCursor,
        "autocommit": False,
        "connect_timeout": 5,
    }
    if include_db:
        kwargs["database"] = db_name or DB_NAME
    return pymysql.connect(**kwargs)


@contextmanager
def get_db_connection(include_db: bool = True, db_name: str | None = None):
    """Context manager that commits on success, rolls back on error, and closes."""
    conn = get_raw_connection(include_db=include_db, db_name=db_name)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@contextmanager
def get_jobs_db_connection():
    """Context manager connected to the scraped linkedin_jobs MySQL database."""
    with get_db_connection(include_db=True, db_name=JOBS_DB_NAME) as conn:
        yield conn


def ensure_database_exists():
    """Create the database if it does not exist yet."""
    with get_db_connection(include_db=False) as conn:
        with conn.cursor() as cursor:
            safe_name = DB_NAME.replace("`", "")
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{safe_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
