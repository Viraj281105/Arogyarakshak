/** The words around a part payment worked out from the policy (ADR-061). They compare two amounts. They never say which way
 *  the insurer used, or that it was right or wrong. */
import type { Calculation, ChargeGroup, DeductionResult, PolicyProblem } from '../shared/api-client';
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
};

export const GROUP_LABEL: Record<ChargeGroup, string> = {
  room: msg('Room and nursing'),
  related: msg('Doctor or treatment'),
  medicines: msg('Medicines'),
  other: msg('Other charge'),
};

const METHOD_TITLE = {
  room_only: msg('If only the room charge is cut'),
  related_charges: msg('If doctors and treatment are cut by the same share as the room'),
  everything_but_medicines: msg('If everything except medicines is cut by the same share as the room'),
};
export const calculationTitle = (c: Pick<Calculation, 'room_method'>): string => (c.room_method ? METHOD_TITLE[c.room_method] : msg('Your co-payment'));

export const STEP_LABEL: Record<Calculation['steps'][number]['rule'], string> = {
  not_covered: msg('Lines not covered'),
  room_limit: msg('Room charge above the limit'),
  same_share: msg('The same share of the other charges'),
  co_payment: msg('Co-payment on what is left'),
};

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
export function policyNotes(result: Pick<DeductionResult, 'room_check' | 'whole_percent' | 'outcome' | 'policy'>): Words[] {
  const notes: Words[] = [];
  if (result.room_check === 'no_room_line') notes.push(words(msg('No line on this bill was read as a room charge, so the room limit was not used. Check the groups below.')));
  if (result.room_check === 'within_limit') notes.push(words(msg('The room charge is within the limit you wrote, so the room limit cuts nothing.')));
  if (result.whole_percent) {
    notes.push(words(msg('The cut is {percent}% of your bill. Check whether your policy has a co-payment of {percent}%, and write it above if it does.'), { percent: result.whole_percent }));
  } else if (result.outcome === 'no_match' && result.policy?.room_limit_per_day == null && result.policy?.co_payment_percent == null) {
    notes.push(words(msg('Look in your policy for a room rent limit or a co-payment. If you write it above, we work out what it would cut.')));
  }
  return notes;
}
