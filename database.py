import mysql.connector
from werkzeug.security import generate_password_hash

from db_config import (
    DB_HOST,
    DB_PORT,
    DB_USER,
    DB_PASSWORD,
    DB_NAME
)


def get_db_connection():
    """Establish and return a connection to MySQL database."""
    return mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )


def init_db():
    """Initialize database tables, ensure schema migrations, and seed default user."""
    db = None
    cursor = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        # 1. Create users table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                target_role VARCHAR(100) DEFAULT 'Data Analyst',
                experience_level VARCHAR(50) DEFAULT 'Student/Fresher',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )

        # 2. Check and add user_id column in resumes table if missing
        cursor.execute("SHOW COLUMNS FROM resumes LIKE 'user_id'")
        col = cursor.fetchone()
        if not col:
            cursor.execute("ALTER TABLE resumes ADD COLUMN user_id INT NULL")
            try:
                cursor.execute(
                    """
                    ALTER TABLE resumes
                    ADD CONSTRAINT fk_resumes_user
                    FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE SET NULL
                    """
                )
            except Exception as fk_err:
                print(f"[DB INIT] Foreign key notice: {fk_err}")

        # 3. Seed demo user if none exists
        cursor.execute("SELECT id FROM users WHERE email = %s", ("demo@smartresume.ai",))
        demo_user = cursor.fetchone()
        if not demo_user:
            demo_pwd_hash = generate_password_hash("Demo@123")
            cursor.execute(
                """
                INSERT INTO users (name, email, password_hash, target_role, experience_level)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    "Demo Candidate",
                    "demo@smartresume.ai",
                    demo_pwd_hash,
                    "Data Analyst",
                    "Student/Fresher"
                )
            )

        db.commit()
        print("[DB INIT] Database tables and demo user verified successfully.")

    except Exception as e:
        print(f"[DB INIT ERROR] Failed to initialize database: {e}")
        if db:
            db.rollback()
    finally:
        if cursor:
            cursor.close()
        if db:
            db.close()


def get_user_by_email(email):
    """Retrieve user record by email."""
    db = None
    cursor = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(%s)", (email.strip(),))
        return cursor.fetchone()
    finally:
        if cursor:
            try:
                cursor.close()
            except:
                pass
        if db:
            try:
                db.close()
            except:
                pass


def get_user_by_id(user_id):
    """Retrieve user record by ID."""
    db = None
    cursor = None
    try:
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, name, email, target_role, experience_level, created_at FROM users WHERE id = %s", (user_id,))
        return cursor.fetchone()
    finally:
        if cursor:
            try:
                cursor.close()
            except:
                pass
        if db:
            try:
                db.close()
            except:
                pass


def create_user(name, email, password_hash, target_role="Data Analyst", experience_level="Student/Fresher"):
    """Insert a new user record into the database."""
    db = None
    cursor = None
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash, target_role, experience_level)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (name.strip(), email.strip().lower(), password_hash, target_role.strip(), experience_level.strip())
        )
        db.commit()
        return cursor.lastrowid
    finally:
        if cursor:
            try:
                cursor.close()
            except:
                pass
        if db:
            try:
                db.close()
            except:
                pass


def update_user_profile(user_id, name, target_role=None, experience_level=None):
    """Update profile details for an existing user."""
    db = None
    cursor = None
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            """
            UPDATE users
            SET name = %s,
                target_role = COALESCE(%s, target_role),
                experience_level = COALESCE(%s, experience_level)
            WHERE id = %s
            """,
            (name.strip(), target_role, experience_level, user_id)
        )
        db.commit()
        return True
    finally:
        if cursor:
            try:
                cursor.close()
            except:
                pass
        if db:
            try:
                db.close()
            except:
                pass


def update_user_password(user_id, new_password_hash):
    """Update user password hash."""
    db = None
    cursor = None
    try:
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (new_password_hash, user_id))
        db.commit()
        return True
    finally:
        if cursor:
            try:
                cursor.close()
            except:
                pass
        if db:
            try:
                db.close()
            except:
                pass
