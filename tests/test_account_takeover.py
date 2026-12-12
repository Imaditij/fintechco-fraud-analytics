import pandas as pd
from fraud_features.account_takeover import new_device_payout_change

LOGINS = pd.DataFrame([
    # C1: new device D1 at 10:00, payout change from D1 at 10:40 -> positive (40 min)
    {"customer_id": "C1", "login_ts": "2026-11-10T10:00:00Z", "device_id": "D1", "is_new_device": True},
    # C2: new device D2, change from a different device D9 -> negative
    {"customer_id": "C2", "login_ts": "2026-11-10T10:00:00Z", "device_id": "D2", "is_new_device": True},
    # C3: known (not new) device D3 -> negative
    {"customer_id": "C3", "login_ts": "2026-11-10T10:00:00Z", "device_id": "D3", "is_new_device": False},
    # C4: new device D4 at 10:00, change at exactly 11:00 -> boundary, included
    {"customer_id": "C4", "login_ts": "2026-11-10T10:00:00Z", "device_id": "D4", "is_new_device": True},
    # C5: new device D5 at 10:00, change at 11:00:01 -> just outside 1h
    {"customer_id": "C5", "login_ts": "2026-11-10T10:00:00Z", "device_id": "D5", "is_new_device": True},
    # C6: new-device login on D6 happens AFTER the change -> negative
    {"customer_id": "C6", "login_ts": "2026-11-10T11:00:00Z", "device_id": "D6", "is_new_device": True},
    # C7: changes from D1, which is only new for C1 -> negative (match is per customer)
    {"customer_id": "C7", "login_ts": "2026-11-10T09:00:00Z", "device_id": "D7", "is_new_device": False},
])
CHANGES = pd.DataFrame([
    {"customer_id": "C1", "change_ts": "2026-11-10T10:40:00Z", "device_id": "D1"},
    {"customer_id": "C2", "change_ts": "2026-11-10T10:10:00Z", "device_id": "D9"},
    {"customer_id": "C3", "change_ts": "2026-11-10T10:10:00Z", "device_id": "D3"},
    {"customer_id": "C4", "change_ts": "2026-11-10T11:00:00Z", "device_id": "D4"},
    {"customer_id": "C5", "change_ts": "2026-11-10T11:00:01Z", "device_id": "D5"},
    {"customer_id": "C6", "change_ts": "2026-11-10T10:30:00Z", "device_id": "D6"},
    {"customer_id": "C7", "change_ts": "2026-11-10T10:00:00Z", "device_id": "D1"},
])
REF = pd.Timestamp("2026-11-10T12:00:00Z")


def test_new_device_payout_change_1h():
    res = new_device_payout_change(LOGINS, CHANGES, reference_ts=REF).set_index("customer_id")
    flagged = set(res.index[res["new_device_payout_change"]])
    assert flagged == {"C1", "C4"}
    assert res.loc["C1", "minutes_new_device_to_change"] == 40.0
    assert res.loc["C4", "minutes_new_device_to_change"] == 60.0
    assert pd.isna(res.loc["C2", "minutes_new_device_to_change"])


def test_wider_window_catches_boundary_miss():
    res = new_device_payout_change(LOGINS, CHANGES, window=pd.Timedelta(hours=6), reference_ts=REF).set_index("customer_id")
    assert res.loc["C5", "new_device_payout_change"]
    assert not res.loc["C6", "new_device_payout_change"]


def test_ignores_changes_after_reference_ts():
    res = new_device_payout_change(LOGINS, CHANGES, reference_ts=pd.Timestamp("2026-11-10T10:30:00Z")).set_index("customer_id")
    assert not res.loc["C1", "new_device_payout_change"]


def test_uses_closest_login_when_multiple():
    logins = pd.DataFrame([
        {"customer_id": "C1", "login_ts": "2026-11-10T10:00:00Z", "device_id": "D1", "is_new_device": True},
        {"customer_id": "C1", "login_ts": "2026-11-10T10:30:00Z", "device_id": "D1", "is_new_device": True},
    ])
    changes = pd.DataFrame([{"customer_id": "C1", "change_ts": "2026-11-10T10:45:00Z", "device_id": "D1"}])
    res = new_device_payout_change(logins, changes).set_index("customer_id")
    assert res.loc["C1", "minutes_new_device_to_change"] == 15.0


def test_new_device_payout_change_empty():
    res = new_device_payout_change(LOGINS.iloc[0:0], CHANGES.iloc[0:0])
    assert res.empty
    assert list(res.columns) == ["customer_id", "new_device_payout_change", "minutes_new_device_to_change"]
