import { readFileSync } from "fs";
import path from "path";

const DATA_DIR = path.join(process.cwd(), "public", "data");

/** Load a JSON file from public/data/ at build time (server-side only). */
export function loadJson<T = unknown>(filename: string): T {
  const filePath = path.join(DATA_DIR, filename);
  const raw = readFileSync(filePath, "utf-8");
  return JSON.parse(raw) as T;
}