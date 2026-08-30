// src/components/charts/ForecastChart.tsx
"use client";
import {
  ComposedChart, Line, Area, XAxis, YAxis,
  CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from "recharts";
import { formatMonth } from "@/lib/format";

export default function ForecastChart({ data }: { data: any[] }) {
  const formatted = data.map((d) => ({
    label:    formatMonth(d.month),
    actual:   d.actual   != null ? +(d.actual   / 1e6).toFixed(1) : null,
    forecast: d.forecast != null ? +(d.forecast / 1e6).toFixed(1) : null,
    band:     d.p10 != null ? [
      +(d.p10 / 1e6).toFixed(1),
      +(d.p90 / 1e6).toFixed(1),
    ] : null,
    isForecast: d.is_forecast,
  }));

  return (
    <ResponsiveContainer width="100%" height={360}>
      <ComposedChart data={formatted}>
        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
        <XAxis dataKey="label" tick={{ fontSize: 11 }} interval={5} />
        <YAxis tickFormatter={(v) => `$${v}M`} />
        <Tooltip formatter={(v: any) => [`$${v}M CAD`]} />
        <Legend />
        {/* Confidence band */}
        <Area
          type="monotone"
          dataKey="band"
          fill="#bfdbfe"
          stroke="none"
          name="p10–p90 band"
          connectNulls
        />
        {/* Historical */}
        <Line
          type="monotone"
          dataKey="actual"
          stroke="#1d4ed8"
          strokeWidth={2}
          dot={false}
          name="Actual"
          connectNulls
        />
        {/* Forecast */}
        <Line
          type="monotone"
          dataKey="forecast"
          stroke="#f59e0b"
          strokeWidth={2}
          strokeDasharray="6 3"
          dot={false}
          name="Forecast (p50)"
          connectNulls
        />
      </ComposedChart>
    </ResponsiveContainer>
  );
}