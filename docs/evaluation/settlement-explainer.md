# Settlement explainer (B3): prototype and test

**Status: prototype. Not in the app, and not tested on any real settlement.**
Since 2026-12-27 the app has a simpler tool that uses two results of this test (ADR-061, ADR-062): it asks for the room limit, the co-payment and other limits, and the
person can correct the group of each line. It works forwards from those facts and does not use this solver.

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
**Correction, 2026-12-22:** circular 151/06/2020 was replaced on 29 May 2024. It is item 19 in Annexure-6 of circular
IRDAI/HLT/CIR/PRO/84/5/2024, read on irdai.gov.in. No rule taking its place was found in that circular, its annexure or the 2024
regulations. The first version of the explainer pointed people to it as if it were in force. It now asks for the policy clause instead.
A policy may still limit the cut to related charges, as New India's does, because its own wording says so.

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

## Result (seed 20261222, run once on 2026-12-22 after commit `f621531`)

Full numbers: `settlement-explainer-result.json`. 4,800 invented cuts from known rules and 4,800 from unknown ones.

| Policy | Bill categories | True combination missing (limit 20%) | Median listed (limit 3) | Unknown rule explained without a warning (limit 10%) | Verdict |
|---|---|---|---|---|---|
| Not known | Correct | 4.5% to 5.8% | 1 | 7.5% to 9.2% | Pass |
| Room limit and co-payment known | Correct | 0% to 0.5% | 1 | 0% to 0.3% | Pass |
| Not known | 10% of lines wrong | **23.0% to 33.3%** | 1 | 6.5% to 8.7% | **Fail** |
| Room limit and co-payment known | 10% of lines wrong | **19.0% to 40.5%** | 1 | 0% to 1.0% | **Fail** (15 lines passes) |

Each range covers 15, 30 and 45 bill lines.

**What this says**
- **The arithmetic points somewhere.** With correct categories, the true combination is almost always listed, and usually alone.
- **The categories decide everything.** Putting one line in ten in the wrong category is enough to fail. The answer is then missing, but
  rarely misleading: at most 2.2% of bills had the true answer missing with no warning. The person has to check the categories first.
- **Two facts from the policy remove nearly all false answers.** The room limit and the co-payment should be asked for first.
- **The items themselves often stay unknown.** When items were cut and the policy was not known, the exact items were pinned down in 86% of
  15-line bills and 31% of 45-line bills. The screen must give the total and ask for the list, not name items as the ones cut.
- **The warning has a cost.** With correct categories, up to 15% of cuts from known rules also got the "could be chance" warning. With 10% of
  lines in the wrong category it was up to 41%.
- **Round deductibles are the main false answer.** About 30% of them are explained as something else when the policy is not known, because
  Rs 10,000 is also five days at Rs 2,000 over a room limit. No threshold fixes this. A question about a deductible would.

**Added after the plan was written:** the columns for a missing answer without a warning, the true setting, and certain items. None is a
pass limit. The weight of the "unknown rule" was chosen on seed 1.

**Limits.** Invented bills only. The generator and the solver have the same author and nearly the same rules, and the invented insurer often
cuts items in the ways the solver favours. Prices, how often each rule applies and the 10% error rate are assumptions. This passes the
prototype stage only. It does not decide B3: the roadmap's test on real settlements does.

## What would be needed before it reaches the app
1. The real test: 30 to 40 consented, redacted settlements, sealed before scoring.
2. A way to fill in bill categories that the person checks. Kadi does not give these categories today.
3. The amount paid as a confirmed fact (ADR-041 allows it; no screen saves it yet).
4. A lawyer's reading of which charges a room limit may reduce, now that the 2020 circular is replaced.

## Running it
`PYTHONPATH=apps/api python scripts/evaluate_settlement.py --seed 1`. Do not tune against seed 20261222: it is spent.
