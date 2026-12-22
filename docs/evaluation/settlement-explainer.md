# Settlement explainer (B3): prototype and test

**Status: prototype. Not in the app, and not tested on any real settlement.**

An insurer pays less than the bill and often does not say why. The explainer takes the bill lines and the amount paid and
lists every combination of common policy rules that gives exactly that amount. It never says which one the insurer used, or
that the insurer was right or wrong.

## Rules it knows

| Rule | What it does | Source |
|---|---|---|
| Items not covered | Removes some non-medical items or consumables | IRDAI/HLT/REG/CIR/176/09/2019, List I |
| Room limit, room only | Cuts the room charge above the daily limit | Any policy with a room limit |
| Room limit, related charges | Also cuts doctors', theatre and procedure charges by the same share. Not medicines, consumables, implants, devices, tests or ICU | IRDAI/HLT/REG/CIR/151/06/2020, paras 3 to 7; New India Flexi Floater wording, p. 1-2 |
| Room limit, wide | Cuts everything except medicines by the same share | SBI General Arogya Sanjeevani wording, p. 12 |
| Limit on the whole claim | Pays at most a fixed amount (a sub-limit or the sum insured) | Both wordings |
| Co-payment | Takes a percentage of what is left, last | SBI General wording, clause 9.3 |

The circular and its lists were read in taxguru.in copies, not on IRDAI's own site. The two wordings were read as PDFs from the
insurers' sites. Neither states one full order for all the cuts; only "co-payment last, on the admissible amount" is stated.
The circular applies to products filed from 1 October 2020 and to existing ones from renewal after 1 April 2021. Whether a
wide cut breaks it depends on the policy, so the explainer raises it as a question.

**Not covered:** deductibles, ICU limits, limits on single items, network tariffs, "reasonable and customary" reductions, and
two hospital rooms at different rates.

## Test plan, written before the solver (2026-12-22)

Bills, policies and cuts are invented by a generator that does its own arithmetic and does not call the solver.

**What counts as the true answer.** The rules that changed the amount: if removing a rule gives the same payment, it is not
part of the answer. A limit that hides a room cut leaves only the limit to be found.

| Measure | Pass | Where the limit comes from |
|---|---|---|
| True combination of rules is missing from the list | at most 20% | Roadmap B3 |
| Median number of combinations listed | at most 3 | Roadmap B3 |
| A cut from a rule it does not know is still given an explanation without a warning | at most 10% | Set here |

**Conditions:** 15, 30 and 45 bill lines; policy unknown, or room limit and co-payment known; bill categories correct, or 10% of
lines put in the wrong category. 400 bills each. Known-rule cuts and unknown-rule cuts are scored separately.

**Seeds:** 1 for building and tuning. Seed 20261222 is run once, after the solver is finished, and its result stands.

**What this cannot show:** how often real insurers use each rule, whether real bills can be put into these categories, or whether
patients understand the answer. The generator and the solver share one author and the same list of rules, so the results are an
upper limit. The roadmap's real test needs 30 to 40 consented settlements.
