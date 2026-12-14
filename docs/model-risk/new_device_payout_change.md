# Model / Rule Change Note: New-Device Payout Change
- **Date:** 2026-12-14
- **Author:** Fraud Data Science

## What Changed
New rule-based feature `new_device_payout_change` (`src/fraud_features/device.py`) flags a payout-account change made on the same device within 1 hour after a new-device login. Spec: `docs/specs/new_device_payout_change.md`.

## Why
Account takeovers follow the sequence new-device login, payout-account change, withdrawal. Backtest (Sep-Nov 2026) at 1 h: 80.6% of fraud customers caught, 67.6% precision, $1.34M of $1.63M fraud dollars covered.

## Risks & Customer Impact
- Roughly 120 false alarms in the backtest (about 1 in 3 flags); legitimate customers who buy a new phone and update their bank would face review or step-up friction. Action should be review, not auto-block.
- Backtest is in-sample, with customer-level (not time-ordered) fraud labels; real performance may be lower.
- Attackers can evade by waiting beyond the window.
- Uses no PII; no demographic inputs.

## Monitoring Plan
Shadow mode first. Track weekly flag rate, review-confirmed precision, fraud dollars caught, and drift in new-device and payout-change volumes. Revisit the window after one full quarter of out-of-sample data.
