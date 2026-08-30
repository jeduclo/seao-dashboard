// src/app/descriptive/page.tsx
import { loadJson } from "@/lib/data";
import AiSummary from "@/components/AiSummary";
import MonthlySpendChart from "@/components/charts/MonthlySpendChart";

export default function DescriptivePage() {
  const buyers     = loadJson<any[]>("top_buyers.json");
  const methods    = loadJson<any[]>("procurement_methods.json");
  const categories = loadJson<any[]>("procurement_categories.json");
  const summary    = loadJson<any>("summaries/descriptive.json");

  return (
    <div className="flex flex-col gap-8">
      <h1 className="text-3xl font-bold text-gray-900">Descriptive Analytics</h1>

      {/* Top buyers table */}
      <div className="bg-white rounded-xl shadow-sm p-6">
        <h2 className="text-lg font-semibold text-gray-800 mb-4">
          Top 10 Buying Organizations
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b text-left text-gray-500">
                <th className="pb-2 pr-4">#</th>
                <th className="pb-2 pr-4">Organization</th>
                <th className="pb-2 pr-4 text-right">Contracts</th>
                <th className="pb-2 text-right">Total Value</th>
              </tr>
            </thead>
            <tbody>
              {buyers.slice(0, 10).map((b, i) => (
                <tr key={b.buyer} className="border-b hover:bg-gray-50">
                  <td className="py-2 pr-4 text-gray-400">{i + 1}</td>
                  <td className="py-2 pr-4 font-medium">{b.buyer}</td>
                  <td className="py-2 pr-4 text-right">
                    {b.contract_count.toLocaleString()}
                  </td>
                  <td className="py-2 text-right text-blue-700 font-semibold">
                    ${(b.total_value_cad / 1e6).toFixed(0)}M
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Methods + Categories side by side */}
      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold text-gray-800 mb-4">
            Procurement Methods
          </h2>
          <div className="flex flex-col gap-2">
            {methods.slice(0, 6).map((m) => (
              <div key={m.method_details} className="flex items-center gap-3">
                <div className="flex-1 text-sm text-gray-700 truncate">
                  {m.method_details}
                </div>
                <div className="w-24 bg-gray-100 rounded-full h-2">
                  <div
                    className="bg-blue-500 h-2 rounded-full"
                    style={{ width: `${Math.min(m.pct_of_total, 100)}%` }}
                  />
                </div>
                <div className="text-xs text-gray-500 w-10 text-right">
                  {m.pct_of_total}%
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold text-gray-800 mb-4">
            Procurement Categories
          </h2>
          <div className="flex flex-col gap-2">
            {categories.slice(0, 6).map((c) => (
              <div key={c.category} className="flex items-center gap-3">
                <div className="flex-1 text-sm text-gray-700 truncate capitalize">
                  {c.category}
                </div>
                <div className="w-24 bg-gray-100 rounded-full h-2">
                  <div
                    className="bg-purple-500 h-2 rounded-full"
                    style={{ width: `${Math.min(c.pct_of_total, 100)}%` }}
                  />
                </div>
                <div className="text-xs text-gray-500 w-10 text-right">
                  {c.pct_of_total}%
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* AI summary */}
      <AiSummary
        headline={summary.headline}
        summary={summary.summary}
        watchThis={summary.watch_this}
        extra={[
          { label: "Top Finding",             content: summary.top_finding },
          { label: "Concentration Insight",   content: summary.concentration_insight },
        ]}
        generatedAt={summary.generated_at}
      />
    </div>
  );
}