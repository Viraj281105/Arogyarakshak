import type { GrievanceTimelineEvent } from "./types";

/**
 * "Add deadlines to my calendar" (week plan task 5.2): an iCalendar (.ics) file built in the browser from the
 * deadlines already on screen. Nothing is sent anywhere.
 *
 * Privacy rule: an event on a calendar can show on a lock screen, in a shared calendar or in a synced account. So
 * an event carries only a generic title and a generic description: no diagnosis, no insurer name, no claim or
 * policy number, no amount, and nothing from the letter. The person opens the app for the detail.
 */

/** A calendar title per tier, in the person's language (the caller passes `tr(...)` results). */
export interface CalendarLabels {
  summary: Record<string, string>;
  description: string;
}

/** Tiers worth a calendar entry; a completed step is not added, and neither is a date that has already passed. */
const SKIP_STATUS = new Set(["COMPLETED"]);

const pad = (n: number, w = 2) => String(n).padStart(w, "0");

/** iCalendar text values escape backslash, semicolon, comma and newline. */
export function escapeText(value: string): string {
  return value.replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\r?\n/g, "\\n");
}

/** Folds a content line to at most 75 octets (UTF-8) per line, never splitting a character. */
export function fold(line: string): string {
  const enc = new TextEncoder();
  const out: string[] = [];
  let current = "";
  let size = 0;
  let limit = 75;
  for (const ch of line) {
    const n = enc.encode(ch).length;
    if (size + n > limit) {
      out.push(current);
      current = "";
      size = 0;
      limit = 74; // a continuation line begins with one space
    }
    current += ch;
    size += n;
  }
  out.push(current);
  return out.join("\r\n ");
}

/** YYYY-MM-DD as an iCalendar DATE (YYYYMMDD), or null when it is not a real date. */
export function icsDate(iso: string): string | null {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso);
  if (!m) return null;
  const d = new Date(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])));
  return d.toISOString().slice(0, 10) === iso ? `${m[1]}${m[2]}${m[3]}` : null;
}

function nextDay(iso: string): string {
  const d = new Date(`${iso}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + 1);
  return icsDate(d.toISOString().slice(0, 10))!;
}

const stamp = (now: Date) =>
  `${now.getUTCFullYear()}${pad(now.getUTCMonth() + 1)}${pad(now.getUTCDate())}T${pad(now.getUTCHours())}${pad(now.getUTCMinutes())}${pad(now.getUTCSeconds())}Z`;

/** The calendar file for the deadlines still ahead, or null when there is none to add. `today` is an ISO date. */
export function buildIcs(events: GrievanceTimelineEvent[], labels: CalendarLabels, today: string, now: Date = new Date()): string | null {
  const lines: string[] = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//ArogyaRakshak//Deadlines//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH"];
  let count = 0;
  for (const ev of events) {
    const start = icsDate(ev.deadline_date);
    if (!start || SKIP_STATUS.has(ev.status) || ev.deadline_date < today) continue;
    const summary = labels.summary[ev.tier];
    if (!summary) continue;
    count += 1;
    lines.push(
      "BEGIN:VEVENT",
      `UID:${ev.tier}-${ev.deadline_date}@arogyarakshak`,
      `DTSTAMP:${stamp(now)}`,
      `DTSTART;VALUE=DATE:${start}`,
      `DTEND;VALUE=DATE:${nextDay(ev.deadline_date)}`,
      `SUMMARY:${escapeText(summary)}`,
      `DESCRIPTION:${escapeText(labels.description)}`,
      "TRANSP:TRANSPARENT",
      // Three days before at 09:00, and on the day at 09:00 (all-day events start at 00:00).
      "BEGIN:VALARM", "ACTION:DISPLAY", `DESCRIPTION:${escapeText(summary)}`, "TRIGGER:-P2DT15H", "END:VALARM",
      "BEGIN:VALARM", "ACTION:DISPLAY", `DESCRIPTION:${escapeText(summary)}`, "TRIGGER:PT9H", "END:VALARM",
      "END:VEVENT",
    );
  }
  if (count === 0) return null;
  lines.push("END:VCALENDAR");
  return lines.map(fold).join("\r\n") + "\r\n";
}
