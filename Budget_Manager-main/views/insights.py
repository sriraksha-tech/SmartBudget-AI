import streamlit as st
from datetime import date, timedelta

import pandas as pd
import services.data as db
from components import charts, ui
from utils.currency import fmt
from utils.ml import detect_unusual_spending, predict_expenses, predict_savings, spending_pattern_analysis


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    theme = user.get("theme", "dark")
    ui.page_header("Insights", "Smart Insights", "AI-powered spending intelligence and forecasts.")

    stats = db.get_dashboard_stats(uid)
    inc_df = db.income_df(uid)
    exp_df = db.expense_df(uid)

    c1, c2, c3 = st.columns(3)
    with c1:
        ui.metric_card("Health Score", f"{stats['health_score']}/100", "🩺")
    with c2:
        ratio = f"{stats['monthly_expense']/stats['monthly_income']*100:.1f}%" if stats["monthly_income"] else "N/A"
        ui.metric_card("Spend Ratio", ratio, "📊")
    with c3:
        ui.metric_card("Savings Rate", f"{stats['savings_pct']:.1f}%", "💰")

    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Analysis", "📈 Trends", "🤖 ML Forecast", "📅 Weekly / Monthly"])

    with tab1:
        if stats["monthly_income"] > 0:
            ratio = stats["monthly_expense"] / stats["monthly_income"] * 100
            if ratio > 80:
                ui.insight_box(f"⚠️ Overspending detected: {ratio:.1f}% of income used.", "warn")
            elif ratio > 60:
                ui.insight_box(f"💡 Moderate spending at {ratio:.1f}%. Room to optimize.", "info")
            else:
                ui.insight_box(f"✅ Excellent control at {ratio:.1f}% spend ratio.", "ok")

        if not exp_df.empty:
            patterns = spending_pattern_analysis(exp_df)
            ui.insight_box(
                f"Top category: <b>{patterns['top_category']}</b> ({fmt(patterns['top_category_amount'], currency)}). "
                f"Weekly trend: <b>{patterns['weekly_trend']}</b>. Busiest: {patterns['busiest_day']}.", "info")

            unusual = detect_unusual_spending(exp_df)
            if unusual:
                ui.insight_box(f"🚨 {len(unusual)} unusual transaction(s) detected (statistical outliers).", "warn")
                for u in unusual[:3]:
                    st.caption(f"• {u.get('category','?')} — {fmt(u['amount'], currency)} on {u['date']}")

    with tab2:
        if exp_df.empty:
            st.info("Add expenses for trend analysis.")
        else:
            exp_df = exp_df.copy()
            exp_df["date"] = pd.to_datetime(exp_df["date"])
            exp_df["week"] = exp_df["date"].dt.isocalendar().week.astype(int)
            weekly = exp_df.groupby("week")["amount"].sum().reset_index()
            st.plotly_chart(charts.line_chart(weekly, "week", "amount", theme=theme), use_container_width=True)

            exp_df["month"] = exp_df["date"].dt.to_period("M").astype(str)
            monthly = exp_df.groupby("month")["amount"].sum().reset_index()
            st.plotly_chart(charts.bar_chart(monthly, "month", "amount", theme=theme), use_container_width=True)

    with tab3:
        pred_exp, err = predict_expenses(exp_df)
        pred_sav, err2 = predict_savings(inc_df, exp_df)
        if pred_exp:
            st.markdown("**Expense Forecast (next 3 months)**")
            st.dataframe(pd.DataFrame(pred_exp), hide_index=True)
        else:
            st.caption(err or "")
        if pred_sav:
            st.markdown("**Savings Forecast**")
            st.dataframe(pd.DataFrame(pred_sav), hide_index=True)
        else:
            st.caption(err2 or "")

    with tab4:
        today = date.today()
        week_start = (today - timedelta(days=today.weekday())).isoformat()
        from utils.helpers import month_range

        month_start, month_end = month_range()

        week_exp = db.get_expenses(uid, week_start, today.isoformat())
        month_exp = db.get_expenses(uid, month_start, month_end)
        week_total = sum(e["amount"] for e in week_exp)
        month_total = sum(e["amount"] for e in month_exp)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**This Week:** {fmt(week_total, currency)} ({len(week_exp)} txns)")
        with c2:
            st.markdown(f"**This Month:** {fmt(month_total, currency)} ({len(month_exp)} txns)")
