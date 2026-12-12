"""Backtest evaluation helpers for binary customer-level fraud signals."""
from __future__ import annotations
from collections.abc import Iterable, Mapping


def evaluate_flag(
    flagged_customers: Iterable[str],
    fraud_customers: Iterable[str],
    fraud_amounts: Mapping[str, float],
) -> dict[str, int | float]:
    """Evaluate a customer-level boolean fraud signal."""
    flagged, fraud = set(flagged_customers), set(fraud_customers)
    caught_ids = flagged & fraud
    caught, missed, false_alarms = len(caught_ids), len(fraud - flagged), len(flagged - fraud)
    return {
        "caught": caught,
        "missed": missed,
        "false_alarms": false_alarms,
        "precision": round(caught / len(flagged), 4) if flagged else 0.0,
        "recall": round(caught / len(fraud), 4) if fraud else 0.0,
        "dollars_caught": round(sum(float(fraud_amounts.get(c, 0.0)) for c in caught_ids), 2),
    }
