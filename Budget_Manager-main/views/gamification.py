import streamlit as st

import services.data as db
from components import ui
from services.data import BADGES


def render(user):
    uid = user["id"]
    ui.page_header("Rewards", "Gamification", "Streaks, badges & financial score rewards.")

    streak = db.get_streak(uid)
    achievements = db.get_achievements(uid)
    user = st.session_state.user

    c1, c2, c3 = st.columns(3)
    with c1:
        ui.metric_card("🔥 Streak", f"{streak['streak_count']} days", "🔥")
    with c2:
        ui.metric_card("Points", str(streak.get("total_points", 0)), "⭐")
    with c3:
        ui.metric_card("Financial Score", f"{user.get('financial_score', 50)}/100", "🩺")

    st.markdown("**🏆 Achievements**")
    earned_names = {a["badge_name"] for a in achievements}

    cols = st.columns(3)
    for i, (name, icon, desc, _, _) in enumerate(BADGES):
        earned = name in earned_names
        opacity = "1" if earned else "0.35"
        border = "2px solid #00d09c" if earned else "1px solid rgba(255,255,255,0.06)"
        with cols[i % 3]:
            st.markdown(f"""<div class="panel-card" style="opacity:{opacity};border:{border};text-align:center;">
            <div style="font-size:2rem;">{icon}</div>
            <strong>{name}</strong>
            <div style="font-size:.78rem;margin-top:.25rem;">{desc}</div>
            <div style="font-size:.72rem;margin-top:.5rem;">{'✅ Earned' if earned else '🔒 Locked'}</div>
            </div>""", unsafe_allow_html=True)

    if achievements:
        st.markdown("**Recent Badges**")
        for a in achievements:
            st.caption(f"{a['badge_icon']} {a['badge_name']} — {a['earned_at'][:10]}")

    ui.insight_box("💡 <b>Tip:</b> Log in daily, add transactions, set budgets, and hit savings goals to earn badges!", "info")
