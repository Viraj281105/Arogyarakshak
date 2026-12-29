import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { overdue } from "../release/data-dates.mjs";

const card = { reference_data: [{ name: "prices", due: "2027-04-01" }, { name: "rules", due: "2027-03-12" }] };

test("a set is overdue from its date on, not a day before", () => {
  assert.deepEqual(overdue(card, "2027-03-11"), []);
  assert.deepEqual(overdue(card, "2027-03-12").map((s) => s.name), ["rules"]);
  assert.equal(overdue(card, "2027-04-01").length, 2);
});

test("a scorecard without data or without a date is refused, not passed", () => {
  assert.throws(() => overdue({}, "2027-01-01"));
  assert.throws(() => overdue({ reference_data: [] }, "2027-01-01"));
  assert.throws(() => overdue({ reference_data: [{ name: "x" }] }, "2027-01-01"));
});

test("the committed scorecard can be read, and the release workflow asks for it", () => {
  const read = (path) => readFileSync(new URL(`../../${path}`, import.meta.url), "utf8");
  assert.ok(overdue(JSON.parse(read("docs/evaluation/scorecard.json")), "2100-01-01").length > 5);
  assert.match(read(".github/workflows/release.yml"), /node scripts\/release\/data-dates\.mjs/);
});
