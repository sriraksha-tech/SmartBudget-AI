from datetime import date, datetime, timedelta

import pandas as pd

from database.db import get_db


def today_iso():
    return date.today().isoformat()


def month_range(year=None, month=None):
    today = date.today()
    year = year or today.year
    month = month or today.month
    start = date(year, month, 1)
    if month == 12:
        end = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        end = date(year, month + 1, 1) - timedelta(days=1)
    return start.isoformat(), end.isoformat()


def rows_to_df(rows):
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame([dict(r) for r in rows])


def calculate_emi(principal, annual_rate, tenure_months):
    if annual_rate == 0:
        return principal / tenure_months
    r = annual_rate / 12 / 100
    emi = principal * r * (1 + r) ** tenure_months / ((1 + r) ** tenure_months - 1)
    return round(emi, 2)


def financial_health_score(total_income, total_expense, savings_pct, budget_adherence=100):
    if total_income == 0 and total_expense == 0:
        return 50
    score = 0
    ratio = (total_expense / total_income * 100) if total_income > 0 else 100
    if ratio <= 50:
        score += 30
    elif ratio <= 70:
        score += 22
    elif ratio <= 80:
        score += 15
    elif ratio <= 100:
        score += 8

    if savings_pct >= 30:
        score += 30
    elif savings_pct >= 20:
        score += 24
    elif savings_pct >= 10:
        score += 16
    elif savings_pct >= 0:
        score += 8

    score += min(budget_adherence / 10, 20)
    if total_income > 0:
        score += 10
    if total_expense > 0:
        score += 10
    return min(round(score), 100)
