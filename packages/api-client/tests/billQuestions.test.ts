import { describe, it } from "node:test";
import assert from "node:assert";
import { describePoint, groupLines, isTicked, tickedIds, type BillQuestion } from "../src/billQuestions";
import type { BillChecks } from "../src/billChecks";
import type { PackageView } from "../src/packages";

const money = (n: number) => `Rs ${n}`;
const audit = {
  audit_items: [
    { item_name: "MRI", charged: 12000, cghs_benchmark: 2750, benchmarked: true, status: "overcharged" },
    { item_name: "Sundries", charged: 90, cghs_benchmark: null, benchmarked: false, status: "not_benchmarked" },
    { item_name: "Ward", charged: 4000, cghs_benchmark: 4500, benchmarked: true, status: "within_benchmark" },
    { item_name: "Nursing", charged: 800, cghs_benchmark: 0, benchmarked: true, status: "bundled" },
    { item_name: "Files", charged: 500, cghs_benchmark: null, benchmarked: false, status: "not_benchmarked" },
  ],
  bill_checks: {
    findings: [
      { kind: "total_differs", lines: [], lines_total: 82, stated_total: 85, difference: 3 },
      { kind: "beside_package", lines: [{ item_name: "OT", charged: 9 }], lines_total: 9, package: { item_name: "Surgery Package", charged: 65 } },
      { kind: "repeated_line", lines: [{ item_name: "CBC", charged: 5 }, { item_name: "CBC", charged: 5 }], lines_total: 10 },
    ],
    not_checked: [],
  } as unknown as BillChecks,
  packages: [{ operations: [{ item_name: "Knee" }, { item_name: "Hip" }], billed: 63, reference: 35, difference: 28, days_covered: 7, groups: [] }] as unknown as PackageView[],
};
const q = (about: BillQuestion["about"], index: number, more: Partial<BillQuestion> = {}): BillQuestion =>
  ({ id: `${about}:${index}`, about, index, amount: 7, suggested: true, ...more });

describe("the points for the letter to the hospital", () => {
  it("names each point and fills in its figures", () => {
    const line = describePoint(q("line", 0), audit, money);
    assert.deepStrictEqual([line.kind, line.title, line.values.charged, line.values.reference, line.values.amount], ["overcharged", "MRI", "Rs 12000", "Rs 2750", "Rs 7"]);
    assert.deepStrictEqual([describePoint(q("line", 3), audit, money).kind, describePoint(q("line", 1), audit, money).kind], ["bundled", "not_benchmarked"]);
    const pack = describePoint(q("package", 0), audit, money);
    assert.deepStrictEqual([pack.kind, pack.title, pack.values.difference], ["package", "Knee, Hip", "Rs 28"]);
  });

  it("names a finding after the line or the package it is about, and leaves the total without a name", () => {
    const [total, beside, repeated] = [0, 1, 2].map((n) => describePoint(q("finding", n), audit, money));
    assert.deepStrictEqual([total.kind, total.title, total.values.stated], ["total_differs", "", "Rs 85"]);
    assert.deepStrictEqual([beside.kind, beside.title, beside.lines.length], ["beside_package", "Surgery Package", 1]);
    assert.deepStrictEqual([repeated.title, repeated.values.count, repeated.lines], ["CBC", 2, []]);
  });

  it("ticks the suggested points until the person says otherwise", () => {
    const questions = [q("line", 0), q("line", 1, { suggested: false }), q("line", 3)];
    assert.deepStrictEqual(tickedIds(questions, {}), ["line:0", "line:3"]);
    assert.deepStrictEqual(tickedIds(questions, { "line:0": false, "line:1": true, "line:gone": true }), ["line:1", "line:3"]);
    assert.deepStrictEqual(tickedIds(undefined, {}), []);
    assert.strictEqual(isTicked(questions[1], {}), false);
  });
});

describe("the lines of the bill in three groups", () => {
  it("puts every line in one group, the biggest charge first, and never calls an uncompared line fine", () => {
    const { above, within, notCompared } = groupLines(audit.audit_items);
    assert.deepStrictEqual([above, within, notCompared].map((g) => g.map((l) => l.item_name)), [["MRI", "Nursing"], ["Ward"], ["Files", "Sundries"]]);
  });

  it("treats a line with no reference as not compared, whatever its status says", () => {
    const odd = { item_name: "x", charged: 1, cghs_benchmark: null, benchmarked: true, status: "within_benchmark" };
    assert.deepStrictEqual(groupLines([odd]).notCompared, [odd]);
  });
});
