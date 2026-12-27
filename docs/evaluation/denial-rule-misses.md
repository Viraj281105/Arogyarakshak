# Denial-rule evaluation (CRMA): every missed case and why

> **The data is synthetic.** The 25 scenarios in `data/evaluation/crma_synthetic.jsonl` are invented, and the labels are the team's own reading of the rules, assigned before the rules were run. They are not legal advice and not lawyer-verified. This note only explains the distance between the rules and those labels. It does not say which side is right, and no label or rule was changed to write it.

## Result

Measured agreement (fully correct share): **0.52 (13 of 25)**. This matches the 0.52 in `apps/api/app/evaluation/baseline/phase4_baseline.json` (`crma.crma`). The older figure of 0.480 (12/25) in `docs/evaluation/phase4-harnesses.md` section 4 is out of date.

Other measures from the same run: "grounds found" precision / recall / F1 = 1.000 / 0.294 / 0.455; clause-citation accuracy 0.417 (5 of 12); clinical-review flag 1.000.

All 12 misses are the same kind: the label says the denial is wrongful, and the rules did not return `GROUNDS_FOUND` (they returned `NEEDS_MORE_INFORMATION`). There are no false alarms.

| Cause | Cases | Count |
|---|---|---|
| missing fact | CRMA-005, 010, 013, 015, 016, 018, 025 | 7 |
| missing rule | CRMA-021, 022, 023 | 3 |
| label in doubt | CRMA-009, 012 | 2 |
| **Total misses** | | **12** |

## Reproduce

Inside Docker only. `pydantic` is the only package the CRMA path needs; installing `kadi` and `bimanyay` in full pulls in easyocr and torch and is very slow, so the command puts the repo packages on `PYTHONPATH` instead of installing them:

```
MSYS_NO_PATHCONV=1 docker run --rm -v "D:/FinalYearProject/Arogyarakshak:/repo" -e PYTHONDONTWRITEBYTECODE=1 -e PYTHONPATH=/repo/packages/kadi:/repo/packages/bimanyay:/repo/apps/api -w /repo devinfra/python-dev:3.11 sh -c "uv pip install -q pydantic; python scripts/evaluate_phase4.py --only crma"
```

The scorer is `apps/api/app/evaluation/crma.py`. The runner `_crma` in `apps/api/app/evaluation/runner.py` calls `audit_claim_denial` (`packages/bimanyay/bimanyay/clause_auditor.py`) and `assess_clinical_review_need`. A case counts as "grounds found" only when the outcome is `GROUNDS_FOUND`. `NEEDS_MORE_INFORMATION` counts as negative.

## How the rules decide

> **Since 2026-12-27 (ADR-059)** the rules also read the reason (only to ask whether the chosen type fits), the paid amount and the
> named clause. The scenarios set none of the new fields, and the scores are the same: 0.520, grounds found in 5 cases. The text
> below describes the rules as they were when the misses were read.

`audit_claim_denial` looks only at the category string (after normalising case, spaces and hyphens), `policy_age_years`, `fraud_alleged` and `policy_clause_cited`. It never reads `denial_reason_raw`. It returns `GROUNDS_FOUND` in two situations only:

- A PED, pre-existing or non-disclosure category, policy age of 5 years or more, and `fraud_alleged` false (the moratorium).
- `policy_clause_cited` is false (the letter names no policy term).

No scenario sets `policy_clause_cited`, so the second path is never exercised. Every other category only produces questions. `EXCLUSION_CLAUSE` has no branch, so it falls to "does the letter point to policy terms?". The clause expectations "standard health definitions" and "216/09/2011" can never match, because the catalogue cites neither as a violation. The delay circular appears only as a question to the insurer, and its number in the catalogue is `IRDA/NL/CIR/MISC/149/06/2017`.

## Missed cases

| Case | Label says | Rules returned | Cause |
|---|---|---|---|
| CRMA-005 | Wrongful. PED category, policy 4.9 years, "insurer cites no prior medical record". | `NEEDS_MORE_INFORMATION`: moratorium does not apply (under 60 months); check the waiting period, the proposal form and the insurer's evidence. | **missing fact.** Whether the insurer holds evidence of the condition is only in the reason text, so the rules cannot see it. The same category, age band and wording appear in CRMA-006 and 007 with evidence cited, and those are labelled not wrongful and pass. The input has no field for "insurer produced evidence", or for the policy's PED waiting period. |
| CRMA-009 | Wrongful, citing "standard health definitions". Investigation-only category, 1.0 year, reason "Admission was for investigation only". | `NEEDS_MORE_INFORMATION`: was treatment given beyond tests, and what does the policy's diagnostics-only wording say? No clause cited. | **label in doubt.** The input says nothing on whether treatment was given. CRMA-011 has the same category and is labelled not wrongful because no treatment was given. This one is labelled wrongful with no such fact, so it reads as a guess. The cited provision is also no longer in the catalogue (ADR-033, text not verified). |
| CRMA-010 | Wrongful, citing "standard health definitions". Reason says IV antibiotics and continuous monitoring were given. | Same question as CRMA-009. | **missing fact.** The deciding fact (treatment was given) is in the reason text, not in a structured field. The label looks reasonable once that fact is read. |
| CRMA-012 | Wrongful, citing "standard health definitions". Investigation-only category, 0.5 years, reason "Condition could have been managed on OPD basis", viral fever. | Same question as CRMA-009. | **label in doubt.** "Could have been managed on OPD" is a clinical judgment, and the scenario gives no fact that the insurer is wrong (no treatment or severity). The clinical-review flag is correctly true, which fits this being a question for a clinician rather than a ground the rules can state. The cited provision is also not in the catalogue. |
| CRMA-013 | Wrongful. Room-rent category, 2.0 years, proportionate deduction applied across all charges including ICU and medicines. | `NEEDS_MORE_INFORMATION`: what room limit does the policy state, which clause allows deductions from other charges, and how was the deduction calculated? | **missing fact.** Whether the policy allows proportionate deduction is the deciding fact, and the input does not have it. CRMA-014 is the opposite case, where the reason says the policy states a room-only deduction, and the label is not wrongful. |
| CRMA-015 | Wrongful, citing circular "216/09/2011". Delay category, 2.0 years, intimation 5 days after emergency admission. | `NEEDS_MORE_INFORMATION`: why was it late, and what shows that? | **missing fact.** The rules need the reason for the delay and the policy's notice period. Neither is a structured field, and the circular is not cited as a violation. |
| CRMA-016 | Wrongful, citing "216/09/2011". Delay category, documents sent 20 days after discharge, hospital held the records during a strike. | Same question as CRMA-015. | **missing fact.** The reason for the delay is in the text, not a field the rules read. |
| CRMA-018 | Wrongful, citing "216/09/2011". Delay category, 10.0 years, "late by one day". | Same question as CRMA-015. | **missing fact.** Same gap: no field for the reason or the policy's notice period. (The label may be sound; the point is that the rules cannot see what it rests on.) |
| CRMA-021 | Wrongful. EXCLUSION_CLAUSE, 2.0 years, dental treatment excluded but the treatment was for accident trauma. | `NEEDS_MORE_INFORMATION`: does the letter point to specific policy terms? | **missing rule.** `EXCLUSION_CLAUSE` has no path of its own. There is no rule for an exclusion that does not apply to an accidental injury, and the facts (accident, dental) are only in the reason text. |
| CRMA-022 | Wrongful. EXCLUSION_CLAUSE, 6.0 years, 30-day initial waiting period applied in the sixth policy year. | Same question as CRMA-021. | **missing rule.** The facts are already in the input (policy age 6.0 years and the reason text), but no rule compares a waiting period with policy age, and `EXCLUSION_CLAUSE` has no branch. |
| CRMA-023 | Wrongful, citing the moratorium. Category EXCLUSION_CLAUSE but the reason is a pre-existing disease (knee arthritis), 7.0 years, no fraud. | Same question as CRMA-021. No violation, so the moratorium clause is not cited. | **missing rule.** The input has what the moratorium rule needs (age 7, no fraud). It does not fire because the rule is keyed only on the category string, and no rule reads the reason text to catch a mis-filed category. |
| CRMA-025 | Wrongful. Category "ROOM RENT CAPPING" (spaces, out of contract), 2.0 years, proportionate deduction across all charges. | Same as CRMA-013 (the spaced spelling is now normalised to `ROOM_RENT`). | **missing fact.** Identical to CRMA-013. The category-spelling problem described in `phase4-harnesses.md` is fixed, but the input still lacks the policy's room-limit and deduction terms. |

## Surprising findings

- **The pass rate is propped up by "needs more information".** Of the 13 passes, 8 are cases the label calls not wrongful that the rules answered with `NEEDS_MORE_INFORMATION` (CRMA-006, 007, 008, 011, 014, 017, 019, 020). Because that outcome counts as negative, they score as correct. **No scenario returns `NO_GROUNDS_FOUND`.** The other 5 passes are the moratorium cases (CRMA-001 to 004, 024). The score measures how often the rules decline to answer, not how often they agree with a verdict.
- **Only one rule produces a ground** (the moratorium). 5 of the 17 wrongful-labelled cases are caught, and all 12 misses are on the wrongful side.
- **The reason text is the real signal.** At least five misses (CRMA-005, 010, 016, 021, 023) turn on facts that are written in `denial_reason_raw`, which `audit_claim_denial` never reads. Adding a field for each fact would fix some cases. Extracting facts from the letter is what the denial-letter reading work (ADR-038) is for.
- **Stale documentation.** `phase4-harnesses.md` section 4 still reports 0.480, a 4/12 clause accuracy and says the two out-of-contract category strings both fail. The current figures are 0.52 and 5/12 (0.417), and CRMA-024 now passes after the category normalisation.
- **The delay cases cite a different circular number from the one in the catalogue** (gold "216/09/2011", catalogue `IRDA/NL/CIR/MISC/149/06/2017` plus the 20 September 2011 guidance in the question text). Worth a human check, since the labels were never verified. **Resolved 2026-12-27 (ADR-058):** both are real, 216/09/2011 is the 2011 guidance itself, and both were replaced on 5 September 2024.
- **Labels and rules were not changed.** Only this file was written. An unrelated edit to `PROJECT_CONTEXT.md` was already in the working tree when the run finished. It was not made by this task.
