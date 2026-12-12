"""Backtest new_device_payout_change across windows on the Sep-Nov 2026 extracts.

Run: .venv/bin/python notebooks/backtest_new_device_payout_change.py
Inputs (from sql/): data/extracts/{payouts_last_90d,new_device_logins_90d,payout_changes_90d}.csv
"""
import pandas as pd
from fraud_features.account_takeover import new_device_payout_change
from fraud_features.backtest import evaluate_flag

D = "data/extracts/"
payouts = pd.read_csv(D + "payouts_last_90d.csv")
logins = pd.read_csv(D + "new_device_logins_90d.csv")
changes = pd.read_csv(D + "payout_changes_90d.csv")
payouts["txn_ts"] = pd.to_datetime(payouts["txn_ts"], utc=True)
changes["change_ts"] = pd.to_datetime(changes["change_ts"], utc=True)
fraud = payouts[payouts["is_fraud"]]
fraud_amounts = fraud.groupby("customer_id")["amount_usd"].sum().to_dict()
total_fraud_usd = sum(fraud_amounts.values())

rows = []
for label, w in [("30m", "30min"), ("1h", "1h"), ("6h", "6h"), ("24h", "24h")]:
    feat = new_device_payout_change(logins, changes, window=pd.Timedelta(w), reference_ts=pd.Timestamp("2026-12-01", tz="UTC"))
    flagged = feat.loc[feat["new_device_payout_change"], "customer_id"]
    m = evaluate_flag(flagged, fraud_amounts.keys(), fraud_amounts)
    rows.append({"window": label, "flagged": len(flagged), **m, "pct_fraud_usd": round(m["dollars_caught"] / total_fraud_usd, 4)})
res = pd.DataFrame(rows).rename(columns={"recall": "catch_rate"})
print(f"Fraud customers: {len(fraud_amounts)}  fraud payout USD: {total_fraud_usd:,.2f}")
print(res.to_string(index=False))
