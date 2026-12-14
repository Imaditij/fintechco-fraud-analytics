# Model / Rule Change Note: New-Device Payout Change
- **Date:** 2026-12-14
- **Author:** Fraud Data Science

## What Changed
Added the rule-based feature `new_device_payout_change` (1-hour window, same device) to the fraud feature library, with tests and a spec for the Payments Service. No trained model; no existing feature changed.

## Why
Account takeovers follow a pattern: new-device login, payout account change, withdrawal. Backtest (Sep-Nov 2026): 250 of 310 fraud customers caught (80.6%), 120 false alarms, $1.34M of $1.63M fraud dollars caught.

## Risks & Customer Impact
- About 1 in 3 flagged customers (120 of 370 in backtest) are legitimate, e.g. people who get a new phone and update their bank. Impact: step-up verification or a delayed withdrawal.
- Misses 19% of fraud customers (slower takeovers, card fraud); it is one signal, not a full control.
- Backtest is in-sample on one 3-month period; production performance may be lower.
- Backtest does not check that the flag precedes the fraudulent payout; to be validated before enforcement.
- Uses no PII.

## Monitoring Plan
Shadow mode first. Track flag rate, precision from Fraud Ops case outcomes, false-alarm rate and customer complaints weekly. Review the window and thresholds after one month; escalate if precision falls below 50%.
