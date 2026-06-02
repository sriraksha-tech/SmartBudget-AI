"""
Machine Learning financial predictions from real SQLite transaction data.
Uses pandas, numpy, and scikit-learn with graceful fallbacks for sparse history.
"""

from __future__ import annotations

from datetime import date
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

import services.data as db

MIN_MONTHS_LINEAR = 2
MIN_MONTHS_RF = 4
MIN_EXPENSE_ROWS = 3


def _monthly_expense_series(user_id: int) -> pd.DataFrame:
    """Aggregate expenses by calendar month (year-month index)."""
    exp_df = db.expense_df(user_id)
    if exp_df.empty:
        return pd.DataFrame(columns=["period", "amount", "month_idx"])

    df = exp_df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    if df.empty:
        return pd.DataFrame(columns=["period", "amount", "month_idx"])

    df["period"] = df["date"].dt.to_period("M")
    monthly = df.groupby("period", as_index=False)["amount"].sum()
    monthly["period_str"] = monthly["period"].astype(str)
    base = monthly["period"].min()
    monthly["month_idx"] = (
        (monthly["period"].dt.year - base.year) * 12
        + (monthly["period"].dt.month - base.month)
    )
    return monthly


def _monthly_income_series(user_id: int) -> pd.DataFrame:
    inc_df = db.income_df(user_id)
    if inc_df.empty:
        return pd.DataFrame(columns=["period", "amount", "month_idx"])

    df = inc_df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    if df.empty:
        return pd.DataFrame(columns=["period", "amount", "month_idx"])

    df["period"] = df["date"].dt.to_period("M")
    monthly = df.groupby("period", as_index=False)["amount"].sum()
    base = monthly["period"].min()
    monthly["month_idx"] = (
        (monthly["period"].dt.year - base.year) * 12
        + (monthly["period"].dt.month - base.month)
    )
    return monthly


def _trend_label(values: list[float]) -> str:
    if len(values) < 2:
        return "stable"
    recent = values[-1]
    prior = values[-2]
    if prior <= 0:
        return "increasing" if recent > 0 else "stable"
    change = (recent - prior) / prior
    if change > 0.08:
        return "increasing"
    if change < -0.08:
        return "decreasing"
    return "stable"


def _confidence_from_samples(n_months: int, model_r2: float | None = None) -> float:
    """Map data volume (+ optional R²) to 0–100 confidence score."""
    base = min(95.0, 35.0 + n_months * 12.0)
    if model_r2 is not None and n_months >= MIN_MONTHS_LINEAR:
        base = min(98.0, base * 0.6 + max(0.0, model_r2) * 40.0)
    return round(max(15.0, min(98.0, base)), 1)


def predict_next_month_expenses(user_id: int) -> dict[str, Any]:
    """
    Predict next month's total expenses using Linear Regression or Random Forest.
    Returns predicted amount, trend, historical series, and confidence.
    """
    monthly = _monthly_expense_series(user_id)
    n = len(monthly)

    if n == 0:
        return {
            "ok": False,
            "message": "No expense history yet. Add expenses to enable prediction.",
            "predicted_amount": 0.0,
            "trend": "unknown",
            "confidence": 0.0,
            "model": None,
            "history": [],
        }

    amounts = monthly["amount"].astype(float).tolist()
    trend = _trend_label(amounts)

    if n < MIN_EXPENSE_ROWS:
        predicted = float(np.mean(amounts))
        return {
            "ok": True,
            "message": "Limited history — using average of recorded months.",
            "predicted_amount": round(max(predicted, 0.0), 2),
            "trend": trend,
            "confidence": _confidence_from_samples(n),
            "model": "average",
            "history": [
                {"period": row["period_str"], "amount": float(row["amount"])}
                for _, row in monthly.iterrows()
            ],
            "insufficient_data": True,
        }

    X = monthly[["month_idx"]].values
    y = monthly["amount"].values
    last_idx = int(monthly["month_idx"].max())
    next_idx = last_idx + 1

    model_name = "linear_regression"
    model = LinearRegression()
    model.fit(X, y)
    pred = float(model.predict([[next_idx]])[0])
    r2 = float(model.score(X, y)) if n >= MIN_MONTHS_LINEAR else None

    if n >= MIN_MONTHS_RF:
        try:
            rf = RandomForestRegressor(n_estimators=50, max_depth=4, random_state=42)
            rf.fit(X, y)
            rf_pred = float(rf.predict([[next_idx]])[0])
            if rf_pred >= 0:
                pred = (pred + rf_pred) / 2.0
                model_name = "linear_regression + random_forest"
        except Exception:
            pass

    pred = max(pred, 0.0)
    confidence = _confidence_from_samples(n, r2)

    return {
        "ok": True,
        "message": None,
        "predicted_amount": round(pred, 2),
        "trend": trend,
        "confidence": confidence,
        "model": model_name,
        "history": [
            {"period": row["period_str"], "amount": float(row["amount"])}
            for _, row in monthly.iterrows()
        ],
        "insufficient_data": n < MIN_MONTHS_RF,
    }


def predict_budget_overspend_risk(user_id: int) -> dict[str, Any]:
    """
    Estimate budget overspending risk: Low / Medium / High.
    Uses current-month pace, utilization, and historical exceed patterns.
    """
    today = date.today()
    budget_rows, exceeded_now = db.budget_utilization(user_id, today.month, today.year)

    if not budget_rows:
        return {
            "ok": False,
            "message": "No budgets set for this month. Create budgets to assess risk.",
            "risk_level": "Unknown",
            "probability": 0.0,
            "confidence": 0.0,
            "factors": [],
        }

    from calendar import monthrange
    from utils.helpers import month_range

    start, end = month_range(today.year, today.month)
    expenses = db.get_expenses(user_id, start, end)
    total_spent = sum(e["amount"] for e in expenses)
    total_budget = sum(b["budget"] for b in budget_rows)
    day_of_month = max(today.day, 1)
    days_in_month = monthrange(today.year, today.month)[1]

    projected_spend = (total_spent / day_of_month) * days_in_month if day_of_month else total_spent
    utilization = (total_spent / total_budget * 100) if total_budget > 0 else 0
    projected_util = (projected_spend / total_budget * 100) if total_budget > 0 else 0

    # Historical: how often budgets were exceeded in past 6 months
    exceed_count = 0
    months_checked = 0
    for i in range(1, 7):
        m = today.month - i
        y = today.year
        while m <= 0:
            m += 12
            y -= 1
        _, ex = db.budget_utilization(user_id, m, y)
        months_checked += 1
        if ex:
            exceed_count += 1

    hist_rate = exceed_count / months_checked if months_checked else 0

    # Score 0–1 → risk band
    score = 0.0
    factors = []

    if exceeded_now:
        score += 0.45
        factors.append(f"{len(exceeded_now)} categor(ies) already over budget")
    if projected_util > 100:
        score += 0.35
        factors.append(f"Projected month-end spend at {projected_util:.0f}% of budget")
    elif projected_util > 85:
        score += 0.2
        factors.append(f"Spending pace suggests {projected_util:.0f}% utilization")
    if utilization > 70 and day_of_month < days_in_month * 0.6:
        score += 0.15
        factors.append("High early-month spend relative to budget")
    if hist_rate >= 0.5:
        score += 0.2
        factors.append(f"Exceeded budgets in {exceed_count} of last {months_checked} months")
    elif hist_rate >= 0.33:
        score += 0.1
        factors.append("Occasional past budget overruns")

    score = min(1.0, score)
    probability = round(score * 100, 1)

    if score < 0.35:
        risk_level = "Low Risk"
    elif score < 0.65:
        risk_level = "Medium Risk"
    else:
        risk_level = "High Risk"

    confidence = round(min(92.0, 50.0 + len(budget_rows) * 5 + months_checked * 4), 1)

    return {
        "ok": True,
        "message": None,
        "risk_level": risk_level,
        "probability": probability,
        "confidence": confidence,
        "factors": factors or ["Spending is within expected range"],
        "utilization_pct": round(utilization, 1),
        "projected_utilization_pct": round(projected_util, 1),
        "categories_at_risk": len(exceeded_now),
    }


def predict_savings_forecast(user_id: int) -> dict[str, Any]:
    """
    Forecast cumulative savings at 1, 3, and 6 months from monthly net cashflow.
    """
    inc_monthly = _monthly_income_series(user_id)
    exp_monthly = _monthly_expense_series(user_id)

    if inc_monthly.empty:
        return {
            "ok": False,
            "message": "Add income records to forecast savings growth.",
            "forecasts": [],
            "monthly_net": 0.0,
            "confidence": 0.0,
            "current_balance": 0.0,
        }

    avg_income = float(inc_monthly["amount"].mean())
    avg_expense = float(exp_monthly["amount"].mean()) if not exp_monthly.empty else 0.0
    monthly_net = avg_income - avg_expense

    stats = db.get_dashboard_stats(user_id)
    current_balance = float(stats.get("balance", 0))

    # Refine net with regression if enough paired months
    confidence = _confidence_from_samples(max(len(inc_monthly), len(exp_monthly)))

    if len(inc_monthly) >= MIN_MONTHS_LINEAR and len(exp_monthly) >= MIN_MONTHS_LINEAR:
        merged = pd.merge(
            inc_monthly[["month_idx", "amount"]].rename(columns={"amount": "income"}),
            exp_monthly[["month_idx", "amount"]].rename(columns={"amount": "expense"}),
            on="month_idx",
            how="outer",
        ).fillna(0)
        merged["net"] = merged["income"] - merged["expense"]
        monthly_net = float(merged["net"].tail(3).mean()) if len(merged) >= 3 else float(merged["net"].mean())
        confidence = min(95.0, confidence + 8.0)

    horizons = [1, 3, 6]
    forecasts = []
    for months in horizons:
        cumulative = current_balance + monthly_net * months
        forecasts.append({
            "months": months,
            "label": f"{months} month" if months == 1 else f"{months} months",
            "projected_savings": round(cumulative, 2),
            "monthly_net": round(monthly_net, 2),
        })

    return {
        "ok": True,
        "message": None,
        "forecasts": forecasts,
        "monthly_net": round(monthly_net, 2),
        "confidence": round(confidence, 1),
        "current_balance": round(current_balance, 2),
        "avg_income": round(avg_income, 2),
        "avg_expense": round(avg_expense, 2),
    }


def get_all_predictions(user_id: int) -> dict[str, Any]:
    """Run all ML modules for the predictions dashboard."""
    return {
        "expense": predict_next_month_expenses(user_id),
        "budget_risk": predict_budget_overspend_risk(user_id),
        "savings": predict_savings_forecast(user_id),
    }
