import pandas as pd
from fraud_features.account_takeover import new_device_payout_change


def test_ato_signal_fires_and_boundaries():
    logins = pd.DataFrame([
        {"customer_id": "C_59M", "device_id": "d1", "login_ts": "2026-11-10T10:00:00Z", "is_new_device": True},
        {"customer_id": "C_61M", "device_id": "d2", "login_ts": "2026-11-10T10:00:00Z", "is_new_device": True},
        {"customer_id": "C_OLD", "device_id": "d3", "login_ts": "2026-11-10T10:00:00Z", "is_new_device": False},
        {"customer_id": "C_DIFF", "device_id": "d4", "login_ts": "2026-11-10T10:00:00Z", "is_new_device": True},
    ])
    changes = pd.DataFrame([
        {"customer_id": "C_59M", "device_id": "d1", "change_ts": "2026-11-10T10:59:00Z"},
        {"customer_id": "C_61M", "device_id": "d2", "change_ts": "2026-11-10T11:01:00Z"},
        {"customer_id": "C_OLD", "device_id": "d3", "change_ts": "2026-11-10T10:10:00Z"},
        {"customer_id": "C_DIFF", "device_id": "d_other", "change_ts": "2026-11-10T10:10:00Z"},
    ])
    res = new_device_payout_change(logins, changes, window_minutes=60).set_index("customer_id")
    assert bool(res.loc["C_59M", "ato_new_device_payout_change"]) is True
    assert bool(res.loc["C_61M", "ato_new_device_payout_change"]) is False
    assert bool(res.loc["C_OLD", "ato_new_device_payout_change"]) is False
    assert bool(res.loc["C_DIFF", "ato_new_device_payout_change"]) is False
