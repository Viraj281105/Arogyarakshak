# ADR-060: Ask one missing fact at a time, and only while it can change the result

- **Status:** Accepted (2026-12-27). Plan item I4.
- **Date:** 2026-12-27
- **Builds on:** ADR-033 (three outcomes, no score), ADR-041 (claim record), ADR-045, ADR-046, ADR-059

## Context
"More information needed" ended in a list of facts to find. The person had to match each point to a field in a long form,
and could not tell which ones still mattered. Some points can be answered in the app; others only by the insurer or the hospital.

## Decision
1. **The server says what to ask.** The result of `analyze` has `open_questions`: an ordered list of request fields.
   A fact is listed only if an answer to it can still change the provisions found, or sends the person to another rule.
2. **The rules decide that, not a second list.** `bimanyay/open_questions.py` runs every possible set of answers through
   `audit_claim_denial` and compares the results. It takes about 2 ms. A new rule is covered as soon as its field is listed in `_unknown`.
3. **The apps show one question.** The answer goes into the form, where it can be seen and changed, and the check runs again.
   "I am not sure" goes to the next question. The shared logic is `packages/api-client/src/openQuestions.ts`.
4. **No question says which answer helps.** The answers go into a letter to the insurer, so they must be true, not useful.
5. **It always ends in something to do:** a question; or, after "I am not sure", the first fact to find out and a button to be
   asked again; or a statement that no other answer in the app can change the result, with the first fact to find out if
   information is still needed.
6. **One saved record.** Each answer runs the check again, so a check without a case now replaces the account's earlier record
   for the same policy number, as a check in a case already did (ADR-041). Nothing reads these records; they were extra copies of health details.

## Alternatives
- **A fixed list of questions per type.** Simpler, but it repeats the rules in a second place, and asks for facts that no longer matter.
- **All open questions at once.** That is the form as it was.
- **A language model that asks.** It could ask for things no rule uses, or lead the person to an answer. Not needed.

## Consequences
- The amount paid is not asked: only one value can fit the other two amounts, so a mismatch is explained instead.
- Letting the person see the outcome change after each answer could invite trying answers out. The panel says the answer may be used in
  the letters; it cannot prevent it.
- The follow-up letter (`/follow-up`) does not have these questions yet.
- On the phone, an answer given without a connection is kept in the form and can be tried again; it is not queued.
- Hindi and Marathi wording is unreviewed. No practitioner has reviewed the rules or the order of the questions.
