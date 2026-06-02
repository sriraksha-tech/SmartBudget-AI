import hashlib
import secrets
from datetime import datetime

from database.db import get_db

SALT_LENGTH = 32
ITERATIONS = 260000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(SALT_LENGTH)
    pwd_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), ITERATIONS
    )
    return f"{salt}${ITERATIONS}${pwd_hash.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, iterations, pwd_hash = stored_hash.split("$")
        iterations = int(iterations)
        new_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations
        )
        return secrets.compare_digest(new_hash.hex(), pwd_hash)
    except (ValueError, AttributeError):
        return False


def register_user(username, email, password, full_name=""):
    from utils.validators import validate_email, validate_password, validate_username

    validate_username(username)
    validate_email(email)
    validate_password(password)

    with get_db() as conn:
        if conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone():
            raise ValueError("Username already exists.")
        if conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone():
            raise ValueError("Email already registered.")

        cur = conn.execute(
            """INSERT INTO users (username, email, password_hash, full_name)
               VALUES (?, ?, ?, ?)""",
            (username.strip().lower(), email.strip().lower(), hash_password(password), full_name.strip()),
        )
        user_id = cur.lastrowid
        conn.execute(
            "INSERT INTO user_streaks (user_id, streak_count, total_points) VALUES (?, 0, 0)",
            (user_id,),
        )
        conn.execute(
            """INSERT INTO notifications (user_id, title, message, ntype)
               VALUES (?, ?, ?, ?)""",
            (user_id, "Welcome to SmartBudget AI!", "Start by adding your first income entry.", "info"),
        )
        return user_id


def login_user(username, password):
    with get_db() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? OR email = ?",
            (username.strip().lower(), username.strip().lower()),
        ).fetchone()
        if not user or not verify_password(password, user["password_hash"]):
            raise ValueError("Invalid username or password.")

        conn.execute(
            "UPDATE users SET last_login = ? WHERE id = ?",
            (datetime.now().isoformat(), user["id"]),
        )
        return dict(user)


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO user_sessions (token, user_id, last_seen) VALUES (?,?,?)",
            (token, user_id, datetime.now().isoformat()),
        )
    return token


def get_user_by_session(token: str):
    if not token:
        return None
    with get_db() as conn:
        row = conn.execute(
            "SELECT user_id FROM user_sessions WHERE token = ?",
            (token,),
        ).fetchone()
        if not row:
            return None
        conn.execute(
            "UPDATE user_sessions SET last_seen=? WHERE token=?",
            (datetime.now().isoformat(), token),
        )
    return get_user_by_id(int(row["user_id"]))


def delete_session(token: str) -> None:
    if not token:
        return
    with get_db() as conn:
        conn.execute("DELETE FROM user_sessions WHERE token=?", (token,))


def get_user_by_id(user_id):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


def update_user_profile(user_id, full_name=None, currency=None, theme=None):
    with get_db() as conn:
        if full_name is not None:
            conn.execute("UPDATE users SET full_name = ? WHERE id = ?", (full_name, user_id))
        if currency is not None:
            conn.execute("UPDATE users SET currency = ? WHERE id = ?", (currency, user_id))
        if theme is not None:
            conn.execute("UPDATE users SET theme = ? WHERE id = ?", (theme, user_id))


def change_password(user_id, old_password, new_password):
    from utils.validators import validate_password

    validate_password(new_password)
    user = get_user_by_id(user_id)
    if not user or not verify_password(old_password, user["password_hash"]):
        raise ValueError("Current password is incorrect.")
    with get_db() as conn:
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (hash_password(new_password), user_id),
        )


def get_all_users():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, username, email, full_name, is_admin, created_at, last_login FROM users ORDER BY id"
        ).fetchall()
        return [dict(r) for r in rows]
