import streamlit as st

import services.data as db
from components import charts, ui
from services.data import INVESTMENT_TYPES
from utils.currency import fmt


def render(user):
    uid = user["id"]
    currency = user.get("currency", "INR")
    theme = user.get("theme", "dark")
    ui.page_header("Invest", "Investment Tracker", "Stocks, mutual funds, crypto & SIP — all in one place.")

    port = db.portfolio_summary(uid)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        ui.metric_card("Portfolio Value", fmt(port["total_current"], currency), "💼")
    with c2:
        ui.metric_card("Invested", fmt(port["total_invested"], currency), "📥")
    with c3:
        pnl_color = "📈" if port["pnl"] >= 0 else "📉"
        ui.metric_card("P&L", f"{fmt(port['pnl'], currency)} ({port['pnl_pct']:+.1f}%)", pnl_color)
    with c4:
        ui.metric_card("Holdings", str(port["count"]), "🏦")

    tab1, tab2 = st.tabs(["➕ Add / Edit", "📊 Portfolio"])

    with tab1:
        with st.form("add_inv"):
            c1, c2 = st.columns(2)
            with c1:
                inv_type = st.selectbox("Type", INVESTMENT_TYPES)
                name = st.text_input("Name", placeholder="Nifty 50 ETF")
                symbol = st.text_input("Symbol", placeholder="NIFTYBEES")
            with c2:
                quantity = st.number_input("Quantity", min_value=0.0, step=0.01)
                buy_price = st.number_input("Buy Price", min_value=0.0, step=0.01)
                current_price = st.number_input("Current Price", min_value=0.0, step=0.01)
            c3, c4 = st.columns(2)
            with c3:
                sip_amount = st.number_input("SIP Amount (optional)", min_value=0.0, step=100.0)
            with c4:
                sip_freq = st.selectbox("SIP Frequency", ["monthly", "weekly", "quarterly"])
            if st.form_submit_button("Add Investment", use_container_width=True):
                db.add_investment(uid, inv_type, name, symbol, quantity, buy_price, current_price, sip_amount, sip_freq)
                db.check_badges(uid, {"investment_count": len(db.get_investments(uid))})
                st.success("Investment added!")
                st.rerun()

        invs = db.get_investments(uid)
        if invs:
            sel = st.selectbox("Edit/Delete", invs, format_func=lambda i: f"{i['name']} ({i['inv_type']})")
            c1, c2 = st.columns(2)
            with c1:
                new_price = st.number_input("Update Current Price", value=float(sel["current_price"]), key="up_price")
                if st.button("Update Price"):
                    db.update_investment(sel["id"], uid, current_price=new_price)
                    st.rerun()
            with c2:
                if st.button("Delete Investment"):
                    db.delete_investment(sel["id"], uid)
                    st.rerun()

    with tab2:
        invs = db.get_investments(uid)
        if not invs:
            st.info("No investments tracked yet.")
        else:
            rows = []
            for i in invs:
                invested = i["quantity"] * i["buy_price"]
                current = i["quantity"] * i["current_price"]
                pnl = current - invested
                rows.append({
                    "Type": i["inv_type"], "Name": i["name"], "Symbol": i["symbol"],
                    "Qty": i["quantity"], "Invested": fmt(invested, currency),
                    "Current": fmt(current, currency), "P&L": fmt(pnl, currency),
                    "SIP": fmt(i["sip_amount"], currency) if i["sip_amount"] else "—",
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)

            import pandas as pd
            type_df = pd.DataFrame([{"type": i["inv_type"], "value": i["quantity"] * i["current_price"]} for i in invs])
            if not type_df.empty:
                agg = type_df.groupby("type")["value"].sum().reset_index()
                st.plotly_chart(charts.pie_chart(agg, "type", "value", theme), use_container_width=True)
