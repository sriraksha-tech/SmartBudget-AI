import streamlit as st

from auth.auth import change_password, get_user_by_id, update_user_profile
from components import ui
from utils.currency import CURRENCIES, fmt
from utils.notifications import get_notifications, mark_all_read, mark_read, unread_count


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    ui.apply_theme(user.get("theme", "dark"))
    ui.page_header("Profile", "User Profile", "Manage your account, preferences & security.")

    tab1, tab2, tab3 = st.tabs(["👤 Profile", "🔐 Security", "🔔 Notifications"])

    with tab1:
        with st.form("profile"):
            full_name = st.text_input("Full Name", value=user.get("full_name") or "")
            curr = st.selectbox("Currency", list(CURRENCIES.keys()),
                                index=list(CURRENCIES.keys()).index(currency) if currency in CURRENCIES else 0)
            theme = st.selectbox("Theme", ["dark", "light"], index=0 if user.get("theme", "dark") == "dark" else 1)
            if st.form_submit_button("Save Profile", use_container_width=True):
                update_user_profile(uid, full_name=full_name, currency=curr, theme=theme)
                st.session_state.user = get_user_by_id(uid)
                st.success("Profile updated!")
                st.rerun()

        st.markdown("---")
        st.markdown(f"**Username:** {user['username']}")
        st.markdown(f"**Email:** {user['email']}")
        st.markdown(f"**Member since:** {user.get('created_at', 'N/A')[:10]}")
        st.markdown(f"**Financial Score:** {user.get('financial_score', 50)}/100")

    with tab2:
        with st.form("password"):
            old = st.text_input("Current Password", type="password")
            new = st.text_input("New Password", type="password")
            confirm = st.text_input("Confirm Password", type="password")
            if st.form_submit_button("Change Password", use_container_width=True):
                if new != confirm:
                    st.error("Passwords don't match.")
                else:
                    try:
                        change_password(uid, old, new)
                        st.success("Password changed!")
                    except Exception as e:
                        st.error(str(e))

    with tab3:
        unread = unread_count(uid)
        st.caption(f"{unread} unread notification(s)")
        if st.button("Mark All Read"):
            mark_all_read(uid)
            st.rerun()

        notifs = get_notifications(uid, limit=20)
        if not notifs:
            st.info("No notifications.")
        for n in notifs:
            read_icon = "✅" if n["is_read"] else "🔵"
            kind = {"warning": "warn", "info": "info"}.get(n["ntype"], "info")
            ui.insight_box(f"{read_icon} <b>{n['title']}</b><br>{n['message']}<br><small>{n['created_at'][:16]}</small>", kind)
            if not n["is_read"]:
                if st.button("Mark read", key=f"nr_{n['id']}"):
                    mark_read(n["id"], uid)
                    st.rerun()
