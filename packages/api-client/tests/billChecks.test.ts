import { describe, it } from "node:test";
import assert from "node:assert";
import { findingValues, uncheckedParts, type BillChecks, type BillFinding } from "../src/billChecks";

const line = { line_id: "L1", item_name: "CBC", charged: 500 };
const money = (n: number) => `Rs ${n}`;

describe("questions about a bill that need no rate", () => {
  it("fills in the figures of a repeated line", () => {
    const values = findingValues({ kind: "repeated_line", lines: [line, line], lines_total: 1000 } as BillFinding, money);
    assert.deepStrictEqual([values.item, values.count, values.each, values.total], ["CBC", 2, "Rs 500", "Rs 1000"]);
  });

  it("fills in the total, the days and the package", () => {
    const total = findingValues({ kind: "total_differs", lines: [], lines_total: 82, stated_total: 85, difference: 3 } as unknown as BillFinding, money);
    assert.deepStrictEqual([total.total, total.stated, total.difference], ["Rs 82", "Rs 85", "Rs 3"]);
    const days = findingValues(
      { kind: "more_days_than_stay", lines: [line], lines_total: 500, days_billed: 5, days_possible: 4, admission: "2026-09-03", discharge: "2026-09-06" } as BillFinding,
      money,
    );
    assert.deepStrictEqual([days.billed, days.possible, days.admission, days.discharge], [5, 4, "03/09/2026", "06/09/2026"]);
    const pack = findingValues({ kind: "beside_package", lines: [line], lines_total: 500, package: { item_name: "Surgery Package", charged: 9 } } as BillFinding, money);
    assert.strictEqual(pack.package, "Surgery Package");
  });

  it("names each part that was not checked once, whatever the number of documents", () => {
    const checks = { findings: [], not_checked: [{ check: "days", reason: "no_dates" }, { check: "total", reason: "no_total" }, { check: "total", reason: "not_read" }] } as BillChecks;
    assert.deepStrictEqual(uncheckedParts(checks), ["total", "days"]);
    assert.deepStrictEqual(uncheckedParts(undefined), []);
  });
});
