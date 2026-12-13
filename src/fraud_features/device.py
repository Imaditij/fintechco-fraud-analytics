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


def new_device_payout_change(
    device_logins: pd.DataFrame,
    payout_changes: pd.DataFrame,
    window: pd.Timedelta = pd.Timedelta(hours=1),
    reference_ts: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Flag customers who changed their payout account from a device that had just logged in as new.

    A customer is flagged when a payout change has the same ``device_id`` as a new-device login
    for that customer, and the change happens within ``window`` after the login (inclusive, and
    never before it). Events after ``reference_ts`` are ignored (default: no cap).
    """
    cols = ["customer_id", "new_device_payout_change"]
    if device_logins.empty and payout_changes.empty:
        return pd.DataFrame(columns=cols)
    logins = device_logins.copy()
    changes = payout_changes.copy()
    logins["login_ts"] = pd.to_datetime(logins["login_ts"], utc=True)
    changes["change_ts"] = pd.to_datetime(changes["change_ts"], utc=True)
    if reference_ts is not None:
        ref = pd.to_datetime(reference_ts, utc=True)
        logins = logins[logins["login_ts"] <= ref]
        changes = changes[changes["change_ts"] <= ref]
    new_logins = logins[logins["is_new_device"].astype(bool)]
    pairs = new_logins.merge(changes, on=["customer_id", "device_id"], how="inner")
    gap = pairs["change_ts"] - pairs["login_ts"]
    hits = pairs[(gap >= pd.Timedelta(0)) & (gap <= window)]
    customers = pd.DataFrame({"customer_id": sorted(set(logins["customer_id"]) | set(changes["customer_id"]))})
    customers["new_device_payout_change"] = customers["customer_id"].isin(hits["customer_id"])
    return customers
