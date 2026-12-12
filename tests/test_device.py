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
