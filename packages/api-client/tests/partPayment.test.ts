import assert from "node:assert/strict";
import test from "node:test";
import { billFromAudit, linesToSend, NO_POLICY, policyProblem, readPolicy, stepSum, type BillLine, type Calculation } from "../src/partPayment";

test("only what the person typed from the policy is sent", () => {
  assert.equal(readPolicy(NO_POLICY), undefined);
  assert.deepEqual(readPolicy({ ...NO_POLICY, coPayment: " 10 " }), { room_limit_per_day: null, room_days: null, co_payment_percent: 10 });
  assert.deepEqual(readPolicy({ roomLimit: "5,000", roomDays: "3.5", coPayment: "0" }), { room_limit_per_day: 5000, room_days: 3.5, co_payment_percent: 0 });
  assert.equal(readPolicy({ ...NO_POLICY, roomDays: "3" }), undefined, "days alone say nothing about the policy");
});

test("a value that cannot be used is named, not dropped", () => {
  const bad = (part: object) => policyProblem({ ...NO_POLICY, ...part });
  assert.equal(bad({}), null);
  for (const roomLimit of ["0", "0.5", "-5", "abc", "1%"]) assert.equal(bad({ roomLimit, roomDays: "2" }), "ROOM_LIMIT", roomLimit);
  for (const roomDays of ["", "0", "400", "two"]) assert.equal(bad({ roomLimit: "5000", roomDays }), "ROOM_DAYS", roomDays);
  for (const coPayment of ["100", "-1", "ten"]) assert.equal(bad({ coPayment }), "CO_PAYMENT", coPayment);
  assert.equal(bad({ coPayment: "12.5" }), null);
  assert.equal(bad({ roomLimit: "1,20,000", roomDays: "366" }), null);
});

test("numbers are read as people type them", () => {
  assert.deepEqual(readPolicy({ roomLimit: "₹ ५,०००", roomDays: "३", coPayment: "10 %" }), { room_limit_per_day: 5000, room_days: 3, co_payment_percent: 10 });
  assert.equal(readPolicy({ roomLimit: "Rs. 5,000/-", roomDays: "3", coPayment: "" })?.room_limit_per_day, 5000);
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
  assert.equal(billFromAudit([item("कमरा किराया ३ दिन", 9000, "room")]).roomDays, "3");
  assert.deepEqual(billFromAudit([item("कमरा ३ दिन", 9000, "room")]).kinds, { "कमरा 3 दिन": "room" }, "digits as the bill box reads them back");
  assert.equal(billFromAudit([item("Medicines 5 days", 9000, "medicines")]).roomDays, "");
  assert.equal(billFromAudit([item("Room 3 days", 9000, "room"), item("Nursing 3 days", 900, "room")]).roomDays, "3", "both say the same");
});

test("a line is sent with BillNyay's kind and the person's own choice", () => {
  const lines: BillLine[] = [{ description: "Room rent", amount: 9000 }, { description: "Surgeon", amount: 100 }];
  assert.deepEqual(linesToSend(lines, { "Room rent": "room" }, { Surgeon: "other" }), [
    { description: "Room rent", amount: 9000, kind: "room" }, { description: "Surgeon", amount: 100, group: "other" },
  ]);
  assert.deepEqual(linesToSend([{ description: "constructor", amount: 1 }], {}, {}), [{ description: "constructor", amount: 1 }]);
});

test("each step is written as a sum a person can redo", () => {
  const calculation: Calculation = {
    room_method: "related_charges", total: 46235, difference: 0, fit: "exact", item_sets: [], item_set_count: 0,
    steps: [
      { rule: "room_limit", base: 40000, amount: 15000 }, { rule: "same_share", base: 60000, amount: 22500 }, { rule: "co_payment", base: 87350, amount: 8735 },
    ],
  };
  const policy = { room_limit_per_day: 5000, room_days: 5, co_payment_percent: 10 };
  assert.equal(stepSum(calculation, 0, policy), "₹40,000 − ₹5,000 × 5 = ₹15,000");
  assert.equal(stepSum(calculation, 1, policy), "₹60,000 × ₹15,000 ÷ ₹40,000 = ₹22,500");
  assert.equal(stepSum(calculation, 2, policy), "₹87,350 × 10 ÷ 100 = ₹8,735");
  assert.equal(stepSum({ ...calculation, steps: [{ rule: "not_covered", base: 1910.5, amount: 1910.5 }] }, 0, policy), "₹1,910.50");
});
