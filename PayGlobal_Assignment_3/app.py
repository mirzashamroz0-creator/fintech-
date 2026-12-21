import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

st.set_page_config(page_title="PayGlobal", page_icon="🌐", layout="wide")

FEE_RATE = 0.001  # 0.10% academic assumption from Assignment 2

if "invoices" not in st.session_state:
    st.session_state.invoices = pd.DataFrame([
        {"Invoice ID":"PG-1001","Client":"Ayesha Creative Studio","Service":"Brand identity design","Amount (PKR)":185000,"Paid (PKR)":185000,"Status":"Paid"},
        {"Invoice ID":"PG-1002","Client":"Northstar Media","Service":"Social media services","Amount (PKR)":240000,"Paid (PKR)":240000,"Status":"Paid"},
        {"Invoice ID":"PG-1003","Client":"Oliver Tech Ltd","Service":"Website development","Amount (PKR)":320000,"Paid (PKR)":0,"Status":"Pending"},
        {"Invoice ID":"PG-1004","Client":"PixelWorks Agency","Service":"UI/UX project","Amount (PKR)":150000,"Paid (PKR)":60000,"Status":"Partially paid"},
        {"Invoice ID":"PG-1005","Client":"BrightPath Consulting","Service":"Automation services","Amount (PKR)":275000,"Paid (PKR)":0,"Status":"Under review"},
    ])

st.title("🌐 PayGlobal")
st.subheader("International payment tracking and financial management for freelancers and small digital agencies")
st.info("Educational prototype only. All records and calculations are simulated. PayGlobal does not process, hold, exchange or transfer real money. This is not financial advice.")

page = st.sidebar.radio("Choose a section", ["Dashboard", "Invoices", "Payment Simulator", "Revenue Model", "About & Reports"])
fee_percent = st.sidebar.number_input("Transaction fee (%)", min_value=0.0, max_value=5.0, value=0.10, step=0.01)
fee_rate = fee_percent / 100

df = st.session_state.invoices.copy()
df["Outstanding (PKR)"] = (df["Amount (PKR)"] - df["Paid (PKR)"]).clip(lower=0)
df["Estimated Fee (PKR)"] = df["Paid (PKR)"] * fee_rate

if page == "Dashboard":
    st.header("Business dashboard")
    a,b,c,d = st.columns(4)
    a.metric("Invoices", len(df))
    b.metric("Total invoiced", f"PKR {df['Amount (PKR)'].sum():,.0f}")
    c.metric("Payments recorded", f"PKR {df['Paid (PKR)'].sum():,.0f}")
    d.metric("Outstanding", f"PKR {df['Outstanding (PKR)'].sum():,.0f}")
    left,right = st.columns(2)
    with left:
        status = df.groupby("Status", as_index=False).size()
        st.plotly_chart(px.pie(status, names="Status", values="size", title="Invoice status breakdown", hole=0.4), use_container_width=True)
    with right:
        st.plotly_chart(px.bar(df, x="Client", y="Amount (PKR)", color="Status", title="Invoice amounts by client"), use_container_width=True)
    st.caption("The dashboard uses illustrative customer and invoice records only.")

elif page == "Invoices":
    st.header("Invoice and payment records")
    with st.form("add_invoice"):
        st.subheader("Create a sample invoice")
        client = st.text_input("Client or agency name")
        service = st.text_input("Service description")
        amount = st.number_input("Invoice amount (PKR)", min_value=1.0, value=50000.0, step=1000.0)
        submitted = st.form_submit_button("Add invoice")
        if submitted:
            if not client.strip() or not service.strip() or amount <= 0:
                st.error("Enter a client, service and positive invoice amount.")
            else:
                next_id = 1001 + len(st.session_state.invoices)
                new = pd.DataFrame([{"Invoice ID":f"PG-{next_id}","Client":client.strip(),"Service":service.strip(),"Amount (PKR)":amount,"Paid (PKR)":0,"Status":"Pending"}])
                st.session_state.invoices = pd.concat([st.session_state.invoices, new], ignore_index=True)
                st.success("Sample invoice added. Refreshing the table below on the next rerun.")
                st.rerun()
    st.subheader("Update a payment status")
    current = st.session_state.invoices.copy()
    chosen = st.selectbox("Select invoice", current["Invoice ID"].tolist())
    row = current[current["Invoice ID"] == chosen].iloc[0]
    with st.form("update_payment"):
        paid = st.number_input("Amount received (PKR)", min_value=0.0, max_value=float(row["Amount (PKR)"]), value=float(row["Paid (PKR)"]), step=1000.0)
        update = st.form_submit_button("Save payment update")
        if update:
            idx = st.session_state.invoices.index[st.session_state.invoices["Invoice ID"] == chosen][0]
            st.session_state.invoices.loc[idx, "Paid (PKR)"] = paid
            if paid == 0:
                st.session_state.invoices.loc[idx, "Status"] = "Pending"
            elif paid < row["Amount (PKR)"]:
                st.session_state.invoices.loc[idx, "Status"] = "Partially paid"
            else:
                st.session_state.invoices.loc[idx, "Status"] = "Paid"
            st.success("Payment record updated.")
            st.rerun()
    st.dataframe(st.session_state.invoices, use_container_width=True, hide_index=True)

elif page == "Payment Simulator":
    st.header("Payment and fee simulator")
    st.write("Estimate the platform fee on a hypothetical eligible payment.")
    payer = st.text_input("Freelancer or agency name", "Example Digital Agency")
    amount = st.number_input("Payment amount (PKR)", min_value=0.0, value=100000.0, step=5000.0)
    channel = st.selectbox("Illustrative payment partner", ["Authorized bank partner", "Payment service provider", "Marketplace payout partner"])
    reference = st.text_input("Invoice reference (optional)", "PG-SIM-001")
    if st.button("Calculate fee", type="primary"):
        if not payer.strip() or amount <= 0:
            st.error("Enter a payer name and a payment amount greater than zero.")
        else:
            fee = amount * fee_rate
            st.metric("Estimated PayGlobal transaction fee", f"PKR {fee:,.2f}")
            st.metric("Illustrative amount after PayGlobal fee", f"PKR {amount-fee:,.2f}")
            st.write({"Payer":payer,"Partner channel":channel,"Invoice reference":reference,"Fee rate":f"{fee_percent:.2f}%","Result":"Simulation only"})
    st.caption("Other bank, foreign-exchange or payment-partner charges are not included.")

elif page == "Revenue Model":
    st.header("Revenue simulation")
    st.write("PayGlobal's selected model earns revenue from transaction fees only.")
    volume = st.number_input("Monthly eligible transaction volume (PKR)", min_value=0.0, value=40000000.0, step=1000000.0)
    costs = st.number_input("Illustrative monthly operating costs (PKR)", min_value=0.0, value=240000.0, step=10000.0)
    revenue = volume * fee_rate
    x,y,z = st.columns(3)
    x.metric("Monthly payment volume", f"PKR {volume:,.0f}")
    y.metric("Gross fee revenue", f"PKR {revenue:,.0f}")
    z.metric("Illustrative result before tax", f"PKR {revenue-costs:,.0f}")
    chart = pd.DataFrame({"Item":["Gross fee revenue","Operating costs"],"PKR":[revenue,costs]})
    st.plotly_chart(px.bar(chart, x="Item", y="PKR", title="Illustrative monthly revenue and costs"), use_container_width=True)
    st.markdown("**Example using the Assignment 2 assumption:** PKR 40,000,000 × 0.10% = PKR 40,000 gross monthly fee revenue. With PKR 240,000 assumed monthly operating costs, the illustrative result is a PKR 200,000 shortfall.")
    st.caption("The 0.10% rate is an academic planning assumption, not a confirmed market price.")

else:
    st.header("About PayGlobal")
    st.markdown("""
    **Purpose:** PayGlobal is a proposed international payment tracking and financial management platform for freelancers and small digital agencies.

    **Operating approach:** The platform provides a unified view of invoices, payment status and basic reconciliation. Actual payment processing and settlement would be performed by appropriately authorized bank or payment-service partners.

    **Commercial model:** Transaction fees only, using the 0.10% planning assumption from Assignment 2.

    **Expansion:** Gradual expansion, beginning in Pakistan and then considering selected international markets.

    **Stakeholders:** Freelancers, small digital agencies, their clients, banks, authorized payment service providers, regulators and technology/service providers.

    **Important limitations:** This prototype does not connect to banks, wallets or payment APIs. It does not hold customer funds, execute transfers, or provide foreign exchange.
    """)
    st.subheader("Sample invoice report")
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("Download invoice report (CSV)", df.to_csv(index=False).encode("utf-8"), "payglobal_report.csv", "text/csv")

st.divider()
st.caption("PayGlobal Assignment 3 | Simulated data | Educational prototype — not financial advice.")
