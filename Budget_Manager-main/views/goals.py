import streamlit as st
from datetime import date

import services.data as db
from components import ui
from utils.currency import fmt


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    ui.page_header("Goals", "Savings Goals", "Set targets, track progress, achieve dreams.")

    tab1, tab2 = st.tabs(["➕ Create Goal", "📊 Progress"])

    with tab1:
        with st.form("add_goal"):
            name = st.text_input("Goal Name", placeholder="Emergency Fund, Vacation…")
            c1, c2 = st.columns(2)
            with c1:
                target = st.number_input(f"Target ({currency})", min_value=0.0, step=100.0)
            with c2:
                deadline = st.date_input("Deadline", value=date.today().replace(year=date.today().year + 1))
            if st.form_submit_button("Create Goal", use_container_width=True):
                try:
                    db.add_goal(uid, name, target, deadline.isoformat())
                    st.success(f"Goal '{name}' created!")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

    with tab2:
        goals = db.get_goals(uid)
        if not goals:
            st.info("No goals yet. Create your first savings goal!")
        for g in goals:
            pct = min(g["current_amount"] / g["target_amount"] * 100, 100) if g["target_amount"] else 0
            done = "✅" if g["completed"] else ""
            st.markdown(f"""<div class="panel-card">
            <div style="display:flex;justify-content:space-between;">
            <strong>{done} {g['name']}</strong>
            <span>{pct:.0f}%</span></div>
            <div style="font-size:.85rem;margin:.5rem 0;">{fmt(g['current_amount'], currency)} / {fmt(g['target_amount'], currency)}</div>
            <div style="font-size:.78rem;opacity:.7;">Deadline: {g['deadline'] or 'None'}</div>
            </div>""", unsafe_allow_html=True)
            st.progress(pct / 100)

            c1, c2, c3 = st.columns([2, 1, 1])
            with c1:
                add_amt = st.number_input("Add savings", min_value=0.0, step=50.0, key=f"ga_{g['id']}")
            with c2:
                if st.button("Add", key=f"gadd_{g['id']}"):
                    db.update_goal(g["id"], uid, current_amount=g["current_amount"] + add_amt)
                    if g["current_amount"] + add_amt >= g["target_amount"]:
                        db.award_badge(uid, "Goal Getter")
                    st.rerun()
            with c3:
                if st.button("Delete", key=f"gdel_{g['id']}"):
                    db.delete_goal(g["id"], uid)
                    st.rerun()

        due = db.goals_due_soon(uid)
        for g in due:
            ui.insight_box(f"⏰ Goal '{g['name']}' deadline approaching: {g['deadline']}", "warn")
