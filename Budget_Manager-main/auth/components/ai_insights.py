"""AI insight computations for dashboard UI — presentation layer only."""

from datetime import date, timedelta

import pandas as pd

import services.data as db
from utils.currency import fmt
from utils.helpers import month_range
from utils.ml import predict_expenses, predict_savings


def _prev_month_range():
    today = date.today()
    if today.month == 1:
        return month_range(today.year - 1, 12)
    return month_range(today.year, today.month - 1)


def compute_copilot_insights(user_id, stats, currency="INR"):
    uid = user_id
    start, end = month_range()
    prev_start, prev_end = _prev_month_range()

    cur_exp = db.expense_df(uid, start, end)
    prev_exp = db.expense_df(uid, prev_start, prev_end)
    inc_df = db.income_df(uid)
    goals = db.get_goals(uid)

    # Today's insight — top category change
    insight = "Add transactions to unlock personalized AI insights."
    if not cur_exp.empty:
        cur_cat = cur_exp.groupby("category")["amount"].sum()
        if not prev_exp.empty:
            prev_cat = prev_exp.groupby("category")["amount"].sum()
            changes = {}
            for cat in cur_cat.index:
                prev_val = prev_cat.get(cat, 0)
                if prev_val > 0:
                    changes[cat] = (cur_cat[cat] - prev_val) / prev_val * 100
                elif cur_cat[cat] > 0:
                    changes[cat] = 100
            if changes:
                top_cat = max(changes, key=lambda k: changes[k])
                pct = changes[top_cat]
                direction = "increased" if pct > 0 else "decreased"
                insight = f'Your <b>{top_cat}</b> spending {direction} <b>{abs(pct):.0f}%</b> this month.'
        else:
            top = cur_cat.idxmax()
            insight = f'<b>{top}</b> is your top spending category at {fmt(cur_cat[top], currency)}.'

    # Savings opportunity
    savings_opp = 0
    savings_text = "Track expenses to discover savings opportunities."
    if stats["monthly_income"] > 0 and not cur_exp.empty:
        discretionary = cur_exp[cur_exp["category"].isin(["Entertainment", "Shopping", "Travel"])]["amount"].sum()
        savings_opp = discretionary * 0.2
        if savings_opp > 0:
            savings_text = f"You can save <b>{fmt(savings_opp, currency)}</b> by reducing discretionary spending."
        else:
            savings_text = "Great discipline! Minimal discretionary spending detected."

    # Risk level
    ratio = (stats["monthly_expense"] / stats["monthly_income"] * 100) if stats["monthly_income"] else 0
    if ratio > 85 or stats["savings"] < 0:
        risk, risk_color = "High", "#ff4757"
    elif ratio > 65:
        risk, risk_color = "Medium", "#ffb020"
    else:
        risk, risk_color = "Low", "#00d09c"

    # Predicted end-of-month balance
    today = date.today()
    days_in_month = (date(today.year, today.month + 1, 1) - timedelta(days=1)).day if today.month < 12 else 31
    days_elapsed = max(today.day, 1)
    daily_burn = stats["monthly_expense"] / days_elapsed if days_elapsed else 0
    projected_expense = daily_burn * days_in_month
    predicted_balance = stats["balance"] + stats["monthly_income"] - projected_expense

    pred_exp, _ = predict_expenses(cur_exp, 1)
    if pred_exp:
        predicted_balance = stats["balance"] + stats["monthly_income"] - pred_exp[0]["predicted_expense"]

    # AI confidence
    data_points = len(db.get_income(uid)) + len(db.get_expenses(uid))
    confidence = min(95, 40 + data_points * 3)

    # Goal achievement rate
    if goals:
        completed = sum(1 for g in goals if g["completed"])
        in_progress = [g for g in goals if not g["completed"]]
        progress_vals = [
            min(g["current_amount"] / g["target_amount"] * 100, 100)
            for g in in_progress if g["target_amount"] > 0
        ]
        avg_progress = (sum(progress_vals) / len(progress_vals)) if progress_vals else 0
        goal_rate = (completed / len(goals) * 100 + avg_progress * (len(in_progress) / len(goals))) if goals else 0
    else:
        goal_rate = 0

    # Monthly growth
    prev_inc = db.income_df(uid, prev_start, prev_end)
    cur_inc_total = stats["monthly_income"]
    prev_inc_total = float(prev_inc["amount"].sum()) if not prev_inc.empty else 0
    growth = ((cur_inc_total - prev_inc_total) / prev_inc_total * 100) if prev_inc_total > 0 else 0

    # Smart recommendations
    recs = []
    if ratio > 80:
        recs.append(("⚠️", "Reduce non-essential spending to stay under 80% of income.", "warn"))
    if savings_opp > 500:
        recs.append(("💡", f"Cut discretionary spend by 20% to save {fmt(savings_opp, currency)}.", "info"))
    if goal_rate < 50 and goals:
        recs.append(("🎯", "Boost savings goal contributions this week.", "info"))
    if stats["health_score"] >= 80:
        recs.append(("✅", "Excellent financial health — consider investing surplus.", "ok"))
    if not recs:
        recs.append(("🤖", "Keep logging transactions daily for sharper AI predictions.", "info"))

    return {
        "insight": insight,
        "savings_text": savings_text,
        "savings_opp": savings_opp,
        "risk": risk,
        "risk_color": risk_color,
        "predicted_balance": predicted_balance,
        "confidence": confidence,
        "goal_rate": round(goal_rate, 1),
        "growth_pct": round(growth, 1),
        "recommendations": recs,
        "health_score": stats["health_score"],
    }
