import test from "node:test";
import assert from "node:assert/strict";
import { buildRows, toCsv, COLUMNS, webHi, webMr, mobileUi } from "../export-translation-review.mjs";

const rows = await buildRows();

test("every web and mobile sentence appears once, with both translations", () => {
  const web = rows.filter((r) => r.area === "web");
  const mobile = rows.filter((r) => r.area === "mobile");
  // Floors, so a loader that reads the wrong object cannot pass by comparing a thing with itself.
  assert.ok(Object.keys(webHi).length > 1500 && Object.keys(mobileUi).length > 200);
  assert.equal(web.length, Object.keys(webHi).length);
  assert.equal(mobile.length, Object.keys(mobileUi).length);
  const sample = web.find((r) => r.english === Object.keys(webHi)[0]);
  assert.equal(sample.hindi, Object.values(webHi)[0]);
  assert.equal(sample.marathi, webMr[Object.keys(webHi)[0]]);
});

test("rows have ids, no reviewer answers filled in, and no empty translations", () => {
  assert.equal(new Set(rows.map((r) => r.id)).size, rows.length);
  for (const row of rows) {
    assert.ok(row.english && row.hindi && row.marathi, row.id);
    assert.ok(!/\[object Object\]/.test(row.english + row.hindi + row.marathi), row.id);
    for (const column of ["hindi_ok", "hindi_correction", "marathi_ok", "marathi_correction", "reviewer_notes"]) {
      assert.equal(row[column], "", `${row.id} ${column}`);
    }
  }
});

test("the CSV keeps commas, quotes and line breaks inside their cells", () => {
  const csv = toCsv([{ ...rows[0], english: 'He said "hi", twice\nthen left' }]);
  assert.ok(csv.includes('"He said ""hi"", twice\nthen left"'));
  assert.equal(csv.split("\n")[0], COLUMNS.join(","));
});
