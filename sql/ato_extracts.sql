-- ATO signal backtest extracts (Sep-Nov 2026): new-device logins, payout-account changes, payouts.
-- Run each statement separately; outputs go to data/extracts/{device_logins,payout_changes,payouts}.csv
SELECT login_id, customer_id, login_ts, device_id, is_new_device
FROM fintechco_demo.device_logins WHERE login_ts >= '2026-09-01' AND login_ts < '2026-12-01';
SELECT change_id, customer_id, change_ts, device_id
FROM fintechco_demo.payout_changes WHERE change_ts >= '2026-09-01' AND change_ts < '2026-12-01';
SELECT txn_id, customer_id, txn_ts, txn_date, amount_usd, device_id, is_fraud
FROM fintechco_demo.transactions WHERE txn_date BETWEEN '2026-09-01' AND '2026-11-30' AND txn_type='payout';
