from pathlib import Path
import duckdb

db_path = Path("data/gold/hospital_recon.duckdb")
con = duckdb.connect(str(db_path))

# Manual sign-off table (append-only audit)
con.execute("""
CREATE TABLE IF NOT EXISTS finance_approvals (
    bill_id VARCHAR,
    approved_by VARCHAR,
    decision VARCHAR,      -- 'APPROVED_TO_CLEAR', 'REJECTED'
    note VARCHAR,
    approved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")

# Ek sample approval sirf tab daalo jab pehle se na ho
exists = con.execute("""
SELECT COUNT(*) FROM finance_approvals WHERE bill_id = 'B2'
""").fetchone()[0]

if exists == 0:
    con.execute("""
    INSERT INTO finance_approvals (bill_id, approved_by, decision, note)
    VALUES ('B2', 'finance_lead', 'APPROVED_TO_CLEAR', 'Insurer confirmed credit note next cycle');
    """)

# Final view: raw recon + manual approval status
con.execute("""
CREATE OR REPLACE VIEW gold_bill_recon_final AS
WITH latest_approval AS (
    SELECT DISTINCT ON (bill_id)
        bill_id,
        decision,
        approved_by,
        approved_at
    FROM finance_approvals
    ORDER BY bill_id, approved_at DESC
)
SELECT
    r.*,
    COALESCE(a.decision, 'NONE') AS approval_status,
    a.approved_by,
    CASE
        WHEN r.recon_status = 'DISPUTE' AND a.decision = 'APPROVED_TO_CLEAR' THEN 'CLEARED_PENDING_CREDIT'
        ELSE r.recon_status
    END AS final_status
FROM gold_bill_recon r
LEFT JOIN latest_approval a
    ON r.bill_id = a.bill_id;
""")

for row in con.execute("""
    SELECT bill_id, open_balance, recon_status, approval_status, final_status
    FROM gold_bill_recon_final
    ORDER BY bill_id
""").fetchall():
    print(row)

con.close()