# Denial rules: one-page review sheet for a practitioner (RT-04)

**For whom:** an insurance-law practitioner or a claims practitioner who has agreed to check the rules. **Not yet
reviewed by anyone.** Nothing here is legal advice. Each row is one rule the BimaNyay denial check applies. Please
write `Yes` (the rule and its source are right), `No` (wrong, say why) or `Change` (right in part, say what) in the
last column. Where the source column says "not read", the rule rests on no source we have read and is deliberately
limited to asking a question.

Code: `packages/bimanyay/bimanyay/clause_auditor.py`, wording in `catalogue.py`. Sources named below were read from
irdai.gov.in on 2026-11-25 (see `packages/bimanyay/tests/test_outcomes.py`); the dates of the pages were not
re-checked for this sheet.

| # | Rule (what the check says) | Source | Outcome it gives | Your answer: Yes / No / Change, and why |
|---|---|---|---|---|
| 1 | After 60 months of continuous coverage a claim cannot be contested for non-disclosure, except for established fraud. Applied only when the insurer's letter does **not** allege fraud and the policy has 60 months or more. | IRDAI Master Circular on Health Insurance Business, IRDAI/HLT/CIR/PRO/84/5/2024 (29 May 2024), Chapter I, paragraph 13 | Grounds found | |
| 2 | Fraud alleged, or not known, with 60 months or more: no ground is stated; the check asks what establishes the fraud. | Same, paragraph 13 | More information needed | |
| 3 | Under 60 months: the moratorium is not claimed; the check asks about the waiting period, the proposal form and the insurer's evidence. | Same, paragraph 13 | More information needed | |
| 4 | A rejection or part payment must be communicated with reference to the specific policy terms. If the letter names none, that is a ground, in **any** denial type. | Same, Chapter I, paragraph 17(b) | Grounds found | |
| 5 | The insurer is asked to confirm that the Product Management Committee or the Claims Review Committee approved any repudiation. A request only, never a ground. | Same, paragraph 17(a) | (question) | |
| 6 | The insurer is asked which documents were requested from the hospital. A request only. | Same, paragraph 17(c) | (question) | |
| 7 | Delayed intimation: the check points to the circular that tells insurers to follow the 20 September 2011 guidance, and asks how it was applied. No breach is claimed. | IRDA/NL/CIR/MISC/149/06/2017 (the 2011 text itself was **not read**) | More information needed | |
| 8 | Investigation-only admission: the check asks whether treatment was given beyond tests, the exact wording of any diagnostics-only exclusion, and the doctor's record of why admission was needed. No ground. | Not read (no official source for a diagnostics-only rule) | More information needed | |
| 9 | Room-rent capping: the check asks for the stated room limit, the clause allowing deductions from other charges, and the calculation. No ground. | Not read | More information needed | |
| 10 | **Medical necessity (new, 2026-12-17).** The check states no ground. It asks the insurer for the clinical criteria and records relied on and who reviewed them, tells the person to ask the treating doctor for a signed note in the doctor's own words, and routes the case to named-clinician review. | Not read | More information needed | |
| 11 | **Policy exclusion (new, 2026-12-17).** The check states no ground (unless rule 4 applies). It asks for the clause number and exact wording and how it applies to the treatment. It never answers "no ground found" for an exclusion because it cannot read the wording. | Not read | More information needed | |
| 12 | A denial type no rule covers, with a cited term: "no ground found by these rules", always with "this does not mean the decision is correct". | None | No ground found | |
| 13 | The 14-day grievance-officer period (IRDAI policyholder site, read 2026-12-20; circular not read), the 15-day Bima Bharosa period and the one-year Ombudsman limit used by the timeline. | See `packages/bimanyay/bimanyay/tracker.py` and the ADR for its sources; **please check these too**. The year limit is counted as 365 days from the insurer's reply, so across a leap day it falls one day before the calendar anniversary (reply 2027-03-01 gives 2028-02-29). Is that the right way to count? | (dates) | |
| 14 | **Evidence checklist (new, 2026-12-17).** For each type the app lists documents that may help and who can supply them (hospital, insurer, treating doctor, you). Presented as suggestions, not legal requirements; a doctor's note is never written by the app. | None (practical suggestions) | (list) | |

## Questions we cannot answer ourselves

1. Is any of rows 8 to 11 a ground you would state in a real appeal, and on what source?
2. Is the evidence list for each type (`packages/bimanyay/bimanyay/evidence.py`) sensible, and is anything misleading or missing?
3. Does anything in the wording of rows 1 to 12 overstate what the sources say?
4. Hindi and Marathi wording has not been checked by a native speaker; ignore it for this review.
