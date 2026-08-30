"""
03_forecast.py
--------------
Loads monthly procurement spend from Module 2 output,
runs Amazon Chronos foundation model to forecast 12 months ahead,
and exports actuals + forecast + confidence bands as JSON.

Run:  python 03_forecast.py

First run downloads ~900 MB of model weights from HuggingFace.
Subsequent runs use the local cache.
"""

import json
import torch
import numpy as np
import warnings
from pathlib import Path
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from chronos import ChronosPipeline

warnings.filterwarnings("ignore")

# ── Config ────────────────────────────────────────────────────────────────────
EXPORTS_PATH   = Path(__file__).parent / "exports"
INPUT_FILE     = EXPORTS_PATH / "monthly_spend.json"
OUTPUT_FILE    = EXPORTS_PATH / "forecast.json"

FORECAST_HORIZON = 12        # months ahead to forecast
QUANTILES        = [0.1, 0.5, 0.9]   # p10, p50 (median), p90
MODEL_SIZE       = "small"   # "small" (fast) | "large" (slower, more accurate)

MODEL_ID = f"amazon/chronos-t5-{MODEL_SIZE}"


# ── Step 1: Load historical monthly spend ────────────────────────────────────
print(f"\n📂 Loading monthly spend from: {INPUT_FILE.name}")

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    monthly_data = json.load(f)

# Filter to realistic date range only
monthly_data = [
    m for m in monthly_data
    if m.get("month") and "2021-01-01" <= m["month"] <= "2026-06-01"
    and m.get("total_value", 0) < 20_000_000_000  # remove outliers > $20B
]
monthly_data.sort(key=lambda x: x["month"])

dates  = [m["month"] for m in monthly_data]
values = [float(m["total_value"]) for m in monthly_data]

print(f"   📅 Series length: {len(values)} months")
print(f"   📅 From: {dates[0]}  To: {dates[-1]}")
print(f"   💰 Latest month total: ${values[-1]:,.0f} CAD")


# ── Step 2: Load Chronos model ───────────────────────────────────────────────
print(f"\n🤖 Loading Chronos model: {MODEL_ID}")
print("   (First run downloads ~900 MB — this is normal)")

from transformers import pipeline as hf_pipeline

# Use GPU if available, otherwise CPU
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"   🖥️  Running on: {device.upper()}")

forecaster = ChronosPipeline.from_pretrained(
    MODEL_ID,
    device_map=device,
    torch_dtype=torch.float32,
)
print("   ✅ Model loaded")


# ── Step 3: Prepare input tensor and run forecast ────────────────────────────
print(f"\n🔮 Forecasting {FORECAST_HORIZON} months ahead...")

# Chronos expects a list of tensors
context = torch.tensor(values, dtype=torch.float32).unsqueeze(0)

# Run the model
with torch.no_grad():
    forecast_output = forecaster.predict(
        context,
        prediction_length=FORECAST_HORIZON,
        num_samples=500,
    )
samples = forecast_output[0].numpy()  # (num_samples, horizon)

# Compute quantiles across samples
p10 = np.quantile(samples, 0.10, axis=0).tolist()
p50 = np.quantile(samples, 0.50, axis=0).tolist()
p90 = np.quantile(samples, 0.90, axis=0).tolist()

print(f"   ✅ Forecast computed from {samples.shape[0]} sample paths")


# ── Step 4: Generate future date labels ──────────────────────────────────────
last_date     = datetime.strptime(dates[-1], "%Y-%m-%d").date()
future_dates  = [
    str(last_date + relativedelta(months=i + 1))
    for i in range(FORECAST_HORIZON)
]


# ── Step 5: Assemble output JSON ─────────────────────────────────────────────
print("\n📦 Assembling output...")

# Historical actuals
actuals = [
    {
        "month":       d,
        "actual":      round(v, 2),
        "forecast":    None,
        "p10":         None,
        "p90":         None,
        "is_forecast": False,
    }
    for d, v in zip(dates, values)
]

# Forecast points
forecasts = [
    {
        "month":       future_dates[i],
        "actual":      None,
        "forecast":    round(p50[i], 2),
        "p10":         round(p10[i], 2),
        "p90":         round(p90[i], 2),
        "is_forecast": True,
    }
    for i in range(FORECAST_HORIZON)
]

# Summary statistics for the AI summary (Module 4)
forecast_summary = {
    "next_month_forecast":  round(p50[0], 2),
    "next_month_p10":       round(p10[0], 2),
    "next_month_p90":       round(p90[0], 2),
    "12month_total_p50":    round(sum(p50), 2),
    "12month_total_p10":    round(sum(p10), 2),
    "12month_total_p90":    round(sum(p90), 2),
    "trend":                "up" if p50[-1] > p50[0] else "down",
    "pct_change_12m":       round(
        100 * (p50[-1] - values[-1]) / values[-1], 1
    ) if values[-1] else None,
}

output = {
    "model":            MODEL_ID,
    "generated_at":     datetime.utcnow().isoformat(),
    "forecast_horizon": FORECAST_HORIZON,
    "series_length":    len(values),
    "summary":          forecast_summary,
    "series":           actuals + forecasts,
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2, default=str)

print(f"   ✅ Saved: {OUTPUT_FILE.name}")


# ── Step 6: Print a human-readable summary ───────────────────────────────────
print(f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔮 SEAO Procurement Forecast Summary
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Model:              {MODEL_ID}
  Historical months:  {len(values)}
  Forecast horizon:   {FORECAST_HORIZON} months

  Next month forecast:
    Median (p50):  ${p50[0]:>15,.0f} CAD
    Low    (p10):  ${p10[0]:>15,.0f} CAD
    High   (p90):  ${p90[0]:>15,.0f} CAD

  12-month total forecast:
    Median (p50):  ${sum(p50):>15,.0f} CAD
    Low    (p10):  ${sum(p10):>15,.0f} CAD
    High   (p90):  ${sum(p90):>15,.0f} CAD

  Trend:  {forecast_summary['trend'].upper()}
  Expected change vs last month: {forecast_summary['pct_change_12m']:+.1f}%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")