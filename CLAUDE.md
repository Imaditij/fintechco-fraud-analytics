# FinTechCo fraud analytics

Fraud data science team. We build fraud signals as tested Python features, backtest them on
BigQuery data, and hand them to engineering as reviewed pull requests with a written spec.

## Data
- Warehouse: BigQuery dataset `fintechco_demo`. Use the `bq` CLI (`bq query --use_legacy_sql=false`).
- Tables: `transactions` (partitioned by `txn_date`), `device_logins`, `payout_changes`, `customers_pii`.
- Every query on `transactions` MUST filter on `txn_date`. BigQuery rejects it otherwise.
- Select only the columns you need. Never `SELECT *`. Dry-run (`--dry_run`) anything large first.
- Work with `customer_id` only. Never query `customers_pii`; contact details are handled by the
  Fraud Ops case tool, not by us.
- Pull extracts to `data/extracts/` as CSV for iteration (git-ignored). Don't re-query the
  warehouse for every experiment.

## Code
- Features live in `src/fraud_features/` as pure functions over pandas DataFrames using the
  BigQuery column names. No I/O inside features. Follow the style of `velocity.py` and `device.py`.
- Every feature has tests in `tests/` built from tiny hand-made DataFrames. Run `pytest -q`.
- Backtests use `fraud_features.backtest.evaluate_flag`. Report catch rate, precision, false alarms
  and fraud dollars caught.
- SQL used for a feature goes in `sql/` with a header comment.

## Handoff to engineering
- Fill in `docs/specs/_TEMPLATE.md` as `docs/specs/<feature-name>.md`. The consumer contract
  section must be precise enough for the payments team to implement without asking us.
- Add a model-change note from `docs/model-risk/_TEMPLATE.md`.
- Work on a branch named `feature/<name>`, commit with a clear message, open a PR with `gh pr create`.
  Never push to `main`.
