import streamlit as st
from datetime import date, timedelta

import services.data as db
from components import ui
from utils.currency import fmt


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    ui.page_header("Bills", "Bill Reminders", "Never miss a payment again.")

    tab1, tab2 = st.tabs(["➕ Add Bill", "📋 Upcoming"])

    with tab1:
        with st.form("add_bill"):
            title = st.text_input("Bill Title", placeholder="Electricity, Rent, Netflix…")
            c1, c2 = st.columns(2)
            with c1:
                amount = st.number_input(f"Amount ({currency})", min_value=0.0, step=0.01)
            with c2:
                due_date = st.date_input("Due Date", value=date.today() + timedelta(days=7))
            c3, c4 = st.columns(2)
            with c3:
                recurring = st.checkbox("Recurring")
            with c4:
                recurrence = st.selectbox("Frequency", ["monthly", "weekly", "yearly"])
            if st.form_submit_button("Add Bill", use_container_width=True):
                db.add_reminder(uid, title, amount, due_date.isoformat(), int(recurring), recurrence)
                st.success(f"Bill '{title}' added!")
                st.rerun()

    with tab2:
        bills = db.get_reminders(uid, upcoming_only=True)
        if not bills:
            st.info("No upcoming bills.")
        for b in bills:
            days_left = (date.fromisoformat(b["due_date"]) - date.today()).days
            urgency = "warn" if days_left <= 3 else "info"
            recur = " 🔄" if b["is_recurring"] else ""
            ui.insight_box(
                f"<b>{b['title']}</b>{recur} — {fmt(b['amount'], currency)} due {b['due_date']} ({days_left}d left)", urgency)
            c1, c2, c3 = st.columns(3)
            with c1:
                if st.button("Mark Paid", key=f"pay_{b['id']}"):
                    db.update_reminder(b["id"], uid, paid=1)
                    if b["is_recurring"]:
                        next_due = date.fromisoformat(b["due_date"])
                        if b["recurrence"] == "monthly":
                            next_due = next_due + timedelta(days=30)
                        elif b["recurrence"] == "weekly":
                            next_due = next_due + timedelta(days=7)
                        else:
                            next_due = next_due.replace(year=next_due.year + 1)
                        db.add_reminder(uid, b["title"], b["amount"], next_due.isoformat(),
                                        b["is_recurring"], b["recurrence"], b["category"])
                    st.rerun()
            with c2:
                if st.button("Edit", key=f"edit_{b['id']}"):
                    st.session_state[f"edit_bill_{b['id']}"] = True
            with c3:
                if st.button("Delete", key=f"del_{b['id']}"):
                    db.delete_reminder(b["id"], uid)
                    st.rerun()

        due = db.bills_due_soon(uid)
        if due:
            ui.insight_box(f"🔔 {len(due)} bill(s) due within 7 days!", "warn")
