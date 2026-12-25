# Hospital Billing Reconciliation

Local DuckDB pipeline for hospital bill vs. insurance settlement reconciliation.

## What it does
- Quarantines invalid/missing-ID bills (`quarantine_bills`).
- Deduplicates raw CSVs into Bronze and Silver DuckDB tables.
- Reconciles billed vs. settled amounts (`PARTIAL`, `MATCHED`, `DISPUTE`).
- Supports manual finance sign-off (`finance_approvals`) without mutating raw history.
- Writes DQ checks and run summary to `logs/run_summary.json`.

## Run order
1. `.\venv\Scripts\Activate.ps1`
2. `python scripts\generate_data.py`
3. `python scripts\load_and_clean.py`
4. `python scripts\reconcile.py`
5. `python scripts\add_approval_flow.py`
6. `python scripts\run_checks_and_log.py`
