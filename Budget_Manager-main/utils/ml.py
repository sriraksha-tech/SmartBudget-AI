import pandas as pd
from sklearn.linear_model import LinearRegression


def predict_expenses(expense_df, months_ahead=3):
    if expense_df.empty or len(expense_df) < 3:
        return None, "Need at least 3 expense records for prediction."

    df = expense_df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["month_idx"] = (df["date"].dt.year - df["date"].dt.year.min()) * 12 + df["date"].dt.month
    monthly = df.groupby("month_idx")["amount"].sum().reset_index()

    if len(monthly) < 2:
        return None, "Insufficient monthly data."

    X = monthly[["month_idx"]].values
    y = monthly["amount"].values
    model = LinearRegression()
    model.fit(X, y)

    last_idx = monthly["month_idx"].max()
    predictions = []
    for i in range(1, months_ahead + 1):
        idx = last_idx + i
        pred = max(model.predict([[idx]])[0], 0)
        predictions.append({"month_offset": i, "predicted_expense": round(pred, 2)})

    return predictions, None


def predict_savings(income_df, expense_df, months_ahead=3):
    if income_df.empty:
        return None, "Add income data for savings prediction."

    inc = income_df.copy()
    exp = expense_df.copy() if not expense_df.empty else pd.DataFrame(columns=["amount", "date"])
    inc["date"] = pd.to_datetime(inc["date"])
    if not exp.empty:
        exp["date"] = pd.to_datetime(exp["date"])

    avg_income = inc["amount"].mean()
    avg_expense = exp["amount"].mean() if not exp.empty else 0
    monthly_savings = avg_income - avg_expense

    forecast = []
    cumulative = 0
    for i in range(1, months_ahead + 1):
        cumulative += monthly_savings
        forecast.append({"month_offset": i, "projected_savings": round(cumulative, 2)})

    return forecast, None


def spending_pattern_analysis(expense_df):
    if expense_df.empty:
        return {}

    df = expense_df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["dow"] = df["date"].dt.day_name()
    df["week"] = df["date"].dt.isocalendar().week.astype(int)

    by_category = df.groupby("category")["amount"].agg(["sum", "mean", "count"]).round(2)
    by_dow = df.groupby("dow")["amount"].sum().sort_values(ascending=False)
    weekly = df.groupby("week")["amount"].sum()

    trend = "stable"
    if len(weekly) >= 2:
        if weekly.iloc[-1] > weekly.iloc[-2] * 1.2:
            trend = "increasing"
        elif weekly.iloc[-1] < weekly.iloc[-2] * 0.8:
            trend = "decreasing"

    return {
        "top_category": by_category["sum"].idxmax(),
        "top_category_amount": float(by_category["sum"].max()),
        "avg_transaction": float(df["amount"].mean()),
        "busiest_day": by_dow.index[0] if len(by_dow) else "N/A",
        "weekly_trend": trend,
        "category_breakdown": by_category["sum"].to_dict(),
    }


def detect_unusual_spending(expense_df, threshold=2.0):
    if expense_df.empty or len(expense_df) < 5:
        return []

    df = expense_df.copy()
    mean = df["amount"].mean()
    std = df["amount"].std()
    if std == 0:
        return []

    unusual = df[df["amount"] > mean + threshold * std]
    return unusual.to_dict("records")
