import test from "node:test";
import assert from "node:assert/strict";
import { buildIcs, escapeText, fold, icsDate } from "../app/components/modules/bimanyay/calendar";
import type { GrievanceTimelineEvent } from "../app/components/modules/bimanyay/types";

const LABELS = {
  summary: {
    LEVEL_1_GRO: "ArogyaRakshak: insurer reply window ends",
    LEVEL_2_BIMA_BHAROSA: "ArogyaRakshak: Bima Bharosa step due",
    LEVEL_3_OMBUDSMAN: "ArogyaRakshak: Ombudsman one-year limit",
  },
  description: "Open ArogyaRakshak to see the next step.",
};
const NOW = new Date(Date.UTC(2026, 11, 14, 5, 0, 0));
const ev = (tier: string, deadline_date: string, status = "PENDING"): GrievanceTimelineEvent => ({
  tier,
  // A title like the server's, with the insurer name in it: must never reach the calendar.
  title: `Tier: Star Health diabetes claim CLM-77`,
  deadline_date,
  status,
  instructions: "Dr Rao, diabetes, ₹1,20,000, policy POL-9",
});

test("an event has only the generic title and description: no insurer, claim, diagnosis or amount", () => {
  const ics = buildIcs([ev("LEVEL_1_GRO", "2026-12-29", "ACTIVE")], LABELS, "2026-12-14", NOW)!;
  for (const secret of ["Star Health", "CLM-77", "diabetes", "Rao", "POL-9", "1,20,000"]) assert.ok(!ics.includes(secret), secret);
  assert.match(ics, /SUMMARY:ArogyaRakshak: insurer reply window ends/);
});

test("it is a valid calendar: CRLF lines, all-day dates, a stable id, alarms three days before and on the day", () => {
  const ics = buildIcs([ev("LEVEL_1_GRO", "2026-12-29", "ACTIVE")], LABELS, "2026-12-14", NOW)!;
  assert.ok(ics.startsWith("BEGIN:VCALENDAR\r\n") && ics.endsWith("END:VCALENDAR\r\n"));
  assert.ok(!/[^\r]\n/.test(ics), "every line break is CRLF");
  assert.match(ics, /DTSTART;VALUE=DATE:20261229\r\n/);
  assert.match(ics, /DTEND;VALUE=DATE:20261230\r\n/);
  assert.match(ics, /UID:LEVEL_1_GRO-2026-12-29@arogyarakshak/);
  assert.match(ics, /TRIGGER:-P2DT15H/);
  assert.match(ics, /TRIGGER:PT9H/);
  assert.match(ics, /DTSTAMP:20261214T050000Z/);
});

test("a deadline at a month or year end ends the all-day event on the next calendar day", () => {
  const ics = buildIcs([ev("LEVEL_2_BIMA_BHAROSA", "2026-12-31")], LABELS, "2026-12-14", NOW)!;
  assert.match(ics, /DTEND;VALUE=DATE:20270101/);
  const leap = buildIcs([ev("LEVEL_3_OMBUDSMAN", "2028-02-29")], LABELS, "2026-12-14", NOW)!;
  assert.match(leap, /DTEND;VALUE=DATE:20280301/);
});

test("completed steps and dates that have passed are left out; today is kept; nothing to add gives null", () => {
  const events = [ev("LEVEL_1_GRO", "2026-12-10", "COMPLETED"), ev("LEVEL_2_BIMA_BHAROSA", "2026-12-13"), ev("LEVEL_3_OMBUDSMAN", "2026-12-14")];
  const ics = buildIcs(events, LABELS, "2026-12-14", NOW)!;
  assert.equal((ics.match(/BEGIN:VEVENT/g) ?? []).length, 1);
  assert.match(ics, /20261214/);
  assert.equal(buildIcs([ev("LEVEL_1_GRO", "2026-12-10", "COMPLETED")], LABELS, "2026-12-14", NOW), null);
  assert.equal(buildIcs([], LABELS, "2026-12-14", NOW), null);
});

test("an unreal date or an unknown tier is skipped rather than written wrongly", () => {
  assert.equal(icsDate("2027-02-30"), null);
  assert.equal(icsDate("2028-02-29"), "20280229");
  assert.equal(buildIcs([ev("LEVEL_1_GRO", "2027-02-30")], LABELS, "2026-12-14", NOW), null);
  assert.equal(buildIcs([ev("OTHER", "2026-12-29")], LABELS, "2026-12-14", NOW), null);
});

test("text is escaped and long Hindi lines fold without splitting a character", () => {
  assert.equal(escapeText("a,b;c\\d\ne"), "a\\,b\\;c\\\\d\\ne");
  const long = "SUMMARY:" + "बीमा".repeat(40);
  const folded = fold(long);
  const enc = new TextEncoder();
  for (const line of folded.split("\r\n")) assert.ok(enc.encode(line).length <= 75, line);
  assert.equal(folded.replace(/\r\n /g, ""), long);
});
