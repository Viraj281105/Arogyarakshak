# ADR-033: A denial check has three outcomes and cites only provisions that were read

- **Status:** Accepted (2026-11-25). Covers issue #185, except the practitioner review.
- **Context:** BimaNyay marked every pre-existing-disease, investigation-only, room-rent and
  delayed-intimation denial as wrongful, gave each a hand-assigned score, and drafted letters that
  alleged violations, a missed deadline and penal interest. Some citations had never been checked.
  A patient could send an accusation the facts did not support.
- **Decision:**
  1. The result is one of `GROUNDS_FOUND`, `NEEDS_MORE_INFORMATION` or `NO_GROUNDS_FOUND`. There is no
     "wrongful" flag and no score. "No ground found" says that this does not make the decision correct.
  2. A ground needs the facts its rule requires. The request gained `fraud_alleged` and
     `policy_clause_cited`; both may be unknown, and unknown never counts as a favourable answer.
  3. Only two grounds exist:
     - **Moratorium** (paragraph 13): a pre-existing-disease or non-disclosure denial, at least 60 months
       of continuous coverage, and fraud not alleged.
     - **No policy terms named** (paragraph 17(b)): any category, when the letter points to no specific term.
  4. Everything else is returned as facts to find out, and as written questions to the insurer: committee
     approval (17(a)), the terms relied on (17(b)), documents asked of the hospital (17(c)), and how the
     delayed-intimation guidance was applied.
  5. A draft alleges something only when a ground was found. No draft claims a missed deadline, demands a
     resolution window or asks for interest.
  6. The case row stores `outcome` (migration `0005_denial_outcome`). The old `is_wrongful` and
     `reversal_probability` columns stay, nullable, for earlier rows, and are no longer written.

## Sources read

Both from irdai.gov.in, read 2026-11-25.

| Provision | Used for | Checked |
|---|---|---|
| Master Circular on Health Insurance Business, IRDAI/HLT/CIR/PRO/84/5/2024 (29.05.2024), Chapter I, paragraph 13 | moratorium ground | text read |
| same, paragraph 17(a), (b), (c) | ground (b) and questions | text read |
| same, paragraph 19 | asking for Ombudsman contact details | text read |
| Circular IRDA/NL/CIR/MISC/149/06/2017 (June 2017) | question on delayed intimation | text read; it refers to guidance of 20.09.2011 |

## Not verified

- The text of the 20.09.2011 guidance, and whether the 2024 circular superseded it (the annexure listing
  superseded circulars was not in the copy read). It is therefore raised only as a question.
- The Master Circular on Protection of Policyholders' Interests (2024). Paragraph 19 of the health circular
  says detail on several paragraphs is there.
- The 15-day and 3-day grievance timelines still used by the deadline tracker (`bimanyay/tracker.py`).
- Any provision on proportionate room-rent deduction or investigation-only admission: none is cited.
- **No insurance-law practitioner has reviewed these rules.** The issue asks for that review; it needs a person.
- Hindi and Marathi wording is machine-written and unreviewed (#37).

## Consequences

- Most denials now answer "more information needed". On the 25 synthetic scenarios, against labels written
  for the old behaviour: grounds-found precision rose from 0.667 to 1.000, recall fell from 0.706 to 0.235,
  fully correct scenarios fell from 14 to 12, and clause checks from 10/12 to 4/12.
- Appeal-completeness fell from 0.888 to 0.551, mostly because no letter demands a 15-day window.
- Retrieval figures fell because the quoted passages changed (see `docs/evaluation/retrieval.md`).
- API clients reading `is_wrongful_denial`, `reversal_probability_score` or `probability_basis` break. The
  web and mobile apps were changed with the API.
- The reason text is still not read. A user who answers the two questions wrongly gets a wrong outcome.
