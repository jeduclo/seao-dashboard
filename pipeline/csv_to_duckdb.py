"""
csv_to_duckdb.py
----------------
Loads all mensuel CSV files from seao_output/ into DuckDB.
Run: python csv_to_duckdb.py
"""

import duckdb
import pandas as pd
import os
import glob

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "seao_data.duckdb")
CSV_DIR    = os.path.join(os.path.dirname(__file__), "data", "seao_output")

con = duckdb.connect(DB_PATH)
con.execute("CREATE SCHEMA IF NOT EXISTS seao")

tables = ["releases", "tender", "awards", "contracts", "parties"]
for table in tables:
    con.execute(f"DROP TABLE IF EXISTS seao.{table}")

for table in tables:
    pattern = os.path.join(CSV_DIR, f"*/{table}.csv")
    files   = sorted(glob.glob(pattern))
    print(f"\n{table}: {len(files)} files found")

    dfs = []
    for f in files:
        try:
            dfs.append(pd.read_csv(f, encoding="utf-8-sig"))
        except Exception as e:
            print(f"  ERROR {f}: {e}")

    if dfs:
        combined = pd.concat(dfs, ignore_index=True)
        con.execute(f"CREATE TABLE seao.{table} AS SELECT * FROM combined")
        count = con.execute(f"SELECT COUNT(*) FROM seao.{table}").fetchone()[0]
        print(f"  ✅ {count:,} rows loaded")

con.close()
print("\n✅ Done — seao.duckdb ready")