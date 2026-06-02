import json
import os
from datetime import datetime

import streamlit as st

import services.data as db
from components import ai_insights, ui
from database.db import get_db
from utils.currency import fmt


def _rule_based_advisor(user, question):
    uid = user["id"]
    currency = user.get("currency", "INR")
    stats = db.get_dashboard_stats(uid)
    exp_df = db.expense_df(uid)
    patterns = {}
    if not exp_df.empty:
        from utils.ml import spending_pattern_analysis
        patterns = spending_pattern_analysis(exp_df)

    q = question.lower()
    if "save" in q or "saving" in q:
        if stats["savings_pct"] < 10:
            return (f"Your savings rate is {stats['savings_pct']:.1f}%. Aim for 20% by cutting discretionary spending. "
                    f"Try the 50/30/20 rule: 50% needs, 30% wants, 20% savings.")
        return f"Great job! You're saving {stats['savings_pct']:.1f}% ({fmt(stats['savings'], currency)}/month). Consider investing surplus in SIPs."

    if "spend" in q or "expense" in q:
        if patterns:
            return (f"Your top spending category is **{patterns['top_category']}** at {fmt(patterns['top_category_amount'], currency)}. "
                    f"Trend: {patterns['weekly_trend']}. Busiest day: {patterns['busiest_day']}.")
        return "Add expense data for personalized spending analysis."

    if "budget" in q:
        util, exceeded = db.budget_utilization(uid)
        if exceeded:
            cats = ", ".join(e["category"] for e in exceeded)
            return f"⚠️ Budget exceeded in: {cats}. Review these categories immediately."
        return "Your budgets look healthy this month. Keep tracking daily."

    if "invest" in q:
        port = db.portfolio_summary(uid)
        if port["count"] == 0:
            return "Start investing with a small SIP. Diversify across mutual funds, stocks, and fixed deposits."
        return f"Portfolio: {fmt(port['total_current'], currency)} (P&L: {port['pnl_pct']:+.1f}%). Rebalance quarterly."

    return (f"**Financial Snapshot:** Balance {fmt(stats['balance'], currency)}, "
            f"Health Score {stats['health_score']}/100. "
            f"Monthly: +{fmt(stats['monthly_income'], currency)} / -{fmt(stats['monthly_expense'], currency)}. "
            "Ask about savings, spending, budgets, or investments!")


def _call_openai(messages):
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=500,
        )
        return resp.choices[0].message.content
    except Exception:
        return None


def _call_anthropic(messages):
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        system = messages[0]["content"] if messages[0]["role"] == "system" else ""
        user_msgs = [m for m in messages if m["role"] != "system"]
        resp = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=500,
            system=system,
            messages=[{"role": m["role"], "content": m["content"]} for m in user_msgs if m["role"] in ("user", "assistant")],
        )
        return resp.content[0].text
    except Exception:
        return None


def _save_chat(user_id, role, content):
    with get_db() as conn:
        conn.execute(
            "INSERT INTO ai_chat_history (user_id, role, content) VALUES (?,?,?)",
            (user_id, role, content),
        )


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    ui.page_header("AI Advisor", "SmartBudget AI Chat", "Your personal AI financial coach.")

    if not st.session_state.get("is_online", True):
        ui.insight_box(
            "You are <b>offline</b>. Cloud AI APIs are unavailable; responses use local Smart Rules only.",
            "warn",
        )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    stats = db.get_dashboard_stats(uid)
    copilot = ai_insights.compute_copilot_insights(uid, stats, currency)

    col_copilot, col_chat = st.columns([1, 1.5])
    with col_copilot:
        ui.ai_copilot_panel(copilot, currency)

    with col_chat:
        st.markdown('<div class="panel-card" style="min-height:420px;">', unsafe_allow_html=True)
        st.caption(f"Health Score: {stats['health_score']}/100 · Powered by AI + Smart Rules")

        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        suggestions = ["How can I save more?", "Analyze my spending", "Budget tips", "Investment advice"]
        cols = st.columns(4)
        for i, s in enumerate(suggestions):
            if cols[i].button(s, key=f"sug_{i}"):
                st.session_state.pending_q = s

        prompt = st.chat_input("Ask about your finances…")
        if "pending_q" in st.session_state:
            prompt = st.session_state.pop("pending_q")

        if prompt:
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            _save_chat(uid, "user", prompt)

            context = _rule_based_advisor(user, prompt)
            system_msg = {
                "role": "system",
                "content": ("You are SmartBudget AI, a concise financial advisor. "
                            f"User context: {context}. Give actionable, friendly advice in 3-5 sentences."),
            }
            messages = [system_msg] + st.session_state.chat_history[-6:]

            if st.session_state.get("is_online", True):
                reply = _call_openai(messages) or _call_anthropic(messages) or context
            else:
                reply = context
            st.session_state.chat_history.append({"role": "assistant", "content": reply})
            _save_chat(uid, "assistant", reply)
            st.rerun()

        if not os.environ.get("OPENAI_API_KEY") and not os.environ.get("ANTHROPIC_API_KEY"):
            ui.insight_box("💡 Running in <b>Smart Rules Mode</b>. Set OPENAI_API_KEY or ANTHROPIC_API_KEY for full AI.", "info")

        st.markdown("</div>", unsafe_allow_html=True)
