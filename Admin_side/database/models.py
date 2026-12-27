import os

from database.connection import ensure_database_exists, get_db_connection

DEFAULT_ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@job360.local")
DEFAULT_ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

ADMIN_TABLES = [
    """
    CREATE TABLE IF NOT EXISTS blocked_emails (
        email VARCHAR(255) PRIMARY KEY,
        reason VARCHAR(500) DEFAULT '',
        blocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS user_status (
        user_id INT PRIMARY KEY,
        is_suspended BOOLEAN DEFAULT FALSE,
        suspend_reason VARCHAR(500) DEFAULT '',
        suspended_at DATETIME NULL,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        CONSTRAINT fk_user_status_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS user_sessions (
        user_id INT PRIMARY KEY,
        total_seconds BIGINT DEFAULT 0,
        today_seconds INT DEFAULT 0,
        today_date DATE NULL,
        last_page VARCHAR(255) DEFAULT '',
        last_seen_at DATETIME NULL,
        login_count INT DEFAULT 0,
        last_login_at DATETIME NULL,
        CONSTRAINT fk_user_sessions_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS user_activity_logs (
        activity_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        action VARCHAR(120) NOT NULL,
        page_path VARCHAR(255) DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_user_activity_user_time (user_id, created_at),
        CONSTRAINT fk_user_activity_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS admin_notifications (
        notif_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        title VARCHAR(180) NOT NULL,
        message VARCHAR(1000) NOT NULL,
        severity VARCHAR(20) DEFAULT 'info',
        is_read BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_admin_notif_user_time (user_id, is_read, created_at),
        CONSTRAINT fk_admin_notif_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS admin_accounts (
        admin_id INT AUTO_INCREMENT PRIMARY KEY,
        email VARCHAR(255) NOT NULL UNIQUE,
        password VARCHAR(255) NOT NULL,
        full_name VARCHAR(120) DEFAULT 'Administrator',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
]


def init_admin_db():
    ensure_database_exists()
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            existing = {list(r.values())[0] for r in cursor.fetchall()}
            if "users" not in existing:
                return  # production_side creates core tables first
            for stmt in ADMIN_TABLES:
                cursor.execute(stmt)
            cursor.execute("SELECT COUNT(*) AS cnt FROM admin_accounts")
            if int(cursor.fetchone()["cnt"]) == 0:
                cursor.execute(
                    "INSERT INTO admin_accounts (email, password, full_name) VALUES (%s, %s, %s)",
                    (DEFAULT_ADMIN_EMAIL.strip().lower(), DEFAULT_ADMIN_PASSWORD, "Job360 Admin"),
                )
