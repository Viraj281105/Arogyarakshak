# Clinician review of BillNyay's medical wording (B9)

**Status, 2026-12-26: the pack is ready. Nobody has reviewed it yet.**

Give the clinician one file: [`clinician-review-pack.docx`](clinician-review-pack.docx) (13 pages, to print or fill in). This page is for the project team. Please do not send it along: the last section lists our own doubts and could steer the answers.

## What the pack covers
| Part | Content | Where it comes from |
|---|---|---|
| 1 | 5 medical passages where the insurer disputes the need, the stay, the finding or the fee | Cases LC-58, 55, 04, 54, 52 |
| 2 | 7 passages where the insurer's reason is not medical | Cases LC-51, 02, 53, 57, 07, 01, 05 |
| 3 | 4 sentences and 5 rules that we wrote | `agents/clinician.py`, `agents/barrister.py`, `billnyay_llm.py` |
| 4 | The table of 6 diagnoses, 21 bill lines run through it, and its messages | `agents/icd_audit.py`, `plausibility.py` |
| 5 | Overall view and signature | |

The passages are the model's own words from `data/evaluation/letter_drafts_2026-12-26/` (file 3; LC-01, 02 and 07 from file 2; LC-04 and 05 from file 4). The English versions of LC-58, 55, 04, 54 and 05 were
translated by the developer's AI assistant and are unchecked. A reviewer who reads Hindi or Marathi should use the original.

Today's checks would refuse the letters of LC-54, 55 and 58, because they state an IRDAI rule backwards; LC-58 also because of "one night". Their medical passages are in the pack because nothing checks medical truth, so a new draft could
argue the same way.

Not in the pack: the medicine and safety messages (section 3 of the [validation plan](../human-validation-plan.md)), the hospital word lists in `cghs_aliases.json` and `matcher_synonyms.json`, and the legal argument.

## Whom to ask
A registered doctor who has worked in an Indian hospital. The cases come from orthopaedics, surgery, medicine, urology and obstetrics, so a general surgeon or a physician with hospital experience can answer most of them.
Two reviewers working separately are better than one. The form asks whether the reviewer knows the team.

A message you can adapt:

> Dear Dr …, I am a final-year engineering student. My project drafts appeal letters for patients whose health insurance claim was rejected. An AI writes the medical paragraph, and no clinician has checked it. Would you review 12 short
> passages and one small table? I estimate about an hour; Parts 1, 4 and 5 matter most. All cases are invented, and there is no patient data. I will publish your name only if you agree. May I send you the pack?

## When it comes back
1. Keep the signed original outside this repository. It is public, and the form has a name and a registration number.
2. Write the date, the reviewer's role, the parts reviewed and every answer that is not "Right" into `docs/validation/practitioner-notes.md` (new file). Add the name only if the last page says yes.
3. Turn each "Wrong or unsafe" into a code change with a test before anything else. "No" to use for real patients means that the medical section is taken out of the letter until it is fixed.
4. Update the clinician row of the [validation plan](../human-validation-plan.md) and row B9 of the [module plan](../../planning/module-depth-plan.md). Only then change what the app says about being unreviewed.

One signed review covers this wording and this table. It does not cover letters the model writes later, and it does not show that appeals succeed.

## Our own doubts, to compare with the answers
Written by the developer's AI assistant before any review. It is not a medical opinion.

- **Statements without room for exceptions:** LC-58 says monitoring is possible only as an inpatient and that a night in hospital is necessary. LC-04 says dengue with low platelets can be treated effectively only in hospital.
- **Facts nobody gave:** LC-04 mentions a sharp fall in platelets. LC-55 calls five days justified without the case papers. Several passages end with "medically necessary" although the model saw no record.
- **Argument beside the point:** LC-54 argues for large stones; the insurer doubts a 12 mm stone. LC-52 goes from surgical skill to "Rs 85,000 is commensurate".
- **The first three sentences of Part 3** say that medical necessity is established, about a case nobody has looked at.
- **The table** knows one or a few operations for each diagnosis. It reports medicines, access procedures and tests such as thrombolysis, AV fistula and coronary angiography as a possible inconsistency, and accepts a total knee replacement for a broken
  femur neck, because "replacement" is enough.

Already fixed: "Appendicectomy", "Lap Chole", "LSCS" and "PTCA" were reported as a possible inconsistency. A copy of the pack that still says so was made before this fix; its answers stay valid.
