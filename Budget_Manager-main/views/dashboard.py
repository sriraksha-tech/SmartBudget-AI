import streamlit as st

import services.data as db
from components import ai_insights, charts, ui
from utils.currency import fmt


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    theme = user.get("theme", "dark")
    name = user.get("full_name") or user.get("username", "")

    stats = db.get_dashboard_stats(uid)
    db.update_streak(uid)
    copilot = ai_insights.compute_copilot_insights(uid, stats, currency)

    inc_df = db.income_df(uid)
    exp_df = db.expense_df(uid)
    goals = db.get_goals(uid)

    # ── Judge-first impression bar ────────────────────────────────────────────
    ui.dashboard_judge_bar(name)

    # ── Executive Hero ────────────────────────────────────────────────────────
    ui.hero_premium(
        name, stats["balance"], stats["health_score"], copilot["growth_pct"],
        stats["monthly_income"], stats["monthly_expense"], stats["savings_pct"], currency,
    )

    # ── AI Command Center ───────────────────────────────────────────────────────
    ui.command_center(copilot, currency)

    # ── KPI Strip ───────────────────────────────────────────────────────────────
    ui.section_header("Key Performance Indicators", "Real-time financial metrics")
    c1, c2 = st.columns(2, gap="medium")
    c3, c4 = st.columns(2, gap="medium")
    with c1:
        ui.kpi_card(
            "Monthly Income",
            fmt(stats["monthly_income"], currency),
            "📈",
            trend=f"{copilot['growth_pct']:+.1f}% MoM",
            trend_dir="up" if copilot["growth_pct"] >= 0 else "down",
            icon_bg="rgba(0,255,163,0.1)",
            delay=0,
        )
    with c2:
        ui.kpi_card(
            "Monthly Expenses",
            fmt(stats["monthly_expense"], currency),
            "📉",
            trend="Current period",
            trend_dir="neutral",
            icon_bg="rgba(255,71,87,0.1)",
            delay=100,
        )
    with c3:
        ui.kpi_card(
            "Net Savings",
            fmt(stats["savings"], currency),
            "💎",
            trend=f"{stats['savings_pct']:.1f}% rate",
            trend_dir="up" if stats["savings"] >= 0 else "down",
            icon_bg="rgba(79,143,247,0.1)",
            delay=200,
        )
    with c4:
        ui.kpi_card(
            "Health Score",
            f"{stats['health_score']}/100",
            "🩺",
            trend="AI-powered",
            trend_dir="up" if stats["health_score"] >= 70 else "down",
            icon_bg="rgba(139,92,246,0.1)",
            delay=300,
        )

    ui.spacer("md")

    # ── Intelligence Row ────────────────────────────────────────────────────────
    ui.section_header("AI Intelligence Layer", "Copilot · Health · Goals")
    col_ai, col_health = st.columns(2, gap="medium")
    col_goal = st.columns(1)[0]

    with col_ai:
        ui.ai_copilot_panel(copilot, currency)

    with col_health:
        ui.glass_panel("Financial Health Gauge")
        st.plotly_chart(charts.health_gauge(stats["health_score"], theme), use_container_width=True)
        ui.close_panel()

    with col_goal:
        ui.glass_panel("Savings Goal Progress")
        if goals:
            active = [g for g in goals if not g["completed"]]
            if active:
                g = active[0]
                pct = min(g["current_amount"] / g["target_amount"] * 100, 100) if g["target_amount"] else 0
                st.markdown(f"<p style='font-weight:600;font-size:0.88rem;margin-bottom:0.5rem;'>{g['name']}</p>", unsafe_allow_html=True)
                st.plotly_chart(charts.goal_progress_ring(pct, theme), use_container_width=True)
                st.markdown(
                    f"<p style='text-align:center;font-size:0.78rem;color:var(--muted);margin-top:0.5rem;'>"
                    f"{fmt(g['current_amount'], currency)} / {fmt(g['target_amount'], currency)}</p>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown("<p style='color:var(--accent);font-weight:600;'>All goals completed ✦</p>", unsafe_allow_html=True)
                st.plotly_chart(charts.goal_progress_ring(100, theme), use_container_width=True)
        else:
            st.plotly_chart(charts.goal_progress_ring(0, theme), use_container_width=True)
            st.caption("Create a savings goal to track progress.")
        ui.close_panel()

    if stats["budget_exceeded"]:
        for b in stats["budget_exceeded"]:
            ui.insight_box(f"⚠️ Budget exceeded in <b>{b['category']}</b> by {fmt(b['over_by'], currency)}", "warn")

    ui.spacer("md")

    # ── Analytics Grid ──────────────────────────────────────────────────────────
    ui.section_header("Analytics & Patterns", "Visual intelligence across your portfolio")
    col_hm, col_pie = st.columns(2, gap="medium")
    with col_hm:
        ui.glass_panel("Spending Heatmap")
        hm = charts.spending_heatmap(exp_df, theme)
        if hm:
            st.plotly_chart(hm, use_container_width=True)
        else:
            st.caption("Add expenses to unlock heatmap analytics.")
        ui.close_panel()
    with col_pie:
        ui.glass_panel("Expense Distribution")
        if not exp_df.empty:
            cat = exp_df.groupby("category")["amount"].sum().reset_index()
            st.plotly_chart(charts.pie_chart(cat, "category", "amount", theme), use_container_width=True)
        else:
            st.caption("No expense data yet.")
        ui.close_panel()

    col_cf, col_trend = st.columns(2, gap="medium")
    with col_cf:
        ui.glass_panel("Income vs Expense Trends")
        fig = charts.cashflow_chart(inc_df, exp_df, theme)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("Add transactions to see cashflow.")
        ui.close_panel()
    with col_trend:
        ui.glass_panel("Spending Trend")
        trend_fig = charts.trend_area_chart(exp_df, theme)
        if trend_fig:
            st.plotly_chart(trend_fig, use_container_width=True)
        else:
            st.caption("No spending trend data.")
        ui.close_panel()

    ui.spacer("md")

    # ── Executive Summary ───────────────────────────────────────────────────────
    ui.section_header("Executive Summary", "Monthly performance at a glance")
    ui.glass_panel("Period Metrics")
    ui.executive_metrics([
        ("Monthly Income", fmt(stats["monthly_income"], currency), "var(--accent)"),
        ("Monthly Expenses", fmt(stats["monthly_expense"], currency), "#ff4757"),
        ("Net Savings", fmt(stats["savings"], currency), "#4f8ff7"),
        ("Predicted EOM", fmt(copilot["predicted_balance"], currency), "#fbbf24"),
    ])
    ui.close_panel()

    ui.spacer("md")

    # ── Recommendations + Timeline ──────────────────────────────────────────────
    ui.section_header("Activity & Recommendations", "AI feed · Transaction ledger")
    col_rec, col_tx = st.columns(2, gap="medium")
    with col_rec:
        ui.recommendation_feed(copilot["recommendations"])
    with col_tx:
        txs = db.recent_transactions(uid, 8)
        ui.transaction_timeline(txs, currency)
