# ADR-042: A rule is used only for a letter it was in force for

- **Status:** Accepted (2026-12-22). The maintainer asked for item B2 of the roadmap.
- **Date:** 2026-12-22
- **No insurance lawyer has reviewed these dates.** The roadmap asks for that review; it needs a person.

## Context
BimaNyay applied the 60-month moratorium and paragraph 17 to every letter, whatever its date. The 60-month rule began in 2024;
before that IRDAI's guidelines said eight years. An older letter could therefore get a ground that did not exist when it was
written. Nothing in the code recorded when a rule began or ended, or that a circular had been replaced.

Read on 2026-12-22 in PDFs from irdai.gov.in, unless stated:

| Rule | Reference | In force | Note |
|---|---|---|---|
| Moratorium of 60 months | Insurance Products Regulations 2024, Schedule III, clause 8; circular 84/5/2024, para 13 | 1 April 2024 | Existing products had until 30 September 2024. A raised sum insured has its own 60 months |
| Moratorium of eight years | Guidelines 177/09/2019, Chapter VI, clause 3 | 1 October 2019 to 31 March 2024 | Existing products until 30 September 2020 |
| Committee approval, naming the terms, documents from the hospital | Circular 84/5/2024, para 17 | 29 May 2024 | In force at once |
| Delayed intimation | Circular 149/06/2017 | June 2017 | Not on the list of replaced circulars |
| Room-rent deduction only from related charges | Circular 151/06/2020 | 1 October 2020 to 28 May 2024 | **Replaced** (Annexure-6, item 19). Text read in a copy |
| Grievance answered in two weeks | Circular 117/9/2024 | 5 September 2024 | Circular not read; its date is used |

Regulation 9(3) keeps insurance contracts made before the 2024 regulations valid.

## Decision
1. `packages/bimanyay/bimanyay/dated_rules.py` holds each rule's reference, dates, exceptions, where it was read and who reviewed it.
2. The date that counts is the date on the insurer's letter.
3. **No date means unknown, and unknown is never counted in the person's favour** (ADR-033). The app asks for the date.
4. The 60-month ground needs a letter from 1 October 2024 or later. For an older letter the app names both periods and asks which one the
   policy states. It does not claim the eight-year rule as a ground.
5. With the ground, the app now says what the 60 months may not cover: a raised sum insured, and a policy not renewed since September 2024.
6. Paragraph 17 is cited only for letters from 29 May 2024. Older letters get the same request without the citation.
7. In a follow-up, a missing date on the newest letter falls back to the first letter's date, because it came later.
8. A test fails if a message or letter cites a circular on the 2024 list of replaced ones, or one that is not in `dated_rules.py`.

## Consequences
- **A person who leaves the date empty now gets a question where they used to get a ground.** The demo letter D has no date, so a demo has
  to type one.
- Most live disputes are about recent letters, so the outcome changes for few of them. The larger gain is that citations are checked.
- `is_superseded` knows only the 2024 list. A circular that is not on it may still have been replaced some other way.
- Two news articles from March and May 2026 describe a new health master circular without a number or date. None was found on the part of
  IRDAI's list that could be read (38 of 609 entries). **Someone should check IRDAI's site before the app is used for a real case.**
- The deadline tracker does not use these dates yet; it only looks forward.
- The evaluation inputs gained a letter date. No expected answer was changed. One score rose (appeal completeness, 0.563 to 0.608) only
  because the test letters now carry a date, so the baseline was left alone.

## Alternatives
- *Keep the ground when the date is unknown, with a condition in the text.* Easier for the person, but it puts a claim in a letter that may
  not hold.
- *Claim the eight-year rule for older letters.* It depends on when the product was filed and changed, which the app does not know.
