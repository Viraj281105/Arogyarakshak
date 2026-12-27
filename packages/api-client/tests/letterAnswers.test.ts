import assert from "node:assert/strict";
import test from "node:test";
import { acceptedAnswers, answerRows, answersPending, decide, fillAnswers, limitInWords, shownAnswers, type LetterAnswers } from "../src/letterAnswers";
import { NO_ANSWERS } from "../src/rejectionTypes";

const no = { state: "not_found", value: null, quote: null, candidates: [], source: "rules" } as const;
const yes = (value: string) => ({ state: "found", value, quote: `The letter says ${value}.`, candidates: [], source: "rules" }) as const;
const read = (over: Partial<LetterAnswers> = {}): LetterAnswers => ({
  waiting_period_kind: no, policy_limit_kind: no, policy_limit_value: no, missing_papers_from_hospital: no, fraud_alleged: no, ...over,
});
const EVERYTHING = read({
  waiting_period_kind: yes("INITIAL"), policy_limit_kind: yes("SUB_LIMIT"), policy_limit_value: yes("40000"),
  missing_papers_from_hospital: yes("YES"), fraud_alleged: yes("YES"),
});
const TYPES = [null, "WAITING_PERIOD", "SUB_LIMIT_OR_COPAY", "MISSING_DOCUMENTS", "PED_NON_DISCLOSURE", "OTHER"];
const keys = (rows: { key: string }[]) => rows.map((r) => r.key);

test("a proposed answer is never used before the person decides, whatever the type", () => {
  for (const type of TYPES) assert.deepEqual(acceptedAnswers(answerRows(EVERYTHING), type), { answers: {}, facts: [] });
});

test("an answer the person says is wrong is not used either", () => {
  const rows = answerRows(EVERYTHING).map((r) => decide(r, false));
  for (const type of TYPES) {
    assert.deepEqual(acceptedAnswers(rows, type), { answers: {}, facts: [] });
    assert.equal(answersPending(rows, type), 0);
  }
});

test("only the answers the agreed type asks for are shown; an allegation of fraud always is", () => {
  const rows = answerRows(EVERYTHING);
  assert.deepEqual(keys(shownAnswers(rows, null)), ["fraud_alleged"]);
  assert.deepEqual(keys(shownAnswers(rows, "WAITING_PERIOD")), ["waiting_period_kind", "fraud_alleged"]);
  assert.deepEqual(keys(shownAnswers(rows, "MISSING_DOCUMENTS")), ["missing_papers_from_hospital", "fraud_alleged"]);
  assert.equal(answersPending(rows, "WAITING_PERIOD"), 2);
});

test("the size of the limit is asked only once its kind is agreed", () => {
  let rows = answerRows(read({ policy_limit_kind: yes("CO_PAYMENT"), policy_limit_value: yes("10") }));
  assert.deepEqual(keys(shownAnswers(rows, "SUB_LIMIT_OR_COPAY")), ["policy_limit_kind"]);
  rows = rows.map((r) => decide(r, true));
  assert.deepEqual(keys(shownAnswers(rows, "SUB_LIMIT_OR_COPAY")), ["policy_limit_kind", "policy_limit_value"]);
  assert.deepEqual(acceptedAnswers(rows, "SUB_LIMIT_OR_COPAY").answers, { limitKind: "CO_PAYMENT", limitValue: "10" });
  rows = rows.map((r) => (r.key === "policy_limit_kind" ? decide(r, false) : r));
  assert.deepEqual(acceptedAnswers(rows, "SUB_LIMIT_OR_COPAY").answers, {}, "a size without its kind says nothing");
});

test("an accepted answer fills the form and is kept with the case as the letter's; fraud is not kept", () => {
  const rows = answerRows(EVERYTHING).map((r) => decide(r, true));
  assert.deepEqual(acceptedAnswers(rows, "MISSING_DOCUMENTS"), {
    answers: { hospitalPapers: "yes" }, fraudAlleged: "yes",
    facts: [{ key: "missing_papers_from_hospital", value: "YES", source: "insurer_letter" }],
  });
});

test("an answer agreed for one type is not used after the type changes", () => {
  const rows = answerRows(EVERYTHING).map((r) => decide(r, true));
  assert.deepEqual(acceptedAnswers(rows, "OTHER").answers, {});
});

test("filling the form keeps other answers, and a new kind of limit forgets the old number", () => {
  const before = { ...NO_ANSWERS, accident: "yes", limitKind: "CO_PAYMENT", limitValue: "10" };
  assert.deepEqual(fillAnswers(before, { waitingKind: "INITIAL" }), { ...before, waitingKind: "INITIAL" });
  assert.deepEqual(fillAnswers(before, { limitKind: "SUB_LIMIT" }), { ...before, limitKind: "SUB_LIMIT", limitValue: "unknown" });
  assert.deepEqual(fillAnswers(before, { limitValue: "40000", limitKind: "SUB_LIMIT" }), { ...before, limitKind: "SUB_LIMIT", limitValue: "40000" });
  assert.deepEqual(fillAnswers(before, {}), before);
});

test("the size of a limit is written as percent or rupees, as its kind says", () => {
  assert.equal(limitInWords(answerRows(read({ policy_limit_kind: yes("CO_PAYMENT") })), "10"), "10%");
  assert.equal(limitInWords(answerRows(read({ policy_limit_kind: yes("SUB_LIMIT") })), "140000"), "₹1,40,000");
});

test("a server that sends no answers changes nothing", () => {
  assert.deepEqual(answerRows(undefined), []);
});
