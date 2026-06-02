import re

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,30}$")


def validate_username(username: str):
    if not username or not USERNAME_RE.match(username.strip()):
        raise ValueError("Username must be 3–30 characters (letters, numbers, underscore).")


def validate_email(email: str):
    if not email or not EMAIL_RE.match(email.strip()):
        raise ValueError("Invalid email address.")


def validate_password(password: str):
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")
    if not re.search(r"[A-Z]", password):
        raise ValueError("Password must contain an uppercase letter.")
    if not re.search(r"[a-z]", password):
        raise ValueError("Password must contain a lowercase letter.")
    if not re.search(r"\d", password):
        raise ValueError("Password must contain a digit.")


def validate_amount(amount, field="Amount"):
    if amount is None or float(amount) <= 0:
        raise ValueError(f"{field} must be greater than zero.")


def sanitize_text(text, max_len=500):
    if text is None:
        return ""
    return str(text).strip()[:max_len]
