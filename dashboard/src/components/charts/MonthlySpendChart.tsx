// src/components/charts/MonthlySpendChart.tsx
"use client";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer,
} from "recharts";
import { formatMonth } from "@/lib/format";

export default function MonthlySpendChart({ data }: { data: any[] }) {
  const formatted = data.map((d) => ({
    ...d,
    label: formatMonth(d.month),
    value_M: +(d.total_value / 1e6).toFixed(1),
  }));

  return (
    <ResponsiveContainer width="100%" height={320}>
      <LineChart data={formatted}>
        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
        <XAxis dataKey="label" tick={{ fontSize: 11 }} interval={5} />
        <YAxis tickFormatter={(v) => `$${v}M`} />
        <Tooltip formatter={(v: number) => [`$${v}M CAD`, "Spend"]} />
        <Line
          type="monotone"
          dataKey="value_M"
          stroke="#3b82f6"
          strokeWidth={2}
          dot={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}