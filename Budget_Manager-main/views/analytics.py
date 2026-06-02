import streamlit as st
from datetime import date

import pandas as pd
import services.data as db
from components import charts, ui
from utils.currency import fmt


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    theme = user.get("theme", "dark")
    ui.page_header("Analytics", "Analytics Dashboard", "Deep-dive charts, cashflow & category intelligence.")

    inc_df = db.income_df(uid)
    exp_df = db.expense_df(uid)

    if inc_df.empty and exp_df.empty:
        st.info("Add data to unlock analytics.")
        return

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown("**Expense by Category**")
        if not exp_df.empty:
            cat = exp_df.groupby("category")["amount"].sum().reset_index()
            st.plotly_chart(charts.pie_chart(cat, "category", "amount", theme), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown("**Monthly Expenses**")
        if not exp_df.empty:
            exp_df = exp_df.copy()
            exp_df["date"] = pd.to_datetime(exp_df["date"])
            exp_df["month"] = exp_df["date"].dt.to_period("M").astype(str)
            monthly = exp_df.groupby("month")["amount"].sum().reset_index()
            st.plotly_chart(charts.bar_chart(monthly, "month", "amount", theme=theme), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.markdown("**Income vs Expense**")
    fig = charts.cashflow_chart(inc_df, exp_df, theme)
    if fig:
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if not exp_df.empty:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown("**Spending Trend (Line)**")
        exp_df["date"] = pd.to_datetime(exp_df["date"])
        exp_df["month"] = exp_df["date"].dt.to_period("M").astype(str)
        trend = exp_df.groupby("month")["amount"].sum().reset_index()
        st.plotly_chart(charts.line_chart(trend, "month", "amount", theme=theme), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.markdown("**Search & Filter Transactions**")
    q = st.text_input("Search", placeholder="Category, source, notes…")
    tx_type = st.selectbox("Type", ["All", "Income", "Expense"])
    rows = db.search_transactions(uid, q, tx_type)
    if rows:
        display = [{"Type": r["type"], "Description": r.get("description", ""), "Amount": fmt(r["amount"], currency),
                    "Date": r["date"]} for r in rows]
        st.dataframe(display, use_container_width=True, hide_index=True)
    else:
        st.caption("No matching transactions.")
    st.markdown("</div>", unsafe_allow_html=True)
