// Stops a release when official data is due for another look (ADR-071).
// Reads docs/evaluation/scorecard.json; the API tests keep that file equal to the code.
//   node scripts/release/data-dates.mjs [YYYY-MM-DD]
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

export function overdue(card, today) {
  const sets = card?.reference_data;
  if (!Array.isArray(sets) || sets.length === 0) throw new Error("the scorecard lists no reference data");
  for (const one of sets) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(one.due ?? "")) throw new Error(`no date for ${one.name}`);
  }
  return sets.filter((one) => today >= one.due);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const file = new URL("../../docs/evaluation/scorecard.json", import.meta.url);
  const late = overdue(JSON.parse(readFileSync(file, "utf8")), process.argv[2] ?? new Date().toISOString().slice(0, 10));
  for (const one of late) console.error(`::error::${one.name} was due for another look on ${one.due}: ${one.review_reason}`);
  if (late.length) process.exit(1);
  console.log("All reference data is within its dates.");
}
