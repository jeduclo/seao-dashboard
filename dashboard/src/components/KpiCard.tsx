// src/components/KpiCard.tsx
interface KpiCardProps {
  label: string;
  value: string;
  insight?: string;
  colour?: string;
}

export default function KpiCard({
  label,
  value,
  insight,
  colour = "blue",
}: KpiCardProps) {
  const border: Record<string, string> = {
    blue:   "border-blue-400",
    green:  "border-emerald-400",
    purple: "border-purple-400",
    amber:  "border-amber-400",
  };

  return (
    <div
      className={`bg-white rounded-xl border-l-4 ${border[colour] ?? border.blue}
                  shadow-sm p-5 flex flex-col gap-1`}
    >
      <p className="text-xs font-semibold uppercase tracking-wide text-gray-400">
        {label}
      </p>
      <p className="text-2xl font-bold text-gray-800">{value}</p>
      {insight && (
        <p className="text-xs text-gray-500 leading-relaxed">{insight}</p>
      )}
    </div>
  );
}