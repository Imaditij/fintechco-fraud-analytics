# Feature Spec: New-Device Payout Change
- **Feature name:** `new_device_payout_change`
- **Owner:** Fraud Data Science
- **Date:** 2026-12-14

## 1. Summary & Fraud Pattern
Account takeover (ATO) pattern: attacker logs in from a device never seen for the customer, changes the payout bank account from that same device, then withdraws funds. The feature flags a payout-account change made within 1 hour after a new-device login by the same customer on the same device.

## 2. Inputs (no PII)
| Table | Columns |
|---|---|
| `device_logins` | `customer_id`, `login_ts`, `device_id`, `is_new_device` |
| `payout_changes` | `customer_id`, `change_id`, `change_ts`, `device_id` |

Only pseudonymous IDs and timestamps are used. No names, phone numbers, or bank details.

## 3. Logic & Window (UTC)
Implementation: `fraud_features.device.new_device_payout_change(device_logins, payout_changes, window)`.
For each payout change, `new_device_payout_change = True` if there exists a login where all hold:
1. same `customer_id` and same `device_id` as the change;
2. `is_new_device` is true;
3. `0 <= change_ts - login_ts <= window` (both ends inclusive; a change before the login never matches).

Default `window` = **1 hour**. All timestamps are normalised to UTC. Output: one row per payout change.

## 4. Thresholds & Tuning
Window was chosen by backtest (Sep-Nov 2026) across 30 min, 1 h, 6 h, 24 h. 1 h has the best catch/precision balance (F1 ~0.74). The feature is boolean; there is no score threshold. Window is a parameter and can be widened to 24 h for a lower-precision second tier.

## 5. Expected Performance (Backtest)
Data: Sep-Nov 2026; 5,787 payouts; 310 fraud customers; $1,626,976 fraud payouts; 2,332 customers with a payout change. Customer-level evaluation via `fraud_features.backtest.evaluate_flag`.

| Window | Flagged | Caught | Catch rate | False alarms | Precision | Fraud $ caught |
|---|---|---|---|---|---|---|
| 30 min | 227 | 164 | 52.9% | 63 | 72.3% | $848,526 |
| **1 h** | 370 | 250 | 80.6% | 120 | 67.6% | $1,335,988 |
| 6 h | 459 | 259 | 83.5% | 200 | 56.4% | $1,387,831 |
| 24 h | 830 | 310 | 100% | 520 | 37.4% | $1,626,976 |

Caveats: a customer counts as fraud if any payout is flagged fraud (not required to follow the change); in-sample, no holdout; the 100% at 24 h is likely a dataset artifact. Validate out of sample before relying on these numbers.

## 6. Test Cases (positive, negative, boundary)
In `tests/test_device.py`:
- Positive: new-device login 10:00, change 10:20 same device, 1 h window -> True.
- Negative: change 90 min after login (1 h window) -> False; login not new -> False; change on a different device -> False; change before login -> False.
- Boundary: change exactly 1 h after login -> True; 6 h later with 1 h window -> False, with 6 h window -> True.
- Empty payout changes -> empty result.

## 7. Consumer Contract (Payments Service: trigger, lookback, action, reason code, store fields)
- **Trigger:** on each payout-account change event.
- **Lookback:** 1 hour (inclusive) before the change timestamp, UTC.
- **Condition:** a login for the same customer and same `device_id` with `is_new_device = true` and `0 <= change_ts - login_ts <= 1h`.
- **Action (proposed, to confirm with Fraud Ops):** route the change and subsequent payouts to manual review / step-up verification; do not auto-block.
- **Reason code (proposed):** `ATO_NEW_DEVICE_PAYOUT_CHANGE`.
- **Store fields:** `customer_id`, `change_id`, `change_ts`, `device_id`, matching `login_id`/`login_ts`, `window_seconds`, flag value, evaluation timestamp.

## 8. Rollout & Monitoring Notes
Roll out in shadow mode first (log only), compare with confirmed fraud, then enable review routing. Monitor flag rate, precision from review outcomes, and fraud dollars caught per week.
