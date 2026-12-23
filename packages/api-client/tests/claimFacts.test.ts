import assert from "node:assert/strict";
import test from "node:test";
import {
  appealFacts,
  claimFactPaths,
  clearedFacts,
  factsFromForm,
  followUpBase,
  followUpGap,
  followUpStart,
  formFromFacts,
  isFromCase,
  type ClaimFact,
  type FactKey,
} from "../src/claimFacts";

const at = (day: string, time = "12:00:00") => new Date(`${day}T${time}`).toISOString();
const fact = (key: FactKey, value: string, day = "2026-11-01", earlier: [string, string, string][] = []): ClaimFact => ({
  key,
  value,
  source: "typed",
  quote: null,
  confirmed_at: at(day),
  earlier: earlier.map(([v, from, to]) => ({ value: v, source: "typed", confirmed_at: at(from), replaced_at: at(to) })),
});

const COMPLETE: ClaimFact[] = [
  fact("policy_number", "P-1"),
  fact("insurer_name", "Sample Insurer"),
  fact("policy_age_years", "2.5"),
  fact("claimed_amount", "10000"),
  fact("denied_amount", "4000"),
  fact("denial_category", "OTHER"),
  fact("stated_reason", "Bills were not submitted."),
  fact("diagnosis", "Dengue"),
];
const swap = (next: ClaimFact) => COMPLETE.map((f) => (f.key === next.key ? next : f));

test("paths escape what they are given", () => {
  assert.equal(claimFactPaths.list("a/b"), "/api/v1/kadi/cases/a%2Fb/facts");
  assert.equal(claimFactPaths.one("c1", "diagnosis"), "/api/v1/kadi/cases/c1/facts/diagnosis");
});

test("saved facts fill the form, and a saved clause answers the question about policy terms", () => {
  const form = formFromFacts([...COMPLETE, fact("clause_cited", "4.1"), fact("letter_date", "2026-10-30"), fact("hospital_name", "City Care")]);
  assert.equal(form.policyNumber, "P-1");
  assert.equal(form.deniedAmount, "4000");
  assert.equal(form.replyDate, "2026-10-30");
  assert.equal(form.clauseCited, "yes");
  assert.equal(formFromFacts(COMPLETE).clauseCited, undefined);
  assert.equal("hospitalName" in form, false);
});

test("the form saves only what is filled in, as typed, and a yes about a clause is not a clause", () => {
  const facts = factsFromForm({ policyNumber: " P-1 ", insurerName: "", diagnosis: "  ", deniedAmount: "0", clauseCited: "yes" });
  assert.deepEqual(facts, [
    { key: "policy_number", value: "P-1", source: "typed" },
    { key: "denied_amount", value: "0", source: "typed" },
  ]);
});

test("an optional detail the person cleared, or a clause they said is not there, does not come back", () => {
  const facts = [...COMPLETE, fact("claim_number", "C-1"), fact("letter_date", "2026-10-30"), fact("clause_cited", "4.1")];
  assert.deepEqual(clearedFacts(facts, { claimNumber: " ", replyDate: "2026-10-30", clauseCited: "yes" }), ["claim_number"]);
  assert.deepEqual(clearedFacts(facts, { claimNumber: "C-1", replyDate: "", clauseCited: "no" }), ["letter_date", "clause_cited"]);
  assert.deepEqual(clearedFacts(facts, { claimNumber: "C-2", replyDate: "2026-10-30", clauseCited: "unknown" }), []);
  // Nothing was saved or loaded: an empty field says nothing.
  assert.deepEqual(clearedFacts([], { claimNumber: "", replyDate: "", clauseCited: "no" }), []);
});

test("saved answers about the rejection reach the appeal, but only the ones its type asks for", () => {
  const answers = [fact("waiting_period_kind", "INITIAL"), fact("treatment_after_accident", "YES"), fact("missing_papers_from_hospital", "YES")];
  const type = (value: string) => [...COMPLETE.filter((f) => f.key !== "denial_category"), fact("denial_category", value), ...answers];
  const waiting = appealFacts(type("WAITING_PERIOD"))!;
  assert.equal(waiting.waiting_period_kind, "INITIAL");
  assert.equal(waiting.treatment_after_accident, true);
  assert.equal(waiting.missing_papers_from_hospital, null);
  assert.equal(appealFacts(type("MISSING_DOCUMENTS"))!.missing_papers_from_hospital, true);
  assert.equal(appealFacts(type("EXCLUSION_CLAUSE"))!.waiting_period_kind, null);
});

test("a field is marked as from the case only while it still holds the saved value", () => {
  assert.equal(isFromCase(COMPLETE, "policy_number", "P-1"), true);
  assert.equal(isFromCase(COMPLETE, "policy_number", "P-2"), false);
  assert.equal(isFromCase(COMPLETE, "claim_number", ""), false);
});

test("an appeal can start from saved facts only when none is missing", () => {
  const facts = appealFacts(COMPLETE);
  assert.ok(facts);
  assert.equal(facts.policy_age_years, 2.5);
  assert.equal(facts.denied_or_deducted_amount, 4000);
  assert.equal(facts.fraud_alleged, null);
  assert.equal(facts.policy_clause_cited, null);
  assert.equal(facts.claim_number, null);
  assert.equal(appealFacts([...COMPLETE, fact("clause_cited", "4.1")])?.policy_clause_cited, true);
  assert.equal(appealFacts(COMPLETE.filter((f) => f.key !== "diagnosis")), null);
});

test("with no change saved since, the follow-up starts from the saved facts and needs no date", () => {
  const start = followUpStart(COMPLETE, "");
  assert.equal(start?.needsFirstDate, false);
  assert.equal(start?.earlier.denial_reason_raw, "Bills were not submitted.");
});

test("a fact changed on a later day: the first appeal's date decides which value it used", () => {
  const facts = swap(fact("denied_amount", "1000", "2026-11-20", [["4000", "2026-11-01", "2026-11-20"]]));
  assert.equal(followUpStart(facts, "")?.needsFirstDate, true);
  assert.equal(followUpStart(facts, "2026-11-05")?.earlier.denied_or_deducted_amount, 4000);
  assert.equal(followUpStart(facts, "2026-11-05")?.needsFirstDate, false);
  assert.equal(followUpStart(facts, "2026-11-25")?.earlier.denied_or_deducted_amount, 1000);
  // Sent before anything was saved here: the first saved value is the closest one known.
  assert.equal(followUpStart(facts, "2026-10-01")?.earlier.denied_or_deducted_amount, 4000);
  assert.equal(followUpStart(facts, "2026-11-05")?.current.denied_or_deducted_amount, 1000);
});

test("a typing mistake corrected the same day is not a change in the insurer's position", () => {
  const typo: ClaimFact = {
    ...fact("denied_amount", "4000"),
    confirmed_at: at("2026-11-01", "12:05:00"),
    earlier: [{ value: "40000", source: "typed", confirmed_at: at("2026-11-01"), replaced_at: at("2026-11-01", "12:05:00") }],
  };
  const start = followUpStart(swap(typo), "");
  assert.equal(start?.needsFirstDate, false);
  assert.equal(start?.earlier.denied_or_deducted_amount, 4000);
});

test("a half-typed date is not used to choose a value", () => {
  const facts = swap(fact("denied_amount", "1000", "2026-11-20", [["4000", "2026-11-01", "2026-11-20"]]));
  assert.equal(followUpStart(facts, "2026-11")?.needsFirstDate, true);
});

test("facts checked on this visit are compared as sent, unless the record shows an older value", () => {
  const now = { ...appealFacts(COMPLETE)!, fraud_alleged: false, denied_or_deducted_amount: 1000 };
  const same = followUpBase(COMPLETE, now, "");
  assert.equal(same?.earlier, now);
  assert.equal(same?.fromSaved, false);
  const facts = swap(fact("denied_amount", "1000", "2026-11-20", [["4000", "2026-11-01", "2026-11-20"]]));
  const later = followUpBase(facts, now, "2026-11-05");
  assert.equal(later?.earlier.denied_or_deducted_amount, 4000);
  assert.equal(later?.current, now);
  assert.equal(followUpBase([], null, ""), null);
  assert.equal(followUpBase([], now, "")?.earlier, now);
});

test("the letter is not written while it could state a false change", () => {
  const facts = swap(fact("denied_amount", "1000", "2026-11-20", [["4000", "2026-11-01", "2026-11-20"]]));
  assert.equal(followUpGap(followUpBase(facts, null, "")!, "no", "unknown"), "FIRST_DATE");
  const base = followUpBase(facts, null, "2026-11-05")!;
  assert.equal(followUpGap(base, "yes", "unknown"), "FIRST_FRAUD");
  assert.equal(followUpGap(base, "yes", "yes"), null);
  assert.equal(followUpGap(base, "no", "unknown"), null);
  assert.equal(followUpGap(followUpBase(COMPLETE, appealFacts(COMPLETE), "")!, "yes", "unknown"), null);
});

test("incomplete saved facts start nothing", () => {
  assert.equal(followUpStart([], "2026-11-05"), null);
});
