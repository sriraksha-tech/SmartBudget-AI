import streamlit as st
from datetime import date

import pandas as pd
import services.data as db
from components import charts, ui
from services import offline_sync
from services.data import EXPENSE_CATEGORIES
from utils.currency import fmt
from utils.voice import parse_voice_expense, speech_to_text_from_mic
from integrations.bank import DemoBankConnector
from integrations.bank.categorize import auto_categorize
from utils.sync_status import get_sync_status


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    theme = user.get("theme", "dark")
    ui.page_header("Expenses", "Expense Management", "Full control over spending with analytics.")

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

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["➕ Add", "📋 History", "✏️ Edit / Delete", "📊 Analytics", "🏦 Bank Import"])

    with tab1:
        with st.expander("🎙️ Voice-Based Expense Entry (demo)", expanded=False):
            st.caption("Speak an expense (or paste a transcript) and we’ll auto-fill the form. You can edit before saving.")
            col_a, col_b = st.columns([1, 2])
            with col_a:
                if st.button("Start voice capture (mic)", use_container_width=True):
                    text, err = speech_to_text_from_mic(timeout_s=7)
                    if err:
                        st.error(err)
                    elif not text:
                        st.warning("No speech detected.")
                    else:
                        st.session_state.voice_transcript = text
                        st.success("Captured speech. Review the transcript below.")
            with col_b:
                transcript = st.text_area(
                    "Transcript",
                    value=st.session_state.get("voice_transcript", ""),
                    placeholder="Example: 'Spent 250 on food at Starbucks'",
                    key="voice_transcript",
                )

            if st.button("Parse transcript → fill form", use_container_width=True):
                draft = parse_voice_expense(transcript, categories=EXPENSE_CATEGORIES)
                if draft.amount is None:
                    st.warning("Could not detect an amount. Please edit the amount manually.")
                if not draft.category:
                    st.warning("Could not detect a category. Please select one manually.")
                st.session_state.voice_suggest_amount = float(draft.amount or 0.0)
                st.session_state.voice_suggest_category = draft.category or "Other"
                st.session_state.voice_suggest_notes = draft.description or transcript
                st.success("Form filled from voice transcript. You can edit fields before saving.")

        with st.form("add_expense"):
            c1, c2 = st.columns(2)
            with c1:
                default_cat = st.session_state.get("voice_suggest_category")
                cat_index = EXPENSE_CATEGORIES.index(default_cat) if default_cat in EXPENSE_CATEGORIES else 0
                category = st.selectbox("Category", EXPENSE_CATEGORIES, index=cat_index, key="expense_category")
                amount = st.number_input(
                    f"Amount ({currency})",
                    min_value=0.0,
                    step=0.01,
                    value=float(st.session_state.get("voice_suggest_amount") or 0.0),
                    key="expense_amount",
                )
            with c2:
                trans_date = st.date_input("Date", value=date.today(), key="expense_date")
            notes = st.text_area("Notes", value=st.session_state.get("voice_suggest_notes", ""), key="expense_notes")
            if st.form_submit_button("Save Expense", use_container_width=True):
                try:
                    effective_online = st.session_state.get("is_online", True)
                    force_offline = not effective_online
                    _, queued = offline_sync.safe_add_expense(
                        uid, category, amount, trans_date.isoformat(), notes,
                        force_offline=force_offline,
                        effective_online=effective_online,
                    )
                    if not queued:
                        db.update_streak(uid)
                    msg = (
                        f"Saved {fmt(amount, currency)} in {category}"
                    )
                    if queued:
                        st.success("Synced ✓")
                        st.caption("Queued offline — will sync when online")
                    else:
                        st.success("Synced ✓")
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

    with tab2:
        records = db.get_expenses(uid)
        if not records:
            st.info("No expenses yet.")
        else:
            df = [{"ID": r["id"], "Category": r["category"], "Amount": fmt(r["amount"], currency),
                   "Date": r["date"], "Notes": r.get("notes") or ""} for r in records]
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button("Export CSV", db.expense_df(uid).to_csv(index=False), "expenses.csv", "text/csv")

    with tab3:
        records = db.get_expenses(uid)
        if not records:
            st.info("Nothing to edit.")
        else:
            sel = st.selectbox("Select", records, format_func=lambda r: f"{r['date']} — {r['category']} ({fmt(r['amount'], currency)})")
            with st.form("edit_expense"):
                category = st.selectbox("Category", EXPENSE_CATEGORIES,
                                        index=EXPENSE_CATEGORIES.index(sel["category"]) if sel["category"] in EXPENSE_CATEGORIES else 0)
                amount = st.number_input("Amount", value=float(sel["amount"]), min_value=0.01)
                trans_date = st.date_input("Date", value=date.fromisoformat(sel["date"]))
                notes = st.text_area("Notes", value=sel.get("notes") or "")
                c1, c2 = st.columns(2)
                with c1:
                    if st.form_submit_button("Update"):
                        db.update_expense(sel["id"], uid, category, amount, trans_date.isoformat(), notes)
                        st.success("Updated!")
                        st.rerun()
                with c2:
                    if st.form_submit_button("Delete"):
                        db.delete_expense(sel["id"], uid)
                        st.warning("Deleted.")
                        st.rerun()

        uploaded = st.file_uploader("Import expense CSV", type=["csv"], key="exp_csv")
        if uploaded:
            df = pd.read_csv(uploaded)
            if st.button("Import Expenses"):
                n = db.import_csv_transactions(uid, df, "expense")
                st.success(f"Imported {n} records.")
                st.rerun()

    with tab4:
        exp_df = db.expense_df(uid)
        if exp_df.empty:
            st.info("Add expenses for analytics.")
        else:
            c1, c2 = st.columns(2)
            with c1:
                cat = exp_df.groupby("category")["amount"].sum().reset_index()
                st.plotly_chart(charts.pie_chart(cat, "category", "amount", theme), use_container_width=True)
            with c2:
                exp_df["date"] = pd.to_datetime(exp_df["date"])
                exp_df["month"] = exp_df["date"].dt.to_period("M").astype(str)
                monthly = exp_df.groupby("month")["amount"].sum().reset_index()
                st.plotly_chart(charts.bar_chart(monthly, "month", "amount", theme=theme), use_container_width=True)

    with tab5:
        ui.section_header("Connect Bank", "Demo connector + modular structure for real APIs later.")
        connector = DemoBankConnector()
        conn_state = st.session_state.get("bank_conn") or {"connected": False, "provider": connector.provider_name}

        c1, c2 = st.columns([1, 2])
        with c1:
            if not conn_state.get("connected"):
                if st.button("Connect (demo)", use_container_width=True):
                    conn = connector.connect(uid)
                    st.session_state.bank_conn = {"connected": conn.connected, "provider": conn.provider, "message": conn.message}
                    st.success(conn.message or "Connected.")
            else:
                if st.button("Disconnect", use_container_width=True):
                    st.session_state.bank_conn = {"connected": False, "provider": connector.provider_name, "message": "Disconnected."}
                    st.info("Disconnected.")

        with c2:
            st.markdown(f"**Provider:** {conn_state.get('provider')}  \n**Status:** {'Connected' if conn_state.get('connected') else 'Not connected'}")
            if conn_state.get("message"):
                st.caption(conn_state["message"])

        if not st.session_state.get("bank_conn", {}).get("connected"):
            st.info("Connect to load demo transactions.")
            return

        tx = connector.fetch_transactions(uid)
        if not tx:
            st.info("No transactions available.")
            return

        rows = []
        for t in tx:
            cat = auto_categorize(t.description)
            rows.append(
                {
                    "Import": True,
                    "Date": t.posted_date,
                    "Description": t.description,
                    "Amount": float(t.amount),
                    "Category": cat,
                    "Notes": f"{t.merchant or ''}".strip(),
                }
            )
        tx_df = pd.DataFrame(rows)
        edited = st.data_editor(tx_df, use_container_width=True, hide_index=True, num_rows="fixed")

        if st.button("Import selected → Expenses", use_container_width=True):
            to_import = edited[edited["Import"] == True].copy()  # noqa: E712
            if to_import.empty:
                st.warning("No rows selected.")
            else:
                import_df = pd.DataFrame(
                    {
                        "category": to_import["Category"].fillna("Other"),
                        "amount": to_import["Amount"].astype(float),
                        "date": to_import["Date"].astype(str).str[:10],
                        "notes": (to_import["Description"].astype(str) + " " + to_import["Notes"].astype(str)).str.strip(),
                    }
                )
                n = db.import_csv_transactions(uid, import_df, "expense")
                st.success(f"Imported {n} expense(s) from bank feed.")
                st.rerun()
