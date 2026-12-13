# Feature Spec: New-Device Payout Change
- **Feature name:** `new_device_payout_change`
- **Owner:** Fraud Data Science
- **Date:** 2026-12-13

## 1. Summary & Fraud Pattern
Account takeover: login from a new device, payout account changed from that same device, then withdrawal. Flags the customer at change time.

## 2. Inputs (no PII)
`device_logins`: customer_id, login_ts, device_id, is_new_device. `payout_changes`: customer_id, change_ts, device_id. No PII.

## 3. Logic & Window (UTC)
Flag when a payout change has the same customer_id and device_id as a new-device login, and 0 <= change_ts - login_ts <= 1 hour (inclusive). Changes before the login never flag.
Code: `fraud_features.device.new_device_payout_change(device_logins, payout_changes, window=1h, reference_ts=None)`.

## 4. Thresholds & Tuning
Windows compared: 30m, 1h, 6h, 24h. 1h chosen: best precision/recall balance (F1 0.735 vs 0.611, 0.674, 0.544).

## 5. Expected Performance (Backtest)
Sep-Nov 2026, customer-level, target = customer with a fraud payout (310 customers, $1,626,975.89). Universe 3,972 customers.

| Window | Flagged | Caught (recall) | False alarms | Precision | Fraud $ caught |
|---|---|---|---|---|---|
| 30m | 227 | 164 (52.9%) | 63 | 72.3% | $848,526 |
| 1h | 370 | 250 (80.7%) | 120 | 67.6% | $1,335,988 |
| 6h | 459 | 259 (83.5%) | 200 | 56.4% | $1,387,831 |
| 24h | 830 | 310 (100%) | 520 | 37.4% | $1,626,976 |

At 1h every caught fraud payout occurs after the change (median lag ~50 min, max 2h25m). In-sample, not out-of-time validated.

## 6. Test Cases (positive, negative, boundary)
`tests/test_device.py`: positive; different device; known device; no change; outside window; exactly at window edge; 1s past; change before login; reference_ts cap; empty input.

## 7. Consumer Contract (Payments Service: trigger, lookback, action, reason code, store fields)
- **Trigger:** on each payout-account change event.
- **Lookback:** new-device logins by same customer_id and device_id in the prior 60 minutes.
- **Action:** hold withdrawals to the new account and route to Fraud Ops review (recommended; Fraud Ops to confirm).
- **Reason code:** `NEW_DEVICE_PAYOUT_CHANGE_1H`.
- **Store fields:** customer_id, change_id, login_id, device_id, flag_ts, window_minutes.

## 8. Rollout & Monitoring Notes
Shadow mode first. Track weekly precision and recall; ~1 in 3 flags is a false alarm, so prefer a hold/step-up over a block.
