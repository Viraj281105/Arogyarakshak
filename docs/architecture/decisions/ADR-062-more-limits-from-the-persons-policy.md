# ADR-062: Deductible, limit on the claim, limits on single items, and two rooms

- **Status:** Accepted (2026-12-27). Second part of plan item I8.
- **Date:** 2026-12-27
- **Builds on:** ADR-061, which left these cuts out

## Context
ADR-061 works out a part payment from the room limit and the co-payment the person reads in their policy. Four common cuts were missing.
One of them made an answer wrong, not only incomplete: two rooms at different rates were added together. Three days in a ward at ₹3,000 and
two in a single room at ₹8,000 come to exactly 5 × ₹5,000, so the panel said the room limit cut nothing. The limit cuts ₹6,000.

## Decision
1. **Two more fields: the deductible, and the most the policy pays for this claim.** Both come after the cuts on lines.
2. **The order is deductible, limit on the claim, co-payment. Another order is shown only when it alone fits.** The two wordings read for the
   prototype give no full order. The steps are numbered in the order used, and the panel says that policies differ.
3. **A limit on one item is written at that line.** It covers an ambulance, an implant or intensive care (a daily limit times the days). A line with
   its own limit is not lowered again by the room share, and is never offered as "not covered".
4. **Each room is held to the limit for its own days.** The days are read from the line ("Ward 3 days", also in Hindi and Marathi), come from a
   confirmed BillNyay count, or are typed. This is used only when the days add up to the stay. If they do not, the panel says so and takes the rooms
   together, as before. A room charge without days, such as nursing, is for the whole stay and is spread by days.
5. **The share for the other charges is the total room cut divided by the total room charge,** also with two rooms.
6. **Lines that were perhaps not covered are looked for in the usual order only.** Trying every order there as well would give more chance matches.
7. **A round sum is a question.** If no lines explain a cut that is a multiple of ₹5,000, the panel asks the person to look for a deductible. In the
   prototype's test round deductibles were the main false answer.

As in ADR-061: a fact not given is not used, no ground is raised, no provision is cited, and nothing is stored.

## Alternatives
- **Show every order.** With three facts that is up to six versions of each of three ways. Too much to read.
- **Separate fields for intensive care.** The limit at the line does the same without two more fields on a long form.
- **Share the other charges out by days in each room.** Neither a bill nor a policy we read says how.

## Consequences
- Trying other orders gives a wrong way more chances to fit within a rupee.
- A line cannot be held to its own limit and lowered by the room share. If an insurer does both, no calculation fits.
- The order, rule 3, rule 5 and the Hindi and Marathi wording are unreviewed (row 28 of `docs/validation/denial-rules-review.md`). Never tried on a real settlement.
- Still not handled: network tariffs, "reasonable and customary" reductions, a no-claim bonus or restored sum insured (the person writes the final limit).
