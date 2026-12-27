from database.connection import ensure_database_exists, get_db_connection

# ==========================================
# EXACT XAMPP MYSQL SCHEMA (7 TABLES)
# ==========================================

TABLE_STATEMENTS = [
    # 1. users — Login Credentials
    """
    CREATE TABLE IF NOT EXISTS users (
        user_id INT AUTO_INCREMENT PRIMARY KEY,
        email VARCHAR(255) NOT NULL UNIQUE,
        password VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 2. profiles — Personal Information
    """
    CREATE TABLE IF NOT EXISTS profiles (
        user_id INT PRIMARY KEY,
        full_name VARCHAR(120) DEFAULT '',
        email VARCHAR(255) NOT NULL,
        phone_number VARCHAR(30) DEFAULT '',
        location VARCHAR(150) DEFAULT '',
        professional_headline VARCHAR(200) DEFAULT '',
        about_me TEXT,
        profile_image_path VARCHAR(500) DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        CONSTRAINT fk_profiles_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 3. education
    """
    CREATE TABLE IF NOT EXISTS education (
        user_id INT NOT NULL,
        edu_school VARCHAR(200) NOT NULL,
        edu_degree VARCHAR(120) NOT NULL,
        edu_field_of_study VARCHAR(150) DEFAULT '',
        edu_start_date DATE NOT NULL,
        edu_end_date DATE NULL,
        edu_grade VARCHAR(50) DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_education_user_id (user_id),
        CONSTRAINT fk_education_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 4. experience
    """
    CREATE TABLE IF NOT EXISTS experience (
        user_id INT NOT NULL,
        exp_job_title VARCHAR(150) NOT NULL,
        exp_organization VARCHAR(200) NOT NULL,
        exp_location VARCHAR(150) DEFAULT '',
        exp_start_date DATE NOT NULL,
        exp_end_date DATE NULL,
        exp_is_current BOOLEAN DEFAULT FALSE,
        exp_description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_experience_user_id (user_id),
        CONSTRAINT fk_experience_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 5. skills
    """
    CREATE TABLE IF NOT EXISTS skills (
        user_id INT NOT NULL,
        skill_name VARCHAR(100) NOT NULL,
        skill_level VARCHAR(30) DEFAULT 'Intermediate',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_skills_user_id (user_id),
        CONSTRAINT fk_skills_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 6. languages
    """
    CREATE TABLE IF NOT EXISTS languages (
        user_id INT NOT NULL,
        language_name VARCHAR(80) NOT NULL,
        language_proficiency VARCHAR(40) DEFAULT 'Professional Working',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_languages_user_id (user_id),
        CONSTRAINT fk_languages_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 7. resumes (1-to-1 with users via unique user_id)
    """
    CREATE TABLE IF NOT EXISTS resumes (
        user_id INT PRIMARY KEY,
        resume_image_path VARCHAR(500) NOT NULL,
        resume_file_name VARCHAR(255) NOT NULL,
        resume_mime_type VARCHAR(50) NOT NULL,
        resume_uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        resume_extracted_data JSON NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        CONSTRAINT fk_resumes_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 8. agent_rules — AI Job Alert Watch Rules & Time Triggers
    """
    CREATE TABLE IF NOT EXISTS agent_rules (
        rule_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        role_title VARCHAR(180) NOT NULL,
        area VARCHAR(180) DEFAULT '',
        category VARCHAR(64) DEFAULT 'all',
        interval_minutes INT NOT NULL DEFAULT 60,
        is_active BOOLEAN DEFAULT TRUE,
        last_run_at DATETIME NULL,
        next_run_at DATETIME NULL,
        last_found_count INT DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        INDEX idx_agent_rules_user_id (user_id),
        INDEX idx_agent_rules_due (is_active, next_run_at),
        CONSTRAINT fk_agent_rules_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 9. agent_notifications — Real LinkedIn Job Alerts Found by AI Agent
    """
    CREATE TABLE IF NOT EXISTS agent_notifications (
        notification_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        rule_id INT NULL,
        job_id VARCHAR(50) NOT NULL,
        job_title VARCHAR(255) NOT NULL,
        company_name VARCHAR(255) DEFAULT '',
        location VARCHAR(255) DEFAULT '',
        category_label VARCHAR(100) DEFAULT '',
        job_url TEXT,
        posted_text VARCHAR(100) DEFAULT '',
        message VARCHAR(500) NOT NULL,
        is_read BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE KEY uq_agent_user_job (user_id, job_id),
        INDEX idx_agent_notif_user_read (user_id, is_read, created_at),
        CONSTRAINT fk_agent_notif_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE,
        CONSTRAINT fk_agent_notif_rule_id
            FOREIGN KEY (rule_id) REFERENCES agent_rules(rule_id)
            ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 10. agent_user_jobs — Private Live-Scraped LinkedIn Jobs Stored Per User
    """
    CREATE TABLE IF NOT EXISTS agent_user_jobs (
        user_id INT NOT NULL,
        job_id VARCHAR(50) NOT NULL,
        rule_id INT NULL,
        job_title VARCHAR(255) NOT NULL,
        search_keyword VARCHAR(180) NOT NULL,
        company_name VARCHAR(255) DEFAULT '',
        company_url TEXT,
        company_logo TEXT,
        location VARCHAR(255) DEFAULT '',
        posted_date DATE NULL,
        posted_text VARCHAR(100) DEFAULT '',
        job_url TEXT,
        found_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        PRIMARY KEY (user_id, job_id),
        INDEX idx_agent_user_jobs_found (user_id, found_at),
        CONSTRAINT fk_agent_user_jobs_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE,
        CONSTRAINT fk_agent_user_jobs_rule_id
            FOREIGN KEY (rule_id) REFERENCES agent_rules(rule_id)
            ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 11. blocked_emails — Admin Email Blocklist
    """
    CREATE TABLE IF NOT EXISTS blocked_emails (
        email VARCHAR(255) PRIMARY KEY,
        reason VARCHAR(500) DEFAULT '',
        blocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 12. user_status — Admin Suspension Control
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
    # 13. user_sessions — Time Spent & Login Tracking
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
    # 14. user_activity_logs — Real User Activity Timeline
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
    # 15. admin_notifications — Messages Sent by Admin to Users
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
    # 16. admin_accounts — Admin Panel Login Accounts
    """
    CREATE TABLE IF NOT EXISTS admin_accounts (
        admin_id INT AUTO_INCREMENT PRIMARY KEY,
        email VARCHAR(255) NOT NULL UNIQUE,
        password VARCHAR(255) NOT NULL,
        full_name VARCHAR(120) DEFAULT 'Administrator',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    # 17. career_roadmaps — Ollama Personalized Visual Learning Roadmaps
    """
    CREATE TABLE IF NOT EXISTS career_roadmaps (
        roadmap_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        target_role VARCHAR(180) NOT NULL,
        roadmap_json JSON NOT NULL,
        completed_steps INT NOT NULL DEFAULT 0,
        total_steps INT NOT NULL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        INDEX idx_career_roadmaps_user_time (user_id, updated_at),
        CONSTRAINT fk_career_roadmaps_user_id
            FOREIGN KEY (user_id) REFERENCES users(user_id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
]


def init_db():
    """Ensure database and all Job360 tables exist in XAMPP MySQL."""
    ensure_database_exists()
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            for statement in TABLE_STATEMENTS:
                cursor.execute(statement)
