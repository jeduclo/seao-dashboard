"""
01_fetch.py
-----------
Fetches SEAO mensuel JSON files from Données Québec using the CKAN API
and loads them incrementally into DuckDB via dlt.

Run:  python 01_fetch.py
"""

import requests
import dlt
import os

# ── Config ────────────────────────────────────────────────────────────────────
BASE_URL    = "https://www.donneesquebec.ca/recherche/api/3/action"
SEARCH_TERM = "Système électronique d'appel d'offres"
HEADERS     = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
DB_PATH     = os.path.join(os.path.dirname(__file__), "data", "seao.duckdb")


# ── Step 1: Auto-discover the dataset ID via CKAN search ─────────────────────
def find_dataset_id(search_term: str) -> str:
    """
    Search the CKAN API for the SEAO dataset.
    Returns the dataset ID without hardcoding it.
    """
    print(f"🔍 Searching for dataset: '{search_term}'")
    resp = requests.get(
        f"{BASE_URL}/package_search",
        params={"q": search_term, "rows": 5}
    )
    resp.raise_for_status()
    results = resp.json()["result"]["results"]

    if not results:
        raise ValueError(f"No dataset found for: {search_term}")

    dataset = results[0]
    print(f"✅ Found: '{dataset['title']}' (id={dataset['id']})")
    return dataset["id"]


# ── Step 2: List all mensuel JSON resources ───────────────────────────────────
def list_mensuel_resources(dataset_id: str) -> list[dict]:
    """
    Returns metadata for all mensuel JSON files in the dataset.
    Filters out hebdo (weekly) files — we only want monthly.
    """
    print(f"📋 Listing resources for dataset: {dataset_id}")
    resp = requests.get(
        f"{BASE_URL}/package_show",
        params={"id": dataset_id}
    )
    resp.raise_for_status()
    resources = resp.json()["result"]["resources"]

    mensuel = [
        {
            "id":            r["id"],
            "name":          r["name"],
            "url":           r["url"],
            "last_modified": r.get("last_modified") or r.get("created"),
        }
        for r in resources
        if r.get("format", "").upper() == "JSON"
        and "mensuel" in r["name"].lower()
    ]

    print(f"📦 Found {len(mensuel)} mensuel files")
    for r in mensuel[:3]:
        print(f"   • {r['name']}  —  last modified: {r['last_modified']}")
    if len(mensuel) > 3:
        print(f"   ... and {len(mensuel) - 3} more")

    return mensuel


# ── Step 3: dlt resources — one per OCDS section ─────────────────────────────

def _iter_releases(mensuel_resources: list[dict], last_value: str):
    """
    Shared generator: downloads each mensuel file and yields releases.
    Skips files already loaded based on last_modified cursor.
    """
    for resource in mensuel_resources:
        mod_time = resource["last_modified"]

        if mod_time and mod_time <= last_value:
            print(f"⏭️  Skipping (already loaded): {resource['name']}")
            continue

        print(f"⬇️  Downloading: {resource['name']} ...")
        try:
            resp = requests.get(resource["url"], headers=HEADERS, timeout=180)
            resp.raise_for_status()
            data = resp.json()
            releases = data.get("releases", [])
            print(f"   📄 {len(releases)} releases")
            yield resource, releases

        except Exception as e:
            print(f"   ❌ Failed: {resource['name']}: {e}")
            continue


@dlt.resource(
    name="releases",
    write_disposition="append",
    primary_key="ocid",
)
def seao_releases(
    last_modified=dlt.sources.incremental(
        "_last_modified",
        initial_value="2000-01-01T00:00:00"
    )
):
    """Top-level release fields."""
    dataset_id = find_dataset_id(SEARCH_TERM)
    resources  = list_mensuel_resources(dataset_id)

    for resource, releases in _iter_releases(resources, last_modified.last_value):
        for r in releases:
            yield {
                "ocid":            r.get("ocid"),
                "id":              r.get("id"),
                "date":            r.get("date"),
                "initiation_type": r.get("initiationType"),
                "language":        r.get("language"),
                "tag":             ", ".join(r.get("tag", [])),
                "_resource_name":  resource["name"],
                "_last_modified":  resource["last_modified"],
            }


@dlt.resource(
    name="tender",
    write_disposition="append",
    primary_key="ocid",
)
def seao_tender(
    last_modified=dlt.sources.incremental(
        "_last_modified",
        initial_value="2000-01-01T00:00:00"
    )
):
    """Tender (procurement) details — one row per release."""
    dataset_id = find_dataset_id(SEARCH_TERM)
    resources  = list_mensuel_resources(dataset_id)

    for resource, releases in _iter_releases(resources, last_modified.last_value):
        for r in releases:
            t = r.get("tender", {})
            if not t:
                continue
            yield {
                "ocid":                       r.get("ocid"),
                "tender_id":                  t.get("id"),
                "tender_title":               t.get("title"),
                "tender_status":              t.get("status"),
                "procurement_method":         t.get("procurementMethod"),
                "procurement_method_details": t.get("procurementMethodDetails"),
                "main_category":              t.get("mainProcurementCategory"),
                "value_amount":               t.get("value", {}).get("amount"),
                "value_currency":             t.get("value", {}).get("currency"),
                "period_start":               t.get("tenderPeriod", {}).get("startDate"),
                "period_end":                 t.get("tenderPeriod", {}).get("endDate"),
                "number_of_tenderers":        t.get("numberOfTenderers"),
                "_resource_name":             resource["name"],
                "_last_modified":             resource["last_modified"],
            }


@dlt.resource(
    name="awards",
    write_disposition="append",
    primary_key=["ocid", "award_id"],
)
def seao_awards(
    last_modified=dlt.sources.incremental(
        "_last_modified",
        initial_value="2000-01-01T00:00:00"
    )
):
    """Awards — one row per award (a release can have multiple)."""
    dataset_id = find_dataset_id(SEARCH_TERM)
    resources  = list_mensuel_resources(dataset_id)

    for resource, releases in _iter_releases(resources, last_modified.last_value):
        for r in releases:
            for a in r.get("awards", []):
                yield {
                    "ocid":           r.get("ocid"),
                    "award_id":       a.get("id"),
                    "award_title":    a.get("title"),
                    "award_status":   a.get("status"),
                    "award_date":     a.get("date"),
                    "value_amount":   a.get("value", {}).get("amount"),
                    "value_currency": a.get("value", {}).get("currency"),
                    "suppliers":      ", ".join(
                        [s.get("name", "") for s in a.get("suppliers", [])]
                    ),
                    "_resource_name": resource["name"],
                    "_last_modified": resource["last_modified"],
                }


@dlt.resource(
    name="contracts",
    write_disposition="append",
    primary_key=["ocid", "contract_id"],
)
def seao_contracts(
    last_modified=dlt.sources.incremental(
        "_last_modified",
        initial_value="2000-01-01T00:00:00"
    )
):
    """Signed contracts — one row per contract."""
    dataset_id = find_dataset_id(SEARCH_TERM)
    resources  = list_mensuel_resources(dataset_id)

    for resource, releases in _iter_releases(resources, last_modified.last_value):
        for r in releases:
            for c in r.get("contracts", []):
                yield {
                    "ocid":            r.get("ocid"),
                    "contract_id":     c.get("id"),
                    "award_id":        c.get("awardID"),
                    "contract_status": c.get("status"),
                    "date_signed":     c.get("dateSigned"),
                    "value_amount":    c.get("value", {}).get("amount"),
                    "value_currency":  c.get("value", {}).get("currency"),
                    "period_start":    c.get("period", {}).get("startDate"),
                    "period_end":      c.get("period", {}).get("endDate"),
                    "_resource_name":  resource["name"],
                    "_last_modified":  resource["last_modified"],
                }


@dlt.resource(
    name="parties",
    write_disposition="append",
    primary_key=["ocid", "party_id"],
)
def seao_parties(
    last_modified=dlt.sources.incremental(
        "_last_modified",
        initial_value="2000-01-01T00:00:00"
    )
):
    """All organizations (buyers, suppliers, etc.) — one row per party."""
    dataset_id = find_dataset_id(SEARCH_TERM)
    resources  = list_mensuel_resources(dataset_id)

    for resource, releases in _iter_releases(resources, last_modified.last_value):
        for r in releases:
            for p in r.get("parties", []):
                yield {
                    "ocid":            r.get("ocid"),
                    "party_id":        p.get("id"),
                    "party_name":      p.get("name"),
                    "roles":           ", ".join(p.get("roles", [])),
                    "address":         p.get("address", {}).get("streetAddress"),
                    "city":            p.get("address", {}).get("locality"),
                    "region":          p.get("address", {}).get("region"),
                    "postal_code":     p.get("address", {}).get("postalCode"),
                    "country":         p.get("address", {}).get("countryName"),
                    "_resource_name":  resource["name"],
                    "_last_modified":  resource["last_modified"],
                }


# ── Step 4: dlt source — bundles all five resources ──────────────────────────

@dlt.source
def seao_source():
    return [
        seao_releases(),
        seao_tender(),
        seao_awards(),
        seao_contracts(),
        seao_parties(),
    ]


# ── Step 5: Run the pipeline ──────────────────────────────────────────────────

if __name__ == "__main__":
    pipeline = dlt.pipeline(
        pipeline_name="seao",
        destination=dlt.destinations.duckdb(DB_PATH),
        dataset_name="seao",
    )

    print("\n🚀 Starting SEAO pipeline...\n")
    load_info = pipeline.run(seao_source())
    print("\n✅ Pipeline complete:")
    print(load_info)