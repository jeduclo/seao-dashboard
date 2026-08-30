// src/app/forecast/page.tsx
import { loadJson } from "@/lib/data";
import { formatCAD, trendColour } from "@/lib/format";
import AiSummary from "@/components/AiSummary";
import ForecastChart from "@/components/charts/ForecastChart";
import KpiCard from "@/components/KpiCard";

export default function ForecastPage() {
  const forecast = loadJson<any>("forecast.json");
  const summary  = loadJson<any>("summaries/forecast.json");
  const s        = forecast.summary;

  return (
    <div className="flex flex-col gap-8">
      <div className="flex items-center gap-4">
        <h1 className="text-3xl font-bold text-gray-900">
          12-Month Forecast
        </h1>
        <span
          className={`text-sm font-semibold px-3 py-1 rounded-full bg-gray-100
                      ${trendColour(s.trend)}`}
        >
          {s.trend === "up" ? "▲" : "▼"} {s.pct_change_12m > 0 ? "+" : ""}
          {s.pct_change_12m}% projected
        </span>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        <KpiCard
          label="Next Month (median)"
          value={formatCAD(s.next_month_forecast)}
          colour="blue"
        />
        <KpiCard
          label="Next Month (low)"
          value={formatCAD(s.next_month_p10)}
          colour="green"
        />
        <KpiCard
          label="Next Month (high)"
          value={formatCAD(s.next_month_p90)}
          colour="amber"
        />
      </div>

      <div className="bg-white rounded-xl shadow-sm p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-1">
          Historical Actuals + 12-Month Forecast
        </h2>
        <p className="text-xs text-gray-400 mb-4">
          Shaded band = p10–p90 confidence interval · Model: {forecast.model}
        </p>
        <ForecastChart data={forecast.series} />
      </div>

      <AiSummary
        headline={summary.headline}
        summary={summary.summary}
        watchThis={summary.watch_this}
        extra={[
          { label: "Confidence Band Explained", content: summary.confidence_interpretation },
          { label: "Budget Implication",        content: summary.budget_implication },
          { label: "Model Note",                content: summary.model_note },
        ]}
        generatedAt={summary.generated_at}
      />
    </div>
  );
}