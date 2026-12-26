import { describe, it } from "node:test";
import assert from "node:assert";
import { packageResult, packageValues, type PackageView } from "../src/packages";

const view = { operations: [], groups: [], billed: 63000, reference: 20900, difference: 42100, days_covered: 7 } as unknown as PackageView;

describe("an operation and what was billed beside it", () => {
  it("says which sentence fits", () => {
    assert.strictEqual(packageResult(view), "above");
    assert.strictEqual(packageResult({ ...view, difference: 0 }), "within");
    assert.strictEqual(packageResult({ ...view, reference: null, difference: null, no_comparison: "longer_stay" }), "longer_stay");
  });

  it("fills in the figures", () => {
    const values = packageValues({ ...view, days_stayed: 9 }, (n) => `Rs ${n}`);
    assert.deepStrictEqual(values, { billed: "Rs 63000", reference: "Rs 20900", difference: "Rs 42100", days: 7, stayed: 9 });
  });
});
