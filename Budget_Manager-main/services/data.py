from datetime import date, datetime, timedelta

import pandas as pd

from database.db import get_db
from utils.helpers import calculate_emi, month_range, rows_to_df
from utils.validators import sanitize_text, validate_amount

INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment Returns", "Bonus", "Other"]
EXPENSE_CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Healthcare", "Education", "Other"]
INVESTMENT_TYPES = ["Stocks", "Mutual Funds", "Crypto", "SIP", "Other"]


# ── Income CRUD ──────────────────────────────────────────────────────────────

def add_income(user_id, source, category, amount, trans_date, notes=""):
    validate_amount(amount)
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO income (user_id, source, category, amount, date, notes)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, sanitize_text(source, 100), category, float(amount), trans_date, sanitize_text(notes)),
        )
        return cur.lastrowid


def get_income(user_id, start=None, end=None):
    with get_db() as conn:
        q = "SELECT * FROM income WHERE user_id = ?"
        params = [user_id]
        if start:
            q += " AND date >= ?"
            params.append(start)
        if end:
            q += " AND date <= ?"
            params.append(end)
        q += " ORDER BY date DESC"
        return [dict(r) for r in conn.execute(q, params).fetchall()]


def update_income(income_id, user_id, source, category, amount, trans_date, notes=""):
    validate_amount(amount)
    with get_db() as conn:
        conn.execute(
            """UPDATE income SET source=?, category=?, amount=?, date=?, notes=?, updated_at=?
               WHERE id=? AND user_id=?""",
            (sanitize_text(source), category, float(amount), trans_date, sanitize_text(notes),
             datetime.now().isoformat(), income_id, user_id),
        )


def delete_income(income_id, user_id):
    with get_db() as conn:
        conn.execute("DELETE FROM income WHERE id=? AND user_id=?", (income_id, user_id))


def income_df(user_id, start=None, end=None):
    return rows_to_df(get_income(user_id, start, end))


# ── Expense CRUD ─────────────────────────────────────────────────────────────

def add_expense(user_id, category, amount, trans_date, notes=""):
    validate_amount(amount)
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO expenses (user_id, category, amount, date, notes)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, category, float(amount), trans_date, sanitize_text(notes)),
        )
        return cur.lastrowid


def get_expenses(user_id, start=None, end=None, category=None):
    with get_db() as conn:
        q = "SELECT * FROM expenses WHERE user_id = ?"
        params = [user_id]
        if start:
            q += " AND date >= ?"
            params.append(start)
        if end:
            q += " AND date <= ?"
            params.append(end)
        if category:
            q += " AND category = ?"
            params.append(category)
        q += " ORDER BY date DESC"
        return [dict(r) for r in conn.execute(q, params).fetchall()]


def update_expense(expense_id, user_id, category, amount, trans_date, notes=""):
    validate_amount(amount)
    with get_db() as conn:
        conn.execute(
            """UPDATE expenses SET category=?, amount=?, date=?, notes=?, updated_at=?
               WHERE id=? AND user_id=?""",
            (category, float(amount), trans_date, sanitize_text(notes),
             datetime.now().isoformat(), expense_id, user_id),
        )


def delete_expense(expense_id, user_id):
    with get_db() as conn:
        conn.execute("DELETE FROM expenses WHERE id=? AND user_id=?", (expense_id, user_id))


def expense_df(user_id, start=None, end=None):
    return rows_to_df(get_expenses(user_id, start, end))


# ── Budget CRUD ────────────────────────────────────────────────────────────────

def add_budget(user_id, category, amount, month, year):
    validate_amount(amount, "Budget")
    with get_db() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO budgets (user_id, category, amount, month, year, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, category, float(amount), month, year, datetime.now().isoformat()),
        )


def get_budgets(user_id, month=None, year=None):
    today = date.today()
    month = month or today.month
    year = year or today.year
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM budgets WHERE user_id=? AND month=? AND year=?",
            (user_id, month, year),
        ).fetchall()
        return [dict(r) for r in rows]


def delete_budget(budget_id, user_id):
    with get_db() as conn:
        conn.execute("DELETE FROM budgets WHERE id=? AND user_id=?", (budget_id, user_id))


def budget_utilization(user_id, month=None, year=None):
    today = date.today()
    month = month or today.month
    year = year or today.year
    start, end = month_range(year, month)
    budgets = get_budgets(user_id, month, year)
    expenses = get_expenses(user_id, start, end)
    exp_by_cat = {}
    for e in expenses:
        exp_by_cat[e["category"]] = exp_by_cat.get(e["category"], 0) + e["amount"]

    result = []
    exceeded = []
    for b in budgets:
        spent = exp_by_cat.get(b["category"], 0)
        remaining = b["amount"] - spent
        pct = (spent / b["amount"] * 100) if b["amount"] > 0 else 0
        item = {
            "category": b["category"],
            "budget": b["amount"],
            "spent": spent,
            "remaining": remaining,
            "utilization_pct": round(pct, 1),
            "exceeded": spent > b["amount"],
            "id": b["id"],
        }
        result.append(item)
        if item["exceeded"]:
            exceeded.append({**item, "over_by": spent - b["amount"]})
    return result, exceeded


# ── Goals CRUD ─────────────────────────────────────────────────────────────────

def add_goal(user_id, name, target_amount, deadline=None):
    validate_amount(target_amount, "Target")
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO goals (user_id, name, target_amount, deadline)
               VALUES (?, ?, ?, ?)""",
            (user_id, sanitize_text(name, 100), float(target_amount), deadline),
        )
        return cur.lastrowid


def get_goals(user_id):
    with get_db() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM goals WHERE user_id=? ORDER BY deadline ASC", (user_id,)
        ).fetchall()]


def update_goal(goal_id, user_id, name=None, target_amount=None, current_amount=None, deadline=None):
    with get_db() as conn:
        goal = conn.execute("SELECT * FROM goals WHERE id=? AND user_id=?", (goal_id, user_id)).fetchone()
        if not goal:
            return
        name = name or goal["name"]
        target = float(target_amount) if target_amount else goal["target_amount"]
        current = float(current_amount) if current_amount is not None else goal["current_amount"]
        dl = deadline if deadline else goal["deadline"]
        completed = 1 if current >= target else 0
        conn.execute(
            """UPDATE goals SET name=?, target_amount=?, current_amount=?, deadline=?,
               completed=?, updated_at=? WHERE id=? AND user_id=?""",
            (name, target, current, dl, completed, datetime.now().isoformat(), goal_id, user_id),
        )


def delete_goal(goal_id, user_id):
    with get_db() as conn:
        conn.execute("DELETE FROM goals WHERE id=? AND user_id=?", (goal_id, user_id))


def goals_due_soon(user_id, days=7):
    goals = get_goals(user_id)
    cutoff = (date.today() + timedelta(days=days)).isoformat()
    return [g for g in goals if g["deadline"] and not g["completed"] and g["deadline"] <= cutoff]


# ── Investments CRUD ───────────────────────────────────────────────────────────

def add_investment(user_id, inv_type, name, symbol="", quantity=0, buy_price=0,
                   current_price=0, sip_amount=0, sip_frequency="monthly"):
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO investments (user_id, inv_type, name, symbol, quantity, buy_price,
               current_price, sip_amount, sip_frequency) VALUES (?,?,?,?,?,?,?,?,?)""",
            (user_id, inv_type, sanitize_text(name), symbol, quantity, buy_price,
             current_price, sip_amount, sip_frequency),
        )
        return cur.lastrowid


def get_investments(user_id):
    with get_db() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM investments WHERE user_id=? ORDER BY created_at DESC", (user_id,)
        ).fetchall()]


def update_investment(inv_id, user_id, **kwargs):
    allowed = ["inv_type", "name", "symbol", "quantity", "buy_price", "current_price", "sip_amount", "sip_frequency"]
    fields = {k: v for k, v in kwargs.items() if k in allowed and v is not None}
    if not fields:
        return
    fields["updated_at"] = datetime.now().isoformat()
    set_clause = ", ".join(f"{k}=?" for k in fields)
    with get_db() as conn:
        conn.execute(
            f"UPDATE investments SET {set_clause} WHERE id=? AND user_id=?",
            (*fields.values(), inv_id, user_id),
        )


def delete_investment(inv_id, user_id):
    with get_db() as conn:
        conn.execute("DELETE FROM investments WHERE id=? AND user_id=?", (inv_id, user_id))


def portfolio_summary(user_id):
    invs = get_investments(user_id)
    total_invested = sum(i["quantity"] * i["buy_price"] for i in invs)
    total_current = sum(i["quantity"] * i["current_price"] for i in invs)
    pnl = total_current - total_invested
    pnl_pct = (pnl / total_invested * 100) if total_invested > 0 else 0
    return {
        "total_invested": total_invested,
        "total_current": total_current,
        "pnl": pnl,
        "pnl_pct": round(pnl_pct, 2),
        "count": len(invs),
    }


# ── Loans CRUD ─────────────────────────────────────────────────────────────────

def add_loan(user_id, name, principal, interest_rate, tenure_months, start_date):
    validate_amount(principal, "Principal")
    emi = calculate_emi(principal, interest_rate, tenure_months)
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO loans (user_id, name, principal, interest_rate, tenure_months,
               emi, outstanding, start_date, next_due_date) VALUES (?,?,?,?,?,?,?,?,?)""",
            (user_id, sanitize_text(name), principal, interest_rate, tenure_months,
             emi, principal, start_date, start_date),
        )
        return cur.lastrowid


def get_loans(user_id):
    with get_db() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM loans WHERE user_id=? ORDER BY next_due_date ASC", (user_id,)
        ).fetchall()]


def update_loan(loan_id, user_id, outstanding=None, next_due_date=None):
    with get_db() as conn:
        if outstanding is not None:
            conn.execute(
                "UPDATE loans SET outstanding=?, updated_at=? WHERE id=? AND user_id=?",
                (outstanding, datetime.now().isoformat(), loan_id, user_id),
            )
        if next_due_date:
            conn.execute(
                "UPDATE loans SET next_due_date=?, updated_at=? WHERE id=? AND user_id=?",
                (next_due_date, datetime.now().isoformat(), loan_id, user_id),
            )


def delete_loan(loan_id, user_id):
    with get_db() as conn:
        conn.execute("DELETE FROM loans WHERE id=? AND user_id=?", (loan_id, user_id))


def record_emi_payment(loan_id, user_id):
    with get_db() as conn:
        loan = conn.execute("SELECT * FROM loans WHERE id=? AND user_id=?", (loan_id, user_id)).fetchone()
        if not loan:
            return
        new_outstanding = max(loan["outstanding"] - loan["emi"], 0)
        next_due = (datetime.fromisoformat(loan["next_due_date"]) + timedelta(days=30)).date().isoformat()
        conn.execute(
            "UPDATE loans SET outstanding=?, next_due_date=?, updated_at=? WHERE id=?",
            (new_outstanding, next_due, datetime.now().isoformat(), loan_id),
        )


# ── Reminders / Bills CRUD ─────────────────────────────────────────────────────

def add_reminder(user_id, title, amount, due_date, is_recurring=0, recurrence="monthly", category="Bill"):
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO reminders (user_id, title, amount, due_date, is_recurring, recurrence, category)
               VALUES (?,?,?,?,?,?,?)""",
            (user_id, sanitize_text(title), float(amount), due_date, is_recurring, recurrence, category),
        )
        return cur.lastrowid


def get_reminders(user_id, upcoming_only=False):
    with get_db() as conn:
        q = "SELECT * FROM reminders WHERE user_id=? AND paid=0"
        if upcoming_only:
            q += " AND due_date >= ?"
            rows = conn.execute(q + " ORDER BY due_date ASC", (user_id, date.today().isoformat())).fetchall()
        else:
            rows = conn.execute(q + " ORDER BY due_date ASC", (user_id,)).fetchall()
        return [dict(r) for r in rows]


def update_reminder(reminder_id, user_id, **kwargs):
    allowed = ["title", "amount", "due_date", "is_recurring", "recurrence", "category", "paid"]
    fields = {k: v for k, v in kwargs.items() if k in allowed}
    if not fields:
        return
    fields["updated_at"] = datetime.now().isoformat()
    set_clause = ", ".join(f"{k}=?" for k in fields)
    with get_db() as conn:
        conn.execute(
            f"UPDATE reminders SET {set_clause} WHERE id=? AND user_id=?",
            (*fields.values(), reminder_id, user_id),
        )


def delete_reminder(reminder_id, user_id):
    with get_db() as conn:
        conn.execute("DELETE FROM reminders WHERE id=? AND user_id=?", (reminder_id, user_id))


def bills_due_soon(user_id, days=7):
    cutoff = (date.today() + timedelta(days=days)).isoformat()
    return [r for r in get_reminders(user_id, upcoming_only=True) if r["due_date"] <= cutoff]


# ── Reports ────────────────────────────────────────────────────────────────────

def save_report(user_id, report_type, period_label, summary_json):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO reports (user_id, report_type, period_label, summary_json)
               VALUES (?,?,?,?)""",
            (user_id, report_type, period_label, summary_json),
        )


def get_reports(user_id):
    with get_db() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM reports WHERE user_id=? ORDER BY created_at DESC", (user_id,)
        ).fetchall()]


# ── Gamification ───────────────────────────────────────────────────────────────

BADGES = [
    ("First Save", "🌱", "Added your first income entry", "income_count", 1),
    ("Budget Master", "🎯", "Created your first budget", "budget_count", 1),
    ("Goal Getter", "🏁", "Completed a savings goal", "goal_completed", 1),
    ("Streak Starter", "🔥", "7-day activity streak", "streak", 7),
    ("Investor", "📈", "Added first investment", "investment_count", 1),
    ("Planner Pro", "💎", "Financial score above 80", "score", 80),
]

BADGE_DEFS = {b[0]: b for b in BADGES}


def update_streak(user_id):
    today = date.today().isoformat()
    with get_db() as conn:
        streak = conn.execute("SELECT * FROM user_streaks WHERE user_id=?", (user_id,)).fetchone()
        if not streak:
            conn.execute(
                "INSERT INTO user_streaks (user_id, streak_count, last_activity_date, total_points) VALUES (?,?,?,?)",
                (user_id, 1, today, 10),
            )
            return
        last = streak["last_activity_date"]
        if last == today:
            return
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        new_streak = streak["streak_count"] + 1 if last == yesterday else 1
        points = streak["total_points"] + 10
        conn.execute(
            "UPDATE user_streaks SET streak_count=?, last_activity_date=?, total_points=? WHERE user_id=?",
            (new_streak, today, points, user_id),
        )


def award_badge(user_id, badge_name):
    badge = BADGE_DEFS.get(badge_name)
    if not badge:
        return
    with get_db() as conn:
        exists = conn.execute(
            "SELECT id FROM achievements WHERE user_id=? AND badge_name=?",
            (user_id, badge_name),
        ).fetchone()
        if not exists:
            conn.execute(
                """INSERT INTO achievements (user_id, badge_name, badge_icon, description)
                   VALUES (?,?,?,?)""",
                (user_id, badge_name, badge[1], badge[2]),
            )


def check_badges(user_id, stats):
    for name, icon, desc, key, threshold in BADGES:
        if stats.get(key, 0) >= threshold:
            award_badge(user_id, name)


def get_achievements(user_id):
    with get_db() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM achievements WHERE user_id=? ORDER BY earned_at DESC", (user_id,)
        ).fetchall()]


def get_streak(user_id):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM user_streaks WHERE user_id=?", (user_id,)).fetchone()
        return dict(row) if row else {"streak_count": 0, "total_points": 0}


# ── Dashboard aggregates ─────────────────────────────────────────────────────────

def get_dashboard_stats(user_id, currency="INR"):
    start, end = month_range()
    all_income = income_df(user_id)
    all_expenses = expense_df(user_id)
    month_income = income_df(user_id, start, end)
    month_expenses = expense_df(user_id, start, end)

    total_income = float(all_income["amount"].sum()) if not all_income.empty else 0
    total_expense = float(all_expenses["amount"].sum()) if not all_expenses.empty else 0
    monthly_income = float(month_income["amount"].sum()) if not month_income.empty else 0
    monthly_expense = float(month_expenses["amount"].sum()) if not month_expenses.empty else 0
    balance = total_income - total_expense
    savings = monthly_income - monthly_expense
    savings_pct = (savings / monthly_income * 100) if monthly_income > 0 else 0

    budget_data, exceeded = budget_utilization(user_id)
    adherence = 100
    if budget_data:
        adherence = sum(100 - min(b["utilization_pct"], 100) for b in budget_data) / len(budget_data)

    from utils.helpers import financial_health_score

    health = financial_health_score(monthly_income, monthly_expense, savings_pct, adherence)

    with get_db() as conn:
        conn.execute("UPDATE users SET financial_score=? WHERE id=?", (health, user_id))

    return {
        "balance": balance,
        "monthly_income": monthly_income,
        "monthly_expense": monthly_expense,
        "savings": savings,
        "savings_pct": savings_pct,
        "health_score": health,
        "total_income": total_income,
        "total_expense": total_expense,
        "budget_exceeded": exceeded,
    }


def recent_transactions(user_id, limit=10):
    income = get_income(user_id)
    expenses = get_expenses(user_id)
    rows = []
    for i in income:
        rows.append({"type": "Income", "description": i["source"], "category": i["category"],
                       "amount": i["amount"], "date": i["date"], "id": i["id"], "table": "income"})
    for e in expenses:
        rows.append({"type": "Expense", "description": e["notes"] or e["category"], "category": e["category"],
                       "amount": e["amount"], "date": e["date"], "id": e["id"], "table": "expense"})
    rows.sort(key=lambda x: x["date"], reverse=True)
    return rows[:limit]


def search_transactions(user_id, query="", tx_type="All", start=None, end=None):
    income = get_income(user_id, start, end)
    expenses = get_expenses(user_id, start, end)
    rows = []
    q = query.lower()
    for i in income:
        if tx_type in ("All", "Income"):
            if not q or q in i["source"].lower() or q in (i.get("notes") or "").lower():
                rows.append({**i, "type": "Income", "description": i["source"]})
    for e in expenses:
        if tx_type in ("All", "Expense"):
            if not q or q in e["category"].lower() or q in (e.get("notes") or "").lower():
                rows.append({**e, "type": "Expense", "description": e["category"]})
    rows.sort(key=lambda x: x["date"], reverse=True)
    return rows


def import_csv_transactions(user_id, df, tx_type):
    count = 0
    for _, row in df.iterrows():
        try:
            if tx_type == "income":
                add_income(user_id, row.get("source", "Import"), row.get("category", "Other"),
                           float(row["amount"]), str(row["date"])[:10], row.get("notes", ""))
            else:
                add_expense(user_id, row.get("category", "Other"), float(row["amount"]),
                            str(row["date"])[:10], row.get("notes", ""))
            count += 1
        except Exception:
            continue
    return count
