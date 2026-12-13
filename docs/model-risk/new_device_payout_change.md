# Model / Rule Change Note: new_device_payout_change
- **Date:** 2026-12-13
- **Author:** Fraud Data Science

## What Changed
New rule feature `new_device_payout_change` (1h window) in `fraud_features.device`.

## Why
Account takeover pattern (new-device login, payout change, withdrawal). Backtest: 80.7% of fraud customers caught, 67.6% precision, $1.34M of $1.63M fraud dollars.

## Risks & Customer Impact
~120 false alarms per quarter-sized backtest (customers who legitimately add a device and change bank on the same day). Impact limited to a hold/review. Backtest is in-sample and synthetic-like; no out-of-time check yet.

## Monitoring Plan
Shadow mode, weekly precision/recall, review of false-alarm cases with Fraud Ops, revisit window after 4 weeks.
