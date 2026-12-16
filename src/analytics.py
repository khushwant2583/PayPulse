import pandas as pd
from statsmodels.stats.proportion import proportions_ztest, proportion_confint

def payment_kpis(tx):
    if tx.empty:
        return {"transactions":0,"volume":0.0,"success_rate":0.0,"avg_transaction":0.0}
    successes = int((tx.status == "Success").sum())
    return {
        "transactions":len(tx),
        "volume":float(tx.loc[tx.status=="Success","amount"].sum()),
        "success_rate":100*successes/len(tx),
        "avg_transaction":float(tx.amount.mean())
    }

def monthly_trends(tx):
    data=tx.copy()
    data["month"]=data.transaction_date.dt.to_period("M").astype(str)
    return data.groupby("month",as_index=False).agg(transactions=("transaction_id","count"),volume=("amount","sum"))

def customer_segments(tx):
    successful=tx[tx.status=="Success"]
    if successful.empty:
        return pd.DataFrame(columns=["segment","customers","transactions","total_spend","avg_spend_per_customer"])
    result=successful.groupby("segment").agg(customers=("customer_id","nunique"),transactions=("transaction_id","count"),total_spend=("amount","sum")).reset_index()
    result["avg_spend_per_customer"]=(result.total_spend/result.customers).round(2)
    result["total_spend"]=result.total_spend.round(2)
    return result

def campaign_performance(campaigns, interactions):
    agg=interactions.groupby("campaign_id").agg(interactions=("interaction_id","count"),conversions=("converted","sum")).reset_index()
    out=campaigns.merge(agg,on="campaign_id",how="left").fillna({"interactions":0,"conversions":0})
    out["conversion_rate_pct"]=(100*out.conversions/out.interactions.replace(0,pd.NA)).fillna(0).round(2)
    out["cost_per_conversion"]=(out.spend/out.conversions.replace(0,pd.NA)).round(2)
    out["revenue"]=out.conversions*75.0
    out["roi_pct"]=(100*(out.revenue-out.spend)/out.spend).round(2)
    return out.sort_values("conversion_rate_pct",ascending=False)

def run_ab_test(control_conversions, control_total, treatment_conversions, treatment_total):
    if control_total<=0 or treatment_total<=0 or control_conversions>control_total or treatment_conversions>treatment_total:
        raise ValueError("Conversion counts must be between zero and group totals, and totals must be positive.")
    counts=[control_conversions,treatment_conversions]
    nobs=[control_total,treatment_total]
    _, pvalue=proportions_ztest(counts,nobs)
    c_rate=control_conversions/control_total
    t_rate=treatment_conversions/treatment_total
    c_low,c_high=proportion_confint(control_conversions,control_total,method="wilson")
    t_low,t_high=proportion_confint(treatment_conversions,treatment_total,method="wilson")
    # Wald CI for difference in independent proportions
    import math
    se=math.sqrt(c_rate*(1-c_rate)/control_total+t_rate*(1-t_rate)/treatment_total)
    diff=t_rate-c_rate
    return {
        "control_rate":100*c_rate,
        "treatment_rate":100*t_rate,
        "absolute_lift_pp":100*diff,
        "relative_lift_pct":100*diff/c_rate if c_rate else float("nan"),
        "p_value":float(pvalue),
        "ci_low_pp":100*(diff-1.96*se),
        "ci_high_pp":100*(diff+1.96*se),
        "significant":bool(pvalue<0.05),
        "control_ci":[100*c_low,100*c_high],
        "treatment_ci":[100*t_low,100*t_high]
    }
