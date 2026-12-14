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


from fraud_features.device import new_device_payout_change


def _logins():
    return pd.DataFrame([
        {"customer_id": "C1", "login_ts": "2026-11-10T10:00:00Z", "device_id": "d1", "is_new_device": True},
        {"customer_id": "C2", "login_ts": "2026-11-10T10:00:00Z", "device_id": "d2", "is_new_device": False},
        {"customer_id": "C3", "login_ts": "2026-11-10T10:00:00Z", "device_id": "d3", "is_new_device": True},
    ])


def _changes(rows):
    return pd.DataFrame([
        {"customer_id": c, "change_id": i, "change_ts": ts, "device_id": d} for i, (c, ts, d) in enumerate(rows)
    ])


def test_new_device_payout_change_window_and_device():
    chg = _changes([
        ("C1", "2026-11-10T10:20:00Z", "d1"),   # within 30m, same device -> flag
        ("C1", "2026-11-10T11:30:00Z", "d1"),   # 90m later -> outside 1h
        ("C2", "2026-11-10T10:10:00Z", "d2"),   # login not new -> no flag
        ("C3", "2026-11-10T10:10:00Z", "other"),  # different device -> no flag
        ("C3", "2026-11-10T09:50:00Z", "d3"),   # change before login -> no flag
    ])
    res = new_device_payout_change(_logins(), chg, window=pd.Timedelta(hours=1))
    assert res["new_device_payout_change"].tolist() == [True, False, False, False, False]


def test_new_device_payout_change_wider_window_and_boundary():
    chg = _changes([("C1", "2026-11-10T11:00:00Z", "d1"), ("C1", "2026-11-10T16:00:00Z", "d1")])
    assert new_device_payout_change(_logins(), chg, pd.Timedelta(hours=1))["new_device_payout_change"].tolist() == [True, False]
    assert new_device_payout_change(_logins(), chg, pd.Timedelta(hours=6))["new_device_payout_change"].tolist() == [True, True]


def test_new_device_payout_change_empty():
    assert new_device_payout_change(_logins(), _changes([])).empty
