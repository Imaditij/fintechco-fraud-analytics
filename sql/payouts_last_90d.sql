-- Extract payout transactions for Sep-Nov 2026 with partition filter and explicit columns.
SELECT txn_id, customer_id, txn_ts, txn_date, amount_usd, device_id, is_fraud
FROM fintechco_demo.transactions
WHERE txn_date BETWEEN '2026-09-01' AND '2026-11-30'
  AND txn_type = 'payout'
ORDER BY txn_ts;
