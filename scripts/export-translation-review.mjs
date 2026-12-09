// Writes the sheet a native Hindi or Marathi speaker marks up: every sentence the web and mobile
// apps show, with the English, the current Hindi and Marathi, and blank reviewer columns.
// It imports the real dictionaries, so the sheet cannot drift from the app.
//
//   node --import tsx scripts/export-translation-review.mjs [output.csv]
//
// Not covered: the generated BimaNyay and BillNyay letters (python scripts/terminology_audit.py
// renders them) and text that only exists in the API.
import { writeFileSync } from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { dumpCopy } from "./terminology/dump_ts_copy.mjs";
import * as hiModule from "../apps/web/app/i18n/locales/hi.ts";
import * as mrModule from "../apps/web/app/i18n/locales/mr.ts";
import { UI as mobileUi } from "../apps/mobile/src/translations/ui.ts";

// tsx hands TypeScript default exports over as module.default, sometimes twice wrapped.
const unwrap = (m) => (m.default && m.default.default ? m.default.default : m.default ?? m);
export const webHi = unwrap(hiModule);
export const webMr = unwrap(mrModule);
export { mobileUi };

export const COLUMNS = [
  "id", "area", "english", "hindi", "marathi",
  "hindi_ok", "hindi_correction", "marathi_ok", "marathi_correction", "reviewer_notes",
];

const blank = { hindi_ok: "", hindi_correction: "", marathi_ok: "", marathi_correction: "", reviewer_notes: "" };

export async function buildRows() {
  const rows = [];
  Object.keys(webHi).forEach((english, i) => {
    rows.push({ id: `web-${i + 1}`, area: "web", english, hindi: webHi[english], marathi: webMr[english], ...blank });
  });
  Object.entries(mobileUi).forEach(([english, [hindi, marathi]], i) => {
    rows.push({ id: `mobile-${i + 1}`, area: "mobile", english, hindi, marathi, ...blank });
  });
  // Older keyed dictionaries: the English is a value, not the key.
  const copy = await dumpCopy();
  for (const [source, langs] of Object.entries(copy)) {
    for (const [key, english] of Object.entries(langs.en)) {
      const hindi = langs.hi[key];
      const marathi = langs.mr[key];
      if (typeof english === "string" && hindi && marathi) {
        rows.push({ id: `${source}:${key}`, area: source, english, hindi, marathi, ...blank });
      }
    }
  }
  return rows;
}

const cell = (value) => (/[",\n\r]/.test(value) ? `"${value.replace(/"/g, '""')}"` : value);

export function toCsv(rows) {
  return [COLUMNS.join(","), ...rows.map((row) => COLUMNS.map((c) => cell(String(row[c] ?? ""))).join(","))].join("\n") + "\n";
}

if (process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href === import.meta.url) {
  const out = process.argv[2] || "docs/validation/translation-review-sheet.csv";
  const rows = await buildRows();
  // A byte-order mark makes Excel read the Devanagari as UTF-8.
  writeFileSync(out, "﻿" + toCsv(rows), "utf8");
  console.log(`${rows.length} rows -> ${out}`);
}
