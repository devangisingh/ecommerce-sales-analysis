"""
Step 2: load the clean tables into a SQLite database (olist.db).

SQLite needs no installation: the database is a single file, and any SQL tool
(DB Browser for SQLite, DBeaver, VS Code) can open it.

Run: python scripts/02_build_database.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
DB = ROOT / "olist.db"

DB.unlink(missing_ok=True)
con = sqlite3.connect(DB)

for table in ["orders", "order_items", "products", "sellers", "payments"]:
    df = pd.read_csv(CLEAN / f"{table}.csv")
    df.to_sql(table, con, index=False)
    print(f"{table:12s} {len(df):>8,} rows")

# Indexes make the joins fast
con.executescript("""
CREATE INDEX idx_orders_id      ON orders(order_id);
CREATE INDEX idx_items_order    ON order_items(order_id);
CREATE INDEX idx_items_product  ON order_items(product_id);
CREATE INDEX idx_items_seller   ON order_items(seller_id);
CREATE INDEX idx_payments_order ON payments(order_id);
""")
con.close()
print(f"Saved {DB.name}")
