import test from "node:test";
import assert from "node:assert/strict";
import { daysBetween, nextStep } from "../app/components/modules/bimanyay/nextStepLogic";
import type { GrievanceTimelineEvent } from "../app/components/modules/bimanyay/types";

const t = (tier: string, deadline_date: string, status = "PENDING"): GrievanceTimelineEvent => ({ tier, title: tier, deadline_date, status, instructions: "x" });
// A dispute started 2026-12-01 with the insurer's reply on 2026-11-04.
const EV = [t("LEVEL_1_GRO", "2026-12-16", "ACTIVE"), t("LEVEL_2_BIMA_BHAROSA", "2026-12-31"), t("LEVEL_3_OMBUDSMAN", "2027-11-04")];

test("before any deadline: appeal to the insurer, with the date and days left", () => {
  assert.deepEqual(nextStep(EV, "2026-12-14"), { kind: "APPEAL_TO_INSURER", date: "2026-12-16", daysLeft: 2 });
});

test("on the deadline day the step is still that window, with 0 days left", () => {
  assert.deepEqual(nextStep(EV, "2026-12-16"), { kind: "APPEAL_TO_INSURER", date: "2026-12-16", daysLeft: 0 });
});

test("the day after, it moves to Bima Bharosa", () => {
  assert.deepEqual(nextStep(EV, "2026-12-17"), { kind: "BIMA_BHAROSA", date: "2026-12-31", daysLeft: 14 });
});

test("after that window too, it is the Ombudsman, counted to the one-year limit", () => {
  assert.deepEqual(nextStep(EV, "2027-01-20"), { kind: "OMBUDSMAN", date: "2027-11-04", daysLeft: daysBetween("2027-01-20", "2027-11-04") });
});

test("once the one-year limit has passed it says so, whatever stage the other dates show", () => {
  const r = nextStep(EV, "2027-11-05");
  assert.deepEqual(r, { kind: "LIMIT_PASSED", date: "2027-11-04", daysLeft: -1 });
  // The limit can pass while the short windows are still open (reply long before the start date).
  const early = [t("LEVEL_1_GRO", "2026-12-16", "ACTIVE"), t("LEVEL_2_BIMA_BHAROSA", "2026-12-31"), t("LEVEL_3_OMBUDSMAN", "2026-12-10", "OVERDUE")];
  assert.equal(nextStep(early, "2026-12-14")?.kind, "LIMIT_PASSED");
});

test("completed steps are skipped; a month and a leap day are counted on the calendar", () => {
  assert.equal(nextStep([t("LEVEL_1_GRO", "2026-12-16", "COMPLETED"), ...EV.slice(1)], "2026-12-14")?.kind, "BIMA_BHAROSA");
  assert.equal(daysBetween("2028-02-28", "2028-03-01"), 2);
  assert.equal(daysBetween("2026-12-31", "2027-01-01"), 1);
});

test("nothing to go on gives null, and a malformed date is ignored, never shown", () => {
  assert.equal(nextStep([], "2026-12-14"), null);
  assert.equal(nextStep([t("LEVEL_1_GRO", "soon", "ACTIVE")], "2026-12-14"), null);
});
