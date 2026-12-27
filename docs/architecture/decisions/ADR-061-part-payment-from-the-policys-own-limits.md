# ADR-061: Work out a part payment from the limits the person reads in their policy

- **Status:** Accepted (2026-12-27). Plan item I8.
- **Date:** 2026-12-27
- **Builds on:** ADR-040 and ADR-048 (BillNyay's kinds of charge), ADR-042 (dated rules), the settlement prototype (`docs/evaluation/settlement-explainer.md`)

## Context
The part-payment panel could only add up lines of the bill. Many cuts are not a sum of lines: a co-payment is a percentage, and a
room limit can lower other charges by the same share. The panel said so and stopped there.

The B3 prototype works backwards: it tries every rule and setting that could give the amount paid. Its own test showed the limits of
that. With one line in ten in the wrong group it missed the true answer in up to 40% of invented bills, and round deductibles were
explained as something else. The same test showed that two facts from the policy remove nearly all false answers: the room limit and
the co-payment.

## Decision
1. **Work forwards, from facts the person gives.** They type the room limit for a day, the days, and the co-payment. A rule they did not
   give is not used. The one exception is a question: if the cut is a round percentage of the bill, the panel asks them to look for a co-payment.
2. **Show three ways of applying a room limit, not one.** Only the room; the room, doctors and treatment; everything except medicines. The
   wordings read for the prototype differ, and IRDAI's 2020 circular on this was replaced in 2024 with nothing found in its place. The
   panel says that the person's own policy decides. **This is not a ground for an appeal**, and no provision is cited.
3. **Every step is written as a sum**, with the figures it uses: "₹60,000 × ₹15,000 ÷ ₹40,000 = ₹22,500". Order: lines not covered, room limit,
   the same share of other charges, co-payment on what is left. Half a paisa is rounded up, as a person would.
4. **Each total is compared with the cut:** it fits within one rupee, leaves a rest, or is more. A rest is looked for among the other lines
   (one line, two lines, or all possible consumables together). More than five possible sets are counted, not listed.
5. **BillNyay's kinds sort the lines, and the person can correct them.** `kind` travels with each line; `group` is the person's choice and wins.
   Typed lines are sorted by the same word list. Intensive care is left out of the room, because it often has its own limit.
6. **The days are taken from the bill** when every room line that gives them says the same. They land in a field that can be corrected.
7. **Nothing is stored,** as before: `POST /bimanyay/deductions/match` answers and forgets.

## Alternatives
- **Connect the prototype.** It guesses the policy. It stays unwired until it is tested on real settlements.
- **Choose one way of applying the room limit.** No rule in force that we could read settles which.
- **Read the limits from the policy document.** That is I5; it can fill these fields later.

## Consequences
- A wrong group gives a wrong sum. The groups are shown and can be changed, and a missing room charge is said.
- Two unrelated lines can make up a rest by chance, more easily on a long bill. The panel says "it fits only if", never "this is what they did".
- Not handled here: deductibles, limits on single items or on intensive care, a limit on the whole claim, two rooms at different rates. **Added in ADR-062.**
  A room limit as a percentage is not handled (the person works out the rupees).
- The word list, the three ways and the Hindi and Marathi wording are unreviewed. Never tried on a real settlement.
