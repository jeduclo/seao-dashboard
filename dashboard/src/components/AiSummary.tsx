// src/components/AiSummary.tsx
interface AiSummaryProps {
  headline: string;
  summary: string;
  watchThis?: string;
  extra?: { label: string; content: string }[];
  generatedAt?: string;
}

export default function AiSummary({
  headline,
  summary,
  watchThis,
  extra = [],
  generatedAt,
}: AiSummaryProps) {
  return (
    <div className="bg-gradient-to-br from-slate-50 to-blue-50 border border-blue-100
                    rounded-xl p-6 flex flex-col gap-4">
      {/* Header */}
      <div className="flex items-start gap-3">
        <span className="text-2xl">🤖</span>
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-blue-500 mb-1">
            AI Analysis · Claude
          </p>
          <p className="text-base font-semibold text-gray-800 leading-snug">
            {headline}
          </p>
        </div>
      </div>

      {/* Main narrative */}
      <div className="text-sm text-gray-700 leading-relaxed whitespace-pre-line">
        {summary}
      </div>

      {/* Extra insights */}
      {extra.map((item) => (
        <div key={item.label} className="border-t border-blue-100 pt-3">
          <p className="text-xs font-semibold text-blue-600 mb-1">{item.label}</p>
          <p className="text-sm text-gray-700">{item.content}</p>
        </div>
      ))}

      {/* Watch this */}
      {watchThis && (
        <div className="bg-amber-50 border border-amber-200 rounded-lg px-4 py-3">
          <p className="text-xs font-semibold text-amber-700 mb-1">⚠ Watch This</p>
          <p className="text-sm text-amber-800">{watchThis}</p>
        </div>
      )}

      {/* Footer */}
      {generatedAt && (
        <p className="text-xs text-gray-400 text-right">
          Generated {new Date(generatedAt).toLocaleDateString("en-CA")}
        </p>
      )}
    </div>
  );
}