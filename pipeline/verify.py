"""Quick verification — run after 01_fetch.py to confirm data loaded."""

import duckdb
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "seao.duckdb")
con = duckdb.connect(DB_PATH)

tables = ["releases", "tender", "awards", "contracts", "parties"]

print("\n📊 Row counts per table:")
print("-" * 35)
for table in tables:
    try:
        count = con.execute(f"SELECT COUNT(*) FROM seao.{table}").fetchone()[0]
        print(f"  {table:<12} {count:>10,} rows")
    except Exception as e:
        print(f"  {table:<12} ❌ {e}")

print("\n📅 Date range in releases:")
row = con.execute("""
    SELECT
        MIN(date)::DATE AS earliest,
        MAX(date)::DATE AS latest,
        COUNT(DISTINCT _resource_name) AS files_loaded
    FROM seao.releases
""").fetchone()
print(f"  From:         {row[0]}")
print(f"  To:           {row[1]}")
print(f"  Files loaded: {row[2]}")

print("\n💰 Total awarded value (CAD):")
row = con.execute("""
    SELECT
        COUNT(*) AS total_awards,
        SUM(value_amount) AS total_value
    FROM seao.awards
    WHERE value_currency = 'CAD'
""").fetchone()
print(f"  Awards:       {row[0]:,}")
print(f"  Total value:  ${row[1]:,.0f}")

print("\n🏢 Top 5 buyers by contract count:")
rows = con.execute("""
    SELECT party_name, COUNT(*) AS contracts
    FROM seao.parties
    WHERE roles LIKE '%buyer%'
    GROUP BY party_name
    ORDER BY contracts DESC
    LIMIT 5
""").fetchall()
for name, count in rows:
    print(f"  {name:<50} {count:>6,}")

con.close()
print("\n✅ Verification complete\n")