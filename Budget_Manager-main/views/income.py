import streamlit as st
from datetime import date

import services.data as db
from components import ui
from services import offline_sync
from services.data import INCOME_CATEGORIES
from utils.currency import fmt
from utils.sync_status import get_sync_status


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    ui.page_header("Income", "Income Management", "Track, edit, and analyze all income sources.")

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

    tab1, tab2, tab3 = st.tabs(["➕ Add", "📋 History", "✏️ Edit / Delete"])

    with tab1:
        with st.form("add_income"):
            c1, c2 = st.columns(2)
            with c1:
                source = st.text_input("Source", placeholder="Salary, Freelance…")
                category = st.selectbox("Category", INCOME_CATEGORIES)
            with c2:
                amount = st.number_input(f"Amount ({currency})", min_value=0.0, step=0.01)
                trans_date = st.date_input("Date", value=date.today())
            notes = st.text_area("Notes")
            if st.form_submit_button("Save Income", use_container_width=True):
                try:
                    effective_online = st.session_state.get("is_online", True)
                    force_offline = not effective_online
                    _, queued = offline_sync.safe_add_income(
                        uid, source, category, amount, trans_date.isoformat(), notes,
                        force_offline=force_offline,
                        effective_online=effective_online,
                    )
                    if not queued:
                        db.update_streak(uid)
                        db.check_badges(uid, {"income_count": len(db.get_income(uid))})
                    if queued:
                        st.success("Synced ✓")
                        st.caption("Queued offline — will sync when online")
                    else:
                        st.success("Synced ✓")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

    with tab2:
        records = db.get_income(uid)
        if not records:
            st.info("No income records yet.")
        else:
            df = [{"ID": r["id"], "Source": r["source"], "Category": r["category"],
                   "Amount": fmt(r["amount"], currency), "Date": r["date"], "Notes": r.get("notes") or ""}
                  for r in records]
            st.dataframe(df, use_container_width=True, hide_index=True)
            csv = db.income_df(uid).to_csv(index=False)
            st.download_button("Export CSV", csv, "income.csv", "text/csv")

    with tab3:
        records = db.get_income(uid)
        if not records:
            st.info("Nothing to edit.")
        else:
            sel = st.selectbox("Select record", records, format_func=lambda r: f"{r['date']} — {r['source']} ({fmt(r['amount'], currency)})")
            with st.form("edit_income"):
                source = st.text_input("Source", value=sel["source"])
                category = st.selectbox("Category", INCOME_CATEGORIES, index=INCOME_CATEGORIES.index(sel["category"]) if sel["category"] in INCOME_CATEGORIES else 0)
                amount = st.number_input("Amount", value=float(sel["amount"]), min_value=0.01)
                trans_date = st.date_input("Date", value=date.fromisoformat(sel["date"]))
                notes = st.text_area("Notes", value=sel.get("notes") or "")
                c1, c2 = st.columns(2)
                with c1:
                    if st.form_submit_button("Update"):
                        try:
                            db.update_income(sel["id"], uid, source, category, amount, trans_date.isoformat(), notes)
                            st.success("Updated!")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
                with c2:
                    if st.form_submit_button("Delete"):
                        db.delete_income(sel["id"], uid)
                        st.warning("Deleted.")
                        st.rerun()

        st.divider()
        st.markdown("**Import CSV**")
        st.caption("Columns: source, category, amount, date, notes")
        uploaded = st.file_uploader("Upload income CSV", type=["csv"], key="inc_csv")
        if uploaded:
            import pandas as pd
            df = pd.read_csv(uploaded)
            if st.button("Import"):
                n = db.import_csv_transactions(uid, df, "income")
                st.success(f"Imported {n} records.")
                st.rerun()
