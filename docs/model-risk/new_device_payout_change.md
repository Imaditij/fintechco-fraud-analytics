# Model / Rule Change Note: New-Device Payout Change
- **Date:** 2026-12-12
- **Author:** Fraud Data Science

## What Changed
New rule `new_device_payout_change` (reason code `ATO_NEW_DEVICE_PAYOUT_CHANGE_1H`). It holds payouts when the
payout account is changed from a device first seen for that customer within the previous 60 minutes.
Spec: `docs/specs/new_device_payout_change.md`.

## Why
Account-takeover losses follow a new-device login → payout change → withdrawal sequence. Backtest (Sep–Nov 2026):
80.6% of fraud customers caught, 67.6% precision, 120 false alarms, $1.34M of $1.63M fraud payouts caught
(82%). All of the caught dollars were paid out after the trigger point.

## Risks & Customer Impact
- About 40 legitimate customers a month have payouts held, for example someone with a new phone who updates
  their bank details. Their payouts are delayed until Fraud Ops verifies them.
- About 19% of fraud customers are missed (they waited more than 1h, or changed the account from a different
  device). A 24h window would catch them, but with 4× the false alarms.
- The window was chosen in-sample on one 90-day period, so performance may drift as attackers adapt.
- Depends on the quality of `is_new_device` and device fingerprinting. A fingerprint reset would make a
  known device look new and raise false alarms.

## Monitoring Plan
2-week shadow mode, then live. Weekly tracking: flag volume, precision from Fraud Ops outcomes, hold-release
time, and the gap distribution of confirmed ATO cases. Alert if weekly volume moves ±50% from 28/week.
Re-backtest quarterly.
