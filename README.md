# PayPulse – Payment Transaction & Marketing Experimentation Analytics

PayPulse is an end-to-end fintech analytics portfolio project built with Python, SQL, statistical testing and Streamlit. It explores payment performance, customer behaviour, marketing campaign outcomes and A/B experimentation through an interactive dashboard.

> **Important:** PayPulse is an independent educational project. It is not affiliated with PayPal and uses entirely synthetic data. No real customer, payment or PayPal data is included.

## Features

- **Payment analytics:** transaction volume, payment volume, success rate, average transaction value, payment-method mix and daily trends.
- **Customer analytics:** customer segments, successful spend and transaction activity.
- **Marketing analytics:** campaign interactions, conversions, conversion rates, estimated revenue, cost per conversion and illustrative ROI.
- **A/B testing:** two-sided two-proportion z-test, p-value, absolute/relative lift and approximate 95% confidence interval for the difference in conversion rates.
- **SQL Lab:** run read-only SELECT queries against the local SQLite database.
- **Synthetic data generation:** reproducible sample data generated locally on first launch.

## Tech stack

Python, Pandas, NumPy, SQLite, SQL, SciPy/Statsmodels, Plotly and Streamlit.

## Requirements

- Windows 10/11, macOS or Linux
- Python 3.10–3.12 recommended
- Internet connection for the initial Python package installation

Check Python:

```bash
python --version
```

On Windows, if `python` is not recognized, install Python from https://www.python.org/downloads/ and select **Add Python to PATH** during installation.

## Run locally (Windows)

1. Download and extract the project ZIP.
2. Open the extracted `paypulse` folder in VS Code.
3. Open the VS Code terminal: **Terminal → New Terminal**.
4. Create a virtual environment:

```powershell
python -m venv .venv
```

5. Activate it:

```powershell
.venv\Scripts\activate
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.venv\Scripts\activate
```

6. Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

7. Start the dashboard:

```powershell
streamlit run app.py
```

The dashboard should open in your browser at `http://localhost:8501`.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## First run and database

On first launch, PayPulse creates `data/paypulse.db` and populates it with seeded synthetic data:
- 10,000 customer profiles
- 100,000 payment transactions
- 20 marketing campaigns
- 30,000 campaign interactions

Data generation may take a short while. Subsequent launches reuse the database. To regenerate the database, stop Streamlit, delete `data/paypulse.db`, and restart the app.

## Project structure

```text
paypulse/
├── app.py                  # Streamlit application and dashboard pages
├── requirements.txt        # Python dependencies
├── README.md               # Setup and project documentation
├── sql/
│   └── schema.sql          # Relational schema reference
├── src/
│   ├── __init__.py
│   ├── database.py         # Synthetic data generation and SQLite I/O
│   └── analytics.py        # KPIs, campaign metrics and A/B test logic
└── data/
    └── paypulse.db         # Generated on first run; not committed
```

## Dashboard guide

1. **Overview:** filter transaction dates, statuses and payment methods; inspect volume, success rate and daily trends.
2. **Transactions:** explore and download the filtered transaction records as CSV.
3. **Customers:** compare successful spend across customer segments.
4. **Marketing:** compare campaign conversion rates, spend, attributed revenue and illustrative ROI.
5. **A/B Testing:** enter control/treatment visitors and conversions to test the difference in conversion rates.
6. **SQL Lab:** select an example query or write your own read-only `SELECT` query.

## A/B testing methodology

The calculator compares two independent conversion proportions using a two-sided two-proportion z-test.

- Null hypothesis (H0): control and treatment conversion rates are equal.
- Alternative hypothesis (H1): conversion rates differ.
- Significance threshold: 0.05.
- The reported confidence interval is a normal-approximation interval for treatment minus control.

A statistically significant result does **not** automatically mean a feature should launch. Check randomization, sample-ratio mismatch, experiment duration, guardrail metrics, novelty effects and business impact. Plan sample size and minimum detectable effect before running a real experiment. This demo does not implement sequential testing or multiple-comparison correction.

## Metric definitions and assumptions

- **Payment volume:** sum of transaction amounts for records with `Success` status.
- **Success rate:** successful transaction attempts divided by all attempts in the filtered data.
- **Average transaction:** arithmetic mean amount across filtered transaction attempts.
- **Campaign conversion rate:** conversions divided by recorded campaign interactions.
- **Attributed revenue:** illustrative fixed estimate of `$75` per campaign conversion.
- **ROI:** `(estimated attributed revenue - campaign spend) / campaign spend × 100`.

Campaign revenue and ROI are illustrative assumptions for demonstrating analytics, not observed financial results. The synthetic generator assigns campaign conversions randomly and does not model causal campaign effects.

## Example SQL questions

```sql
-- Monthly successful payment volume
SELECT
    strftime('%Y-%m', transaction_date) AS month,
    COUNT(*) AS successful_transactions,
    ROUND(SUM(amount), 2) AS payment_volume
FROM transactions
WHERE status = 'Success'
GROUP BY month
ORDER BY month;

-- Top 10 customers by successful spend
SELECT
    c.customer_id,
    c.segment,
    ROUND(SUM(t.amount), 2) AS total_spend
FROM customers c
JOIN transactions t USING (customer_id)
WHERE t.status = 'Success'
GROUP BY c.customer_id, c.segment
ORDER BY total_spend DESC
LIMIT 10;

-- Payment success rate by method
SELECT
    payment_method,
    COUNT(*) AS attempts,
    SUM(CASE WHEN status = 'Success' THEN 1 ELSE 0 END) AS successes,
    ROUND(100.0 * SUM(CASE WHEN status = 'Success' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_pct
FROM transactions
GROUP BY payment_method;
```

## Troubleshooting

**`python` is not recognized:** install Python and enable Add Python to PATH, then reopen VS Code.

**`streamlit` is not recognized:** activate `.venv` and run `python -m pip install -r requirements.txt`; launch with `python -m streamlit run app.py`.

**Port 8501 is busy:**

```bash
streamlit run app.py --server.port 8502
```

**Want a clean database:** stop the app, delete `data/paypulse.db`, and relaunch.

**Import errors:** make sure the terminal's current directory is the project root (the folder containing `app.py`).

## Limitations and responsible use

This is a portfolio demonstration, not a production payment system. It does not process payments, connect to PayPal, store sensitive payment credentials, or make real financial decisions. The generated data is synthetic. The dashboard's campaign attribution and ROI are simplified assumptions; do not interpret them as causal marketing lift.

## Suggested future extensions

- PostgreSQL deployment and scheduled ETL
- Realistic campaign attribution and cohort retention analysis
- Sample-size and power calculator for experiment planning
- Experiment guardrail metrics and sample-ratio mismatch checks
- Automated data-quality tests and unit tests
- Tableau dashboard version
- Cloud deployment

## Interview discussion points

Be prepared to explain:
1. Why payment success rate and payment volume should be monitored together.
2. How SQL joins and window functions support customer and transaction analysis.
3. The assumptions behind the two-proportion z-test.
4. Why statistical significance is different from business significance.
5. Why the synthetic campaign ROI is illustrative rather than causal.
