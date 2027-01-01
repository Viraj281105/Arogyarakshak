import assert from "node:assert/strict";
import test from "node:test";
import type { ClaimFact, FactKey } from "../src/claimFacts";
import { disputeFacts, policyFromAnswers, refusalFromFacts, sentDay } from "../src/reuse";

const fact = (key: FactKey, value: string): ClaimFact => ({ key, value, source: "typed", quote: null, confirmed_at: "2026-12-01T10:00:00Z", earlier: [] });
const LETTER = [fact("insurer_name", "Sample Insurer"), fact("stated_reason", "Not covered."), fact("letter_date", "2026-11-30")];

test("a refused cashless request starts from the letter the case already holds", () => {
  const whole = { insurer: "Sample Insurer", reason: "Not covered.", date: "2026-11-30" };
  assert.deepEqual(refusalFromFacts(LETTER), whole);
  assert.deepEqual(refusalFromFacts([...LETTER, fact("denial_category", "CASHLESS_REFUSED")]), whole);
  assert.deepEqual(refusalFromFacts([]), {});
});

test("the letter of another dispute gives the insurer only", () => {
  assert.deepEqual(refusalFromFacts([...LETTER, fact("denial_category", "WAITING_PERIOD")]), { insurer: "Sample Insurer" });
});

test("a policy limit that was given once is used to work out the part payment", () => {
  assert.deepEqual(policyFromAnswers({ policy_limit_kind: "CO_PAYMENT", policy_limit_value: 20 }), { coPayment: "20" });
  assert.deepEqual(policyFromAnswers({ policy_limit_kind: "SUB_LIMIT", policy_limit_value: 40000 }), { claimLimit: "40000" });
  assert.deepEqual(policyFromAnswers({ policy_limit_kind: "SUB_LIMIT", policy_limit_value: null }), {});
  assert.deepEqual(policyFromAnswers({ policy_limit_kind: null, policy_limit_value: 5 }), {});
});

const SAID = { sentOn: "2026-12-10", state: "Goa", repayment: "" };
const TODAY = "2027-01-01";

test("the day of the complaint and the state are kept for the next visit", () => {
  assert.deepEqual(disputeFacts([], SAID, TODAY), [
    { key: "complaint_sent_on", value: "2026-12-10", source: "typed" },
    { key: "home_state", value: "Goa", source: "typed" },
  ]);
});

test("only what is new is kept, and never a day still to come or half a date", () => {
  assert.deepEqual(disputeFacts([fact("complaint_sent_on", "2026-12-10"), fact("home_state", "Goa")], SAID, TODAY), []);
  assert.deepEqual(disputeFacts([], { sentOn: "2027-02-01", state: "", repayment: "" }, TODAY), []);
  assert.deepEqual(disputeFacts([], { sentOn: "2026-12", state: "", repayment: "" }, TODAY), []);
});

test("an answer about repayment is kept once; a changed one would read as a change by the insurer", () => {
  const said = { sentOn: "", state: "", repayment: "yes" };
  assert.deepEqual(disputeFacts([], said, TODAY), [{ key: "repayment_claim_sent", value: "YES", source: "typed" }]);
  assert.deepEqual(disputeFacts([fact("repayment_claim_sent", "NO")], said, TODAY), []);
});

test("the day of a complaint is a real day that has passed", () => {
  assert.equal(sentDay(" 2026-12-10 ", TODAY), "2026-12-10");
  assert.equal(sentDay(TODAY, TODAY), TODAY);
  for (const text of ["", "2027-01-02", "2026-02-30", "2026-13-01", "10/12/2026"]) assert.equal(sentDay(text, TODAY), "", text);
});
