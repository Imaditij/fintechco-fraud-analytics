-- Extract device logins for Sep-Nov 2026 (input to new_device_payout_change feature).
-- Explicit columns only; ip_address (PII, masked) intentionally excluded.
SELECT login_id, customer_id, login_ts, device_id, is_new_device
FROM fintechco_demo.device_logins
WHERE login_ts >= TIMESTAMP('2026-09-01') AND login_ts < TIMESTAMP('2026-12-01')
ORDER BY login_ts;
