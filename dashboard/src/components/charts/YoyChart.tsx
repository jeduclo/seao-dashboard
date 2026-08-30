// src/components/charts/YoyChart.tsx
"use client";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend,
} from "recharts";
import { formatCAD } from "@/lib/format";

export default function YoyChart({ data }: { data: any[] }) {
  const formatted = data.map((d) => ({
    ...d,
    total_value_B: +(d.total_value_cad / 1e9).toFixed(2),
  }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={formatted}>
        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
        <XAxis dataKey="year" />
        <YAxis
          tickFormatter={(v) => `$${v}B`}
          label={{ value: "CAD (billions)", angle: -90, position: "insideLeft", offset: 10 }}
        />
        <Tooltip formatter={(v: number) => [`$${v}B CAD`, "Total Spend"]} />
        <Bar dataKey="total_value_B" fill="#3b82f6" radius={[4, 4, 0, 0]} name="Total Spend" />
      </BarChart>
    </ResponsiveContainer>
  );
}