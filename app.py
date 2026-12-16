import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from src.database import initialize_database, load_data
from src.analytics import payment_kpis, monthly_trends, customer_segments, campaign_performance, run_ab_test

st.set_page_config(page_title="PayPulse | Fintech Analytics", page_icon="💳", layout="wide")
st.title("💳 PayPulse")
st.caption("Payment Transaction & Marketing Experimentation Analytics | Synthetic demonstration data")

DB_PATH = Path("data/paypulse.db")
initialize_database(DB_PATH)
data = load_data(DB_PATH)
tx, customers, campaigns, interactions = data

with st.sidebar:
    st.header("Dashboard filters")
    date_min, date_max = tx["transaction_date"].min().date(), tx["transaction_date"].max().date()
    date_range = st.date_input("Transaction date range", value=(date_min, date_max), min_value=date_min, max_value=date_max)
    statuses = st.multiselect("Transaction status", sorted(tx["status"].unique()), default=sorted(tx["status"].unique()))
    methods = st.multiselect("Payment method", sorted(tx["payment_method"].unique()), default=sorted(tx["payment_method"].unique()))
    st.divider()
    st.caption("All records are synthetic and generated locally. No real PayPal data is used.")

if len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]) + pd.Timedelta(days=1)
    filtered = tx[(tx.transaction_date >= start) & (tx.transaction_date < end)]
else:
    filtered = tx.copy()
filtered = filtered[filtered.status.isin(statuses) & filtered.payment_method.isin(methods)]

tabs = st.tabs(["Overview", "Transactions", "Customers", "Marketing", "A/B Testing", "SQL Lab"])
with tabs[0]:
    st.subheader("Business overview")
    k = payment_kpis(filtered)
    cols = st.columns(4)
    for col, label, value in zip(cols, ["Transactions", "Payment volume", "Success rate", "Average transaction"], 
                                  [f'{k["transactions"]:,}', f'${k["volume"]:,.0f}', f'{k["success_rate"]:.1f}%', f'${k["avg_transaction"]:,.2f}']):
        col.metric(label, value)
    daily = filtered.assign(day=filtered.transaction_date.dt.date).groupby("day", as_index=False).agg(transactions=("transaction_id","count"), volume=("amount","sum"))
    if not daily.empty:
        st.plotly_chart(px.line(daily, x="day", y="volume", title="Daily payment volume", markers=True), use_container_width=True)
    left, right = st.columns(2)
    left.plotly_chart(px.pie(filtered, names="status", title="Transaction status mix"), use_container_width=True)
    right.plotly_chart(px.bar(filtered.groupby("payment_method", as_index=False).amount.sum(), x="payment_method", y="amount", title="Volume by payment method"), use_container_width=True)
    st.info("Interpretation tip: a rising payment volume is not automatically positive if failure rates also rise. Always inspect both.")

with tabs[1]:
    st.subheader("Transaction explorer")
    st.dataframe(filtered.sort_values("transaction_date", ascending=False), use_container_width=True, hide_index=True)
    st.download_button("Download filtered transactions CSV", filtered.to_csv(index=False).encode(), "paypulse_transactions.csv", "text/csv")

with tabs[2]:
    st.subheader("Customer analytics")
    enriched = tx.merge(customers[["customer_id","segment","acquisition_channel","country"]], on="customer_id", how="left")
    enriched = enriched[enriched.transaction_date.between(pd.Timestamp(date_min), pd.Timestamp(date_max))]
    seg = customer_segments(enriched)
    st.dataframe(seg, use_container_width=True, hide_index=True)
    if not seg.empty:
        st.plotly_chart(px.bar(seg, x="segment", y="total_spend", color="segment", title="Customer spend by segment"), use_container_width=True)
    st.caption("Segments are assigned in the synthetic customer profile; spend is calculated from successful transactions.")

with tabs[3]:
    st.subheader("Marketing campaign performance")
    perf = campaign_performance(campaigns, interactions)
    st.dataframe(perf, use_container_width=True, hide_index=True)
    if not perf.empty:
        st.plotly_chart(px.bar(perf, x="campaign_name", y="conversion_rate_pct", color="channel", title="Campaign conversion rate"), use_container_width=True)
        st.plotly_chart(px.scatter(perf, x="spend", y="revenue", size="conversions", color="channel", hover_name="campaign_name", title="Campaign spend vs attributed revenue"), use_container_width=True)

with tabs[4]:
    st.subheader("A/B experiment analysis")
    st.write("Example experiment: did the new checkout experience improve purchase conversion?")
    a, b = st.columns(2)
    control_n = a.number_input("Control visitors", min_value=100, max_value=1000000, value=5000, step=100)
    control_c = a.number_input("Control conversions", min_value=0, max_value=int(control_n), value=600, step=10)
    treatment_n = b.number_input("Treatment visitors", min_value=100, max_value=1000000, value=5000, step=100)
    treatment_c = b.number_input("Treatment conversions", min_value=0, max_value=int(treatment_n), value=660, step=10)
    result = run_ab_test(int(control_c), int(control_n), int(treatment_c), int(treatment_n))
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Control conversion", f'{result["control_rate"]:.2f}%')
    c2.metric("Treatment conversion", f'{result["treatment_rate"]:.2f}%')
    c3.metric("Absolute lift", f'{result["absolute_lift_pp"]:+.2f} pp')
    c4.metric("P-value", f'{result["p_value"]:.4f}')
    st.write(f'95% confidence interval for treatment-control difference: **[{result["ci_low_pp"]:+.2f}, {result["ci_high_pp"]:+.2f}] percentage points**')
    if result["significant"]:
        st.success("The observed difference is statistically significant at the 5% level. Evaluate guardrail metrics and business impact before rollout.")
    else:
        st.warning("The observed difference is not statistically significant at the 5% level. Do not claim that treatment is better based on this test.")
    st.caption("Two-sided two-proportion z-test. This simplified calculator assumes independent randomized groups and a pre-specified metric.")

with tabs[5]:
    st.subheader("SQL Lab")
    st.markdown("Run the example SQL queries against the locally generated SQLite database. You can also inspect the schema in `sql/schema.sql`.")
    from sqlalchemy import create_engine, text
    engine = create_engine(f"sqlite:///{DB_PATH}")
    examples = {
        "Monthly successful payment volume": """SELECT strftime('%Y-%m', transaction_date) AS month, COUNT(*) AS successful_transactions, ROUND(SUM(amount),2) AS payment_volume FROM transactions WHERE status='Success' GROUP BY month ORDER BY month;""",
        "Top 10 customers by successful spend": """SELECT c.customer_id, c.segment, ROUND(SUM(t.amount),2) AS total_spend FROM customers c JOIN transactions t USING(customer_id) WHERE t.status='Success' GROUP BY c.customer_id, c.segment ORDER BY total_spend DESC LIMIT 10;""",
        "Payment success rate by method": """SELECT payment_method, COUNT(*) AS attempts, SUM(CASE WHEN status='Success' THEN 1 ELSE 0 END) AS successes, ROUND(100.0*SUM(CASE WHEN status='Success' THEN 1 ELSE 0 END)/COUNT(*),2) AS success_rate_pct FROM transactions GROUP BY payment_method ORDER BY success_rate_pct DESC;""",
        "Campaign conversion by channel": """SELECT c.channel, COUNT(i.interaction_id) AS interactions, SUM(CASE WHEN i.converted=1 THEN 1 ELSE 0 END) AS conversions, ROUND(100.0*SUM(CASE WHEN i.converted=1 THEN 1 ELSE 0 END)/COUNT(i.interaction_id),2) AS conversion_rate_pct FROM campaigns c JOIN campaign_interactions i USING(campaign_id) GROUP BY c.channel ORDER BY conversion_rate_pct DESC;"""
    }
    choice = st.selectbox("Choose an example query", list(examples))
    query = st.text_area("SQL query (read-only SELECT)", examples[choice], height=150)
    if st.button("Run SQL"):
        if not query.strip().lower().startswith("select"):
            st.error("For safety, SQL Lab only permits SELECT queries.")
        else:
            try:
                with engine.connect() as conn:
                    result_df = pd.read_sql_query(text(query), conn)
                st.dataframe(result_df, use_container_width=True, hide_index=True)
            except Exception as exc:
                st.error(f"SQL error: {exc}")

st.divider()
st.caption("PayPulse is an independent portfolio project using synthetic data. It is not affiliated with PayPal.")
