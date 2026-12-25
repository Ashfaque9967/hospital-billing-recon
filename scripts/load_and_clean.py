from pathlib import Path
import duckdb

db_path = Path("data/gold/hospital_recon.duckdb")
db_path.parent.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(str(db_path))

# 1. Bronze: raw CSVs as-is
con.execute("""
CREATE OR REPLACE TABLE bronze_bills AS
SELECT * FROM read_csv_auto('data/raw/bills.csv', header=True);
""")

con.execute("""
CREATE OR REPLACE TABLE bronze_settlements AS
SELECT * FROM read_csv_auto('data/raw/settlements.csv', header=True);
""")

# 2. Quarantine: missing patient_id ya invalid amount
con.execute("""
CREATE OR REPLACE TABLE quarantine_bills AS
SELECT *
FROM bronze_bills
WHERE patient_id IS NULL OR billed_amt <= 0;
""")

# 3. Silver: clean + deduplicated
con.execute("""
CREATE OR REPLACE TABLE silver_bills AS
SELECT DISTINCT ON (bill_id)
    bill_id,
    patient_id,
    payer,
    CAST(bill_date AS DATE) AS bill_date,
    CAST(billed_amt AS DOUBLE) AS billed_amt
FROM bronze_bills
WHERE patient_id IS NOT NULL AND billed_amt > 0
ORDER BY bill_id, bill_date DESC;
""")

con.execute("""
CREATE OR REPLACE TABLE silver_settlements AS
SELECT DISTINCT ON (txn_id)
    txn_id,
    bill_id,
    CAST(txn_date AS DATE) AS txn_date,
    txn_type,
    CAST(amount AS DOUBLE) AS amount
FROM bronze_settlements
ORDER BY txn_id, txn_date DESC;
""")

print("Quarantine bills:", con.execute("SELECT COUNT(*) FROM quarantine_bills").fetchone()[0])
print("Silver bills:", con.execute("SELECT COUNT(*) FROM silver_bills").fetchone()[0])
print("Silver settlements:", con.execute("SELECT COUNT(*) FROM silver_settlements").fetchone()[0])
con.close()