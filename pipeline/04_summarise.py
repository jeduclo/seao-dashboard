"""
04_summarise.py
---------------
Reads JSON exports from Modules 2 and 3, calls the Claude API
to generate one structured narrative summary per dashboard page,
and saves results to pipeline/exports/summaries/.

Run:  python 04_summarise.py
"""

import json
import os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import anthropic

# ── Config ────────────────────────────────────────────────────────────────────
load_dotenv()

EXPORTS_PATH   = Path(__file__).parent / "exports"
SUMMARIES_PATH = EXPORTS_PATH / "summaries"
SUMMARIES_PATH.mkdir(exist_ok=True)

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
MODEL  = "claude-sonnet-4-6"


# ── Helper functions ──────────────────────────────────────────────────────────
def load_json(filename: str) -> dict | list:
    path = EXPORTS_PATH / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_summary(filename: str, data: dict) -> None:
    path = SUMMARIES_PATH / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"   ✅ Saved: summaries/{filename}")

def call_claude(system_prompt: str, user_content: str) -> dict:
    """
    Call Claude API and return parsed JSON response.
    The system prompt instructs Claude to respond only in JSON.
    """
    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=system_prompt,
        messages=[
            {"role": "user", "content": user_content}
        ]
    )
    raw = response.content[0].text.strip()

    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    return json.loads(raw)


# ── Shared system prompt ──────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are an expert data analyst writing concise, insightful 
summaries of Québec government procurement data for a professional analytics 
dashboard. Your audience is government analysts, researchers, and students.

You MUST respond with valid JSON only — no preamble, no markdown, no explanation 
outside the JSON structure. Use the exact schema provided in each request.

Write in clear, professional English. Be specific — cite actual numbers from 
the data. Keep each field concise but substantive."""


# ── Page 1: Overview summary ──────────────────────────────────────────────────
print("\n📄 Page 1 — Overview summary...")

kpi      = load_json("kpi_overview.json")
yoy      = load_json("year_over_year.json")
forecast = load_json("forecast.json")

overview_prompt = f"""
Analyze this Québec government procurement overview data and write a summary.

KPI Data:
{json.dumps(kpi, indent=2)}

Year-over-year trend:
{json.dumps(yoy[-3:], indent=2)}

Forecast summary:
{json.dumps(forecast["summary"], indent=2)}

Respond with this exact JSON schema:
{{
  "headline": "One sentence capturing the single most important finding (max 20 words)",
  "summary": "Two to three paragraph narrative covering: total procurement scale, 
               recent trend, and what the forecast suggests about the coming year.",
  "key_metrics": [
    {{"label": "metric name", "value": "formatted value", "insight": "one sentence context"}}
  ],
  "watch_this": "One sentence flagging the most important thing to monitor next month",
  "generated_at": "ISO timestamp"
}}
"""

overview = call_claude(SYSTEM_PROMPT, overview_prompt)
overview["generated_at"] = datetime.utcnow().isoformat()
save_summary("overview.json", overview)


# ── Page 2: Descriptive statistics summary ────────────────────────────────────
print("\n📄 Page 2 — Descriptive summary...")

buyers      = load_json("top_buyers.json")
methods     = load_json("procurement_methods.json")
categories  = load_json("procurement_categories.json")
status      = load_json("tender_status.json")
distribution = load_json("award_distribution.json")

descriptive_prompt = f"""
Analyze this Québec government procurement descriptive statistics data.

Top 5 buyers by value:
{json.dumps(buyers[:5], indent=2)}

Procurement methods:
{json.dumps(methods[:5], indent=2)}

Procurement categories:
{json.dumps(categories[:5], indent=2)}

Tender status breakdown:
{json.dumps(status, indent=2)}

Award value distribution:
{json.dumps(distribution, indent=2)}

Respond with this exact JSON schema:
{{
  "headline": "One sentence capturing the single most important structural finding (max 20 words)",
  "summary": "Two to three paragraph narrative covering: who spends the most, 
               how procurement is conducted (methods), what is being procured (categories),
               and the distribution of contract sizes.",
  "top_finding": "The single most surprising or notable finding from this data",
  "concentration_insight": "One paragraph on whether procurement is concentrated 
                             among few buyers/suppliers or broadly distributed",
  "watch_this": "One sentence flagging the most important structural pattern to monitor",
  "generated_at": "ISO timestamp"
}}
"""

descriptive = call_claude(SYSTEM_PROMPT, descriptive_prompt)
descriptive["generated_at"] = datetime.utcnow().isoformat()
save_summary("descriptive.json", descriptive)


# ── Page 3: Time series summary ───────────────────────────────────────────────
print("\n📄 Page 3 — Time series summary...")

monthly = load_json("monthly_spend.json")

# Summarize the series for the prompt — send stats not raw data
values       = [m["total_value"] for m in monthly if m.get("total_value")]
avg_monthly  = sum(values) / len(values) if values else 0
max_month    = max(monthly, key=lambda x: x.get("total_value") or 0)
min_month    = min(
    [m for m in monthly if m.get("total_value") and m["total_value"] > 0],
    key=lambda x: x["total_value"]
)
recent_6     = monthly[-6:]

timeseries_prompt = f"""
Analyze this Québec government procurement monthly spend time series.

Series statistics:
- Total months in series: {len(monthly)}
- Date range: {monthly[0]['month']} to {monthly[-1]['month']}
- Average monthly spend: ${avg_monthly:,.0f} CAD
- Peak month: {max_month['month']} at ${max_month.get('total_value', 0):,.0f} CAD
- Lowest month: {min_month['month']} at ${min_month.get('total_value', 0):,.0f} CAD

Last 6 months:
{json.dumps(recent_6, indent=2)}

Respond with this exact JSON schema:
{{
  "headline": "One sentence describing the dominant trend in the series (max 20 words)",
  "summary": "Two to three paragraph narrative covering: overall trend direction, 
               notable peaks or troughs, any seasonal patterns visible in the data,
               and what the historical pattern suggests about future spend.",
  "trend_description": "short | one of: strongly_up | moderately_up | flat | moderately_down | strongly_down",
  "seasonality_insight": "One paragraph describing any seasonal pattern — 
                           is there a fiscal-year-end spike? A summer slowdown?",
  "anomaly": "Describe the most notable outlier month and a possible explanation",
  "watch_this": "One sentence about what to look for in the next month's data",
  "generated_at": "ISO timestamp"
}}
"""

timeseries = call_claude(SYSTEM_PROMPT, timeseries_prompt)
timeseries["generated_at"] = datetime.utcnow().isoformat()
save_summary("timeseries.json", timeseries)


# ── Page 4: Forecast summary ──────────────────────────────────────────────────
print("\n📄 Page 4 — Forecast summary...")

forecast_prompt = f"""
Analyze this Chronos foundation model forecast of Québec government procurement spend.

Model: {forecast['model']}
Historical months used: {forecast['series_length']}
Forecast horizon: {forecast['forecast_horizon']} months

Forecast summary:
{json.dumps(forecast['summary'], indent=2)}

First 3 forecast months:
{json.dumps([m for m in forecast['series'] if m['is_forecast']][:3], indent=2)}

Respond with this exact JSON schema:
{{
  "headline": "One sentence stating the forecast direction and magnitude (max 20 words)",
  "summary": "Two to three paragraph narrative covering: what the model predicts 
               for the next 12 months, the range of uncertainty (p10 to p90), 
               what the trend implies for government budgeting, and any caveats 
               about interpreting an AI forecast.",
  "confidence_interpretation": "One paragraph explaining what the p10/p90 
                                 confidence band means in plain language for 
                                 a non-technical audience",
  "budget_implication": "One sentence on what this forecast means for 
                          government budget planning",
  "model_note": "One sentence acknowledging this is a statistical model and 
                  results should be interpreted alongside domain knowledge",
  "watch_this": "One sentence on what real-world event could cause the forecast to be wrong",
  "generated_at": "ISO timestamp"
}}
"""

forecast_summary = call_claude(SYSTEM_PROMPT, forecast_prompt)
forecast_summary["generated_at"] = datetime.utcnow().isoformat()
save_summary("forecast.json", forecast_summary)


# ── Page 5: Supplier analysis summary ────────────────────────────────────────
print("\n📄 Page 5 — Supplier summary...")

suppliers = load_json("top_suppliers.json")
geo       = load_json("supplier_geography.json")

supplier_prompt = f"""
Analyze this Québec government procurement supplier data.

Top 10 suppliers by total awarded value:
{json.dumps(suppliers[:10], indent=2)}

Geographic distribution (top 10 regions):
{json.dumps(geo[:10], indent=2)}

Respond with this exact JSON schema:
{{
  "headline": "One sentence on the most notable finding about supplier concentration (max 20 words)",
  "summary": "Two to three paragraph narrative covering: who the dominant suppliers are,
               how concentrated the supplier market is, geographic distribution of 
               suppliers, and what this means for procurement competition.",
  "concentration_level": "one of: highly_concentrated | moderately_concentrated | competitive",
  "concentration_insight": "One paragraph explaining what the concentration level 
                             means for government procurement policy and competition",
  "geographic_insight": "One paragraph on the geographic distribution — 
                          are most suppliers local to Québec? From other provinces?",
  "watch_this": "One sentence on what to monitor regarding supplier market health",
  "generated_at": "ISO timestamp"
}}
"""

supplier_summary = call_claude(SYSTEM_PROMPT, supplier_prompt)
supplier_summary["generated_at"] = datetime.utcnow().isoformat()
save_summary("suppliers.json", supplier_summary)


# ── Done ─────────────────────────────────────────────────────────────────────
print(f"""
🎉 All summaries generated:
   summaries/overview.json
   summaries/descriptive.json
   summaries/timeseries.json
   summaries/forecast.json
   summaries/suppliers.json

These will be copied to dashboard/public/data/summaries/ and
rendered alongside charts on each dashboard page.
""")