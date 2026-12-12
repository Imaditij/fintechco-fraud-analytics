# Feature Spec: Account-Takeover New-Device Payout Change
- **Feature name:** `ato_new_device_payout_change`
- **Owner:** Fraud Data Science
- **Date:** 2026-12-12

## 1. Summary & Fraud Pattern
Detects account takeovers where a fraudster logs in from a new device, changes the payout bank account from that same device within 60 minutes, and withdraws funds.

## 2. Inputs (no PII)
- `device_logins`: `customer_id`, `device_id`, `login_ts` (UTC), `is_new_device`
- `payout_changes`: `customer_id`, `device_id`, `change_ts` (UTC)

## 3. Logic & Window (UTC)
True if there exists a login (`is_new_device = true`) and a payout-account change for the same `customer_id` and `device_id` with `0 <= (change_ts - login_ts) <= 60 minutes`.

## 4. Thresholds & Tuning
60 minutes is the sweet spot: catches 81% of payout fraud ($1.34M) with 120 false alarms (vs 520 at 24h).

## 5. Expected Performance (Backtest, Sep–Nov 2026; 310 payout-fraud customers, $1,626,976)
| Window | Flagged | Caught | False alarms | Fraud $ caught |
|---|---|---|---|---|
| 30 min | 227 | 164 (53%) | 63 | $848,526 |
| **60 min** | **370** | **250 (81%)** | **120** | **$1,335,988** |
| 6 hours | 459 | 259 (84%) | 200 | $1,387,831 |
| 24 hours | 830 | 310 (100%) | 520 | $1,626,976 |

## 6. Test Cases
- Fires: new-device login + same-device payout change 59 minutes later.
- Boundary miss: 61 minutes later -> does not fire.
- Negative: known device (`is_new_device=false`), or payout change from a different device -> does not fire.

## 7. Consumer Contract (Payments Service)
- Trigger: `POST /payouts` on `device_id` where, within the last **24 hours** before `requested_at`, the customer had a `DeviceLoginEvent(is_new_device=True)` on that same `device_id` followed within **60 minutes** (`0 <= change_ts - login_ts <= 60 min`) by a `PayoutAccountChangeEvent` on that same `device_id`.
- Action: `step_up` (OTP challenge), reason: `"ato_new_device_payout_change"`.
- Store fields: `store.device_logins`, `store.payout_account_changes`.

## 8. Rollout & Monitoring Notes
Deploy as OTP step-up (not hard block) due to 120 legitimate customers over 90 days; monitor OTP completion rate and false-alarm volume.
