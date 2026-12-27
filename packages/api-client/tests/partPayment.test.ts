import assert from "node:assert/strict";
import test from "node:test";
import { billFromAudit, lineFact, lineKey, linesToSend, NO_POLICY, policyProblem, readPolicy, stepSum, type BillLine, type Calculation, type PolicyCuts } from "../src/partPayment";

test("only what the person typed from the policy is sent", () => {
  assert.equal(readPolicy(NO_POLICY), undefined);
  assert.deepEqual(readPolicy({ ...NO_POLICY, coPayment: " 10 " }), { room_limit_per_day: null, room_days: null, co_payment_percent: 10, deductible: null, claim_limit: null });
  assert.deepEqual(readPolicy({ roomLimit: "5,000", roomDays: "3.5", coPayment: "0", deductible: "10,000", claimLimit: "₹1,00,000" }), { room_limit_per_day: 5000, room_days: 3.5, co_payment_percent: 0, deductible: 10000, claim_limit: 100000 });
  assert.equal(readPolicy({ ...NO_POLICY, roomDays: "3" }), undefined, "days alone say nothing about the policy");
});

test("a value that cannot be used is named, not dropped", () => {
  const bad = (part: object) => policyProblem({ ...NO_POLICY, ...part });
  assert.equal(bad({}), null);
  for (const roomLimit of ["0", "0.5", "-5", "abc", "1%"]) assert.equal(bad({ roomLimit, roomDays: "2" }), "ROOM_LIMIT", roomLimit);
  for (const roomDays of ["", "0", "400", "two"]) assert.equal(bad({ roomLimit: "5000", roomDays }), "ROOM_DAYS", roomDays);
  for (const coPayment of ["100", "-1", "ten"]) assert.equal(bad({ coPayment }), "CO_PAYMENT", coPayment);
  assert.equal(bad({ coPayment: "12.5" }), null);
  for (const deductible of ["-5", "ten", "10%", "200000000"]) assert.equal(bad({ deductible }), "DEDUCTIBLE", deductible);
  for (const claimLimit of ["0", "-5", "abc"]) assert.equal(bad({ claimLimit }), "CLAIM_LIMIT", claimLimit);
  assert.equal(bad({ deductible: "0", claimLimit: "50000" }), null, "0 says the policy has no deductible");
  assert.equal(bad({ roomLimit: "1,20,000", roomDays: "366" }), null);
});

test("numbers are read as people type them", () => {
  assert.deepEqual(readPolicy({ ...NO_POLICY, roomLimit: "₹ ५,०००", roomDays: "३", coPayment: "10 %" }), { room_limit_per_day: 5000, room_days: 3, co_payment_percent: 10, deductible: null, claim_limit: null });
  assert.equal(readPolicy({ ...NO_POLICY, roomLimit: "Rs. 5,000/-", roomDays: "3" })?.room_limit_per_day, 5000);
  assert.equal(policyProblem({ ...NO_POLICY, roomLimit: "1%", roomDays: "3" }), "ROOM_LIMIT", "a share of the sum insured is not rupees");
});

test("a bill from BillNyay brings its lines, their kinds and the days in the room", () => {
  const item = (item_name: string, charged: number, kind: string, days?: number) => ({ item_name, charged, kind, count: days ? { unit: "day", most: 60, answer: days } : null });
  const bill = billFromAudit([item("Room  rent", 40000, "room", 5), item("Package A", 60000, "treatment")]);
  assert.deepEqual(bill.lines, [{ description: "Room rent", amount: 40000 }, { description: "Package A", amount: 60000 }]);
  assert.deepEqual(bill.kinds, { "Room rent": "room", "Package A": "treatment" });
  assert.equal(bill.roomDays, "5");
  assert.equal(billFromAudit([item("Room rent 3 days", 9000, "room")]).roomDays, "3", "the days are in the line");
  assert.equal(billFromAudit([item("Room rent", 9000, "room")]).roomDays, "", "not known, so not guessed");
  assert.equal(billFromAudit([item("Room 3 days", 9000, "room"), item("Deluxe room 2 days", 9000, "room")]).roomDays, "", "two rooms: the person counts");
  assert.deepEqual(billFromAudit([item("Room", 9000, "room", 3), item("Room", 16000, "room", 2)]).facts, { Room: { days: 3 }, "Room\n2": { days: 2 } }, "two lines with one name are kept apart");
  assert.deepEqual(billFromAudit([item("Medicines", 9000, "medicines", 5)]).facts, {});
  assert.equal(billFromAudit([item("कमरा किराया ३ दिन", 9000, "room")]).roomDays, "3");
  assert.deepEqual(billFromAudit([item("कमरा ३ दिन", 9000, "room")]).kinds, { "कमरा 3 दिन": "room" }, "digits as the bill box reads them back");
  assert.equal(billFromAudit([item("Medicines 5 days", 9000, "medicines")]).roomDays, "");
  assert.equal(billFromAudit([item("Room 3 days", 9000, "room"), item("Nursing 3 days", 900, "room")]).roomDays, "3", "both say the same");
});

test("a line is sent with BillNyay's kind and the person's own choice", () => {
  const lines: BillLine[] = [{ description: "Room rent", amount: 9000 }, { description: "Surgeon", amount: 100 }];
  assert.deepEqual(linesToSend(lines, { "Room rent": "room" }, { Surgeon: "other" }, {}), [
    { description: "Room rent", amount: 9000, kind: "room" }, { description: "Surgeon", amount: 100, group: "other" },
  ]);
  assert.deepEqual(linesToSend([{ description: "constructor", amount: 1 }], {}, {}, {}), [{ description: "constructor", amount: 1 }]);
});

test("a limit or the days go to the one line they were written for", () => {
  const lines: BillLine[] = [{ description: "Room", amount: 9000 }, { description: "Room", amount: 16000 }, { description: "Ambulance", amount: 5000 }];
  assert.deepEqual(lines.map((_, i) => lineKey(lines, i)), ["Room", "Room\n2", "Ambulance"]);
  assert.deepEqual(linesToSend(lines, {}, {}, { "Room\n2": { days: 2 }, Ambulance: { limit: 2000 } }), [
    lines[0], { ...lines[1], days: 2 }, { ...lines[2], limit: 2000 },
  ]);
});

test("what is typed for one line is a number, empty, or not usable", () => {
  assert.equal(lineFact("limit", "₹ २,०००/-"), 2000);
  assert.equal(lineFact("limit", "0"), 0, "the policy pays nothing for it");
  assert.equal(lineFact("days", "2.5"), 2.5);
  assert.equal(lineFact("limit", "  "), null);
  for (const text of ["-1", "abc", "200000000"]) assert.equal(lineFact("limit", text), undefined, text);
  for (const text of ["0", "400", "two"]) assert.equal(lineFact("days", text), undefined, text);
});

test("each step is written as a sum a person can redo", () => {
  const calculation: Calculation = {
    room_method: "related_charges", total: 46235, difference: 0, fit: "exact", item_sets: [], item_set_count: 0,
    steps: [
      { rule: "room_limit", base: 40000, amount: 15000, days: 5 }, { rule: "same_share", base: 60000, amount: 22500, room_cut: 15000, room_charge: 40000 }, { rule: "co_payment", base: 87350, amount: 8735 },
    ],
  };
  const policy: PolicyCuts = { room_limit_per_day: 5000, room_days: 5, co_payment_percent: 10 };
  assert.equal(stepSum(calculation, 0, policy), "₹40,000 − ₹5,000 × 5 = ₹15,000");
  assert.equal(stepSum(calculation, 1, policy), "₹60,000 × ₹15,000 ÷ ₹40,000 = ₹22,500");
  assert.equal(stepSum(calculation, 2, policy), "₹87,350 × 10 ÷ 100 = ₹8,735");
  const only = (step: Calculation["steps"][number], more: object = {}) => stepSum({ ...calculation, steps: [step] }, 0, { ...policy, ...more });
  assert.equal(only({ rule: "item_limit", base: 45000, amount: 20000, line_index: 1 }), "₹45,000 − ₹25,000 = ₹20,000");
  assert.equal(only({ rule: "room_limit", base: 16000, amount: 6000, days: 2, line_index: 1 }), "₹16,000 − ₹5,000 × 2 = ₹6,000");
  assert.equal(only({ rule: "room_limit", base: 16000, amount: 7000, days: 2, whole_stay: 2500, line_index: 1 }), "₹16,000 + ₹2,500 × 2 ÷ 5 − ₹5,000 × 2 = ₹7,000");
  assert.equal(only({ rule: "deductible", base: 124850, amount: 10000 }, { deductible: 10000 }), "₹10,000");
  assert.equal(only({ rule: "claim_limit", base: 124850, amount: 24850 }, { claim_limit: 100000 }), "₹1,24,850 − ₹1,00,000 = ₹24,850");
  assert.equal(stepSum({ ...calculation, steps: [{ rule: "not_covered", base: 1910.5, amount: 1910.5 }] }, 0, policy), "₹1,910.50");
});
