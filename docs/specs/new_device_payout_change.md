# Feature Spec: New-Device Payout Change
- **Feature name:** `new_device_payout_change`
- **Owner:** Fraud Data Science
- **Date:** 2026-12-12

## 1. Summary & Fraud Pattern
Account takeover (ATO): a fraudster logs in from a device the customer has never used, changes the
payout bank account from that same device, then withdraws funds. This feature fires when a payout-account
change is made from a device whose first-ever login for that customer was **within the last 1 hour**.

## 2. Inputs (no PII)
| Source | Columns |
|---|---|
| `device_logins` | `customer_id`, `login_ts`, `device_id`, `is_new_device` |
| `payout_changes` | `customer_id`, `change_ts`, `device_id` |

No contact details, IP addresses, or bank account details are used. Extract SQL:
`sql/new_device_logins_90d.sql`, `sql/payout_changes_90d.sql`; labels from `sql/payouts_last_90d.sql`.

## 3. Logic & Window (UTC)
A payout change `(customer_id, change_ts, device_id = D)` **triggers** if there exists a login with:
- same `customer_id` and same `device_id = D`,
- `is_new_device = TRUE`,
- `change_ts - 60 minutes <= login_ts <= change_ts` (both ends inclusive).

Library: `fraud_features.account_takeover.new_device_payout_change(device_logins, payout_changes,
window=pd.Timedelta(hours=1), reference_ts=None)`, which returns one row per customer:
`customer_id`, `new_device_payout_change` (bool), `minutes_new_device_to_change` (float, smallest
login→change gap among triggering pairs; NaN if no trigger). Changes after `reference_ts` are ignored.

## 4. Thresholds & Tuning
Window chosen from {30m, 1h, 6h, 24h}. In the data, the login→change gap is bimodal: fraud-heavy
pairs sit at ≤60 min, and nothing falls between 60 and 120 min. Beyond 2h the fraud rate (10–17%) is
the same as the base rate among all customers who changed payout accounts (310/2,332 = 13%), so
widening past 1h adds false alarms without lift.

## 5. Expected Performance (Backtest)
Sep 1 – Nov 30 2026, customer level, `evaluate_flag`. 310 fraud customers, $1,626,975.89 fraud payouts.

| Window | Flagged | Caught | Catch rate | Precision | False alarms | Fraud $ caught | % of fraud $ |
|---|---|---|---|---|---|---|---|
| 30m | 227 | 164 | 52.9% | 72.3% | 63 | $848,526 | 52.2% |
| **1h** | **370** | **250** | **80.6%** | **67.6%** | **120** | **$1,335,988** | **82.1%** |
| 6h | 459 | 259 | 83.6% | 56.4% | 200 | $1,387,831 | 85.3% |
| 24h | 830 | 310 | 100% | 37.4% | 520 | $1,626,976 | 100% |

At 1h, 100% of the caught fraud dollars were paid out **after** the trigger. The first fraud payout came
5–60 min after the payout change (median 33 min), so the action must be synchronous.
Caveat: one 90-day in-sample window. The window was picked on the same data it is reported on.

## 6. Test Cases (positive, negative, boundary)
See `tests/test_account_takeover.py`.
- Positive: new-device login 10:00, change from same device 10:40 → trigger, 40 min.
- Boundary: login 10:00, change 11:00:00 → trigger (inclusive); change 11:00:01 → no trigger.
- Negative: change from a different device; device not new; new-device login *after* the change;
  device new for a different customer; change after `reference_ts`.
- Multiple new-device logins on the same device → gap uses the closest one.

## 7. Consumer Contract (Payments Service: trigger, lookback, action, reason code, store fields)
- **Trigger:** synchronously, on every successful payout-account change event, before the new
  payout account is usable.
- **Lookback:** query the customer's logins where `device_id = change.device_id` AND
  `is_new_device = TRUE` AND `login_ts BETWEEN change_ts - INTERVAL 60 MINUTE AND change_ts`
  (inclusive, UTC). Fire if ≥1 row. If `change.device_id` is null, do not fire.
- **Action:** place a hold on payouts to the **new** account and send the case to the Fraud Ops case
  tool for step-up verification. Do not auto-reverse the change. Release the hold when Fraud Ops clears it.
- **Reason code:** `ATO_NEW_DEVICE_PAYOUT_CHANGE_1H`
- **Store fields:** `change_id`, `customer_id`, `device_id`, `change_ts`, triggering `login_id`,
  `login_ts`, `minutes_new_device_to_change`, `rule_version = 1`, action taken, and the Fraud Ops outcome.
- **Expected volume:** about 123 flags per month (370 over 90 days), of which about 40 per month are false alarms.

## 8. Rollout & Monitoring Notes
- Shadow mode for 2 weeks (log the reason code, no hold). Confirm volume is close to 120/month and
  check that the logged `minutes_new_device_to_change` values are ≤ 60.
- Then enable the hold. Track weekly precision from Fraud Ops outcomes, the false-alarm rate, and
  time-to-release for legitimate customers.
- Re-backtest quarterly. Fraudsters may learn to wait more than 1h, so watch the share of confirmed
  ATO cases with a 1–24h gap.
