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


def _logins(rows):
    return pd.DataFrame(rows, columns=["customer_id", "login_ts", "device_id", "is_new_device"])


def _changes(rows):
    return pd.DataFrame(rows, columns=["customer_id", "change_ts", "device_id"])


def _flags(logins, changes, **kw):
    return new_device_payout_change(logins, changes, **kw).set_index("customer_id")["new_device_payout_change"]


def test_new_device_payout_change_positive_and_negatives():
    logins = _logins([
        ("C1", "2026-11-10T10:00:00Z", "D1", True),    # new device, change 20m later -> flag
        ("C2", "2026-11-10T10:00:00Z", "D2", True),    # new device, change from a DIFFERENT device
        ("C3", "2026-11-10T10:00:00Z", "D3", False),   # known device -> no flag
        ("C4", "2026-11-10T10:00:00Z", "D4", True),    # new device, no change at all
        ("C5", "2026-11-10T10:00:00Z", "D5", True),    # change 3h later: outside a 1h window
    ])
    changes = _changes([
        ("C1", "2026-11-10T10:20:00Z", "D1"),
        ("C2", "2026-11-10T10:20:00Z", "DX"),
        ("C3", "2026-11-10T10:20:00Z", "D3"),
        ("C5", "2026-11-10T13:00:00Z", "D5"),
    ])
    res = _flags(logins, changes, window=pd.Timedelta(hours=1))
    assert res.to_dict() == {"C1": True, "C2": False, "C3": False, "C4": False, "C5": False}
    assert _flags(logins, changes, window=pd.Timedelta(hours=6))["C5"]


def test_new_device_payout_change_window_boundary_and_ordering():
    logins = _logins([("C1", "2026-11-10T10:00:00Z", "D1", True), ("C2", "2026-11-10T10:00:00Z", "D2", True),
                      ("C3", "2026-11-10T10:00:00Z", "D3", True)])
    changes = _changes([
        ("C1", "2026-11-10T10:30:00Z", "D1"),   # exactly 30m -> inside (inclusive)
        ("C2", "2026-11-10T10:30:01Z", "D2"),   # 1s past the window -> outside
        ("C3", "2026-11-10T09:59:00Z", "D3"),   # change BEFORE the login -> never flagged
    ])
    res = _flags(logins, changes, window=pd.Timedelta(minutes=30))
    assert res.to_dict() == {"C1": True, "C2": False, "C3": False}


def test_new_device_payout_change_reference_ts_and_empty():
    logins = _logins([("C1", "2026-11-10T10:00:00Z", "D1", True)])
    changes = _changes([("C1", "2026-11-10T10:20:00Z", "D1")])
    assert not _flags(logins, changes, reference_ts=pd.Timestamp("2026-11-10T10:10:00Z"))["C1"]
    assert _flags(logins, changes, reference_ts=pd.Timestamp("2026-11-10T10:20:00Z"))["C1"]
    empty = new_device_payout_change(logins.iloc[0:0], changes.iloc[0:0])
    assert empty.empty and list(empty.columns) == ["customer_id", "new_device_payout_change"]
