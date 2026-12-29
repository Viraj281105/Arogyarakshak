import type { components } from '../shared/api-client';

/** What the person says about a refused cashless request. Everything may stay open: BimaNyay asks for what is missing. */
export interface RefusalForm {
  insurer: string;
  reason: string;
  /** Year-month-day, as typed. */
  date: string;
  whole: 'yes' | 'no' | 'unknown';
}

/** A real calendar day written as year-month-day. */
function isDay(text: string): boolean {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(text)) return false;
  const day = new Date(`${text}T00:00:00Z`);
  return !Number.isNaN(day.getTime()) && day.toISOString().startsWith(text);
}

/** The request, or null when the date is not a day. What is not known is sent as null, never as "no". */
export function refusalBody({ insurer, reason, date, whole }: RefusalForm): components['schemas']['RefusedRequest'] | null {
  const day = date.trim();
  if (day && !isDay(day)) return null;
  return {
    insurer_name: insurer.trim() || null,
    reason: reason.trim() || null,
    letter_date: day || null,
    whole_amount_refused: whole === 'unknown' ? null : whole === 'yes',
  };
}
