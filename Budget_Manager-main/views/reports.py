import json
import streamlit as st
from datetime import date

import pandas as pd
import services.data as db
from components import ui
from utils.currency import fmt
from utils.export import export_csv, export_excel, generate_pdf_report
from utils.helpers import month_range


def _period_report(user, period_type):
    uid = user["id"]
    currency = user.get("currency", "INR")
    today = date.today()

    if period_type == "monthly":
        start, end = month_range()
        label = today.strftime("%B %Y")
    elif period_type == "quarterly":
        q = (today.month - 1) // 3
        start_month = q * 3 + 1
        start = date(today.year, start_month, 1).isoformat()
        end = today.isoformat()
        label = f"Q{q+1} {today.year}"
    else:
        start = date(today.year, 1, 1).isoformat()
        end = today.isoformat()
        label = str(today.year)

    inc = db.get_income(uid, start, end)
    exp = db.get_expenses(uid, start, end)
    total_inc = sum(i["amount"] for i in inc)
    total_exp = sum(e["amount"] for e in exp)
    savings = total_inc - total_exp

    return {
        "label": label,
        "period_type": period_type,
        "start": start,
        "end": end,
        "total_income": total_inc,
        "total_expense": total_exp,
        "savings": savings,
        "savings_pct": (savings / total_inc * 100) if total_inc else 0,
        "income_records": inc,
        "expense_records": exp,
    }


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    ui.page_header("Reports", "Financial Reports", "Generate, export & download professional reports.")

    period = st.selectbox("Report Period", ["monthly", "quarterly", "yearly"])
    report = _period_report(user, period)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        ui.metric_card("Income", fmt(report["total_income"], currency), "📈")
    with c2:
        ui.metric_card("Expenses", fmt(report["total_expense"], currency), "📉")
    with c3:
        ui.metric_card("Savings", fmt(report["savings"], currency), "💰")
    with c4:
        ui.metric_card("Savings Rate", f"{report['savings_pct']:.1f}%", "🎯")

    st.markdown(f"**Period:** {report['label']} ({report['start']} → {report['end']})")

    inc_df = pd.DataFrame(report["income_records"]) if report["income_records"] else pd.DataFrame()
    exp_df = pd.DataFrame(report["expense_records"]) if report["expense_records"] else pd.DataFrame()

    c1, c2, c3 = st.columns(3)
    summary = {
        "Period": report["label"],
        "Total Income": report["total_income"],
        "Total Expenses": report["total_expense"],
        "Net Savings": report["savings"],
        "Savings Rate": f"{report['savings_pct']:.1f}%",
    }

    all_tx = []
    for i in report["income_records"]:
        all_tx.append({"Type": "Income", "Description": i["source"], "Amount": i["amount"], "Date": i["date"]})
    for e in report["expense_records"]:
        all_tx.append({"Type": "Expense", "Description": e["category"], "Amount": e["amount"], "Date": e["date"]})
    tx_df = pd.DataFrame(all_tx)

    with c1:
        if not tx_df.empty:
            data, fname = export_csv(tx_df, f"report_{period}.csv")
            st.download_button("📥 Export CSV", data, fname, "text/csv", use_container_width=True)

    with c2:
        sheets = {}
        if not inc_df.empty:
            sheets["Income"] = inc_df
        if not exp_df.empty:
            sheets["Expenses"] = exp_df
        if sheets:
            data, fname = export_excel(sheets, f"report_{period}.xlsx")
            st.download_button("📊 Export Excel", data, fname,
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               use_container_width=True)

    with c3:
        if not tx_df.empty:
            pdf_data, fname = generate_pdf_report(user, summary, tx_df, f"report_{period}.pdf")
            if pdf_data:
                st.download_button("📄 Export PDF", pdf_data, fname, "application/pdf", use_container_width=True)
            else:
                st.error(
                    "PDF export failed on this system. Try CSV/Excel export, or install a Unicode font "
                    "(e.g. DejaVuSans) and restart the app."
                )

    if st.button("Save Report to History"):
        db.save_report(uid, period, report["label"], json.dumps(summary))
        st.success("Report saved!")

    history = db.get_reports(uid)
    if history:
        st.markdown("**Report History**")
        st.dataframe([{"Type": r["report_type"], "Period": r["period_label"], "Date": r["created_at"]} for r in history[:10]],
                     hide_index=True, use_container_width=True)
