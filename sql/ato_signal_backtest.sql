-- Backtest new-device login followed by same-device payout change within 60 minutes.
WITH flagged AS (
  SELECT DISTINCT l.customer_id
  FROM fintechco_demo.device_logins l
  JOIN fintechco_demo.payout_changes c
    ON l.customer_id = c.customer_id AND l.device_id = c.device_id
  WHERE l.is_new_device = TRUE
    AND TIMESTAMP_DIFF(c.change_ts, l.login_ts, SECOND) BETWEEN 0 AND 3600
),
payouts AS (
  SELECT customer_id, LOGICAL_OR(is_fraud) AS is_fraud, SUM(IF(is_fraud, amount_usd, 0)) AS fraud_usd
  FROM fintechco_demo.transactions
  WHERE txn_date BETWEEN '2026-09-01' AND '2026-11-30' AND txn_type = 'payout'
  GROUP BY customer_id
)
SELECT COUNTIF(f.customer_id IS NOT NULL) AS flagged,
       COUNTIF(f.customer_id IS NOT NULL AND p.is_fraud) AS caught,
       COUNTIF(f.customer_id IS NOT NULL AND NOT IFNULL(p.is_fraud, FALSE)) AS false_alarms,
       SUM(IF(f.customer_id IS NOT NULL AND p.is_fraud, p.fraud_usd, 0)) AS fraud_usd_caught
FROM flagged f LEFT JOIN payouts p USING (customer_id);
