from pathlib import Path
import pandas as pd

raw_dir = Path("data/raw")
raw_dir.mkdir(parents=True, exist_ok=True)

bills = pd.DataFrame([
    {"bill_id": "B1", "patient_id": "P101", "payer": "StarHealth", "bill_date": "2026-01-01", "billed_amt": 10000},
    {"bill_id": "B1", "patient_id": "P101", "payer": "StarHealth", "bill_date": "2026-01-01", "billed_amt": 10000},  # dup
    {"bill_id": "B2", "patient_id": "P102", "payer": "ICICI",      "bill_date": "2026-01-02", "billed_amt": 20000},
    {"bill_id": "B3", "patient_id": None,   "payer": "HDFC",       "bill_date": "2026-01-03", "billed_amt": 5000},   # bad row
    {"bill_id": "B4", "patient_id": "P104", "payer": "StarHealth", "bill_date": "2026-01-04", "billed_amt": 8000},
])

settlements = pd.DataFrame([
    {"txn_id": "T1", "bill_id": "B1", "txn_date": "2026-01-05", "txn_type": "PAY",    "amount": 7500},
    {"txn_id": "T1", "bill_id": "B1", "txn_date": "2026-01-05", "txn_type": "PAY",    "amount": 7500},  # retry dup
    {"txn_id": "T2", "bill_id": "B1", "txn_date": "2026-01-10", "txn_type": "ADJUST", "amount": 2000},
    {"txn_id": "T3", "bill_id": "B2", "txn_date": "2026-01-12", "txn_type": "PAY",    "amount": 22000}, # overpay
    {"txn_id": "T4", "bill_id": "B4", "txn_date": "2026-01-15", "txn_type": "PAY",    "amount": 8000},
])

bills.to_csv(raw_dir / "bills.csv", index=False)
settlements.to_csv(raw_dir / "settlements.csv", index=False)
print("Generated bills.csv and settlements.csv")