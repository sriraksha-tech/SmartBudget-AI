"""ML Predictions — expense forecast, budget risk, savings outlook."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components import charts, ui
from services import ml_predictor
from utils.currency import fmt


def _confidence_bar(confidence: float, theme: str) -> None:
    pct = max(0.0, min(100.0, confidence))
    color = "#00D09C" if theme == "dark" else "#059669"
    st.markdown(
        f"""<div style="margin:0.5rem 0 0.75rem;">
        <div style="display:flex;justify-content:space-between;font-size:0.72rem;color:var(--muted);margin-bottom:0.25rem;">
        <span>Model confidence</span><span>{pct:.0f}%</span></div>
        <div style="background:rgba(148,163,184,0.2);border-radius:999px;height:8px;overflow:hidden;">
        <div style="width:{pct}%;height:100%;background:{color};border-radius:999px;"></div>
        </div></div>""",
        unsafe_allow_html=True,
    )


def _risk_badge(risk_level: str) -> str:
    colors = {
        "Low Risk": ("rgba(0,208,156,0.15)", "#00D09C"),
        "Medium Risk": ("rgba(251,191,36,0.15)", "#fbbf24"),
        "High Risk": ("rgba(248,113,113,0.15)", "#f87171"),
    }
    bg, fg = colors.get(risk_level, ("rgba(148,163,184,0.15)", "#94a3b8"))
    return (
        f'<span style="display:inline-block;padding:0.35rem 0.85rem;border-radius:100px;'
        f'font-size:0.78rem;font-weight:700;background:{bg};color:{fg};">{risk_level}</span>'
    )


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    theme = user.get("theme", "dark")

    ui.page_header(
        "ML Predictions",
        "Predictive Finance Engine",
        "Forecasts trained on your real income, expense, and budget history.",
    )

    preds = ml_predictor.get_all_predictions(uid)
    exp = preds["expense"]
    risk = preds["budget_risk"]
    savings = preds["savings"]

    # ── Summary KPI row ─────────────────────────────────────────────────────
    c1, c2, c3 = st.columns(3)
    with c1:
        val = fmt(exp["predicted_amount"], currency) if exp["ok"] else "—"
        ui.kpi_card(
            "Next Month Expenses",
            val,
            icon="📉",
            trend=exp.get("trend", "").title() if exp.get("trend") else None,
            trend_dir="up" if exp.get("trend") == "increasing" else "down" if exp.get("trend") == "decreasing" else "neutral",
            icon_bg="rgba(255,71,87,0.12)",
        )
    with c2:
        ui.kpi_card(
            "Budget Risk",
            risk.get("risk_level", "—") if risk["ok"] else "—",
            icon="⚠️",
            trend=f"{risk.get('probability', 0)}% likelihood" if risk["ok"] else None,
            trend_dir="down" if risk.get("risk_level") == "Low Risk" else "up",
            icon_bg="rgba(251,191,36,0.12)",
        )
    with c3:
        f1 = savings["forecasts"][0]["projected_savings"] if savings["ok"] and savings["forecasts"] else 0
        ui.kpi_card(
            "Savings (+1 mo)",
            fmt(f1, currency) if savings["ok"] else "—",
            icon="💰",
            trend=f"Net {fmt(savings.get('monthly_net', 0), currency)}/mo" if savings["ok"] else None,
            icon_bg="rgba(0,212,146,0.12)",
        )

    ui.spacer("md")

    # ── Expense prediction ────────────────────────────────────────────────────
    ui.section_header("Expense Prediction", "Next month · trend · history")
    col_a, col_b = st.columns([1.2, 1])

    with col_a:
        ui.glass_panel("Forecast")
        if not exp["ok"]:
            st.info(exp["message"])
        else:
            if exp.get("message"):
                st.caption(exp["message"])
            st.markdown(
                f"<p style='font-size:1.75rem;font-weight:800;margin:0.25rem 0;'>{fmt(exp['predicted_amount'], currency)}</p>",
                unsafe_allow_html=True,
            )
            trend_icon = {"increasing": "↑", "decreasing": "↓", "stable": "→"}.get(exp["trend"], "→")
            st.markdown(
                f"<p style='color:var(--muted);font-size:0.85rem;'>Trend: {trend_icon} {exp['trend'].title()} · Model: {exp.get('model', 'n/a')}</p>",
                unsafe_allow_html=True,
            )
            _confidence_bar(exp["confidence"], theme)
        ui.close_panel()

    with col_b:
        ui.glass_panel("Monthly expense history")
        if exp.get("history"):
            hist_df = pd.DataFrame(exp["history"])
            fig = charts.bar_chart(hist_df, "period", "amount", theme=theme)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("Add expenses to see history.")
        ui.close_panel()

    ui.spacer("md")

    # ── Budget risk ───────────────────────────────────────────────────────────
    ui.section_header("Budget Overspending Risk", "Probability · utilization")
    r1, r2 = st.columns(2)

    with r1:
        ui.glass_panel("Risk assessment")
        if not risk["ok"]:
            st.info(risk["message"])
        else:
            st.markdown(_risk_badge(risk["risk_level"]), unsafe_allow_html=True)
            st.markdown(
                f"<p style='margin-top:0.75rem;font-size:0.9rem;'>Estimated probability: <b>{risk['probability']}%</b></p>",
                unsafe_allow_html=True,
            )
            _confidence_bar(risk["confidence"], theme)
            for factor in risk.get("factors", []):
                st.markdown(f"- {factor}")
        ui.close_panel()

    with r2:
        ui.glass_panel("Current month utilization")
        if risk["ok"]:
            util = risk.get("utilization_pct", 0)
            proj = risk.get("projected_utilization_pct", 0)
            layout = charts.get_layout(theme, height=220)
            fig = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=util,
                    title={"text": "Budget used %"},
                    gauge={
                        "axis": {"range": [0, 150]},
                        "bar": {"color": "#00D09C" if util < 85 else "#fbbf24" if util < 100 else "#f87171"},
                        "steps": [
                            {"range": [0, 70], "color": "rgba(0,212,146,0.12)"},
                            {"range": [70, 100], "color": "rgba(251,191,36,0.12)"},
                            {"range": [100, 150], "color": "rgba(248,113,113,0.12)"},
                        ],
                    },
                )
            )
            fig.update_layout(**layout)
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"Projected month-end: {proj}% of total budget")
        else:
            st.caption("Set monthly budgets to enable risk scoring.")
        ui.close_panel()

    ui.spacer("md")

    # ── Savings forecast ────────────────────────────────────────────────────────
    ui.section_header("Savings Forecast", "1 · 3 · 6 month outlook")
    s1, s2 = st.columns([1, 1.2])

    with s1:
        ui.glass_panel("Projected balance")
        if not savings["ok"]:
            st.info(savings["message"])
        else:
            st.caption(f"Current balance: {fmt(savings['current_balance'], currency)}")
            st.caption(
                f"Avg income {fmt(savings['avg_income'], currency)} · "
                f"Avg expense {fmt(savings['avg_expense'], currency)} · "
                f"Net {fmt(savings['monthly_net'], currency)}/mo"
            )
            _confidence_bar(savings["confidence"], theme)
            for row in savings["forecasts"]:
                st.markdown(
                    f"**{row['label']}** — {fmt(row['projected_savings'], currency)}",
                )
        ui.close_panel()

    with s2:
        ui.glass_panel("Growth trajectory")
        if savings["ok"] and savings["forecasts"]:
            fc_df = pd.DataFrame(savings["forecasts"])
            fc_df["label"] = fc_df["months"].astype(str) + " mo"
            fig = charts.line_chart(fc_df, "label", "projected_savings", theme=theme)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("Income data required for savings forecast.")
        ui.close_panel()
