"""Backtest new_device_payout_change over several windows. Usage: python backtest_...py (run from repo root)."""
import pandas as pd
from fraud_features.backtest import evaluate_flag
from fraud_features.device import new_device_payout_change

E = "data/extracts/"
logins = pd.read_csv(E + "new_device_logins.csv")
changes = pd.read_csv(E + "payout_changes.csv")
payouts = pd.read_csv(E + "payouts.csv", parse_dates=["txn_ts"])
payouts["txn_ts"] = pd.to_datetime(payouts["txn_ts"], utc=True)
fraud = payouts[payouts["is_fraud"]]
amounts = fraud.groupby("customer_id")["amount_usd"].sum().to_dict()
base = len(set(payouts["customer_id"]) | set(changes["customer_id"]) | set(logins["customer_id"]))
print(f"fraud payout customers={len(amounts)}  fraud $={sum(amounts.values()):,.2f}  customers seen={base}")
for label, w in [("30m", "30min"), ("1h", "1h"), ("6h", "6h"), ("24h", "24h")]:
    flags = new_device_payout_change(logins, changes, window=pd.Timedelta(w))
    flagged = flags.loc[flags["new_device_payout_change"], "customer_id"]
    m = evaluate_flag(flagged, amounts.keys(), amounts)
    print(label, "flagged", len(flagged), m, "fpr_vs_all=%.4f" % (m["false_alarms"] / (base - len(amounts))))
