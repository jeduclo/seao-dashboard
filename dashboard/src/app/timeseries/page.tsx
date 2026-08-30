// src/app/timeseries/page.tsx
import { loadJson } from "@/lib/data";
import AiSummary from "@/components/AiSummary";
import MonthlySpendChart from "@/components/charts/MonthlySpendChart";

export default function TimeSeriesPage() {
  const monthly = loadJson<any[]>("monthly_spend.json");
  const summary = loadJson<any>("summaries/timeseries.json");

  return (
    <div className="flex flex-col gap-8">
      <h1 className="text-3xl font-bold text-gray-900">Time Series Analysis</h1>

      <div className="bg-white rounded-xl shadow-sm p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">
          Monthly Procurement Spend (CAD)
        </h2>
        <MonthlySpendChart data={monthly} />
      </div>

      <AiSummary
        headline={summary.headline}
        summary={summary.summary}
        watchThis={summary.watch_this}
        extra={[
          { label: "Seasonality",  content: summary.seasonality_insight },
          { label: "Notable Anomaly", content: summary.anomaly },
        ]}
        generatedAt={summary.generated_at}
      />
    </div>
  );
}