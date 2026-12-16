-- PayPulse relational schema (SQLite)
CREATE TABLE customers (
  customer_id INTEGER PRIMARY KEY, signup_date TEXT, country TEXT,
  segment TEXT, acquisition_channel TEXT
);
CREATE TABLE transactions (
  transaction_id INTEGER PRIMARY KEY, customer_id INTEGER,
  transaction_date TEXT, amount REAL, currency TEXT, status TEXT,
  payment_method TEXT, device TEXT,
  FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE campaigns (
  campaign_id INTEGER PRIMARY KEY, campaign_name TEXT, channel TEXT,
  start_date TEXT, spend REAL, target_audience TEXT
);
CREATE TABLE campaign_interactions (
  interaction_id INTEGER PRIMARY KEY, campaign_id INTEGER, customer_id INTEGER,
  interaction_date TEXT, converted INTEGER,
  FOREIGN KEY(campaign_id) REFERENCES campaigns(campaign_id),
  FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);
