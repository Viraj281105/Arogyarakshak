import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { disputeBody, disputeGap, paperNames, printableHearing, sameAnswers, startForm, type DisputeForm } from "../app/components/modules/bimanyay/dispute";
import type { AppealFacts, FollowUpBase } from "../app/shared/api-client";

const FACTS: AppealFacts = {
  policy_number: "P-1", insurer_name: "Ins", policy_age_years: 6, claimed_amount: 100000, denied_or_deducted_amount: 60000,
  denial_category: "PED_NON_DISCLOSURE", denial_reason_raw: "Not disclosed.", diagnosis: "d", fraud_alleged: false,
  policy_clause_cited: true, claim_number: "CLM-1", insurer_letter_date: "2026-11-04",
  waiting_period_kind: null, treatment_after_accident: null, condition_declared: null, missing_papers_from_hospital: null,
  policy_limit_kind: null, policy_limit_value: null, limit_is_only_reason: null, repayment_claim_sent: null,
  paid_amount: 40000, policy_clause_text: "Clause 4.2",
};
const BASE: FollowUpBase = { earlier: FACTS, current: FACTS, needsFirstDate: false, fromSaved: false };
const TODAY = "2026-12-29";
const refused = (over: Partial<DisputeForm> = {}): DisputeForm => ({ ...startForm(FACTS, FACTS, "2026-11-10"), answer: "REFUSED", answerOn: "2026-12-10", ...over });

test("the form starts with what is known and answers no question for the person", () => {
  const f = startForm(FACTS, FACTS, "2026-11-10");
  assert.deepEqual([f.sentOn, f.answer, f.answerOn, f.reason, f.reasonText, f.court, f.repayment, f.state], ["2026-11-10", "NOTHING_YET", "", "", "", "", "", ""]);
  assert.equal(startForm(FACTS, { ...FACTS, denial_reason_raw: "Waiting period." }, "").reasonText, "Waiting period.");
});

test("with no answer yet only the first facts are sent, twice, and nothing about a reply", () => {
  const body = disputeBody(BASE, { ...startForm(FACTS, FACTS, "2026-11-10"), reason: "new", reasonText: "Old draft", answerOn: "2026-12-01" });
  assert.deepEqual(body.now, body.earlier);
  assert.deepEqual([body.complaint_sent_on, body.answer_on, body.new_reason, body.court_case, body.state], ["2026-11-10", null, null, null, null]);
});

test("a new reason changes only the newest facts and leaves the old clause behind", () => {
  const body = disputeBody(BASE, refused({ reason: "new", reasonText: "Fraud.", category: "OTHER", fraud: "yes", clause: "unknown", letterDate: "2026-12-09" }));
  assert.equal(body.earlier, FACTS);
  assert.deepEqual([body.now.denial_reason_raw, body.now.fraud_alleged, body.now.policy_clause_text, body.now.insurer_letter_date], ["Fraud.", true, null, "2026-12-09"]);
  assert.equal(body.new_reason, true);
});

test("the answers of a type are sent only for that type", () => {
  const f = refused({ reason: "new", reasonText: "Papers missing", category: "MISSING_DOCUMENTS" });
  const now = disputeBody(BASE, { ...f, rejection: { ...f.rejection, hospitalPapers: "yes", accident: "yes" } }).now;
  assert.equal(now.missing_papers_from_hospital, true);
  assert.equal(now.treatment_after_accident, null);
});

test("the same reason keeps every fact, and a new amount drops the old paid amount", () => {
  assert.deepEqual({ ...disputeBody(BASE, refused({ reason: "same" })).now, insurer_letter_date: "2026-11-04" }, FACTS);
  const part = disputeBody(BASE, refused({ answer: "PART_PAID", reason: "same", denied: "20,000" })).now;
  assert.deepEqual([part.denied_or_deducted_amount, part.paid_amount], [20000, null]);
  assert.equal(disputeBody(BASE, refused({ denied: "abc" })).now.denied_or_deducted_amount, 60000);
});

test("papers and a repayment claim go only where they belong", () => {
  const asked = disputeBody(BASE, refused({ answer: "ASKED_FOR_PAPERS", papers: " Bill 7 \n\nDischarge summary\nBill 7", wantedBy: "2027-01-05" }));
  assert.deepEqual([asked.papers_asked_for, asked.papers_wanted_by, asked.now], [["Bill 7", "Discharge summary"], "2027-01-05", FACTS]);
  assert.deepEqual(disputeBody(BASE, refused({ papers: "Bill 7" })).papers_asked_for, []);
  const cashless = { ...FACTS, denial_category: "CASHLESS_REFUSED" };
  const body = disputeBody({ ...BASE, earlier: cashless, current: cashless }, refused({ repayment: "yes", category: "CASHLESS_REFUSED" }));
  assert.deepEqual([body.earlier.repayment_claim_sent, body.now.repayment_claim_sent], [true, true]);
  assert.equal(disputeBody(BASE, refused({ repayment: "yes" })).now.repayment_claim_sent, null);
  assert.deepEqual(paperNames("a\n b  c \n"), ["a", "b c"]);
});

test("what is missing is said before anything is sent", () => {
  assert.equal(disputeGap(BASE, startForm(FACTS, FACTS, ""), TODAY), null);
  assert.equal(disputeGap(BASE, startForm(FACTS, FACTS, "2026-12-30"), TODAY), "SENT_LATER");
  assert.equal(disputeGap(BASE, refused({ sentOn: "" }), TODAY), "SENT");
  assert.equal(disputeGap(BASE, refused({ answerOn: "" }), TODAY), "ANSWERED");
  assert.equal(disputeGap(BASE, refused({ answerOn: "2026-11-09" }), TODAY), "ANSWER_TOO_EARLY");
  assert.equal(disputeGap(BASE, refused({ answerOn: "2026-12-30" }), TODAY), "ANSWER_LATER");
  assert.equal(disputeGap(BASE, refused({ denied: "abc" }), TODAY), "AMOUNT");
  assert.equal(disputeGap(BASE, refused({ denied: "" }), TODAY), null);
  assert.equal(disputeGap(BASE, refused({ reason: "new", reasonText: " " }), TODAY), "REASON");
  assert.equal(disputeGap(BASE, refused({ reason: "new", reasonText: "x" }), TODAY), null);
  const saved = { ...BASE, fromSaved: true };
  assert.equal(disputeGap(saved, refused({ reason: "new", reasonText: "x", fraud: "yes" }), TODAY), "FIRST_FRAUD");
  const said = refused({ reason: "new", reasonText: "x", fraud: "yes", fraudFirst: "no" });
  assert.equal(disputeGap(saved, said, TODAY), null);
  assert.equal(disputeBody(saved, said).earlier.fraud_alleged, false);
});

test("the hearing page to print cannot run anything it contains", () => {
  const html = printableHearing({ title: "T", about: "<b>a</b>", sections: [{ heading: "H", lines: ["<script>x</script>"] }], footer: "f" }, "mr");
  assert.ok(!html.includes("<script>") && !html.includes("<b>a") && html.includes("&lt;script&gt;"));
  assert.match(html, /<html lang="mr">/);
});

const read = (...p: string[]) => readFileSync(join(process.cwd(), "app", "components", "modules", ...p), "utf-8");
const panel = read("bimanyay", "DisputePath.tsx");

test("the panel loads only when it is needed, and works from saved facts on a later visit", () => {
  const view = read("BimaNyayView.tsx");
  assert.match(view, /dynamic\(\(\) => import\("\.\/bimanyay\/DisputePath"\)/);
  assert.match(view, /\(\(result && analyzedFacts\) \|\| appealFacts\(saved\)\) && \(\s*<DisputePath/);
});

test("one question at a time, and no office is chosen for a split state", () => {
  assert.match(panel, /plan\?\.questions\?\.\[0\]/);
  assert.match(panel, /\(plan\.office\.offices \?\? \[\]\)\.map/);
  assert.match(panel, /official_page/);
});

test("the state is never saved in the browser or put in an address", () => {
  assert.doesNotMatch(panel + read("bimanyay", "dispute.ts"), /localStorage|sessionStorage|document\.cookie|[?&]state=/);
});

test("a complaint that is not sent yet is written from the newest facts, not from corrected ones", () => {
  const old = { ...FACTS, denied_or_deducted_amount: 50000 };
  const body = disputeBody({ earlier: old, current: FACTS, needsFirstDate: true, fromSaved: true }, startForm(old, FACTS, ""));
  assert.equal(body.earlier, FACTS);
  assert.equal(body.now, FACTS);
});

test("a plan is only shown for the answers and the language it was made for", () => {
  const panel = read("bimanyay", "DisputePath.tsx");
  assert.match(panel, /shown\?\.lang === currentLang && sameAnswers\(shown\.answers, form\) \? shown\.plan : null/);
  assert.match(panel, /setShown\(result && \{ plan: result, lang: currentLang, answers: now \}\)/);
  assert.match(panel, /if \(missing\) return;[^;]*setShown\(\(old\) => old && \{ \.\.\.old, answers: now \}\);/); // no flicker while a reply is on its way
  const asked = refused();
  assert.ok(sameAnswers(asked, { ...asked, held: ["discharge summary"] as unknown as DisputeForm["held"] }), "a ticked paper keeps the plan");
  for (const change of [{ answer: "PART_PAID" }, { answerOn: "2026-12-11" }, { court: "yes" }, { state: "Goa" }] as Partial<DisputeForm>[]) {
    assert.ok(!sameAnswers(asked, { ...asked, ...change }), JSON.stringify(change));
  }
});
