/** Format a number as Canadian dollars */
export function formatCAD(value: number | null | undefined): string {
  if (value == null) return "—";
  if (value >= 1_000_000_000)
    return `$${(value / 1_000_000_000).toFixed(1)}B`;
  if (value >= 1_000_000)
    return `$${(value / 1_000_000).toFixed(1)}M`;
  if (value >= 1_000)
    return `$${(value / 1_000).toFixed(0)}K`;
  return `$${value.toFixed(0)}`;
}

/** Format a large integer with commas */
export function formatNumber(value: number | null | undefined): string {
  if (value == null) return "—";
  return value.toLocaleString("en-CA");
}

/** Format a date string as Month YYYY */
export function formatMonth(dateStr: string): string {
  const d = new Date(dateStr);
  return d.toLocaleDateString("en-CA", { year: "numeric", month: "short" });
}

/** Return a colour for trend direction */
export function trendColour(trend: string): string {
  if (trend === "up" || trend === "strongly_up" || trend === "moderately_up")
    return "text-emerald-600";
  if (trend === "down" || trend === "strongly_down" || trend === "moderately_down")
    return "text-red-500";
  return "text-gray-500";
}