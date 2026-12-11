import sqlite3
import hashlib
import re

DB_PATH = "users.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            role TEXT NOT NULL,
            email TEXT DEFAULT '',
            phone TEXT DEFAULT '',
            password_hash TEXT NOT NULL
        )
    """)
    existing_cols = [row[1] for row in c.execute("PRAGMA table_info(users)").fetchall()]
    if "email" not in existing_cols:
        c.execute("ALTER TABLE users ADD COLUMN email TEXT DEFAULT ''")
    if "phone" not in existing_cols:
        c.execute("ALTER TABLE users ADD COLUMN phone TEXT DEFAULT ''")
    conn.commit()
    conn.close()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def is_valid_phone(phone: str) -> bool:
    digits = re.sub(r"\D", "", phone)
    return 10 <= len(digits) <= 15

def register_user(full_name: str, username: str, role: str, password: str, email: str = "", phone: str = "") -> tuple[bool, str]:
    if not full_name.strip() or not username.strip() or not password.strip() or not phone.strip():
        return False, "Full name, username, phone number, and password are required."
    if not is_valid_phone(phone):
        return False, "Please enter a valid 10-digit phone number."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."

    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO users (full_name, username, role, email, phone, password_hash) VALUES (?, ?, ?, ?, ?, ?)",
            (full_name.strip(), username.strip().lower(), role, email.strip(), phone.strip(), hash_password(password))
        )
        conn.commit()
        return True, "Phone verified & account created! Please switch to the Login tab."
    except sqlite3.IntegrityError:
        return False, "Username already exists. Please choose a different username."
    finally:
        conn.close()

def authenticate_user(username: str, password: str) -> dict | None:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT full_name, username, role, email, phone FROM users WHERE username = ? AND password_hash = ?",
        (username.strip().lower(), hash_password(password))
    )
    row = c.fetchone()
    conn.close()
    if row:
        return {"full_name": row[0], "username": row[1], "role": row[2], "email": row[3] or "", "phone": row[4] or ""}
    return None

def update_user_profile(username: str, full_name: str, email: str, phone: str) -> tuple[bool, str]:
    if not full_name.strip():
        return False, "Full Name cannot be empty."
    if phone.strip() and not is_valid_phone(phone):
        return False, "Please enter a valid 10-digit phone number."

    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET full_name = ?, email = ?, phone = ? WHERE username = ?",
              (full_name.strip(), email.strip(), phone.strip(), username))
    conn.commit()
    conn.close()
    return True, "Profile updated successfully!"
