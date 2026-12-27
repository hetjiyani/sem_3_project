import os
from contextlib import contextmanager

import pymysql
from pymysql.cursors import DictCursor

# ==========================================
# XAMPP MYSQL CONFIGURATION (linkedin_jobs)
# Override any value with environment variables
# ==========================================

DB_HOST = os.getenv("JOBS_DB_HOST", os.getenv("DB_HOST", "127.0.0.1"))
DB_PORT = int(os.getenv("JOBS_DB_PORT", os.getenv("DB_PORT", "3306")))
DB_USER = os.getenv("JOBS_DB_USER", os.getenv("DB_USER", "root"))
DB_PASSWORD = os.getenv("JOBS_DB_PASSWORD", os.getenv("DB_PASSWORD", ""))
DB_NAME = os.getenv("JOBS_DB_NAME", "linkedin_jobs")


def get_raw_connection(include_db: bool = True):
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
        kwargs["database"] = DB_NAME
    return pymysql.connect(**kwargs)


@contextmanager
def get_db_connection(include_db: bool = True):
    """Context manager that commits on success, rolls back on error, and closes."""
    conn = get_raw_connection(include_db=include_db)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def ensure_database_exists():
    with get_db_connection(include_db=False) as conn:
        with conn.cursor() as cursor:
            safe_name = DB_NAME.replace("`", "")
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{safe_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
