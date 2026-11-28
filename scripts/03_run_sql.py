"""
Step 3: run every query in sql/ and save each result to outputs/sql_results/.

Run: python scripts/03_run_sql.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "sql_results"
OUT.mkdir(parents=True, exist_ok=True)

con = sqlite3.connect(ROOT / "olist.db")
for path in sorted((ROOT / "sql").glob("*.sql")):
    result = pd.read_sql_query(path.read_text(), con)
    result.to_csv(OUT / f"{path.stem}.csv", index=False)
    print(f"\n=== {path.stem} ===")
    print(result.to_string(index=False))
con.close()
