// src/app/page.tsx
import { loadJson } from "@/lib/data";
import { formatCAD, formatNumber } from "@/lib/format";
import KpiCard from "@/components/KpiCard";
import AiSummary from "@/components/AiSummary";
import YoyChart from "@/components/charts/YoyChart";

export default function OverviewPage() {
  const kpi      = loadJson<any>("kpi_overview.json");
  const yoy      = loadJson<any[]>("year_over_year.json");
  const summary  = loadJson<any>("summaries/overview.json");

  return (
    <div className="flex flex-col gap-8">
      <h1 className="text-3xl font-bold text-gray-900">
        Procurement Overview
      </h1>
      <p className="text-gray-500 -mt-4">
        {kpi.date_from} → {kpi.date_to}
      </p>

      {/* KPI cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <KpiCard
          label="Total Awarded"
          value={formatCAD(kpi.total_awarded_cad)}
          colour="blue"
        />
        <KpiCard
          label="Contracts"
          value={formatNumber(kpi.total_contracts)}
          colour="green"
        />
        <KpiCard
          label="Buying Orgs"
          value={formatNumber(kpi.total_buyers)}
          colour="purple"
        />
        <KpiCard
          label="Suppliers"
          value={formatNumber(kpi.total_suppliers)}
          colour="amber"
        />
      </div>

      {/* Year-over-year chart */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">
          Year-over-Year Spend
        </h2>
        <YoyChart data={yoy} />
      </div>

      {/* AI summary */}
      <AiSummary
        headline={summary.headline}
        summary={summary.summary}
        watchThis={summary.watch_this}
        extra={summary.key_metrics?.map((m: any) => ({
          label: m.label,
          content: `${m.value} — ${m.insight}`,
        }))}
        generatedAt={summary.generated_at}
      />
    </div>
  );
}