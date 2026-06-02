import streamlit as st

from auth.auth import get_all_users
from components import ui
from database.db import get_db
import services.data as db


def render(user):
    if not user.get("is_admin"):
        st.error("Access denied. Admin privileges required.")
        return

    ui.page_header("Admin", "Admin Panel", "System overview, user management & monitoring.")

    tab1, tab2, tab3 = st.tabs(["👥 Users", "📊 System Stats", "🔔 System Alerts"])

    with tab1:
        users = get_all_users()
        st.dataframe(users, use_container_width=True, hide_index=True)
        st.caption(f"Total users: {len(users)}")

    with tab2:
        with get_db() as conn:
            stats = {
                "Users": conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"],
                "Income Records": conn.execute("SELECT COUNT(*) as c FROM income").fetchone()["c"],
                "Expense Records": conn.execute("SELECT COUNT(*) as c FROM expenses").fetchone()["c"],
                "Budgets": conn.execute("SELECT COUNT(*) as c FROM budgets").fetchone()["c"],
                "Goals": conn.execute("SELECT COUNT(*) as c FROM goals").fetchone()["c"],
                "Investments": conn.execute("SELECT COUNT(*) as c FROM investments").fetchone()["c"],
                "Loans": conn.execute("SELECT COUNT(*) as c FROM loans").fetchone()["c"],
                "Bills": conn.execute("SELECT COUNT(*) as c FROM reminders").fetchone()["c"],
                "Notifications": conn.execute("SELECT COUNT(*) as c FROM notifications").fetchone()["c"],
            }
        c1, c2, c3 = st.columns(3)
        items = list(stats.items())
        for i, (k, v) in enumerate(items):
            with [c1, c2, c3][i % 3]:
                ui.metric_card(k, str(v), "📊")

    with tab3:
        with get_db() as conn:
            recent = conn.execute(
                "SELECT title, message, created_at FROM notifications ORDER BY created_at DESC LIMIT 15"
            ).fetchall()
        for r in recent:
            st.caption(f"**{r['title']}** — {r['message']} ({r['created_at'][:16]})")
