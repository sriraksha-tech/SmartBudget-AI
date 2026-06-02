import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "smartbudget.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def get_connection():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema)
        _seed_admin(conn)


def _seed_admin(conn):
    from auth.auth import hash_password

    existing = conn.execute("SELECT id FROM users WHERE username = ?", ("admin",)).fetchone()
    if not existing:
        conn.execute(
            """INSERT INTO users (username, email, password_hash, full_name, is_admin, currency)
               VALUES (?, ?, ?, ?, 1, 'INR')""",
            ("admin", "admin@smartbudget.ai", hash_password("Admin@123"), "System Admin"),
        )


def execute_query(query, params=(), fetchone=False, fetchall=False):
    with get_db() as conn:
        cur = conn.execute(query, params)
        if fetchone:
            return cur.fetchone()
        if fetchall:
            return cur.fetchall()
        return cur.lastrowid


def execute_many(query, params_list):
    with get_db() as conn:
        conn.executemany(query, params_list)
