import test from "node:test";
import assert from "node:assert/strict";
import { buildFollowUpBody, initialEdits, type AnalyzedFacts } from "../app/components/modules/bimanyay/followUp";

const FACTS: AnalyzedFacts = {
  policy_number: "P-1", insurer_name: "Ins", policy_age_years: 6, claimed_amount: 100000, denied_or_deducted_amount: 60000,
  denial_category: "PED_NON_DISCLOSURE", denial_reason_raw: "Not disclosed.", diagnosis: "d", fraud_alleged: false,
  policy_clause_cited: true, claim_number: "CLM-1", insurer_letter_date: "2026-11-04",
};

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
