"""SmartBudget AI — Main Application Entry Point."""

import streamlit as st

from auth.auth import delete_session, get_user_by_id, get_user_by_session
from components.ui import apply_theme, get_theme
from database.db import init_db
from services.offline_sync import ensure_offline_tables, pending_count, sync_pending
from utils.currency import fmt
from utils.network import refresh_connection_state
from utils.notifications import unread_count
from utils.sync_status import get_sync_status

st.set_page_config(
    page_title="SmartBudget AI",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()
ensure_offline_tables()

# Restore auth on browser refresh via session token in URL.
if not st.session_state.get("authenticated", False):
    token = st.query_params.get("session")
    if token:
        u = get_user_by_session(token)
        if u:
            st.session_state.authenticated = True
            st.session_state.user = u
            if "page" in st.query_params:
                st.session_state.nav_page = st.query_params.get("page") or "Dashboard"

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user" not in st.session_state:
    st.session_state.user = None
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Dashboard"

NAV_GROUPS = {
    "Overview": [
        ("Dashboard", "🏠"),
    ],
    "Money": [
        ("Income", "💰"),
        ("Expenses", "💸"),
        ("Budget", "🎯"),
    ],
    "Intelligence": [
        ("Analytics", "📊"),
        ("Insights", "🧠"),
        ("ML Predictions", "🔮"),
        ("AI Advisor", "🤖"),
    ],
    "Wealth": [
        ("Goals", "🏁"),
        ("Bills", "📅"),
        ("Investments", "📈"),
        ("Loans", "🏦"),
    ],
    "Account": [
        ("Reports", "📋"),
        ("Rewards", "🏆"),
        ("Profile", "👤"),
    ],
}


def _nav_button(label, icon, key):
    is_active = st.session_state.nav_page == label
    btn_type = "primary" if is_active else "secondary"
    if st.button(f"{icon}  {label}", key=key, use_container_width=True, type=btn_type):
        st.session_state.nav_page = label
        st.query_params["page"] = label
        st.rerun()


def render_sidebar(user):
    apply_theme(get_theme())

    # Connection Mode control
    if "connection_mode" not in st.session_state:
        st.session_state.connection_mode = "auto"

    prev_mode = st.session_state.connection_mode
    mode_label = st.radio(
        "Connection Mode",
        ["🟢 Auto Detect", "🟢 Online", "🔴 Offline"],
        index=0 if st.session_state.connection_mode == "auto" else 1 if st.session_state.connection_mode == "online" else 2,
        key="connection_mode_ui",
    )
    st.session_state.connection_mode = "auto" if "Auto" in mode_label else "online" if "Online" in mode_label else "offline"
    if st.session_state.connection_mode != prev_mode:
        # Recompute effective status immediately; do NOT touch auth/session.
        refresh_connection_state(st.session_state, min_interval_s=0.0)

    stats_balance = 0
    health = 50
    try:
        import services.data as db
        s = db.get_dashboard_stats(user["id"])
        stats_balance = s["balance"]
        health = s["health_score"]
    except Exception:
        pass

    unread = unread_count(user["id"])
    notif_badge = f" · {unread} new" if unread else ""
    initials = (user.get("full_name") or user["username"])[:2].upper()
    display_name = user.get("full_name") or user["username"]
    sync = get_sync_status(st.session_state, user["id"])
    online = sync.online
    pending = sync.pending
    if sync.is_synced:
        status_label = "🟢 Online & Synced"
    elif online and pending:
        status_label = f"🟢 Online • {pending} pending"
    else:
        status_label = f"🔴 Offline • {pending} pending"

    st.markdown(
        f'<div style="font-size:0.72rem;font-weight:600;margin:0.35rem 0 0.5rem;padding:0.35rem 0.6rem;'
        f'border-radius:8px;text-align:center;background:rgba(255,255,255,0.04);'
        f'border:1px solid var(--border-subtle);">{status_label}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""<div style="padding:0.25rem 0 0.5rem;">
        <div class="sidebar-avatar">{initials}</div>
        <div class="sidebar-brand-text">Smart<span>Budget</span> AI</div>
        <div style="font-size:0.72rem;color:var(--muted);margin-top:0.2rem;line-height:1.35;">{display_name}</div>
        <div class="sidebar-funding">Series A · $10M Raised</div>
        </div>""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""<div class="sidebar-wallet">
        <div class="sidebar-wallet-label">Portfolio Value</div>
        <div class="sidebar-wallet-value">{fmt(stats_balance, user.get('currency','INR'))}</div>
        <div class="sidebar-wallet-footer">
        <span>Health <strong style="color:#00d492;">{health}/100</strong></span>
        <span>{"🔔 " + str(unread) + " new" if unread else "🔔 All clear"}</span>
        </div></div>""",
        unsafe_allow_html=True,
    )

    for group_name, items in NAV_GROUPS.items():
        with st.expander(group_name, expanded=(group_name in ("Overview", "Money", "Intelligence"))):
            for label, icon in items:
                _nav_button(label, icon, key=f"nav_{label}")

    if user.get("is_admin"):
        with st.expander("Admin", expanded=False):
            _nav_button("Admin", "⚙️", key="nav_Admin")

    st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)

    if st.button("🚪  Logout", use_container_width=True, key="logout_btn"):
        delete_session(st.session_state.get("session_token") or st.query_params.get("session"))
        st.query_params.pop("session", None)
        st.query_params.pop("page", None)
        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.nav_page = "Dashboard"
        st.session_state.pop("chat_history", None)
        st.rerun()

    st.markdown(
        '<div style="text-align:center;font-size:0.62rem;color:#334155;margin-top:1.25rem;letter-spacing:0.04em;">SmartBudget AI · Enterprise Edition</div>',
        unsafe_allow_html=True,
    )

    return st.session_state.nav_page


def main():
    if not st.session_state.authenticated:
        from views import auth_page
        apply_theme("dark")
        auth_page.render()
        return

    user = st.session_state.user
    if user:
        fresh = get_user_by_id(user["id"])
        if fresh:
            st.session_state.user = fresh
            user = fresh

    apply_theme(get_theme())
    refresh_connection_state(st.session_state)

    # Auto-sync when we become online and have queued items.
    if st.session_state.get("is_online", True):
        pending = pending_count(user["id"])
        if pending > 0 and (st.session_state.get("trigger_sync") or st.session_state.get("just_came_online")):
            n = sync_pending(user["id"])
            st.session_state.trigger_sync = False
            if n > 0:
                st.session_state.sync_message = f"Sync completed successfully — {n} queued record(s) synced."
                st.rerun()
        else:
            st.session_state.trigger_sync = False

    with st.sidebar:
        page = render_sidebar(user)

    sync = get_sync_status(st.session_state, user["id"])
    if not sync.online:
        st.warning(
            f"🔴 **Offline Mode** ({sync.connection_label}) — transactions will sync once internet returns."
            + (f"  \n**{sync.pending} pending item(s) waiting to sync.**" if sync.pending else "")
        )
    elif sync.pending:
        st.info(f"🟢 **Online** ({sync.connection_label}) — **{sync.pending} pending item(s) waiting to sync.**")
    else:
        st.success(f"🟢 **Online & Synced** ({sync.connection_label}) — All transactions are synced.")
    if st.session_state.get("sync_message"):
        st.success(st.session_state.sync_message)
        del st.session_state.sync_message

    pages = {
        "Dashboard": "views.dashboard",
        "Income": "views.income",
        "Expenses": "views.expense",
        "Budget": "views.budget",
        "Analytics": "views.analytics",
        "Insights": "views.insights",
        "ML Predictions": "views.ml_predictions",
        "AI Advisor": "views.ai_advisor",
        "Goals": "views.goals",
        "Bills": "views.bills",
        "Investments": "views.investments",
        "Loans": "views.loans",
        "Reports": "views.reports",
        "Rewards": "views.gamification",
        "Profile": "views.profile",
        "Admin": "views.admin",
    }

    module_path = pages.get(page, "views.dashboard")
    import importlib
    module = importlib.import_module(module_path)
    module.render(user)


if __name__ == "__main__":
    main()
