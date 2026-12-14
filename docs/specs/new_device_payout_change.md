# Feature Spec: New-Device Payout Change
- **Feature name:** `new_device_payout_change`
- **Owner:** Fraud Data Science
- **Date:** 2026-12-14

## 1. Summary & Fraud Pattern
Account takeover (ATO) pattern: an attacker logs in from a device the customer has never used, changes the
payout bank account from that same device, then withdraws funds to the new account. The feature flags a
customer when a payout-account change happens within 1 hour after a new-device login on the same device.

## 2. Inputs (no PII)
- `device_logins`: `customer_id`, `login_ts` (UTC), `device_id`, `is_new_device`
- `payout_changes`: `customer_id`, `change_ts` (UTC), `device_id`

No names, phone numbers, IP addresses or account numbers are used. Customers are identified by `customer_id` only.

## 3. Logic & Window (UTC)
Customer is flagged (`new_device_payout_change = true`) if there exist a login L with `is_new_device = true` and a
payout change C such that:
- `L.customer_id = C.customer_id` and `L.device_id = C.device_id`
- `0 <= C.change_ts - L.login_ts <= 1 hour` (both ends inclusive; change before login does not count)

Implementation: `fraud_features.device.new_device_payout_change_flag` (pure function; window is a parameter,
default 1 hour). Output: one row per customer seen in either input, with a boolean column.

## 4. Thresholds & Tuning
Windows compared on Sep 1 - Nov 30, 2026 data: 30 min, 1 h, 6 h, 24 h. **1 hour selected**: going from 30 min to
1 h adds 86 caught customers for 57 extra false alarms; going to 6 h adds only 9 more catches for 80 more false
alarms. 24 h catches all fraud customers but quadruples false alarms vs 1 h and suits a review queue, not an automatic hold.

## 5. Expected Performance (Backtest)
Population: 3,374 customers with payouts; 310 have fraudulent payouts ($1,626,976 total). Label: customer has at least one payout with `is_fraud = true`.

| Window | Caught | Catch rate | False alarms | Precision | Fraud $ caught |
|---|---|---|---|---|---|
| 30 min | 164 | 52.9% | 63 | 72.2% | $848,526 |
| **1 h** | **250** | **80.6%** | **120** | **67.6%** | **$1,335,988** |
| 6 h | 259 | 83.5% | 200 | 56.4% | $1,387,831 |
| 24 h | 310 | 100% | 520 | 37.4% | $1,626,976 |

Caveats: in-sample, single 3-month period, data is synthetic-like with a strong planted pattern; expect lower
performance in production. The signal does not address card fraud (150 customers in the sample). The backtest flags a customer
if the pattern occurred at any time, not only before the fraudulent payout; a time-ordered check should be done before an automatic hold.

## 6. Test Cases (positive, negative, boundary)
In `tests/test_device.py`:
- Positive: change 45 min after new-device login on same device -> flagged.
- Negative: change 2 h after login (outside 1 h) -> not flagged.
- Negative: login not marked new -> not flagged.
- Negative: change from a different device than the login -> not flagged.
- Negative: change 10 min before the login -> not flagged.
- Boundary: change exactly at window end is flagged (inclusive), tested with a 2 h window.
- Empty inputs return an empty frame / no flags.

## 7. Consumer Contract (Payments Service: trigger, lookback, action, reason code, store fields)
- **Trigger:** on each payout-account change event (and on any withdrawal request, re-evaluated).
- **Lookback:** new-device logins by the same customer on the same `device_id` in the 60 minutes before `change_ts`, inclusive.
- **Action:** recommended step-up verification and a temporary hold on withdrawals to the new account pending review (final action to be agreed with Fraud Ops).
- **Reason code:** `ATO_NEWDEV_PAYOUT_CHG_1H`
- **Store fields:** `customer_id`, `login_id`, `change_id`, `device_id`, `login_ts`, `change_ts`, `gap_seconds`, window used, flag value, evaluation time.
- Timestamps are UTC; missing `device_id` on either side means no match (not flagged).

## 8. Rollout & Monitoring Notes
Start in shadow mode (log only), then alert-only to Fraud Ops, then enforce. Track daily flag rate, precision from
reviewed cases, and false-alarm rate. Re-check the window against fresh data after one month.
