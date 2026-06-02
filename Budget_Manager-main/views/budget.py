import streamlit as st
from datetime import date

import services.data as db
from components import ui
from services import offline_sync
from services.data import EXPENSE_CATEGORIES
from utils.currency import fmt
from utils.sync_status import get_sync_status


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    today = date.today()
    ui.page_header("Budget", "Budget Planning", "Set limits, track utilization, get alerts.")
    sync = get_sync_status(st.session_state, uid)
    if not sync.online:
        if sync.pending:
            st.warning(f"{sync.pending} queued offline — will sync when online")
        else:
            st.warning("🔴 Offline Mode")
    elif sync.pending:
        st.info(f"{sync.pending} pending item(s) waiting to sync")
    else:
        st.success("All data synced")

    tab1, tab2 = st.tabs(["🎯 Set Budget", "📊 Utilization"])

    with tab1:
        with st.form("add_budget"):
            c1, c2, c3 = st.columns(3)
            with c1:
                category = st.selectbox("Category", EXPENSE_CATEGORIES)
            with c2:
                amount = st.number_input(f"Budget ({currency})", min_value=0.0, step=100.0)
            with c3:
                month = st.number_input("Month", 1, 12, today.month)
                year = st.number_input("Year", 2020, 2035, today.year)
            if st.form_submit_button("Save Budget", use_container_width=True):
                try:
                    effective_online = st.session_state.get("is_online", True)
                    force_offline = not effective_online
                    _, queued = offline_sync.safe_add_budget(
                        uid, category, amount, int(month), int(year),
                        force_offline=force_offline,
                        effective_online=effective_online,
                    )
                    db.check_badges(uid, {"budget_count": len(db.get_budgets(uid, int(month), int(year)))})
                    if queued:
                        st.success("Synced ✓")
                        st.caption("Queued offline — will sync when online")
                    else:
                        st.success("Synced ✓")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

        budgets = db.get_budgets(uid, today.month, today.year)
        if budgets:
            st.markdown("**Current Month Budgets**")
            for b in budgets:
                c1, c2 = st.columns([4, 1])
                with c1:
                    st.write(f"**{b['category']}** — {fmt(b['amount'], currency)}")
                with c2:
                    if st.button("🗑️", key=f"del_b_{b['id']}"):
                        db.delete_budget(b["id"], uid)
                        st.rerun()

    with tab2:
        month = st.number_input("Month", 1, 12, today.month, key="bud_m")
        year = st.number_input("Year", 2020, 2035, today.year, key="bud_y")
        util, exceeded = db.budget_utilization(uid, int(month), int(year))

        if not util:
            st.info("No budgets set for this period.")
        else:
            for item in util:
                color = "#ff4757" if item["exceeded"] else "#00d09c"
                st.markdown(f"""<div class="panel-card">
                <div style="display:flex;justify-content:space-between;margin-bottom:.5rem;">
                <strong>{item['category']}</strong>
                <span style="color:{color};">{item['utilization_pct']:.0f}% used</span></div>
                <div style="font-size:.85rem;opacity:.8;">Spent {fmt(item['spent'], currency)} of {fmt(item['budget'], currency)} · Remaining {fmt(item['remaining'], currency)}</div>
                </div>""", unsafe_allow_html=True)
                st.progress(min(item["utilization_pct"] / 100, 1.0))

            if exceeded:
                for e in exceeded:
                    ui.insight_box(f"🚨 {e['category']} exceeded by {fmt(e['over_by'], currency)}!", "warn")
