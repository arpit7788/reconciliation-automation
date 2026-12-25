# Reconciliation Automation

A sanitized, synthetic-data demo of replacing a manual monthly reconciliation SOP with a small, auditable tool. The same core logic can sit behind a CLI or a Streamlit-style upload UI.

## Inputs
- `input_a.csv` — `item_id,amount` from system A
- `input_b.csv` — `item_id,amount` from system B
- `tracker.csv` — master tracker: `item_id,owner,email,active`

## Outputs
- `distribution.csv` — validated recipients for reconciled items (active owners only, de-duplicated)
- `exceptions.csv` — every problem, labeled: `only_in_a`, `only_in_b`, `amount_mismatch`, `missing_owner`, `inactive_owner`
- `summary.txt` — counts that reconcile across inputs

## Design choices
- **Exceptions are first-class.** Nothing is silently dropped; each item lands in exactly one bucket.
- **Distribution list is validated, not copied.** Inactive or missing owners become exceptions instead of bounced mail.
- **Stdlib core.** The reconciliation logic has no dependencies, so it is easy to test and to wrap in any UI.

## Run
```bash
python reconcile.py input_a.csv input_b.csv tracker.csv --out out/
python reconcile.py --demo
python -m pytest -q
```

## Files
- `reconcile.py` — core logic, CSV I/O, CLI, synthetic demo data
- `test_reconcile.py` — pytest suite (match, mismatch, one-sided, owner validation)

All data is synthetic. No real people, organizations, or figures are included.
