import assert from "node:assert/strict";
import test from "node:test";
import { afterAnswer, afterSkip, answerForm, answerProblem, askSkippedAgain, currentQuestion, NOTHING_ASKED, questionInput, stillUnsure, type AskedFacts, type QuestionKey } from "../src/openQuestions";
import { NO_ANSWERS, rejectionFields } from "../src/rejectionTypes";

const ALL: QuestionKey[] = [
  "denial_category", "insurer_letter_date", "policy_age_years", "waiting_period_kind", "treatment_after_accident", "condition_declared",
  "missing_papers_from_hospital", "policy_limit_kind", "policy_limit_value", "limit_is_only_reason", "repayment_claim_sent",
  "fraud_alleged", "policy_clause_cited",
];
const open = (...keys: QuestionKey[]) => keys.map((key) => ({ key, types: [] }));
const FORM: AskedFacts = { denialCategory: "WAITING_PERIOD", replyDate: "", policyAgeYears: "2", fraudAlleged: "unknown", clauseCited: "unknown", rejection: NO_ANSWERS };

test("one question at a time, in the server's order", () => {
  const questions = open("insurer_letter_date", "fraud_alleged");
  assert.equal(currentQuestion(questions, NOTHING_ASKED)?.key, "insurer_letter_date");
  assert.equal(currentQuestion(questions, afterSkip(NOTHING_ASKED, "insurer_letter_date"))?.key, "fraud_alleged");
  assert.equal(currentQuestion([], NOTHING_ASKED), null);
  assert.equal(currentQuestion(undefined, NOTHING_ASKED), null, "an older server sends no questions");
});

test("a question is never asked twice in a row, whatever the server says", () => {
  for (const key of ALL) {
    assert.equal(currentQuestion(open(key), afterAnswer(NOTHING_ASKED, FORM, key, "x")), null, key);
    assert.equal(currentQuestion(open(key), afterSkip(NOTHING_ASKED, key)), null, key);
  }
});

test("the person can go back to what they were not sure about", () => {
  const asked = afterSkip(afterAnswer(NOTHING_ASKED, FORM, "insurer_letter_date", "2026-11-04"), "fraud_alleged");
  assert.deepEqual(asked.skipped, ["fraud_alleged"]);
  assert.equal(currentQuestion(open("insurer_letter_date", "fraud_alleged"), askSkippedAgain(asked))?.key, "fraud_alleged");
});

test("a skipped fact that can still change the result is not forgotten", () => {
  const asked = afterSkip(afterSkip(NOTHING_ASKED, "fraud_alleged"), "policy_clause_cited");
  assert.equal(stillUnsure(open("fraud_alleged"), asked), true);
  assert.equal(stillUnsure(open("insurer_letter_date"), asked), false, "the skipped ones no longer matter");
  assert.equal(stillUnsure(undefined, asked), false);
});

test("another type of rejection starts the questions afresh; keeping the type does not", () => {
  const asked = afterSkip(NOTHING_ASKED, "policy_clause_cited");
  assert.deepEqual(afterAnswer(asked, FORM, "denial_category", "MISSING_DOCUMENTS"), { answered: ["denial_category"], skipped: [] });
  assert.deepEqual(afterAnswer(asked, FORM, "denial_category", "WAITING_PERIOD"), { answered: ["denial_category"], skipped: ["policy_clause_cited"] });
});

test("an answer fills only its own field of the form", () => {
  assert.deepEqual(answerForm(FORM, "insurer_letter_date", " 2026-11-04 "), { ...FORM, replyDate: "2026-11-04" });
  assert.deepEqual(answerForm(FORM, "policy_age_years", "4"), { ...FORM, policyAgeYears: "4" });
  assert.deepEqual(answerForm(FORM, "denial_category", "OTHER"), { ...FORM, denialCategory: "OTHER" });
  assert.deepEqual(answerForm(FORM, "fraud_alleged", "no"), { ...FORM, fraudAlleged: "no" });
  assert.deepEqual(answerForm(FORM, "policy_clause_cited", "no"), { ...FORM, clauseCited: "no" });
});

test("every question about the type of rejection reaches the request", () => {
  const cases: [QuestionKey, string, string, Partial<typeof NO_ANSWERS>, unknown][] = [
    ["waiting_period_kind", "INITIAL", "WAITING_PERIOD", {}, "INITIAL"],
    ["treatment_after_accident", "yes", "WAITING_PERIOD", { waitingKind: "INITIAL" }, true],
    ["condition_declared", "no", "WAITING_PERIOD", { waitingKind: "PRE_EXISTING" }, false],
    ["missing_papers_from_hospital", "yes", "MISSING_DOCUMENTS", {}, true],
    ["policy_limit_kind", "SUB_LIMIT", "SUB_LIMIT_OR_COPAY", {}, "SUB_LIMIT"],
    ["policy_limit_value", "40,000", "SUB_LIMIT_OR_COPAY", { limitKind: "SUB_LIMIT" }, 40000],
    ["limit_is_only_reason", "yes", "SUB_LIMIT_OR_COPAY", { limitKind: "SUB_LIMIT" }, true],
    ["repayment_claim_sent", "no", "CASHLESS_REFUSED", {}, false],
  ];
  for (const [key, value, type, known, sent] of cases) {
    const form = answerForm({ ...FORM, denialCategory: type, rejection: { ...NO_ANSWERS, ...known } }, key, value);
    assert.equal(rejectionFields(type, form.rejection)[key as keyof ReturnType<typeof rejectionFields>], sent, key);
  }
});

test("every question has a way to answer it", () => {
  assert.equal(questionInput("insurer_letter_date"), "date");
  assert.equal(questionInput("policy_age_years"), "number");
  assert.equal(questionInput("policy_limit_value"), "number");
  for (const key of ALL.filter((k) => !["insurer_letter_date", "policy_age_years", "policy_limit_value"].includes(k))) assert.equal(questionInput(key), "choice", key);
});

test("an answer that cannot be right is not used", () => {
  const today = "2026-12-27";
  const bad = (key: QuestionKey, value: string, form = FORM) => answerProblem(form, key, value, today);
  for (const value of ["", "  ", "2026-02-30", "04/11/2026", "2026-12-28"]) assert.equal(bad("insurer_letter_date", value), "DATE", value);
  assert.equal(bad("insurer_letter_date", today), null);
  for (const value of ["", "0", "-1", "101", "two", "1,5"]) assert.equal(bad("policy_age_years", value), "YEARS", value);
  for (const value of ["0.5", "100", " 4 "]) assert.equal(bad("policy_age_years", value), null, value);
  const copay = { ...FORM, rejection: { ...NO_ANSWERS, limitKind: "CO_PAYMENT" } };
  for (const value of ["", "0", "101", "ten"]) assert.equal(bad("policy_limit_value", value, copay), "LIMIT", value);
  assert.equal(bad("policy_limit_value", "10", copay), null);
  assert.equal(bad("fraud_alleged", "no"), null);
});
