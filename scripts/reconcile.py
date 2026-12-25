from pathlib import Path
import duckdb

db_path = Path("data/gold/hospital_recon.duckdb")
con = duckdb.connect(str(db_path))

con.execute("""
CREATE OR REPLACE TABLE gold_bill_recon AS
WITH settled AS (
    SELECT
        bill_id,
        SUM(amount) AS settled_amt,
        COUNT(*) AS txn_count,
        MAX(txn_date) AS last_txn_date
    FROM silver_settlements
    GROUP BY bill_id
)
SELECT
    b.bill_id,
    b.patient_id,
    b.payer,
    b.bill_date,
    b.billed_amt,
    COALESCE(s.settled_amt, 0) AS settled_amt,
    b.billed_amt - COALESCE(s.settled_amt, 0) AS open_balance,
    COALESCE(s.txn_count, 0) AS txn_count,
    s.last_txn_date,
    CASE
        WHEN COALESCE(s.settled_amt, 0) > b.billed_amt THEN 'DISPUTE'
        WHEN COALESCE(s.settled_amt, 0) = b.billed_amt THEN 'MATCHED'
        ELSE 'PARTIAL'
    END AS recon_status
FROM silver_bills b
LEFT JOIN settled s
    ON b.bill_id = s.bill_id
ORDER BY b.bill_id;
""")

rows = con.execute("SELECT * FROM gold_bill_recon").fetchall()
for r in rows:
    print(r)

con.close()