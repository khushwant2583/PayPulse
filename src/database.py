import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd

def initialize_database(db_path):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        return
    rng = np.random.default_rng(42)
    n_customers, n_transactions = 10000, 100000
    customer_ids = np.arange(1, n_customers + 1)
    segments = rng.choice(["Standard", "Silver", "Gold", "Platinum"], n_customers, p=[.55,.25,.15,.05])
    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "signup_date": pd.to_datetime("2023-01-01") + pd.to_timedelta(rng.integers(0, 1000, n_customers), unit="D"),
        "country": rng.choice(["US","UK","IN","CA","AU","DE"], n_customers),
        "segment": segments,
        "acquisition_channel": rng.choice(["Organic","Paid Search","Social","Referral","Email"], n_customers)
    })
    cust_idx = rng.integers(0, n_customers, n_transactions)
    dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n_transactions), unit="D") + pd.to_timedelta(rng.integers(0,86400,n_transactions), unit="s")
    amount = np.round(np.clip(rng.lognormal(3.2, 1.0, n_transactions), 2, 2500), 2)
    status = rng.choice(["Success","Failed","Pending"], n_transactions, p=[.91,.07,.02])
    tx = pd.DataFrame({
        "transaction_id": np.arange(1,n_transactions+1),
        "customer_id": customer_ids[cust_idx],
        "transaction_date": dates,
        "amount": amount,
        "currency": "USD",
        "status": status,
        "payment_method": rng.choice(["Card","Bank Account","Wallet","Pay Later"], n_transactions, p=[.48,.22,.25,.05]),
        "device": rng.choice(["Mobile","Desktop","Tablet"], n_transactions, p=[.62,.33,.05])
    })
    campaign_names = ["Spring Cashback","Welcome Offer","Holiday Promo","Referral Boost","Weekend Rewards","Travel Bonus","Cart Recovery","Loyalty Push","Student Offer","App Install"]
    campaigns = pd.DataFrame({
        "campaign_id": np.arange(1,21),
        "campaign_name": [campaign_names[i%len(campaign_names)] + f" {i//10+1}" for i in range(20)],
        "channel": rng.choice(["Email","Paid Search","Social","Push","Affiliate"],20),
        "start_date": pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0,250,20),unit="D"),
        "spend": np.round(rng.uniform(5000,50000,20),2),
        "target_audience": rng.choice(["New","Active","Lapsed","All"],20)
    })
    n_interactions = 30000
    camp_idx = rng.integers(0,20,n_interactions)
    converted = rng.binomial(1, .075, n_interactions)
    interactions = pd.DataFrame({
        "interaction_id": np.arange(1,n_interactions+1),
        "campaign_id": camp_idx+1,
        "customer_id": rng.integers(1,n_customers+1,n_interactions),
        "interaction_date": pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0,365,n_interactions),unit="D"),
        "converted": converted
    })
    with sqlite3.connect(db_path) as conn:
        customers.to_sql("customers", conn, index=False)
        tx.to_sql("transactions", conn, index=False)
        campaigns.to_sql("campaigns", conn, index=False)
        interactions.to_sql("campaign_interactions", conn, index=False)
        conn.execute("CREATE INDEX idx_tx_customer ON transactions(customer_id)")
        conn.execute("CREATE INDEX idx_tx_date ON transactions(transaction_date)")
        conn.execute("CREATE INDEX idx_interaction_campaign ON campaign_interactions(campaign_id)")

def load_data(db_path):
    with sqlite3.connect(db_path) as conn:
        tx = pd.read_sql_query("SELECT * FROM transactions", conn, parse_dates=["transaction_date"])
        customers = pd.read_sql_query("SELECT * FROM customers", conn, parse_dates=["signup_date"])
        campaigns = pd.read_sql_query("SELECT * FROM campaigns", conn, parse_dates=["start_date"])
        interactions = pd.read_sql_query("SELECT * FROM campaign_interactions", conn, parse_dates=["interaction_date"])
    return tx, customers, campaigns, interactions
