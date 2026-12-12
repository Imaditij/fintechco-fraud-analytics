# Model / Rule Change Note: ato_new_device_payout_change
- **Date:** 2026-12-12
- **Author:** Fraud Data Science

## What Changed
Added deterministic signal `ato_new_device_payout_change` (60-minute window).
## Why
Catches 81% of payout ATO fraud ($1,335,988 over 90 days) while excluding card fraud.
## Risks & Customer Impact
120 false alarms over 90 days; mitigated by OTP step-up instead of hard block.
## Monitoring Plan
Track daily step-up triggers, OTP pass/fail rates, and post-change payout fraud loss.
