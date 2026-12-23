# ADR-045: Rules for waiting periods, missing papers and non-payable items

- **Status:** Accepted (2026-12-23). The maintainer asked for this step (part of I2 in `docs/planning/module-depth-plan.md`). No lawyer has
  reviewed the rules.

## Context
BimaNyay had rules for six types of rejection. A waiting period was filed under "policy exclusion", and missing papers and deducted items had
no type at all, so people got only general questions.

## Decision
1. **Three new types:** `WAITING_PERIOD`, `MISSING_DOCUMENTS`, `NON_PAYABLE_ITEMS`. Each has questions, an evidence list, questions for the
   insurer and tests.
2. **A ground is stated only from a text that was read, for a letter dated when the rule was in force, and when every fact it needs was given**
   (ADR-033, ADR-042).

   | Ground | Facts needed | Source |
   |---|---|---|
   | A waiting period for a listed disease or operation ended | 36 months of continuous coverage or more | Insurance Products Regulations 2024, Schedule III, clause 1.7 |
   | A waiting period for a disease the patient already had ended | The same, and the disease was declared | The same, clause 7 |
   | A waiting period does not apply after an accident | The treatment followed an accident | Guidelines 177/09/2019, Chapter III, Excl02(a) and Excl03(a) |
   | The first 30 days do not apply after a year | More than twelve months of continuous coverage | The same, Excl03(b) |
   | The insurer must collect papers from the hospital | The hospital keeps the missing papers | Master Circular 84/5/2024, Chapter I, paragraph 17(c) |

3. **Non-payable items have no ground.** We did not find and read a list that is still in force. The app asks which items were deducted and under
   which policy term.
4. **A disease that was not declared gets no waiting-period ground.** Clause 7 covers declared diseases only. The app says that the letter may
   really be about non-disclosure.
5. **Up to two questions are added to the form,** only for the type they belong to. "Not sure" is always an answer. An answer for another type is
   not sent. It stays saved until the person takes it back, because a later follow-up letter compares with the letter that rested on it.
6. The answers are facts in the shared claim record (ADR-041): `waiting_period_kind`, `treatment_after_accident`, `condition_declared`,
   `missing_papers_from_hospital`. There is no new table or route.
7. **The letter reader suggests the new types.** When a letter names a waiting period or a deducted item, the general word "excluded" no longer
   makes the type unclear. A waiting period for a pre-existing disease stays unclear between two types, and the person picks.
8. **A new answer counts as a change in the follow-up letter.** Before, the letter could say that nothing had changed and still state a new
   ground.
9. **A new reason alone does not give up an old ground.** The follow-up letter used to say it no longer relied on a point when the insurer only
   changed its reason. Now that point is kept as the answer to the earlier reason. It is given up only when the newest facts end it.

## Consequences
- The rules look at the date of the letter, not the day of admission or the version of the policy. A policy not renewed since September 2024 may
  still state up to 48 months; the app says so and asks the person to check.
- A raised sum insured has its own waiting period. The app mentions it but does not ask for the amounts.
- Paragraph 17(c) does not say who sends the claim form, identity proof or bank details. The app tells people to send those.
- The day of the 2019 guidelines cannot be read in the scan, so letters say "September 2019". They are not in the 2024 circular's list of
  replaced circulars. **A lawyer should confirm that they still apply.**
- The person can give a wrong answer, and it goes into the letter. The question says so.
- The Hindi and Marathi wording is machine-written.

## Checks
- On the 20 development letters the reader's scores are the same before and after. The held-out letters give no new score, because each set
  may be scored only once; the existing test that guards the reason options on all the letters still passes.
- Short parts of some held-out letters were seen by accident before the new patterns were written, so those sets are no longer fully unseen for
  these types. The patterns were written from general knowledge and have not been measured on new or real letters.
