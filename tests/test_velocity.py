import pandas as pd
from fraud_features.velocity import compute_velocity_features


def test_velocity_counts_only_last_24h():
    txns = pd.DataFrame([
        {"customer_id": "C1", "txn_ts": "2026-11-10T10:00:00Z", "txn_type": "payout", "amount_usd": 500.0},
        {"customer_id": "C1", "txn_ts": "2026-11-10T12:00:00Z", "txn_type": "card_purchase", "amount_usd": 50.0},
        {"customer_id": "C1", "txn_ts": "2026-11-08T09:00:00Z", "txn_type": "payout", "amount_usd": 999.0},
        {"customer_id": "C2", "txn_ts": "2026-11-08T09:00:00Z", "txn_type": "payout", "amount_usd": 100.0},
    ])
    res = compute_velocity_features(txns, reference_ts=pd.Timestamp("2026-11-10T12:00:00Z")).set_index("customer_id")
    assert res.loc["C1", "txn_count_24h"] == 2
    assert res.loc["C1", "payout_amount_24h"] == 500.0
    assert res.loc["C2", "txn_count_24h"] == 0
    assert res.loc["C2", "payout_amount_24h"] == 0.0


def test_velocity_empty():
    res = compute_velocity_features(pd.DataFrame(columns=["customer_id", "txn_ts", "txn_type", "amount_usd"]))
    assert res.empty
