# ADR-076: The whole dispute after the first complaint

- **Status:** Accepted (2026-12-29). Plan item I6 (`docs/planning/module-depth-plan.md`, section 5).
- **Date:** 2026-12-29
- **Builds on:** ADR-041 (dated case facts), ADR-058 (source pack), ADR-059 (only confirmed values), ADR-060 (one question at a time)

## Context
BimaNyay stopped after the first letters. The insurer's answer came back days later, and the only help then was a follow-up letter. Nothing said what to do next, whether the Insurance
Ombudsman could take the case, which of its offices is the right one, what to attach, or what to expect at a hearing.

## Decision
1. **One call plans the dispute:** `POST /api/v1/bimanyay/dispute`. The person says when the complaint was sent and what the insurer answered: nothing yet, refused, paid part, asked for papers, or paid.
2. **One next step.** It follows from that answer and the calendar, by fixed rules in `bimanyay/dispute.py`. No language model takes part.
3. **A missing fact becomes a question, not a guess.** Whether the reason is new, whether a court has the case, whether a repayment claim was sent, and the state are asked one at a time.
4. **A new reason never replaces the first one.** Both are kept side by side and both are answered in the statement. The rule used against the first reason is not lost.
   Answering a new reason first is our suggestion, not a rule, and the screen says so. The Ombudsman statement stays available next to it, so nobody is sent in circles.
5. **The Ombudsman's conditions are shown one by one with their rule:** 14(3)(a) complaint first, 14(3)(b) one year, 14(4) late, 14(5) no court, 13(1)(b) refused claims, 17(3)(ii) largest award.
   A state is met, not met, unknown or a note. The app never says that the Ombudsman will accept the case.
6. **Two readings of the year.** Rule 14(3)(b) counts from the insurer's answer or from one month of silence. When counting from an earlier letter gives an earlier end, that day is shown too as the safer one.
7. **The office comes from the official list only,** copied by hand from https://www.cioins.co.in/ombudsman on 29 December 2026: 18 offices. When several offices share a state, all are shown with the
   list's own words for their area, and nothing is chosen. The page link and the date we read it stand beside every address.
8. **Hearing notes are for the person's own use.** They hold facts the person checked and questions we think may be asked, marked as our own list. The browser prints them; no file is made.
9. **Nothing is stored.** The dates, the state and the letters exist only for the call and on the open page. The metric counts the step only. (Since ADR-084 the day of the complaint, the state and the answer about repayment are kept with the case.)
10. The web's follow-up panel is replaced. `/follow-up` stays, because phones with an older version use it.

## Consequences
- A person must tell the app again what happened when they come back: the complaint date and the answer are not saved. Saving them needs a decision of its own. (Taken for the complaint date in ADR-084.)
- The office list is dated data. It is in `reference_sets.py` and must be looked at again 90 days after it was read, or a release stops.
- The phone has its own screen since 29 December 2026. Its hearing notes go to the share sheet instead of the print dialog.
- The Hindi and Marathi wording is unreviewed, and no lawyer has checked the steps or the questions for the hearing.

## Alternatives
- *Let the model decide the next step.* It cannot be tested case by case, and a wrong deadline does harm.
- *Pick the office from the district.* The Mumbai and Thane lists go by ward. A wrong choice costs time; two addresses with their areas do not.
- *Give a chance of success.* No data supports one.

## Not covered
The daily penalty for an award that is not paid (circular 117/9/2024, item VI.4), IRDAI's circular of 23 July 2026 on insurers' notes to the Ombudsman (not opened), and the text of the two ward lists (linked only).
