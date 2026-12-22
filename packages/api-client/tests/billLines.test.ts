import { describe, it } from "node:test";
import assert from "node:assert";
import { NONE_FITS, billLinePaths, linesToChoose, type CghsRow } from "../src/billLines";

const row: CghsRow = { code: "RI089", name: "MRI brain", rate: 2750, unit: "per service" };

describe("bill lines that need a choice", () => {
  it("counts only lines with rows to choose from and no answer", () => {
    const open = { candidates: [row], choice: null };
    assert.deepStrictEqual(
      linesToChoose([open, { candidates: [row], choice: NONE_FITS }, { candidates: [row], choice: "RI089" }, { candidates: [], choice: null }, {}]),
      [open],
    );
  });

  it("encodes both ids in the path", () => {
    assert.strictEqual(billLinePaths.cghsRow("A/1", "e?2"), "/api/v1/billnyay/cases/A%2F1/lines/e%3F2/cghs-row");
  });
});
