import assert from "node:assert";
import { describe, it } from "node:test";
import { letterPath, lettersReducer, NO_LETTERS, type LettersAction } from "../src/billLetters";

type Letter = { letter_kind?: "insurer_denial_appeal" | "hospital_bill_query"; text: string };
const appeal: Letter = { letter_kind: "insurer_denial_appeal", text: "appeal" };
const hospital: Letter = { letter_kind: "hospital_bill_query", text: "hospital" };
const run = (...actions: LettersAction<Letter>[]) => actions.reduce(lettersReducer<Letter>, NO_LETTERS);
const written = (letter: Letter, audits = 0): LettersAction<Letter> => ({ type: "written", letter, audits });

describe("the two letters of a case", () => {
  it("keeps both, whichever is written first", () => {
    for (const order of [[appeal, hospital], [hospital, appeal]]) {
      const state = run(...order.map((l) => written(l)));
      assert.deepStrictEqual([state.appeal, state.hospital], [appeal, hospital]);
    }
  });

  it("reads a letter without a kind as an appeal, as older servers sent it", () => {
    assert.strictEqual(run(written({ text: "old" })).appeal?.text, "old");
  });

  it("drops only the letter to the hospital when the audit or a tick changes, and says why", () => {
    for (const why of ["audit", "points"] as const) {
      const state = run(written(appeal), written(hospital), { type: why });
      assert.deepStrictEqual([state.appeal, state.hospital, state.outdated], [appeal, null, why]);
    }
  });

  it("says nothing when there was no letter to the hospital", () => {
    assert.strictEqual(run(written(appeal), { type: "audit" }, { type: "points" }).outdated, null);
  });

  it("does not show a letter to the hospital whose audit changed while it was written", () => {
    const state = run({ type: "write", hospital: true }, { type: "audit" }, written(hospital, 0));
    assert.deepStrictEqual([state.hospital, state.outdated], [null, "audit"]);
    assert.strictEqual(run({ type: "audit" }, written(appeal, 0)).appeal, appeal, "an appeal does not come from the audit");
  });

  it("clears the notice and the old letter to the hospital when a new one is asked for, but keeps the appeal", () => {
    const again = run(written(appeal), written(hospital), { type: "points" }, written(hospital), { type: "write", hospital: true });
    assert.deepStrictEqual([again.appeal, again.hospital, again.outdated], [appeal, null, null]);
    assert.strictEqual(run(written(hospital), { type: "write", hospital: false }).hospital, hospital);
  });

  it("keeps saying that the letter to the hospital is out of date until that letter is written again", () => {
    const drafted = run(written(hospital), { type: "points" }, { type: "write", hospital: false }, written(appeal));
    assert.strictEqual(drafted.outdated, "points", "an appeal does not replace it");
    assert.strictEqual(lettersReducer<Letter>(drafted, written(hospital)).outdated, null);
  });

  it("forgets both for another case", () => {
    const state = run(written(appeal), written(hospital), { type: "reset" });
    assert.deepStrictEqual([state.appeal, state.hospital, state.outdated], [null, null, null]);
  });

  it("asks for the PDF of one kind", () => {
    assert.strictEqual(letterPath("a/b", "pdf", "hospital_bill_query"), "/api/v1/billnyay/cases/a%2Fb/appeal/pdf?letter_kind=hospital_bill_query");
  });
});
