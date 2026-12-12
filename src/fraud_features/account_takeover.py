"""Account-takeover signal: new-device login followed by same-device payout change."""
from __future__ import annotations
import pandas as pd


def new_device_payout_change(
    device_logins: pd.DataFrame,
    payout_changes: pd.DataFrame,
    window_minutes: int = 60,
) -> pd.DataFrame:
    """Flag customers with a new-device login and same-device payout change within window_minutes."""
    if device_logins.empty or payout_changes.empty:
        return pd.DataFrame(columns=["customer_id", "ato_new_device_payout_change"])
    logins = device_logins[device_logins["is_new_device"].astype(bool)][["customer_id", "device_id", "login_ts"]].copy()
    changes = payout_changes[["customer_id", "device_id", "change_ts"]].copy()
    logins["login_ts"] = pd.to_datetime(logins["login_ts"], utc=True)
    changes["change_ts"] = pd.to_datetime(changes["change_ts"], utc=True)
    merged = logins.merge(changes, on=["customer_id", "device_id"], how="inner")
    delta_min = (merged["change_ts"] - merged["login_ts"]).dt.total_seconds() / 60.0
    flagged = set(merged[(delta_min >= 0) & (delta_min <= window_minutes)]["customer_id"])
    all_customers = sorted(set(device_logins["customer_id"]).union(payout_changes["customer_id"]))
    return pd.DataFrame({"customer_id": all_customers, "ato_new_device_payout_change": [c in flagged for c in all_customers]})
