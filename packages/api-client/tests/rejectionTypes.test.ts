import assert from "node:assert/strict";
import test from "node:test";
import type { ClaimFact, FactKey } from "../src/claimFacts";
import { NO_ANSWERS, REJECTION_TYPES, answerChanges, answersFromFacts, answersFromFields, questionsFor, rejectionFields } from "../src/rejectionTypes";

const fact = (key: FactKey, value: string): ClaimFact => ({ key, value, source: "typed", quote: null, confirmed_at: "2026-11-01T12:00:00Z", earlier: [] });
const NOTHING = { waiting_period_kind: null, treatment_after_accident: null, condition_declared: null, missing_papers_from_hospital: null };

test("each type asks only what its rules use, and the second question depends on the first", () => {
  assert.deepEqual(questionsFor("WAITING_PERIOD", NO_ANSWERS), ["waitingKind"]);
  assert.deepEqual(questionsFor("WAITING_PERIOD", { ...NO_ANSWERS, waitingKind: "INITIAL" }), ["waitingKind", "accident"]);
  assert.deepEqual(questionsFor("WAITING_PERIOD", { ...NO_ANSWERS, waitingKind: "SPECIFIC_DISEASE" }), ["waitingKind", "accident"]);
  assert.deepEqual(questionsFor("WAITING_PERIOD", { ...NO_ANSWERS, waitingKind: "PRE_EXISTING" }), ["waitingKind", "declared"]);
  assert.deepEqual(questionsFor("MISSING_DOCUMENTS", NO_ANSWERS), ["hospitalPapers"]);
  for (const type of REJECTION_TYPES.filter((t) => t !== "WAITING_PERIOD" && t !== "MISSING_DOCUMENTS")) assert.deepEqual(questionsFor(type, NO_ANSWERS), []);
});

test("an answer is sent only while its question is on the screen, and an unknown one as null", () => {
  const all = { waitingKind: "PRE_EXISTING", accident: "yes", declared: "no", hospitalPapers: "yes" };
  assert.deepEqual(rejectionFields("WAITING_PERIOD", all), { ...NOTHING, waiting_period_kind: "PRE_EXISTING", condition_declared: false });
  assert.deepEqual(rejectionFields("MISSING_DOCUMENTS", all), { ...NOTHING, missing_papers_from_hospital: true });
  assert.deepEqual(rejectionFields("ROOM_RENT_CAPPING", all), NOTHING);
  assert.deepEqual(rejectionFields("WAITING_PERIOD", NO_ANSWERS), NOTHING);
});

test("the follow-up form starts from the answers that were sent", () => {
  const answers = { ...NO_ANSWERS, waitingKind: "PRE_EXISTING", declared: "no" };
  assert.deepEqual(answersFromFields(rejectionFields("WAITING_PERIOD", answers)), answers);
  assert.deepEqual(answersFromFields({}), NO_ANSWERS);
});

test("answers survive being saved and read back", () => {
  const answers = { ...NO_ANSWERS, waitingKind: "INITIAL", accident: "no" };
  const { save, remove } = answerChanges([], "WAITING_PERIOD", answers);
  assert.deepEqual(save, [
    { key: "waiting_period_kind", value: "INITIAL", source: "typed" },
    { key: "treatment_after_accident", value: "NO", source: "typed" },
  ]);
  assert.deepEqual(remove, []);
  assert.deepEqual(answersFromFacts(save.map((s) => fact(s.key, s.value))), answers);
  assert.deepEqual(answersFromFacts([]), NO_ANSWERS);
});

test("a saved answer is removed only when the person takes it back", () => {
  const saved = [fact("waiting_period_kind", "INITIAL"), fact("treatment_after_accident", "YES"), fact("diagnosis", "x")];
  assert.deepEqual(answerChanges(saved, "WAITING_PERIOD", { ...NO_ANSWERS, waitingKind: "INITIAL" }).remove, ["treatment_after_accident"]);
  // The insurer gave another reason: a later follow-up letter still needs what the first letter rested on.
  assert.deepEqual(answerChanges(saved, "MISSING_DOCUMENTS", { ...answersFromFacts(saved), hospitalPapers: "yes" }), {
    save: [{ key: "missing_papers_from_hospital", value: "YES", source: "typed" }],
    remove: [],
  });
});
