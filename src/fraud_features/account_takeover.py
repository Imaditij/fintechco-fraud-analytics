"""Account-takeover sequence features."""
from __future__ import annotations
import pandas as pd


def new_device_payout_change(
    device_logins: pd.DataFrame,
    payout_changes: pd.DataFrame,
    window: pd.Timedelta = pd.Timedelta(hours=1),
    reference_ts: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Flag customers who changed their payout account from a device first seen within `window` before.

    A payout change at change_ts on device D triggers when the same customer logged in from D with
    is_new_device = TRUE at login_ts, where change_ts - window <= login_ts <= change_ts.
    Only payout changes at or before reference_ts are considered (default: latest change_ts).
    """
    cols = ["customer_id", "new_device_payout_change", "minutes_new_device_to_change"]
    if payout_changes.empty:
        return pd.DataFrame(columns=cols)
    chg = payout_changes[["customer_id", "change_ts", "device_id"]].copy()
    chg["change_ts"] = pd.to_datetime(chg["change_ts"], utc=True)
    ref = pd.to_datetime(reference_ts, utc=True) if reference_ts is not None else chg["change_ts"].max()
    chg = chg[(chg["change_ts"] <= ref) & chg["device_id"].notna()]
    logins = device_logins[["customer_id", "login_ts", "device_id", "is_new_device"]].copy()
    logins["login_ts"] = pd.to_datetime(logins["login_ts"], utc=True)
    logins = logins[logins["is_new_device"].fillna(False).astype(bool) & logins["device_id"].notna()]
    pairs = chg.merge(logins, on=["customer_id", "device_id"], how="inner")
    gap = pairs["change_ts"] - pairs["login_ts"]
    pairs = pairs[(gap >= pd.Timedelta(0)) & (gap <= window)].copy()
    pairs["minutes_new_device_to_change"] = (pairs["change_ts"] - pairs["login_ts"]).dt.total_seconds() / 60
    customers = pd.DataFrame({"customer_id": sorted(set(payout_changes["customer_id"]) | set(device_logins["customer_id"]))})
    agg = pairs.groupby("customer_id", as_index=False).agg(minutes_new_device_to_change=("minutes_new_device_to_change", "min"))
    out = customers.merge(agg, on="customer_id", how="left")
    out["new_device_payout_change"] = out["minutes_new_device_to_change"].notna()
    out["minutes_new_device_to_change"] = out["minutes_new_device_to_change"].round(2)
    return out[cols]
