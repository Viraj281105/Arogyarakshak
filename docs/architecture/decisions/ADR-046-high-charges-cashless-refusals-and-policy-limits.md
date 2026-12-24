# ADR-046: High charges, refused cashless treatment, and sub-limits or co-payments

- **Status:** Accepted (2026-12-24). The maintainer asked for this step (the rest of I2 in `docs/planning/module-depth-plan.md`). No lawyer has
  reviewed the rules.

## Context
After ADR-045, three common types of rejection still had only general questions: charges called too high ("reasonable and customary"), a refused
cashless request, and a deduction for a sub-limit or a co-payment.

## Decision
1. **Three new types:** `REASONABLE_CHARGES`, `CASHLESS_REFUSED`, `SUB_LIMIT_OR_COPAY`. Each has questions for the person and the insurer, an
   evidence list and tests.
2. **Only the limit type has a ground of its own, and it is arithmetic.** A co-payment of 10% on INR 1,00,000 explains at most INR 10,000. If the
   insurer took INR 30,000 and gave no other reason, no policy term was given for the other INR 20,000. That rests on paragraph 17(b) of Master
   Circular 84/5/2024: a claim refused in part must be explained with reference to the policy terms.
   - It needs the kind of limit, its value, the answer that it is the only reason, and a letter dated on or after 29 May 2024.
   - The app uses the largest cut the limit can explain (the percentage of the whole claim, or everything above the sub-limit), so it does not
     overstate the gap. A gap under one rupee is rounding.
   - With the ground come three checks: an earlier claim that used part of a yearly limit, a limit per day, and other deductions made first.
3. **High charges have no ground.** IRDAI's definition was in a circular that was replaced in 2024, and we found no newer one. The app asks which
   charges were cut and what they were compared with. It tells the person **not** to send the CGHS comparison with this letter: those rates do not
   bind a private hospital, are often lower, and could support the insurer.
4. **A refused cashless request is not treated as a refused claim.** Paragraph 17 and Ombudsman rule 13(1)(b) speak of claims, so for this type the
   app cites neither, and the drafts have their own words. The person is asked whether a claim for repayment was sent. If it was, the insurer's
   answer to that claim is the letter to check.
   - The letter asks when the request arrived and when it was decided, because paragraph 15(b) allows one hour. The app does not say the time was
     missed: it does not know.
   - We found no official page saying that repayment stays possible after a cashless refusal, so the app tells people to read their own policy.
5. **Up to three questions are added to the form.** The limit is the first answer that is a number: rupees for a sub-limit, percent for a
   co-payment. Changing the kind clears the number. A number that cannot be a limit is shown as a problem and is not sent.
6. The answers are facts in the shared claim record (ADR-041): `policy_limit_kind`, `policy_limit_value`, `limit_is_only_reason`,
   `repayment_claim_sent`. There is no new table or route.
7. **The letter reader suggests the new types.** "Your cashless request is denied" says what was decided, not why, so it is never proposed as the
   stated reason. A room-rent sub-limit stays under room rent.
8. **The follow-up letter compares grounds, not only paragraphs,** because two grounds can now rest on paragraph 17(b).

## Consequences
- The app takes the limit from the person's answer. It does not read the policy.
- A sub-limit that covers only one part of the bill can explain less than the app assumes, so some real gaps are missed. That is the safe side.
- An amount split over several reasons is not checked. The app asks how much was deducted for each.
- The Hindi and Marathi wording is machine-written.

## Checks
- On the 20 development letters the reader's scores are the same before and after. The held-out sets were not scored again.
- The new patterns were written from general knowledge and have not been measured on new or real letters.
