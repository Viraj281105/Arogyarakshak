# ADR-059: The denial rules use what the letter says, once the person confirms it

- **Status:** Accepted (2026-12-27). Plan item I3.
- **Date:** 2026-12-27
- **Builds on:** ADR-033 (grounds only from provisions read), ADR-038 (letter facts), ADR-041 (claim record), ADR-045, ADR-046

## Context
The letter reader already proposes nine facts, each with the insurer's words, and only a value the person ticks, edits or
chooses reaches the form. But the rules then lose much of what was read:

| In the letter | What happened to it |
|---|---|
| Amount paid | Shown "so you can compare", never confirmed, never sent |
| Clause | Reduced to "yes, a clause is named"; its code or number was dropped |
| Stated reason | Printed in the appeal; no rule read it, so a wrongly chosen type went unnoticed |
| Which waiting period, the limit and its size, whose papers are missing, an allegation of fraud | Not read; the person had to find and answer them |

## Decision
**A value read from the letter changes an outcome only after the person confirmed that value.** There is no "confirm all".

1. **Five proposed answers.** `kadi.denial_letter.read_answers` proposes the waiting period, the kind of limit, its size, that
   the missing papers are the hospital's, and that fraud is alleged, each with the sentence it came from. Two different readings
   give no proposal. A waiting period given in months or years for a named operation, with no other kind named, is proposed as the
   one for a listed disease or operation. The person answers "Yes, that is right" or "No, I will answer it myself". Until then the values cannot be used.
2. **What is never proposed.** A "no" (not finding something is not a finding that it is absent); whether the limit is the *only*
   reason; an accident or what was declared, because a letter often recites the policy's accident exception.
3. **The amount paid** is confirmed like the others and sent as `paid_amount`. If anything was paid, the "refused in full" grounds
   (late notice, missing papers) do not apply. If paid and refused do not add up to the claim, the person is asked, and no ground
   that rests on those figures is stated.
4. **The clause** is sent as `policy_clause_text` and printed in the letter to the insurer. A named clause means the ground "no
   policy terms were named" cannot be stated. The standard codes Excl01, Excl02 and Excl03 say which waiting period is meant; if the
   person's own answer differs, no waiting-period ground is stated until it is settled.
5. **The stated reason** is compared with the chosen type. If its words point to other types only, the person is asked to check
   the type. It never changes the type and never adds or removes a ground, because the word lists are not certain enough.
6. A follow-up letter carries the paid amount only while the refused amount is unchanged, and the clause only while the reason
   is unchanged: a value from the first letter is not a confirmed value of the second.
   Reading another letter does the same in the form and in the saved case. A ground of the first appeal that rested on the clause
   is not given up because the newest letter names none.

The API cannot know who confirmed a value. Its contract is that every field is the person's own statement; the two apps are where
confirmation happens, through one function (`collectPatch`), and tests hold them to it.

## Alternatives
- **Send the letter's text to the rules.** Fewer steps, but a misreading would become a ground in a legal letter. Rejected.
- **Fill the form and mark values "from your letter".** Easy to skip past. Rejected in ADR-038 and again here.
- **Send a "confirmed" flag with each value.** A client that is wrong would send a wrong flag. It adds no safety.

## Consequences
- Up to three more rows to answer, shown only for the type of rejection the person agreed to.
- No new legal provision is used, so `data/legal_sources` is unchanged. The code meanings come from the 2019 guideline already there.
- Wording in Hindi and Marathi is unreviewed. No practitioner has reviewed the rules.
- Answers are shown only for a type agreed to on the check screen. If the person picks the type later in the form, they answer the
  questions there themselves.
- On the phone, an amount that is not a plain number is now refused with a message. Before, "1,20,000" was sent as 1.
- The policy's start date is not read, so years of cover are still typed.
