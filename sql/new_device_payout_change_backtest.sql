-- Backtest extracts for new_device_payout_change_flag (new-device login, then payout-account
-- change from the same device). Three small extracts, one per table; windows are applied in
-- Python via fraud_features.device. Sep-Nov 2026. Explicit columns; transactions filtered on txn_date.
SELECT login_id, customer_id, login_ts, device_id, is_new_device
FROM fintechco_demo.device_logins
WHERE is_new_device;

SELECT change_id, customer_id, change_ts, device_id
FROM fintechco_demo.payout_changes;

SELECT txn_id, customer_id, txn_ts, txn_date, amount_usd, device_id, is_fraud
FROM fintechco_demo.transactions
WHERE txn_date BETWEEN '2026-09-01' AND '2026-11-30'
  AND txn_type = 'payout';
