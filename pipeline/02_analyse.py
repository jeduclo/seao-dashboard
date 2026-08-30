"""
02_analyse.py
-------------
Queries the SEAO DuckDB database to produce descriptive statistics
and exports results as JSON files for the Next.js dashboard.

Run:  python 02_analyse.py
"""

import duckdb
import json
import os
from datetime import datetime
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────
DB_PATH = Path(__file__).parent / "data" / "seao_data.duckdb"
EXPORTS_PATH = Path(__file__).parent / "exports"
EXPORTS_PATH.mkdir(exist_ok=True)

con = duckdb.connect(str(DB_PATH))


# ── Helper ────────────────────────────────────────────────────────────────────
def save_json(filename: str, data: dict | list) -> None:
    """Save data as a pretty-printed JSON file in the exports folder."""
    path = EXPORTS_PATH / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    print(f"   ✅ Saved: {filename}")


def query_to_records(sql: str) -> list[dict]:
    """Run a SQL query and return results as a list of dicts."""
    rel = con.execute(sql)
    cols = [desc[0] for desc in rel.description]
    return [dict(zip(cols, row)) for row in rel.fetchall()]


# ── 1. KPI Overview ───────────────────────────────────────────────────────────
print("\n📊 Computing KPI overview...")

kpi = con.execute("""
    SELECT
        COUNT(DISTINCT r.ocid)                          AS total_contracts,
        COUNT(DISTINCT p.party_name)
            FILTER (WHERE p.roles LIKE '%buyer%')       AS total_buyers,
        COUNT(DISTINCT p.party_name)
            FILTER (WHERE p.roles LIKE '%supplier%')    AS total_suppliers,
        ROUND(SUM(a.value_amount) FILTER (
            WHERE a.value_currency = 'CAD'), 2)         AS total_awarded_cad,
        ROUND(AVG(a.value_amount) FILTER (
            WHERE a.value_currency = 'CAD'), 2)         AS avg_award_cad,
        MIN(r.date)::DATE                               AS date_from,
        MAX(r.date)::DATE                               AS date_to,
    FROM seao.releases r
    LEFT JOIN seao.awards  a ON r.ocid = a.ocid
    LEFT JOIN seao.parties p ON r.ocid = p.ocid
""").fetchone()

kpi_data = {
    "total_contracts":   kpi[0],
    "total_buyers":      kpi[1],
    "total_suppliers":   kpi[2],
    "total_awarded_cad": kpi[3],
    "avg_award_cad":     kpi[4],
    "date_from":         str(kpi[5]),
    "date_to":           str(kpi[6]),
    "generated_at":      datetime.utcnow().isoformat(),
}
save_json("kpi_overview.json", kpi_data)


# ── 2. Monthly spend (time series input) ─────────────────────────────────────
print("\n📅 Computing monthly spend...")

monthly = query_to_records("""
    SELECT
        DATE_TRUNC('month', a.award_date::TIMESTAMP)::DATE  AS month,
        COUNT(*)                                             AS award_count,
        ROUND(SUM(a.value_amount), 2)                        AS total_value,
        ROUND(AVG(a.value_amount), 2)                        AS avg_value,
    FROM seao.awards a
    WHERE a.value_currency = 'CAD'
      AND a.award_date IS NOT NULL
    GROUP BY 1
    ORDER BY 1
""")

save_json("monthly_spend.json", monthly)


# ── 3. Top ministries / buyers ────────────────────────────────────────────────
print("\n🏢 Computing top buyers...")

top_buyers = query_to_records("""
    SELECT
        p.party_name                            AS buyer,
        COUNT(DISTINCT r.ocid)                  AS contract_count,
        ROUND(SUM(a.value_amount), 2)           AS total_value_cad,
        ROUND(AVG(a.value_amount), 2)           AS avg_value_cad,
    FROM seao.parties  p
    JOIN seao.releases r ON r.ocid = p.ocid
    JOIN seao.awards   a ON a.ocid = p.ocid
    WHERE p.roles LIKE '%buyer%'
      AND a.value_currency = 'CAD'
    GROUP BY p.party_name
    ORDER BY total_value_cad DESC
    LIMIT 20
""")

save_json("top_buyers.json", top_buyers)


# ── 4. Procurement methods distribution ───────────────────────────────────────
print("\n⚖️  Computing procurement methods...")

proc_methods = query_to_records("""
    SELECT
        COALESCE(t.procurement_method, 'unknown')           AS method,
        COALESCE(t.procurement_method_details, 'unknown')   AS method_details,
        COUNT(*)                                             AS count,
        ROUND(SUM(t.value_amount), 2)                        AS total_value_cad,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)  AS pct_of_total,
    FROM seao.tender t
    WHERE t.value_currency::VARCHAR = 'CAD'
    GROUP BY 1, 2
    ORDER BY count DESC
    LIMIT 15
""")

save_json("procurement_methods.json", proc_methods)


# ── 5. Procurement categories ────────────────────────────────────────────────
print("\n🗂️  Computing procurement categories...")

categories = query_to_records("""
    SELECT
        COALESCE(main_procurement_category, 'unknown')       AS category,
        COUNT(*)                                              AS count,
        ROUND(SUM(value_amount), 2)                           AS total_value_cad,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)   AS pct_of_total,
    FROM seao.tender
    WHERE value_currency::VARCHAR = 'CAD'
    GROUP BY 1
    ORDER BY count DESC
""")

save_json("procurement_categories.json", categories)


# ── 6. Top suppliers ─────────────────────────────────────────────────────────
print("\n🏭 Computing top suppliers...")

top_suppliers = query_to_records("""
    SELECT
        supplier,
        COUNT(*)                                  AS award_count,
        ROUND(SUM(value_amount), 2)               AS total_value_cad,
        ROUND(AVG(value_amount), 2)               AS avg_value_cad,
    FROM (
        SELECT
            UNNEST(STRING_SPLIT(a.suppliers, ', ')) AS supplier,
            a.value_amount
        FROM seao_data.seao.awards a
        WHERE a.value_currency::VARCHAR = 'CAD'
          AND a.suppliers IS NOT NULL
          AND a.suppliers != ''
    ) sub
    WHERE supplier != ''
    GROUP BY supplier
    ORDER BY total_value_cad DESC
    LIMIT 25
""")

save_json("top_suppliers.json", top_suppliers)


# ── 7. Supplier geographic distribution ──────────────────────────────────────
print("\n🗺️  Computing supplier geography...")

geo = query_to_records("""
    SELECT
        COALESCE(p.region, 'Unknown')   AS region,
        COALESCE(p.city, 'Unknown')     AS city,
        COUNT(DISTINCT p.party_name)    AS supplier_count,
        COUNT(DISTINCT p.ocid)          AS contract_count,
    FROM seao.parties p
    WHERE p.roles LIKE '%supplier%'
      AND p.country IN ('Canada', 'CA', 'CAN')
    GROUP BY 1, 2
    ORDER BY contract_count DESC
    LIMIT 50
""")

save_json("supplier_geography.json", geo)


# ── 8. Award value distribution (histogram buckets) ──────────────────────────
print("\n📈 Computing award value distribution...")

distribution = query_to_records("""
    SELECT
        CASE
            WHEN value_amount < 10000          THEN '< $10K'
            WHEN value_amount < 50000          THEN '$10K–$50K'
            WHEN value_amount < 100000         THEN '$50K–$100K'
            WHEN value_amount < 500000         THEN '$100K–$500K'
            WHEN value_amount < 1000000        THEN '$500K–$1M'
            WHEN value_amount < 5000000        THEN '$1M–$5M'
            ELSE '> $5M'
        END                          AS bucket,
        COUNT(*)                     AS count,
        ROUND(SUM(value_amount), 2)  AS total_value,
    FROM seao.awards
    WHERE value_currency = 'CAD'
      AND value_amount > 0
    GROUP BY 1
    ORDER BY MIN(value_amount)
""")

save_json("award_distribution.json", distribution)


# ── 9. Year-over-year comparison ─────────────────────────────────────────────
print("\n📆 Computing year-over-year comparison...")

yoy = query_to_records("""
    SELECT
        year,
        COUNT(*)                             AS award_count,
        ROUND(SUM(value_amount), 2)          AS total_value_cad,
        ROUND(AVG(value_amount), 2)          AS avg_value_cad,
    FROM (
        SELECT
            YEAR(award_date::TIMESTAMP)      AS year,
            value_amount,
        FROM seao_data.seao.awards
        WHERE value_currency::VARCHAR = 'CAD'
          AND award_date IS NOT NULL
    ) sub
    GROUP BY year
    ORDER BY year
""")

save_json("year_over_year.json", yoy)


# ── 10. Tender status summary ────────────────────────────────────────────────
print("\n📋 Computing tender status summary...")

tender_status = query_to_records("""
    SELECT
        COALESCE(tender_status, 'unknown')              AS status,
        COUNT(*)                                         AS count,
        ROUND(SUM(value_amount), 2)                      AS total_value_cad,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct,
    FROM seao.tender
    WHERE value_currency::VARCHAR = 'CAD'
    GROUP BY 1
    ORDER BY count DESC
""")

save_json("tender_status.json", tender_status)


# ── Done ─────────────────────────────────────────────────────────────────────
con.close()

print(f"""
🎉 Analysis complete — {len(list(EXPORTS_PATH.glob('*.json')))} JSON files saved to:
   {EXPORTS_PATH}

These files will be copied to dashboard/public/data/ in Module 5.
""")