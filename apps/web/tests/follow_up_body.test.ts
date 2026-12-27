import test from "node:test";
import assert from "node:assert/strict";
import { buildFollowUpBody, initialEdits, type AnalyzedFacts } from "../app/components/modules/bimanyay/followUp";

const FACTS: AnalyzedFacts = {
  policy_number: "P-1", insurer_name: "Ins", policy_age_years: 6, claimed_amount: 100000, denied_or_deducted_amount: 60000,
  denial_category: "PED_NON_DISCLOSURE", denial_reason_raw: "Not disclosed.", diagnosis: "d", fraud_alleged: false,
  policy_clause_cited: true, claim_number: "CLM-1", insurer_letter_date: "2026-11-04",
  waiting_period_kind: null, treatment_after_accident: null, condition_declared: null, missing_papers_from_hospital: null,
  policy_limit_kind: null, policy_limit_value: null, limit_is_only_reason: null, repayment_claim_sent: null,
  paid_amount: 40000, policy_clause_text: "Clause 4.2",
};

test("a new reason brings the answers of its own type and leaves the old type's behind", () => {
  const first: AnalyzedFacts = { ...FACTS, denial_category: "WAITING_PERIOD", waiting_period_kind: "INITIAL", treatment_after_accident: true };
  const start = initialEdits(first);
  assert.equal(buildFollowUpBody(first, start).now.treatment_after_accident, true);
  const now = buildFollowUpBody(first, { ...start, category: "MISSING_DOCUMENTS", rejection: { ...start.rejection, hospitalPapers: "yes" } }).now;
  assert.equal(now.missing_papers_from_hospital, true);
  assert.equal(now.waiting_period_kind, null);
  assert.equal(now.treatment_after_accident, null);
});

test("untouched edits send the same facts as the first time, so nothing is reported as changed", () => {
  const body = buildFollowUpBody(FACTS, initialEdits(FACTS));
  assert.deepEqual({ ...body.now, insurer_letter_date: FACTS.insurer_letter_date }, FACTS);
  assert.equal(body.earlier, FACTS);
  assert.equal(body.reply_kind, "REJECTED_AGAIN");
  assert.equal(body.reply_date, null);
});

test("edits change only `now`; `earlier` stays exactly what the first appeal used", () => {
  const e = { ...initialEdits(FACTS), reason: "Fraud.", denied: "20000", fraud: "yes", clause: "no", replyKind: "PART_PAID" as const, replyDate: "2026-12-10", letterDate: "2026-12-09" };
  const body = buildFollowUpBody(FACTS, e);
  assert.equal(body.now.denial_reason_raw, "Fraud.");
  assert.equal(body.now.denied_or_deducted_amount, 20000);
  assert.equal(body.now.fraud_alleged, true);
  assert.equal(body.now.policy_clause_cited, false);
  assert.equal(body.now.insurer_letter_date, "2026-12-09");
  assert.equal(body.earlier.denied_or_deducted_amount, 60000);
  assert.equal(body.earlier.fraud_alleged, false);
  assert.equal(body.reply_date, "2026-12-10");
});

test("'not sure' is sent as null, blank dates as null, and an unreadable amount keeps the earlier one", () => {
  const e = { ...initialEdits(FACTS), fraud: "unknown", clause: "unknown", denied: "abc", replyDate: "  ", firstAppealDate: "" };
  const body = buildFollowUpBody(FACTS, e);
  assert.equal(body.now.fraud_alleged, null);
  assert.equal(body.now.policy_clause_cited, null);
  assert.equal(body.now.denied_or_deducted_amount, 60000);
  assert.equal(body.reply_date, null);
  assert.equal(body.first_appeal_date, null);
});

test("the starting form reflects the first facts, with no invented dates", () => {
  const e = initialEdits({ ...FACTS, fraud_alleged: null, claim_number: null });
  assert.equal(e.fraud, "unknown");
  assert.equal(e.claimNumber, "");
  assert.equal(e.replyDate, "");
  assert.equal(e.firstAppealDate, "");
});

test("the paid amount and the clause belong to the letter they were confirmed on (ADR-059)", () => {
  const start = initialEdits(FACTS);
  const same = buildFollowUpBody(FACTS, start).now;
  assert.deepEqual([same.paid_amount, same.policy_clause_text], [40000, "Clause 4.2"]);
  assert.equal(buildFollowUpBody(FACTS, { ...start, denied: "20000" }).now.paid_amount, null);
  assert.equal(buildFollowUpBody(FACTS, { ...start, reason: "Fraud." }).now.policy_clause_text, null);
  assert.equal(buildFollowUpBody(FACTS, { ...start, clause: "no" }).now.policy_clause_text, null);
  assert.equal(buildFollowUpBody(FACTS, { ...start, denied: "20000", reason: "Fraud." }).earlier, FACTS);
});
