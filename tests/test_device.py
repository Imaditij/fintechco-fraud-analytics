import pandas as pd
from fraud_features.device import new_device_logins_7d


def test_new_device_logins_7d():
    logins = pd.DataFrame([
        {"customer_id": "C1", "login_ts": "2026-11-10T10:00:00Z", "is_new_device": True},
        {"customer_id": "C1", "login_ts": "2026-11-09T10:00:00Z", "is_new_device": False},
        {"customer_id": "C1", "login_ts": "2026-11-01T10:00:00Z", "is_new_device": True},
        {"customer_id": "C2", "login_ts": "2026-11-10T10:00:00Z", "is_new_device": False},
    ])
    res = new_device_logins_7d(logins, reference_ts=pd.Timestamp("2026-11-10T12:00:00Z")).set_index("customer_id")
    assert res.loc["C1", "new_device_logins_7d"] == 1
    assert res.loc["C2", "new_device_logins_7d"] == 0


from fraud_features.device import new_device_payout_change_flag


def _logins():
    return pd.DataFrame([
        {"customer_id": "C1", "login_ts": "2026-11-10T10:00:00Z", "device_id": "dA", "is_new_device": True},
        {"customer_id": "C2", "login_ts": "2026-11-10T10:00:00Z", "device_id": "dA", "is_new_device": True},
        {"customer_id": "C3", "login_ts": "2026-11-10T10:00:00Z", "device_id": "dA", "is_new_device": False},
        {"customer_id": "C4", "login_ts": "2026-11-10T10:00:00Z", "device_id": "dA", "is_new_device": True},
        {"customer_id": "C5", "login_ts": "2026-11-10T10:00:00Z", "device_id": "dA", "is_new_device": True},
    ])


def _changes():
    return pd.DataFrame([
        {"customer_id": "C1", "change_ts": "2026-11-10T10:45:00Z", "device_id": "dA"},  # in window, same device
        {"customer_id": "C2", "change_ts": "2026-11-10T12:00:00Z", "device_id": "dA"},  # too late
        {"customer_id": "C3", "change_ts": "2026-11-10T10:10:00Z", "device_id": "dA"},  # login not new
        {"customer_id": "C4", "change_ts": "2026-11-10T10:10:00Z", "device_id": "dB"},  # different device
        {"customer_id": "C5", "change_ts": "2026-11-10T09:50:00Z", "device_id": "dA"},  # change before login
    ])


def test_new_device_payout_change_flag_default_window():
    res = new_device_payout_change_flag(_logins(), _changes()).set_index("customer_id")["new_device_payout_change"]
    assert res.to_dict() == {"C1": True, "C2": False, "C3": False, "C4": False, "C5": False}


def test_new_device_payout_change_flag_custom_window_and_boundary():
    res = new_device_payout_change_flag(_logins(), _changes(), window=pd.Timedelta(hours=2)).set_index("customer_id")
    assert res.loc["C2", "new_device_payout_change"]  # exactly 2h is inclusive
    assert not res.loc["C5", "new_device_payout_change"]


def test_new_device_payout_change_flag_empty():
    empty_l = _logins().iloc[0:0]
    empty_c = _changes().iloc[0:0]
    assert new_device_payout_change_flag(empty_l, empty_c).empty
    res = new_device_payout_change_flag(_logins(), empty_c)
    assert not res["new_device_payout_change"].any()
