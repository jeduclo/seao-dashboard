// src/app/layout.tsx
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import Nav from "@/components/Nav";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "SEAO Decision Intelligence Dashboard",
  description:
    "Québec government procurement analytics — descriptive stats, time series, and AI-powered forecasting.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={`${inter.className} bg-gray-50 min-h-screen`}>
        <Nav />
        <main className="max-w-7xl mx-auto px-4 py-8">{children}</main>
        <footer className="text-center text-xs text-gray-400 py-6">
          Data: Données Québec · CC-BY 4.0 · Pipeline: dlt + DuckDB + Chronos + Claude
        </footer>
      </body>
    </html>
  );
}