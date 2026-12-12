"""Transaction velocity features."""
from __future__ import annotations
import pandas as pd


def compute_velocity_features(
    transactions: pd.DataFrame,
    reference_ts: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Compute 24h transaction count and payout volume per customer."""
    if transactions.empty:
        return pd.DataFrame(columns=["customer_id", "txn_count_24h", "payout_amount_24h"])
    df = transactions.copy()
    df["txn_ts"] = pd.to_datetime(df["txn_ts"], utc=True)
    ref = pd.to_datetime(reference_ts, utc=True) if reference_ts is not None else df["txn_ts"].max()
    recent = df[(df["txn_ts"] >= ref - pd.Timedelta(hours=24)) & (df["txn_ts"] <= ref)].copy()
    recent["payout_usd"] = recent["amount_usd"].where(recent["txn_type"] == "payout", 0.0).astype(float)
    customers = pd.DataFrame({"customer_id": sorted(df["customer_id"].unique())})
    agg = recent.groupby("customer_id", as_index=False).agg(
        txn_count_24h=("txn_ts", "count"),
        payout_amount_24h=("payout_usd", "sum"),
    )
    out = customers.merge(agg, on="customer_id", how="left")
    out["txn_count_24h"] = out["txn_count_24h"].fillna(0).astype(int)
    out["payout_amount_24h"] = out["payout_amount_24h"].fillna(0.0).round(2)
    return out
