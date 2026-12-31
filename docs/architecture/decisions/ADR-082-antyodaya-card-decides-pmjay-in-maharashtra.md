# ADR-082: In Maharashtra an Antyodaya ration card decides PM-JAY

- **Status:** Accepted (2026-12-31). Completes plan item S3.
- **Date:** 2026-12-31
- **Builds on:** ADR-068 (deciding questions), ADR-073 (the Maharashtra orders). Changes the point about Antyodaya families under "Not settled" in ADR-073.

## Context
The order of 28 July 2023 (page 3, AB PM-JAY column) names three kinds of PM-JAY families in the state: families in the SECC list, families of the Antyodaya food scheme, and
others that the central government fixes on the state's recommendation. ADR-073 noted this but did not ask for the card, because "the official list decides it".

That left a wrong answer. A family with an Antyodaya card that was told "not on the list" heard "you do not qualify" for PM-JAY. The order of 4 November 2025 changes the treatments and
rates, not these groups (pages 1 and 2 read again).

## Decision
1. **One more question, "Is it an Antyodaya ration card?"**, only for a family known to live in Maharashtra with a ration card from there. Nobody is asked more than six questions.
2. **Yes:** the whole family qualifies for PM-JAY, with page 3 of the order as the source. Told "not on the list", it keeps the answer and gets the existing warning.
3. **Not known:** one step, "look at your ration card". Never a "no".
4. **Only in Maharashtra.** No source read here says it for another state, so the card decides nothing elsewhere.
5. **The colour stays unasked.** For MJPJAY the order accepts every card.
6. **Both checks agree.** `/eligibility` takes `antyodaya_ration_card`, and a test compares both checks for all 2,916 households.

## Links to official sites
Checked after ADR-081. The Maharashtra orders site states no condition for links. The home page of nha.gov.in links to beneficiary.nha.gov.in itself. The policy page of the National Health
Authority is on pmjay.gov.in, which did not answer on 31 December 2026, so **it is not read**.

## Alternatives
- **Treat the card as "one step" and send the family to the list.** Safer for us, but the order itself names the family, and the list can be wrong or late.
- **Ask everywhere in India.** Other states may have the same rule; none was read.

## Consequences
- An Antyodaya family is told it belongs to PM-JAY first and is not in both schemes, and asks the desk for its card.
- An older caller that sends "not on the list" without the card now hears "ambiguous" in Maharashtra, not "ineligible".
- Nobody at a scheme desk has confirmed that a family outside the list gets its card this way. The Hindi and Marathi sentences are unreviewed. Tested on invented households only.
