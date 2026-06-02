from datetime import datetime

from database.db import get_db


def create_notification(user_id, title, message, ntype="info"):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO notifications (user_id, title, message, ntype)
               VALUES (?, ?, ?, ?)""",
            (user_id, title, message, ntype),
        )


def get_notifications(user_id, unread_only=False, limit=50):
    with get_db() as conn:
        q = "SELECT * FROM notifications WHERE user_id = ?"
        params = [user_id]
        if unread_only:
            q += " AND is_read = 0"
        q += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        return [dict(r) for r in conn.execute(q, params).fetchall()]


def mark_read(notification_id, user_id):
    with get_db() as conn:
        conn.execute(
            "UPDATE notifications SET is_read = 1 WHERE id = ? AND user_id = ?",
            (notification_id, user_id),
        )


def mark_all_read(user_id):
    with get_db() as conn:
        conn.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))


def unread_count(user_id):
    with get_db() as conn:
        row = conn.execute(
            "SELECT COUNT(*) as c FROM notifications WHERE user_id = ? AND is_read = 0",
            (user_id,),
        ).fetchone()
        return row["c"]


def check_and_generate_alerts(user_id, budgets_exceeded, goals_due, bills_due):
    for b in budgets_exceeded:
        create_notification(
            user_id,
            "Budget Exceeded",
            f"Category '{b['category']}' exceeded budget by {b['over_by']:.0f}.",
            "warning",
        )
    for g in goals_due:
        create_notification(
            user_id,
            "Goal Deadline Approaching",
            f"Goal '{g['name']}' deadline is {g['deadline']}.",
            "info",
        )
    for bill in bills_due:
        create_notification(
            user_id,
            "Bill Due Soon",
            f"'{bill['title']}' due on {bill['due_date']}.",
            "warning",
        )
