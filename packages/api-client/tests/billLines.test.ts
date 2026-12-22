import { describe, it } from "node:test";
import assert from "node:assert";
import { NONE_FITS, billLinePaths, linesToChoose, linesToCount, readCount, type CghsRow } from "../src/billLines";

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

describe("bill lines that need a count", () => {
  const count = { unit: "eye", most: 2, answer: null };

  it("lists only lines that still wait for a number", () => {
    const open = { count };
    assert.deepStrictEqual(linesToCount([open, { count: { ...count, answer: 1 } }, { count: null }, {}]), [open]);
  });

  it("accepts whole numbers up to the most possible and nothing else", () => {
    assert.strictEqual(readCount(" 2 ", 2), 2);
    assert.strictEqual(readCount("012", 999), 12);
    for (const bad of ["", " ", "0", "3", "-1", "1.5", "1e1", "two"]) assert.strictEqual(readCount(bad, 2), null, bad);
  });

  it("reads Devanagari digits, which Hindi and Marathi keyboards type", () => {
    assert.strictEqual(readCount("१२", 999), 12);
  });

  it("encodes both ids in the path", () => {
    assert.strictEqual(billLinePaths.count("A/1", "e?2"), "/api/v1/billnyay/cases/A%2F1/lines/e%3F2/count");
  });
});
