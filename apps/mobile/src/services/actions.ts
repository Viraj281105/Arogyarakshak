// Action and resolution records of a case (ADR-031), as on the web (issue 190): what the person chose to do and
// what they say happened since. Wording states the person's own record; nothing here says "submitted",
// "accepted" or "approved", and the app sends nothing to any institution.
import { apiClient } from '../api/client';
import { caseActionPaths } from '../shared/api-client/accounts';
import type { ActionCreate, ActionEventCreate, ActionModule, ActionStatus, CaseAction, CaseActionList, ContactMethod } from '../shared/api-client/accounts';
import { msg } from '../translations/tr';

export const STATUS_LABEL: Record<ActionStatus, string> = {
  planned: msg('Chosen, not done yet'),
  draft_prepared: msg('Draft prepared'),
  sent: msg('You marked this as sent'),
  awaiting_response: msg('Awaiting a response'),
  response_received: msg('Response received (your record)'),
  further_action_needed: msg('Further action needed'),
  resolved: msg('Resolved, confirmed by you'),
  partially_resolved: msg('Partly resolved'),
  unresolved: msg('Not resolved'),
  closed: msg('Closed without resolution'),
  withdrawn: msg('Withdrawn by you'),
};

/** The choices offered under "What happened?". */
export const EVENT_LABEL: Record<ActionStatus, string> = {
  planned: msg('I will do this after all'),
  draft_prepared: msg('I prepared a draft'),
  sent: msg('I sent or raised it'),
  awaiting_response: msg('I am waiting for a reply'),
  response_received: msg('I received a reply'),
  further_action_needed: msg('More action is needed'),
  resolved: msg('It is resolved'),
  partially_resolved: msg('It is partly resolved'),
  unresolved: msg('It was not resolved'),
  closed: msg('Close it'),
  withdrawn: msg('I withdraw it'),
};

export const NEXT_HINT: Record<ActionStatus, string> = {
  planned: msg('Prepare what you need. Record the day you send or raise it.'),
  draft_prepared: msg('Read the draft, correct it and send it yourself. Then record the day.'),
  sent: msg('Keep any reference number. Record the reply when it arrives.'),
  awaiting_response: msg('If no reply comes, follow up in writing and record that too.'),
  response_received: msg('Read the reply. Record whether it settles your question.'),
  further_action_needed: msg('Decide the next step: follow up, take it to the next level, or get help.'),
  resolved: msg('Keep the documents. Reopen this if something changes.'),
  partially_resolved: msg('Note what is still open. You can reopen this.'),
  unresolved: msg('You can follow up again or take it to the next level.'),
  closed: msg('You can reopen this later.'),
  withdrawn: msg('You can plan this again later.'),
};

export const CONTACT_LABEL: Record<ContactMethod, string> = {
  in_person: msg('In person'),
  phone: msg('Phone'),
  email: msg('Email'),
  letter: msg('Letter'),
  online_portal: msg('Online portal'),
  other: msg('Other'),
};

/** The same rules as the web: these need the day; these ask for an amount. */
export const NEEDS_DATE: ReadonlySet<ActionStatus> = new Set<ActionStatus>(['sent', 'response_received']);
export const ASKS_AMOUNT_CORRECTED: ReadonlySet<ActionStatus> = new Set<ActionStatus>(['response_received', 'resolved', 'partially_resolved']);

export interface EventFields {
  day: string;
  note: string;
  institution: string;
  method: ContactMethod | '';
  amount: string;
}

export type EventProblem = 'DAY_REQUIRED' | 'DAY_INVALID' | 'AMOUNT_INVALID';

/** A real calendar date written YYYY-MM-DD (not 2026-02-30). */
export function isRealDay(value: string): boolean {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  if (!m) return false;
  const [y, mo, d] = [Number(m[1]), Number(m[2]), Number(m[3])];
  const date = new Date(Date.UTC(y, mo - 1, d));
  return date.getUTCFullYear() === y && date.getUTCMonth() === mo - 1 && date.getUTCDate() === d;
}

/**
 * What to send for "this is what happened", or what is wrong with it. Contact details are kept only for "sent", the
 * amount only where it is asked, exactly as on the web; blank means not given, never zero.
 */
export function buildEvent(next: ActionStatus, f: EventFields): { body: ActionEventCreate } | { problem: EventProblem } {
  const day = f.day.trim();
  if (NEEDS_DATE.has(next) && !day) return { problem: 'DAY_REQUIRED' };
  if (day && !isRealDay(day)) return { problem: 'DAY_INVALID' };
  const asksAmount = ASKS_AMOUNT_CORRECTED.has(next);
  let amount: number | null = null;
  if (asksAmount && f.amount.trim() !== '') {
    amount = Number(f.amount);
    if (!Number.isFinite(amount) || amount < 0) return { problem: 'AMOUNT_INVALID' };
  }
  const asksContact = next === 'sent';
  return {
    body: {
      status: next,
      occurred_on: day || null,
      note: f.note.trim() || null,
      institution: asksContact && f.institution.trim() ? f.institution.trim() : null,
      contact_method: asksContact && f.method ? f.method : null,
      amount_corrected: amount,
    },
  };
}

export const listActions = (caseId: string): Promise<CaseAction[]> =>
  apiClient.get<CaseActionList>(caseActionPaths.list(caseId)).then((body) => body.actions);

export const createAction = (caseId: string, body: ActionCreate): Promise<CaseAction> =>
  apiClient.post<CaseAction>(caseActionPaths.list(caseId), body);

export const recordActionEvent = (caseId: string, actionId: string, body: ActionEventCreate): Promise<CaseAction> =>
  apiClient.post<CaseAction>(caseActionPaths.events(caseId, actionId), body);

export const deleteAction = (caseId: string, actionId: string): Promise<void> =>
  apiClient.delete<void>(caseActionPaths.one(caseId, actionId));

export type { ActionModule };
