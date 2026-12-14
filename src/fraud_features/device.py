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
) -> pd.DataFrame:
    """Flag customers who changed payout account from a device first seen in a login shortly before.

    A customer is flagged when a payout change occurs within ``window`` after a new-device login
    (``is_new_device`` true) by the same customer on the same ``device_id``. Returns one row per
    payout change: ``customer_id``, ``change_id``, ``change_ts``, ``device_id`` and the boolean
    ``new_device_payout_change``.
    """
    cols = ["customer_id", "change_id", "change_ts", "device_id", "new_device_payout_change"]
    if payout_changes.empty:
        return pd.DataFrame(columns=cols)
    chg = payout_changes[["customer_id", "change_id", "change_ts", "device_id"]].copy()
    chg["change_ts"] = pd.to_datetime(chg["change_ts"], utc=True)
    logins = device_logins[["customer_id", "login_ts", "device_id", "is_new_device"]].copy()
    logins["login_ts"] = pd.to_datetime(logins["login_ts"], utc=True)
    logins = logins[logins["is_new_device"].astype(bool)].drop(columns="is_new_device")
    merged = chg.merge(logins, on=["customer_id", "device_id"], how="left")
    delta = merged["change_ts"] - merged["login_ts"]
    merged["hit"] = (delta >= pd.Timedelta(0)) & (delta <= window)
    hit = merged.groupby("change_id")["hit"].any()
    chg["new_device_payout_change"] = chg["change_id"].map(hit).fillna(False).astype(bool)
    return chg[cols].reset_index(drop=True)
