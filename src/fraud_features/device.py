"""Device hygiene and login features."""
from __future__ import annotations
import pandas as pd


def new_device_logins_7d(
    device_logins: pd.DataFrame,
    reference_ts: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Count logins from new devices in the last 7 days per customer."""
    if device_logins.empty:
        return pd.DataFrame(columns=["customer_id", "new_device_logins_7d"])
    df = device_logins.copy()
    df["login_ts"] = pd.to_datetime(df["login_ts"], utc=True)
    ref = pd.to_datetime(reference_ts, utc=True) if reference_ts is not None else df["login_ts"].max()
    recent = df[(df["login_ts"] >= ref - pd.Timedelta(days=7)) & (df["login_ts"] <= ref) & df["is_new_device"].astype(bool)]
    customers = pd.DataFrame({"customer_id": sorted(df["customer_id"].unique())})
    agg = recent.groupby("customer_id", as_index=False).agg(new_device_logins_7d=("login_ts", "count"))
    out = customers.merge(agg, on="customer_id", how="left")
    out["new_device_logins_7d"] = out["new_device_logins_7d"].fillna(0).astype(int)
    return out
