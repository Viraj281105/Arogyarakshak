# Denial rules: one-page review sheet for a practitioner (RT-04)

**For whom:** an insurance-law practitioner or a claims practitioner who has agreed to check the rules. **Not yet
reviewed by anyone.** Nothing here is legal advice. Each row is one rule the BimaNyay denial check applies. Please
write `Yes` (the rule and its source are right), `No` (wrong, say why) or `Change` (right in part, say what) in the
last column. Where the source column says "not read", the rule rests on no source we have read and is deliberately
limited to asking a question.

Code: `packages/bimanyay/bimanyay/clause_auditor.py`, wording in `catalogue.py`. Sources named below were read from
irdai.gov.in on 2026-11-25 (see `packages/bimanyay/tests/test_outcomes.py`); the dates of the pages were not
re-checked for this sheet. All of them were read again on 2026-12-27: file, page and clause are in
`data/legal_sources/README.md`.

| # | Rule (what the check says) | Source | Outcome it gives | Your answer: Yes / No / Change, and why |
|---|---|---|---|---|
| 1 | After 60 months of continuous coverage a claim cannot be contested for non-disclosure, except for established fraud. Applied only when the insurer's letter does **not** allege fraud and the policy has 60 months or more. | IRDAI Master Circular on Health Insurance Business, IRDAI/HLT/CIR/PRO/84/5/2024 (29 May 2024), Chapter I, paragraph 13 | Grounds found | |
| 2 | Fraud alleged, or not known, with 60 months or more: no ground is stated; the check asks what establishes the fraud. | Same, paragraph 13 | More information needed | |
| 3 | Under 60 months: the moratorium is not claimed; the check asks about the waiting period, the proposal form and the insurer's evidence. | Same, paragraph 13 | More information needed | |
| 4 | A rejection or part payment must be communicated with reference to the specific policy terms. If the letter names none, that is a ground, in **any** denial type. | Same, Chapter I, paragraph 17(b) | Grounds found | |
| 5 | The insurer is asked to confirm that the Product Management Committee or the Claims Review Committee approved any repudiation. A request only, never a ground. | Same, paragraph 17(a) | (question) | |
| 6 | The insurer is asked which documents were requested from the hospital. A request only. | Same, paragraph 17(c) | (question) | |
| 7 | **Late report of a claim (changed 2026-12-27).** Letter from 5 September 2024 on and nothing was paid: an insurer may not reject or close a claim for a late report. Part deduction: only a question. Older letter: only the question how the guidance of 20 September 2011 was applied. The circular names no starting day, so its date is used. Is that right? | IRDAI/PP&GR/CIR/MISC/117/9/2024, Section I, Part B, item V.1(ii) and Section II, Chapter V, item 22. It replaced 149/06/2017 and 216/09/2011 (Chapter IX) | Grounds found, or more information needed | |
| 8 | Investigation-only admission: the check asks whether treatment was given beyond tests, the exact wording of any diagnostics-only exclusion, and the doctor's record of why admission was needed. No ground. | Not read (no official source for a diagnostics-only rule) | More information needed | |
| 9 | Room-rent capping: the check asks for the stated room limit, the clause allowing deductions from other charges, and the calculation. No ground. | Not read | More information needed | |
| 10 | **Medical necessity (new, 2026-12-17).** The check states no ground. It asks the insurer for the clinical criteria and records relied on and who reviewed them, tells the person to ask the treating doctor for a signed note in the doctor's own words, and routes the case to named-clinician review. | Not read | More information needed | |
| 11 | **Policy exclusion (new, 2026-12-17).** The check states no ground (unless rule 4 applies). It asks for the clause number and exact wording and how it applies to the treatment. It never answers "no ground found" for an exclusion because it cannot read the wording. | Not read | More information needed | |
| 12 | A denial type no rule covers, with a cited term: "no ground found by these rules", always with "this does not mean the decision is correct". | None | No ground found | |
| 13 | The 14-day grievance-officer period, the 14 days ("two weeks") for the insurer to answer a complaint on Bima Bharosa, and the one-year Ombudsman limit used by the timeline. The Bima Bharosa days are counted from the end of the first 14, although a person may register there sooner. | 117/9/2024, Part B, item VI.2(i); policyholder.gov.in, "Grievance Cell"; Ombudsman Rules, rule 14(3)(b). Pages in `data/legal_sources/README.md`; **please check these too**. The year limit is counted as 365 days from the insurer's reply, so across a leap day it falls one day before the calendar anniversary (reply 2027-03-01 gives 2028-02-29). Is that the right way to count? | (dates) | |
| 14 | **Evidence checklist (new, 2026-12-17).** For each type the app lists documents that may help and who can supply them (hospital, insurer, treating doctor, you). Presented as suggestions, not legal requirements; a doctor's note is never written by the app. | None (practical suggestions) | (list) | |
| 15 | **Waiting period, listed disease or operation (new, 2026-12-23).** After 36 months of continuous coverage the waiting period has ended. Letters from October 2024 only. | Insurance Products Regulations 2024 (20 March 2024), Schedule III, clause 1.7 | Grounds found | |
| 16 | **Waiting period, pre-existing disease (new).** The same, only when the person says the disease was declared. If it was not declared: no ground, and the app says the letter may be about non-disclosure. | Insurance Products Regulations 2024 (20 March 2024), Schedule III, clause 7 | Grounds found, or more information needed | |
| 17 | **Waiting period and accident (new).** The waiting period for a listed disease, and the one for the first 30 days, do not apply to a claim after an accident (for the 30 days: if the policy covers accidents). Letters from October 2020 only. | IRDAI/HLT/REG/CIR/177/09/2019, Chapter III, Excl02(a) and Excl03(a) | Grounds found | |
| 18 | **First 30 days (new).** They do not apply after more than twelve months of continuous coverage. Letters from October 2020 only. | IRDAI/HLT/REG/CIR/177/09/2019, Chapter III, Excl03(b) | Grounds found | |
| 19 | **Missing documents (new).** When the hospital keeps the missing papers, the insurer had to collect them from the hospital. The app tells the person to send papers only they have. | Master Circular 84/5/2024, Chapter I, paragraph 17(c) | Grounds found | |
| 20 | **Non-payable items (new).** No ground. The app asks which items were deducted and under which policy term. | Not read (no list still in force was found) | More information needed | |
| 21 | **All waiting-period rules (new)** use the date of the letter, not the day of admission or the policy version, and the 2019 guidelines are treated as still in force because the 2024 circular does not list them as replaced. Is that right? | See above | (question) | |
| 22 | **Sub-limit or co-payment (new, 2026-12-24).** The app works out the largest deduction the limit can explain. If more was deducted and the letter gives no other reason, no policy term was given for the rest. Letters from 29 May 2024 only. | Master Circular 84/5/2024, Chapter I, paragraph 17(b) | Grounds found | |
| 23 | **Charges called too high (new).** No ground. The app asks which charges were cut and what they were compared with, and tells the person not to send CGHS rates with this letter. | Not found (the old definition was in a circular replaced in 2024) | More information needed | |
| 24 | **Cashless treatment refused (new).** Not treated as a refused claim: paragraph 17 and rule 13(1)(b) are not cited, and the Ombudsman statement names only rule 13(1). The app asks about a claim for repayment. Is that right? | Master Circular 84/5/2024, Chapter I, paragraph 15(b), for the one-hour decision | More information needed | |
| 25 | **Missing documents, any papers (new, 2026-12-27).** Letter from 5 September 2024 on and nothing was paid: an insurer may not reject or close a claim for want of documents. The app still tells the person to send the papers only they have. Does the rule hold when the person never answered the insurer's requests? | 117/9/2024, the same two items as row 7 | Grounds found | |
| 26 | **Paid amount (new, 2026-12-27).** If the person confirms that anything was paid, rows 7 and 25 give no ground. If paid and refused do not add up to the claim, the app asks, and row 22 gives no ground until it is settled. | Our reading of "rejected or closed"; arithmetic | More information needed | |
| 27 | **Clause named (new, 2026-12-27).** If the person confirms a clause from the letter, row 4 gives no ground and the clause is printed in the letter to the insurer. The codes Excl01, Excl02 and Excl03 say which waiting period is meant; if the person's answer differs, rows 15 to 18 give no ground. Is naming a clause number enough to meet paragraph 17(b)? | Master Circular 84/5/2024, Chapter I, paragraph 17(b); IRDAI/HLT/REG/CIR/177/09/2019, Chapter III | More information needed | |

## Questions we cannot answer ourselves

1. Is any of rows 8 to 11, 20, 23 or 24 a ground you would state in a real appeal, and on what source?
2. Is the evidence list for each type (`packages/bimanyay/bimanyay/evidence.py`) sensible, and is anything misleading or missing?
3. Does anything in the wording of rows 1 to 12, 15 to 20 or 22 to 24 overstate what the sources say?
4. Hindi and Marathi wording has not been checked by a native speaker; ignore it for this review.
