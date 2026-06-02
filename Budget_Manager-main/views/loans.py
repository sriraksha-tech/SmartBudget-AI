import streamlit as st
from datetime import date

import services.data as db
from components import ui
from utils.currency import fmt
from utils.helpers import calculate_emi


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    ui.page_header("Loans", "Loan Management", "EMI calculator, tracker & payment reminders.")

    tab1, tab2, tab3 = st.tabs(["🧮 EMI Calculator", "➕ Add Loan", "📋 Tracker"])

    with tab1:
        c1, c2, c3 = st.columns(3)
        with c1:
            principal = st.number_input("Principal", min_value=0.0, step=10000.0, value=500000.0, key="emi_p")
        with c2:
            rate = st.number_input("Interest Rate (% p.a.)", min_value=0.0, step=0.1, value=10.5, key="emi_r")
        with c3:
            tenure = st.number_input("Tenure (months)", min_value=1, value=60, key="emi_t")
        emi = calculate_emi(principal, rate, int(tenure))
        total_pay = emi * tenure
        interest = total_pay - principal
        st.markdown(f"""<div class="panel-card">
        <div style="font-size:2rem;font-weight:700;">{fmt(emi, currency)}/mo</div>
        <div style="margin-top:.75rem;font-size:.9rem;">
        Total Payment: {fmt(total_pay, currency)} · Interest: {fmt(interest, currency)}
        </div></div>""", unsafe_allow_html=True)

    with tab2:
        with st.form("add_loan"):
            name = st.text_input("Loan Name", placeholder="Home Loan, Car Loan…")
            c1, c2 = st.columns(2)
            with c1:
                p = st.number_input("Principal", min_value=0.0, step=10000.0)
                rate = st.number_input("Rate (% p.a.)", min_value=0.0, step=0.1)
            with c2:
                tenure = st.number_input("Tenure (months)", min_value=1, value=36)
                start = st.date_input("Start Date", value=date.today())
            if st.form_submit_button("Add Loan", use_container_width=True):
                db.add_loan(uid, name, p, rate, int(tenure), start.isoformat())
                st.success(f"Loan '{name}' added!")
                st.rerun()

    with tab3:
        loans = db.get_loans(uid)
        if not loans:
            st.info("No loans tracked.")
        for loan in loans:
            progress = 1 - (loan["outstanding"] / loan["principal"]) if loan["principal"] else 0
            st.markdown(f"""<div class="panel-card">
            <strong>{loan['name']}</strong>
            <div style="font-size:.85rem;margin:.5rem 0;">
            EMI: {fmt(loan['emi'], currency)} · Outstanding: {fmt(loan['outstanding'], currency)}<br>
            Rate: {loan['interest_rate']}% · Next Due: {loan['next_due_date']}
            </div></div>""", unsafe_allow_html=True)
            st.progress(min(max(progress, 0), 1))
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Record EMI Payment", key=f"emi_{loan['id']}"):
                    db.record_emi_payment(loan["id"], uid)
                    st.rerun()
            with c2:
                if st.button("Delete Loan", key=f"del_loan_{loan['id']}"):
                    db.delete_loan(loan["id"], uid)
                    st.rerun()
