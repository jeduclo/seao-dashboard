// src/components/Nav.tsx
"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import clsx from "clsx";

const links = [
  { href: "/",            label: "Overview" },
  { href: "/descriptive", label: "Descriptive" },
  { href: "/timeseries",  label: "Time Series" },
  { href: "/forecast",    label: "Forecast" },
  { href: "/suppliers",   label: "Suppliers" },
];

export default function Nav() {
  const path = usePathname();
  return (
    <nav className="bg-slate-900 text-white px-6 py-4 flex items-center gap-8">
      <span className="font-bold text-lg tracking-tight whitespace-nowrap">
        🏛 SEAO Dashboard
      </span>
      <div className="flex gap-1 flex-wrap">
        {links.map((l) => (
          <Link
            key={l.href}
            href={l.href}
            className={clsx(
              "px-3 py-1.5 rounded-md text-sm font-medium transition-colors",
              path === l.href
                ? "bg-blue-600 text-white"
                : "text-slate-300 hover:bg-slate-700"
            )}
          >
            {l.label}
          </Link>
        ))}
      </div>
      <span className="ml-auto text-xs text-slate-500 hidden md:block">
        Québec Procurement · Updated monthly
      </span>
    </nav>
  );
}