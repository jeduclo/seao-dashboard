// src/app/suppliers/page.tsx
import { loadJson } from "@/lib/data";
import AiSummary from "@/components/AiSummary";

export default function SuppliersPage() {
  const suppliers = loadJson<any[]>("top_suppliers.json");
  const geo       = loadJson<any[]>("supplier_geography.json");
  const summary   = loadJson<any>("summaries/suppliers.json");

  const concentration: Record<string, string> = {
    highly_concentrated:    "bg-red-100 text-red-700",
    moderately_concentrated:"bg-amber-100 text-amber-700",
    competitive:            "bg-emerald-100 text-emerald-700",
  };

  return (
    <div className="flex flex-col gap-8">
      <div className="flex items-center gap-4">
        <h1 className="text-3xl font-bold text-gray-900">Supplier Analysis</h1>
        <span
          className={`text-xs font-semibold px-3 py-1 rounded-full capitalize
            ${concentration[summary.concentration_level] ?? "bg-gray-100 text-gray-700"}`}
        >
          {summary.concentration_level?.replace(/_/g, " ")}
        </span>
      </div>

      {/* Top suppliers table */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">
          Top 15 Suppliers by Awarded Value
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b text-left text-gray-500">
                <th className="pb-2 pr-4">#</th>
                <th className="pb-2 pr-4">Supplier</th>
                <th className="pb-2 pr-4 text-right">Awards</th>
                <th className="pb-2 pr-4 text-right">Total Value</th>
                <th className="pb-2 text-right">Avg Value</th>
              </tr>
            </thead>
            <tbody>
              {suppliers.slice(0, 15).map((s, i) => (
                <tr key={s.supplier} className="border-b hover:bg-gray-50">
                  <td className="py-2 pr-4 text-gray-400">{i + 1}</td>
                  <td className="py-2 pr-4 font-medium truncate max-w-xs">
                    {s.supplier}
                  </td>
                  <td className="py-2 pr-4 text-right">
                    {s.award_count.toLocaleString()}
                  </td>
                  <td className="py-2 pr-4 text-right text-blue-700 font-semibold">
                    ${(s.total_value_cad / 1e6).toFixed(0)}M
                  </td>
                  <td className="py-2 text-right text-gray-500">
                    ${(s.avg_value_cad / 1e3).toFixed(0)}K
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Geographic distribution */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">
          Top Supplier Regions
        </h2>
        <div className="flex flex-col gap-2">
          {geo.slice(0, 10).map((g) => {
            const max = geo[0]?.contract_count || 1;
            return (
              <div key={`${g.region}-${g.city}`} className="flex items-center gap-3">
                <div className="w-32 text-xs text-gray-600 truncate">
                  {g.city}, {g.region}
                </div>
                <div className="flex-1 bg-gray-100 rounded-full h-2">
                  <div
                    className="bg-emerald-500 h-2 rounded-full"
                    style={{ width: `${(g.contract_count / max) * 100}%` }}
                  />
                </div>
                <div className="text-xs text-gray-500 w-16 text-right">
                  {g.contract_count.toLocaleString()} contracts
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* AI summary */}
      <AiSummary
        headline={summary.headline}
        summary={summary.summary}
        watchThis={summary.watch_this}
        extra={[
          { label: "Concentration Analysis", content: summary.concentration_insight },
          { label: "Geographic Insight",     content: summary.geographic_insight },
        ]}
        generatedAt={summary.generated_at}
      />
    </div>
  );
}