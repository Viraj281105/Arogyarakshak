import assert from "node:assert/strict";
import test from "node:test";
import type { ClaimFact, FactKey } from "../src/claimFacts";
import { NO_ANSWERS, REJECTION_TYPES, answerChanges, answersFromFacts, answersFromFields, changeAnswer, limitIsUnusable, questionsFor, rejectionFields } from "../src/rejectionTypes";

const fact = (key: FactKey, value: string): ClaimFact => ({ key, value, source: "typed", quote: null, confirmed_at: "2026-11-01T12:00:00Z", earlier: [] });
const NOTHING = {
  waiting_period_kind: null, treatment_after_accident: null, condition_declared: null, missing_papers_from_hospital: null,
  policy_limit_kind: null, policy_limit_value: null, limit_is_only_reason: null, repayment_claim_sent: null,
};
const COPAY = { ...NO_ANSWERS, limitKind: "CO_PAYMENT", limitValue: "10", limitOnly: "yes" };

test("each type asks only what its rules use, and the second question depends on the first", () => {
  assert.deepEqual(questionsFor("WAITING_PERIOD", NO_ANSWERS), ["waitingKind"]);
  assert.deepEqual(questionsFor("WAITING_PERIOD", { ...NO_ANSWERS, waitingKind: "INITIAL" }), ["waitingKind", "accident"]);
  assert.deepEqual(questionsFor("WAITING_PERIOD", { ...NO_ANSWERS, waitingKind: "SPECIFIC_DISEASE" }), ["waitingKind", "accident"]);
  assert.deepEqual(questionsFor("WAITING_PERIOD", { ...NO_ANSWERS, waitingKind: "PRE_EXISTING" }), ["waitingKind", "declared"]);
  assert.deepEqual(questionsFor("MISSING_DOCUMENTS", NO_ANSWERS), ["hospitalPapers"]);
  assert.deepEqual(questionsFor("SUB_LIMIT_OR_COPAY", NO_ANSWERS), ["limitKind"]);
  assert.deepEqual(questionsFor("SUB_LIMIT_OR_COPAY", COPAY), ["limitKind", "limitValue", "limitOnly"]);
  assert.deepEqual(questionsFor("CASHLESS_REFUSED", NO_ANSWERS), ["repaymentSent"]);
  const asks = ["WAITING_PERIOD", "MISSING_DOCUMENTS", "SUB_LIMIT_OR_COPAY", "CASHLESS_REFUSED"];
  for (const type of REJECTION_TYPES.filter((t) => !asks.includes(t))) assert.deepEqual(questionsFor(type, NO_ANSWERS), []);
});

test("an answer is sent only while its question is on the screen, and an unknown one as null", () => {
  const all = { ...COPAY, waitingKind: "PRE_EXISTING", accident: "yes", declared: "no", hospitalPapers: "yes", repaymentSent: "no" };
  assert.deepEqual(rejectionFields("WAITING_PERIOD", all), { ...NOTHING, waiting_period_kind: "PRE_EXISTING", condition_declared: false });
  assert.deepEqual(rejectionFields("MISSING_DOCUMENTS", all), { ...NOTHING, missing_papers_from_hospital: true });
  assert.deepEqual(rejectionFields("SUB_LIMIT_OR_COPAY", all), { ...NOTHING, policy_limit_kind: "CO_PAYMENT", policy_limit_value: 10, limit_is_only_reason: true });
  assert.deepEqual(rejectionFields("CASHLESS_REFUSED", all), { ...NOTHING, repayment_claim_sent: false });
  assert.deepEqual(rejectionFields("ROOM_RENT_CAPPING", all), NOTHING);
  assert.deepEqual(rejectionFields("WAITING_PERIOD", NO_ANSWERS), NOTHING);
});

test("a limit is sent only when it can be a real one", () => {
  const value = (limitKind: string, limitValue: string) => rejectionFields("SUB_LIMIT_OR_COPAY", { ...COPAY, limitKind, limitValue }).policy_limit_value;
  assert.equal(value("SUB_LIMIT", "40,000"), 40000);
  assert.equal(value("SUB_LIMIT", " 1,50,000.50 "), 150000.5);
  assert.equal(value("CO_PAYMENT", "12.5"), 12.5);
  for (const [kind, typed] of [["CO_PAYMENT", "40000"], ["CO_PAYMENT", "0"], ["SUB_LIMIT", "0"], ["SUB_LIMIT", "forty"], ["SUB_LIMIT", "-5"], ["SUB_LIMIT", "1e9"]]) {
    assert.equal(value(kind, typed), null, typed);
    assert.equal(limitIsUnusable({ ...COPAY, limitKind: kind, limitValue: typed }), true, typed);
  }
  assert.equal(limitIsUnusable(COPAY), false);
  assert.equal(limitIsUnusable({ ...COPAY, limitValue: "unknown" }), false);
});

test("a new kind of limit forgets the number, because rupees are not percent", () => {
  assert.deepEqual(changeAnswer(COPAY, "limitKind", "SUB_LIMIT"), { ...COPAY, limitKind: "SUB_LIMIT", limitValue: "unknown" });
  assert.deepEqual(changeAnswer(COPAY, "limitKind", "CO_PAYMENT"), COPAY);
  assert.deepEqual(changeAnswer(COPAY, "limitValue", ""), { ...COPAY, limitValue: "unknown" });
  assert.deepEqual(changeAnswer(COPAY, "limitOnly", "no"), { ...COPAY, limitOnly: "no" });
});

test("a limit survives being sent, saved and read back", () => {
  assert.deepEqual(answersFromFields(rejectionFields("SUB_LIMIT_OR_COPAY", COPAY)), COPAY);
  const { save } = answerChanges([], "SUB_LIMIT_OR_COPAY", { ...COPAY, limitKind: "SUB_LIMIT", limitValue: "40,000" });
  assert.deepEqual(save.map((s) => [s.key, s.value]), [["policy_limit_kind", "SUB_LIMIT"], ["policy_limit_value", "40000"], ["limit_is_only_reason", "YES"]]);
  assert.deepEqual(answersFromFacts(save.map((s) => fact(s.key, s.value))), { ...COPAY, limitKind: "SUB_LIMIT", limitValue: "40000" });
  const old = [fact("policy_limit_value", "40000")];
  assert.deepEqual(answerChanges(old, "SUB_LIMIT_OR_COPAY", { ...COPAY, limitValue: "unknown" }).remove, ["policy_limit_value"]);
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
