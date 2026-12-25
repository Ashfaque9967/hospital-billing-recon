from datetime import datetime, timezone
from pathlib import Path
import json
import duckdb

db_path = Path("data/gold/hospital_recon.duckdb")
log_dir = Path("logs")
log_dir.mkdir(parents=True, exist_ok=True)

con = duckdb.connect(str(db_path))

checks = {}

# 1. No duplicate bill_id in gold_bill_recon
dup_bills = con.execute("""
    SELECT COUNT(*) FROM (
        SELECT bill_id FROM gold_bill_recon GROUP BY bill_id HAVING COUNT(*) > 1
    )
""").fetchone()[0]
checks["no_duplicate_gold_bills"] = dup_bills == 0

# 2. Every DISPUTE must have a decision recorded (warn/track, not hard-fail here)
unreviewed_disputes = con.execute("""
    SELECT COUNT(*) FROM gold_bill_recon_final
    WHERE recon_status = 'DISPUTE' AND approval_status = 'NONE'
""").fetchone()[0]
checks["unreviewed_disputes_count"] = unreviewed_disputes

# 3. Quarantine count for visibility
quarantine_count = con.execute("SELECT COUNT(*) FROM quarantine_bills").fetchone()[0]

summary = {
    "run_at_utc": datetime.now(timezone.utc).isoformat(),
    "status": "PASS" if checks["no_duplicate_gold_bills"] else "FAIL",
    "checks": checks,
    "quarantine_bills_count": quarantine_count,
}

out_file = log_dir / "run_summary.json"
out_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")

print(json.dumps(summary, indent=2))
con.close()