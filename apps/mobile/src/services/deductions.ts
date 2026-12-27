/**
 * Part payment (roadmap 4.4): which lines of the person's own itemised bill add up to what the insurer deducted.
 * The web app has the same panel (apps/web/app/lib/deductions.ts). POST /api/v1/bimanyay/deductions/match does
 * the arithmetic and stores nothing; the bill lines and the result live in component state only. It makes no
 * finding about the insurer, and neither does anything written here.
 */
import { api } from '../api';
import { billFromAudit, type BillLine, type DeductionResult } from '../shared/api-client';
import { msg } from '../translations/tr';

/** The API's limits (bimanyay/deductions.py). */
export const MAX_BILL_LINES = 500;
const MAX_DESCRIPTION_CHARS = 200;

const toAsciiDigits = (s: string) => s.replace(/[०-९]/g, (d) => String(d.charCodeAt(0) - 0x0966));

const AMOUNT = /(?:₹|rs\.?|inr)?\s*(\d[\d,]*(?:\.\d{1,2})?)\s*(?:\/-)?/i;
const AMOUNT_ONLY = new RegExp(`^${AMOUNT.source}$`, 'i');
/** A description, a separator, then the amount that ends the line. */
const LINE = new RegExp(`^(.*?\\S)(?:\\s*[:|=]\\s*|\\s+[-–]\\s+|\\s+)${AMOUNT.source}$`, 'i');

/** One typed amount ("₹ 2,500.50", "Rs. 450/-"), or null when it is not exactly one amount. */
export function parseAmount(text: string): number | null {
  const found = AMOUNT_ONLY.exec(toAsciiDigits(text.trim()));
  return found ? Number(found[1].replace(/,/g, '')) : null;
}

/** The pasted bill, one item a line with its amount at the end. `unread` holds the 1-based numbers of lines that
 *  have no description or no amount: they are shown to the person, never dropped without saying. */
export function parseBillLines(text: string): { lines: BillLine[]; unread: number[] } {
  const lines: BillLine[] = [];
  const unread: number[] = [];
  text.split(/\r?\n/).forEach((raw, i) => {
    const row = toAsciiDigits(raw.trim());
    if (!row) return;
    const found = LINE.exec(row);
    if (!found) return void unread.push(i + 1);
    lines.push({ description: found[1].slice(0, MAX_DESCRIPTION_CHARS), amount: Number(found[2].replace(/,/g, '')) });
  });
  return { lines, unread };
}

/** The parsed bill with what the panel says about it before anything is sent. */
export function readBill(text: string): { lines: BillLine[]; unread: number[]; total: number; tooMany: boolean } {
  const { lines, unread } = parseBillLines(text);
  return { lines, unread, total: lines.reduce((sum, l) => sum + l.amount, 0), tooMany: lines.length > MAX_BILL_LINES };
}

/** Bill lines taken from the person's case, in the same form they could have typed. */
export function linesAsText(lines: BillLine[]): string {
  return lines.map((l) => `${l.description.replace(/\s+/g, ' ')}: ${l.amount}`).join('\n');
}

export type CaseBill = Omit<ReturnType<typeof billFromAudit>, 'lines'> & { text: string };

/** The case's bill from its audit: lines as text, their kinds, and the days it gives for the room. Null when the case has none.
 *  Rejects when it cannot be fetched. */
export async function caseBill(caseId: string): Promise<CaseBill | null> {
  const audit = await api.billnyay.audit(caseId);
  if (audit.audit_items.length === 0) return null;
  const { lines, kinds, facts, roomDays } = billFromAudit(audit.audit_items);
  return { text: linesAsText(lines), kinds, facts, roomDays };
}

/** The answer about the lines as an interface sentence and its values. Null when no lines add up but a calculation from the
 *  policy fits: then that is the answer. */
export function outcomeText(result: Pick<DeductionResult, 'outcome' | 'match_count' | 'calculations'>): { key: string; vars: Record<string, number> } | null {
  if (result.outcome === 'no_match' && result.calculations?.some((c) => c.fit === 'exact')) return null;
  const vars: Record<string, number> = { count: result.match_count ?? 0 };
  switch (result.outcome) {
    case 'one_match':
      return { key: msg('One set of lines on your bill adds up to the amount deducted.'), vars };
    case 'several_matches':
      return { key: msg('{count} different sets of lines add up to this amount, so the numbers alone cannot say which the insurer meant.'), vars };
    case 'too_many':
      return { key: msg('{count} sets of lines add up to this amount. That is too many to point anywhere.'), vars };
    default:
      return { key: msg('No lines add up to this amount. The insurer may have used a percentage, a limit or a room-rent proportion.'), vars };
  }
}
