/** The words around a part payment worked out from the policy (ADR-061, ADR-062). They compare two amounts. They never say which way
 *  the insurer used, or that it was right or wrong. */
import type { Calculation, ChargeGroup, DeductionResult, LineFact, PolicyProblem } from '../shared/api-client';
import { inRupees } from '../shared/api-client';
import { msg } from '../translations/tr';

export interface Words {
  key: string;
  vars: Record<string, string | number>;
}
const words = (key: string, vars: Words['vars'] = {}): Words => ({ key, vars });

export const POLICY_PROBLEM: Record<PolicyProblem, string> = {
  ROOM_LIMIT: msg('Write the room limit in rupees for one day, for example 5000. If your policy gives a percentage of the sum insured, work it out first.'),
  ROOM_DAYS: msg('Write how many days you were in the room, for example 3. The room limit is for each day.'),
  CO_PAYMENT: msg('Write the co-payment as a percentage below 100, for example 10.'),
  DEDUCTIBLE: msg('Write the deductible in rupees, for example 10000. Write 0 if your policy has none.'),
  CLAIM_LIMIT: msg('Write the most your policy pays for this claim, in rupees, for example 50000.'),
};

export const GROUP_LABEL: Record<ChargeGroup, string> = {
  room: msg('Room and nursing'),
  related: msg('Doctor or treatment'),
  medicines: msg('Medicines'),
  other: msg('Other charge'),
};

export const LINE_FACT_LABEL: Record<LineFact, string> = {
  limit: msg('Most the policy pays for this item (₹)'),
  days: msg('Days for this charge'),
};
export const LINE_FACT_PROBLEM: Record<LineFact, string> = {
  limit: msg('Write the limit in rupees, for example 2000, or leave it empty.'),
  days: msg('Write the days as a number, for example 3, or leave it empty.'),
};

const METHOD_TITLE = {
  room_only: msg('If only the room charge is cut'),
  related_charges: msg('If doctors and treatment are cut by the same share as the room'),
  everything_but_medicines: msg('If everything except medicines is cut by the same share as the room'),
};
/** The title for a bill without a room cut: the co-payment alone, or the other limits as well. */
export function calculationTitle(c: Pick<Calculation, 'room_method' | 'steps'>): string {
  if (c.room_method) return METHOD_TITLE[c.room_method];
  return c.steps.every((s) => s.rule === 'co_payment' || s.rule === 'not_covered') ? msg('Your co-payment') : msg('The limits you wrote');
}

export const STEP_LABEL: Record<Calculation['steps'][number]['rule'], string> = {
  not_covered: msg('Lines not covered'),
  item_limit: msg('Line above its own limit'),
  room_limit: msg('Room charge above the limit'),
  same_share: msg('The same share of the other charges'),
  deductible: msg('Deductible'),
  claim_limit: msg('Above the limit on the claim'),
  co_payment: msg('Co-payment on what is left'),
};

const WHOLE_CLAIM = ['deductible', 'claim_limit', 'co_payment'];
/** Whether the order of the cuts on the whole claim matters in what is shown. */
export const orderMatters = (calculations: readonly Pick<Calculation, 'steps'>[]): boolean =>
  calculations.some((c) => c.steps.filter((s) => WHOLE_CLAIM.includes(s.rule)).length > 1);

/** What the total means beside the amount the insurer did not pay. */
export function fitText(c: Calculation): Words[] {
  const total = inRupees(c.total);
  const difference = inRupees(Math.abs(c.difference));
  if (c.fit === 'more') return [words(msg('Together {total}. That is {difference} more than the insurer cut, so this way does not fit.'), { total, difference })];
  if (c.fit === 'less') {
    const rest = words(msg('Together {total}. That leaves {difference} of the cut with no explanation.'), { total, difference });
    const many = words(msg('{count} different sets of lines could make up the rest. That is too many to point anywhere.'), { count: c.item_set_count ?? 0 });
    return c.item_set_count ? [rest, many] : [rest];
  }
  const fits = words(msg('Together {total}. This fits the amount the insurer did not pay.'), { total });
  const sets = c.item_sets?.length ?? 0;
  if (sets === 0) return [fits];
  if (sets === 1) return [fits, words(msg('It fits only if these lines were not covered as well:'))];
  return [fits, words(msg('It fits only if one of these {count} sets of lines was not covered as well. The steps use the first set.'), { count: sets })];
}

/** What to say about the policy facts themselves, before any calculation. */
export function policyNotes(result: Pick<DeductionResult, 'room_check' | 'room_days_found' | 'whole_percent' | 'round_sum' | 'outcome' | 'policy' | 'calculations'>): Words[] {
  const notes: Words[] = [];
  const policy = result.policy ?? {};
  if (result.room_check === 'no_room_line') notes.push(words(msg('No line on this bill was read as a room charge, so the room limit was not used. Check the groups below.')));
  if (result.room_check === 'within_limit') notes.push(words(msg('The room charge is within the limit you wrote, so the room limit cuts nothing.')));
  if (result.room_days_found) {
    notes.push(words(msg('The days on the room lines add up to {found}, but you wrote {days}. So all rooms were taken together, which can hide one room above the limit. Check the days.'), { found: result.room_days_found, days: policy.room_days ?? 0 }));
  }
  if (policy.claim_limit && !result.calculations?.some((c) => c.steps.some((s) => s.rule === 'claim_limit'))) {
    notes.push(words(msg('The bill does not go above the limit on the claim that you wrote, so that limit cuts nothing.')));
  }
  if (result.whole_percent) {
    notes.push(words(msg('The cut is {percent}% of your bill. Check whether your policy has a co-payment of {percent}%, and write it above if it does.'), { percent: result.whole_percent }));
  }
  if (result.round_sum) {
    notes.push(words(msg('The cut is exactly {amount}. Check whether your policy has a deductible of that amount, and write it above if it does.'), { amount: inRupees(result.round_sum) }));
  }
  const given = [policy.room_limit_per_day, policy.co_payment_percent, policy.deductible, policy.claim_limit].some((n) => n != null);
  if (result.outcome === 'no_match' && !given && notes.length === 0) {
    notes.push(words(msg('Look in your policy for a room rent limit, a co-payment, a deductible or a limit on the claim. If you write it above, we work out what it would cut.')));
  }
  return notes;
}
