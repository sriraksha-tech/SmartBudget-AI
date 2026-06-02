from __future__ import annotations

from services.data import EXPENSE_CATEGORIES


_RULES: list[tuple[str, str]] = [
    ("swiggy", "Food"),
    ("zomato", "Food"),
    ("starbucks", "Food"),
    ("restaurant", "Food"),
    ("uber", "Travel"),
    ("ola", "Travel"),
    ("irctc", "Travel"),
    ("air", "Travel"),
    ("netflix", "Entertainment"),
    ("spotify", "Entertainment"),
    ("amazon", "Shopping"),
    ("flipkart", "Shopping"),
    ("electric", "Bills"),
    ("water", "Bills"),
    ("rent", "Bills"),
    ("recharge", "Bills"),
    ("pharmacy", "Healthcare"),
    ("hospital", "Healthcare"),
    ("school", "Education"),
    ("course", "Education"),
]


def auto_categorize(description: str) -> str:
    """
    Deterministic demo categorizer. Designed to be replaced by ML later.
    """
    d = (description or "").lower()
    for key, cat in _RULES:
        if key in d and cat in EXPENSE_CATEGORIES:
            return cat
    return "Other" if "Other" in EXPENSE_CATEGORIES else EXPENSE_CATEGORIES[-1]

