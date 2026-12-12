from fraud_features.backtest import evaluate_flag


def test_evaluate_flag():
    m = evaluate_flag(
        flagged_customers=["C1", "C2", "C3"],
        fraud_customers=["C1", "C2", "C4"],
        fraud_amounts={"C1": 1000.0, "C2": 2500.0, "C4": 500.0},
  )
    assert m == {"caught": 2, "missed": 1, "false_alarms": 1, "precision": 0.6667, "recall": 0.6667, "dollars_caught": 3500.0}
