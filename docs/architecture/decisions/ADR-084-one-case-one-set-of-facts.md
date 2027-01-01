# ADR-084: One case, one set of facts

- **Status:** Accepted (2027-01-01). Plan item K6.
- **Date:** 2027-01-01
- **Builds on:** ADR-041 (the facts of a case), ADR-069 and ADR-077 (only confirmed values are used). It answers the question left open in ADR-076: saving the day of the complaint.

## Context
Each module asked for what it needed, also when another module of the same case had been told already. The state was asked by SchemeSetu and again before the Ombudsman's office. The day of the
complaint had to be typed again on every visit. A refused cashless request asked for the insurer, the reason and the date of a letter that was already confirmed.

## Decision
1. **Two more facts:** `complaint_sent_on` (a real day, not in the future) and `home_state` (one of the 36 states and union territories of the server's own list).
2. **A known fact stands in an ordinary field, marked "from your case".** What the person types there wins, also when they empty the field. Nothing is sent before the person presses the button
   that sent it before.
3. **The state is offered, not assumed.** SchemeSetu still asks the question, with the saved state chosen, and the person says yes to it. "I don't know" leaves the saved state alone.
4. **Where a fact is reused now:**

   | Asked in | Comes from |
   |---|---|
   | SchemeSetu: the state | `home_state` |
   | BimaNyay, after the complaint: the state, the day of the complaint, the claim for repayment | `home_state`, `complaint_sent_on`, `repayment_claim_sent` |
   | BimaNyay, part payment: the co-payment or the most the policy pays | the limit given for the rejection on the same page |
   | DaaviSetu, refused request: insurer, reason, date | `insurer_name`; `stated_reason` and `letter_date` only when the saved letter is not about another kind of refusal |
   | DaaviSetu, coverage warnings: the day of admission, after an accident | `admission_date`, `treatment_after_accident` |

5. **The answer about repayment is kept once from the step after the complaint.** A later change there would read as a change in what the first letter rested on.
6. **Only facts an appeal rests on count as "changed"** when the follow-up asks for the day of the first appeal. Before, a changed hospital city also set off that question.
7. **On the phone a screen reads the facts again when it comes back into view,** because the tabs stay open. Only what changed meanwhile is filled in.

## Left out on purpose
- **The other answers of the household check** (ration card, age, special groups) and the income: only SchemeSetu asks for them.
- **The patient's name:** not a fact of the case, so that it is stored in one place less.
- **A court case, the insurer's second letter:** they belong to one step of the dispute, and the answer can change.
- **The diagnosis is not put into SchemeSetu's "medical need".** That field decides nothing, and the server already looks at the case when it is empty. Filling it would only send a diagnosis once more.

## Consequences
- The texts that promised "stores nothing" in SchemeSetu and "the dates and the state are not saved" in BimaNyay are changed, in three languages. The Hindi and Marathi texts are unreviewed.
- The state and the day of the complaint are shown on the case page (phone: on the BimaNyay screen) and can be removed there. They go when the case goes.
- Without an open case nothing is kept, as before.
- No migration: the table of facts does not limit the keys.
- The phone build leaves out five more unused parts of its libraries to stay within its size limit (`docs/development/performance-budgets.md`).
