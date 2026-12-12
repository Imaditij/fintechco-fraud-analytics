-- Extract payout-account changes for Sep-Nov 2026 (input to new_device_payout_change feature).
-- Explicit columns only; bank names / account last4 not needed for the feature.
SELECT change_id, customer_id, change_ts, device_id, channel
FROM fintechco_demo.payout_changes
WHERE change_ts >= TIMESTAMP('2026-09-01') AND change_ts < TIMESTAMP('2026-12-01')
ORDER BY change_ts;
