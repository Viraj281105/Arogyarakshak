# Scorecard

Made by `python -m app.evaluation.scorecard` (run from `apps/api`). Do not edit by hand; a test fails when this page is stale. Why it looks like this: ADR-071.

**Every figure here comes from invented documents. Not one says how the app does on real ones.**

How to read a figure:

- **unseen, scored once**: the reader had not been built on this data, and it was scored one time. The set is spent now.
- **known data, not an unseen score**: the data was used while building, or is run again and again. It can show a fault. It is never a pass.
- **not measured**: nobody knows yet. It is not a zero.
- **changed since**: the files of the reader are not the ones that were scored. The figure is about the old version; there is no unseen score for the present one.
- Sets are never added together. Two sets hold different documents, so a difference between them is not progress.

## The pass marks of the plan

| Module | Pass mark, fixed before measuring | Where it stands | Still missing |
|---|---|---|---|
| BillNyay, hospital bills | Unseen bills: at least 60% of lines get a rate or a correct "no single rate", at most 1% get a wrong rate | **met once** on 110 bill lines (invented), 2026-12-22; the reader has **changed since** | Measured on single lines, not on bills. |
| BimaNyay, rejected and part-paid claims | Unseen letters: recall at least 80%, wrong values at most 3% | **met once** on 36 letters, 324 facts (invented), 2026-12-28; the reader has **changed since** | The plan also asks for a practitioner to review every rejection type; nobody has. |
| Kadi, reading and privacy | Unseen documents: at most 5% of personal details missed, at most 2% of needed content lost | **not met** on 36 documents, 513 personal details, 363 things to keep (invented), 2026-12-28; the reader has **changed since** | No unseen score for the rules as they are now (K5b). |
| DawaCheck, medicine prices | Unseen list: at least 90% of scheduled medicines found, no wrong medicine | **not measured** | There is no unseen list yet. |
| SchemeSetu, government schemes | Unseen households: no wrong "eligible" or "not eligible" | **not measured** | There is no unseen set yet. |
| DaaviSetu, before admission | Unseen admissions: a billing-desk reviewer accepts the package without adding a field | **not measured** | There is no reviewer yet. |

## BillNyay, hospital bills

**What it covers**

| What | Count | Counted from | Remark |
|---|---|---|---|
| CGHS rows, Tier I cities | 1,998 | `billnyay/data/cghs_full_tier1.json` |  |
| CGHS rows, Tier II cities | 1,998 | `billnyay/data/cghs_other_cities.json` |  |
| CGHS rows, Tier III cities | 1,998 | `billnyay/data/cghs_other_cities.json` |  |
| Everyday names tied to one CGHS rate by hand | 48 | `billnyay/data/cghs_rates.json` |  |
| Other wordings of bill lines | 512 | `billnyay/data/cghs_aliases.json` | written by the team, not reviewed |
| Diagnoses in the table of expected operations | 6 | `billnyay.agents.icd_audit` | written by the team, not reviewed |

**What was measured**

| What | Figure | Data | Scored | Version scored | Pass mark | Result file | Remark |
|---|---|---|---|---|---|---|---|
| Bill line to CGHS rate | **unseen, scored once**: handled 98.2% (108 of 110); wrong rate without asking 0 of 110 | 110 bill lines, invented (`bill_lines_heldout_synthetic.jsonl`) | 2026-12-22 | bfc29df; **changed since**, no unseen score for the present version | handled at least 60%, wrong rate at most 1%: **met** | `cghs-full-list.md` | Single lines, not whole bills. One author wrote the lines, the labels and the matcher. 0 of 110 still allows a true rate of up to about 3%. On 2026-12-28 the only change since was a remark inside cghs_rates.json. |
| Letters of the language model: figures without a source | **unseen, scored once**: in drafts 0 of 8; in letters received 0 of 7 | 8 cases, invented (`letter_cases_synthetic.jsonl`) | 2026-12-26 | frozen code, SHA-256 207ad841…; **changed since**, no unseen score for the present version | no figure without a source, no amount beside another line's item: **met** | `letter-figures.md` | The check sees figures only. All 3 Hindi and Marathi letters stated an IRDAI rule backwards; that was fixed afterwards. No lawyer has read the letters. The amount beside the wrong item was checked by reading, not by the script. |
| Bill line to the 48 hand-picked CGHS names | **known data, not an unseen score**: right 92.3% | 78 lines, invented (`bma_synthetic.jsonl`) | on every pull request | the present code | - | `phase4_baseline.json` | A floor: below it the check fails, and the code may do better. |
| Finding lines that are charged too high | **known data, not an unseen score**: lines F1 95.7% | 39 bills, 70 lines, invented (`billing_anomaly_synthetic.jsonl`) | on every pull request | the present code | - | `phase4_baseline.json` | A floor: below it the check fails, and the code may do better. |
| Whole bills, from the file to the rate | **not measured** | - | - | - | - | - | Reading and matching were measured apart, on different invented lines. No real bill has been tried. |

## BimaNyay, rejected and part-paid claims

**What it covers**

| What | Count | Counted from | Remark |
|---|---|---|---|
| Rejection types | 12 | `bimanyay.evidence.CATEGORIES` |  |
| Grounds that cite a rule | 12 | `bimanyay.catalogue.VIOLATION_KEYS` |  |
| IRDAI rules with dates | 9 | `bimanyay.dated_rules.RULES` |  |
| of these, still in force as far as we know | 6 | `bimanyay.dated_rules.RULES` |  |
| Languages of the letters | 3 | `bimanyay.catalogue.LANGUAGES` | Hindi and Marathi are not reviewed |

**What was measured**

| What | Figure | Data | Scored | Version scored | Pass mark | Result file | Remark |
|---|---|---|---|---|---|---|---|
| Rules against the team's own answers | **known data, not an unseen score**: fully agree 52.0% | 25 cases, invented (`crma_synthetic.jsonl`) | on every pull request | the present code | - | `phase4_baseline.json` | A floor: below it the check fails, and the code may do better. The answers are the team's own and no lawyer has checked them. Most agreements are cases where the rules only ask for more information (docs/evaluation/denial-rule-misses.md). |
| Appeal letters: parts a letter should have | **known data, not an unseen score**: mean score 60.8% | 75 letters, invented (`crma_synthetic.jsonl`) | on every pull request | the present code | - | `phase4_baseline.json` | A floor: below it the check fails, and the code may do better. |
| Prototype, not in the app: which rules explain a part payment, all bill lines in the right group | **unseen, scored once**: true answer missing 5.8%; answers listed 1; unknown rule explained without a warning 9.2% | 2400 cuts from known rules and as many from unknown ones; the worst of 6 conditions is shown, invented | 2026-12-22 | f621531; **changed since**, no unseen score for the present version | missing at most 20%, listed at most 3, unknown at most 10%: **met** | `settlement-explainer-result.json` | The generator and the solver have the same author and nearly the same rules. On 2026-12-28 the only change since was the wording of a question. |
| Prototype, not in the app: which rules explain a part payment, one bill line in ten in the wrong group | **unseen, scored once**: true answer missing 40.5%; answers listed 1; unknown rule explained without a warning 8.7% | 2400 cuts from known rules and as many from unknown ones; the worst of 6 conditions is shown, invented | 2026-12-22 | f621531; **changed since**, no unseen score for the present version | missing at most 20%, listed at most 3, unknown at most 10%: **not met** | `settlement-explainer-result.json` | The generator and the solver have the same author and nearly the same rules. On 2026-12-28 the only change since was the wording of a question. |
| Rules on cases nobody here has written | **not measured** | - | - | - | - | - | There is no unseen set of cases, and no practitioner has checked the rules (I9). |
| Part payment from the limits in the policy (the tool in the app) | **not measured** | - | - | - | - | - | Tested on invented bills only; there is no score. |

## Kadi, reading and privacy

**What it covers**

| What | Count | Counted from | Remark |
|---|---|---|---|
| Document types with their own reader | 3 | `scorecard_coverage._DOCUMENT_READERS` | hospital bill, rejection letter, health record file (FHIR) |
| Facts read from a rejection letter | 9 | `kadi.denial_letter.models.DenialLetterFacts` |  |
| Facts a case can keep once confirmed | 31 | `kadi.claim_facts.FactKey` |  |
| Picture formats | 5 | `kadi.ocr.ocr_parser.IMAGE_EXTENSIONS` | besides PDF and text |

**What was measured**

| What | Figure | Data | Scored | Version scored | Pass mark | Result file | Remark |
|---|---|---|---|---|---|---|---|
| Rejection letter reader, set 11 (nine facts, typed text) | **unseen, scored once**: recall 84.6%; wrong values 1.5% | 36 letters, 324 facts, invented (`denial_letters_heldout11_synthetic.jsonl`) | 2026-12-28 | 55955a0; **changed since**, no unseen score for the present version | recall at least 80%, wrong values at most 3%: **met** | `denial-letters-heldout11-result.json` | Written by three model agents apart from each other. The rules had been built on earlier letters from the same kind of author. 95% interval: recall 79.7% to 88.6%, wrong values 0.7% to 3.6%. |
| Rejection letter reader, set 10 (nine facts, typed text) | **unseen, scored once**: recall 82.1%; wrong values 4.3% | 36 letters, 324 facts, invented (`denial_letters_heldout10_synthetic.jsonl`) | 2026-12-27 | 60a02bd; **changed since**, no unseen score for the present version | recall at least 80%, wrong values at most 3%: **not met** | `denial-letters-heldout10-result.json` | Written by three model agents apart from each other. The rules had been built on earlier letters from the same kind of author. |
| Rejection letter reader, set 9 (nine facts, typed text) | **unseen, scored once**: recall 68.8%; wrong values 2.8% | 36 letters, 324 facts, invented (`denial_letters_heldout9_synthetic.jsonl`) | 2026-12-27 | 5d5f1ab; **changed since**, no unseen score for the present version | recall at least 80%, wrong values at most 3%: **not met** | `denial-letters-heldout9-result.json` | Written by three model agents apart from each other. The rules had been built on earlier letters from the same kind of author. |
| Rejection letter reader, set 8 (nine facts, typed text) | **unseen, scored once**: recall 76.7%; wrong values 7.4% | 12 letters, 108 facts, invented (`denial_letters_heldout8_synthetic.jsonl`) | 2026-12-19 | d087e43; **changed since**, no unseen score for the present version | recall at least 80%, wrong values at most 3% (only proposed at the time): **not met** | `denial-letters-heldout8-result.json` | Written by a model agent that was told not to open the reader. It read more of the set's description than it was told to. |
| Rejection letter reader, set 7 (nine facts, typed text) | **unseen, scored once**: recall 66.7%; wrong values 3.7% | 12 letters, 108 facts, invented (`denial_letters_heldout7_synthetic.jsonl`) | 2026-12-17 | cfccb2c; **changed since**, no unseen score for the present version | none named for this run | `denial-letters-heldout7-result.json` | Written by a model agent that was told not to open the reader. |
| Rejection letter reader, set 6 (nine facts, typed text) | **unseen, scored once**: recall 67.0%; wrong values 7.4% | 12 letters, 108 facts, invented (`denial_letters_heldout6_synthetic.jsonl`) | 2026-12-17 | a6abe23; **changed since**, no unseen score for the present version | none named for this run | `denial-letters-heldout6-result.json` | Written by a model agent that was told not to open the reader. |
| Rejection letter reader, set 5 (nine facts, typed text) | **unseen, scored once**: recall 74.4%; wrong values 8.3% | 12 letters, 108 facts, invented (`denial_letters_heldout5_synthetic.jsonl`) | 2026-12-17 | 5060408; **changed since**, no unseen score for the present version | none named for this run | `denial-letters-heldout5-result.json` | Written by a model agent that was told not to open the reader. |
| Rejection letter reader, set 4 (nine facts, typed text) | **unseen, scored once**: recall 58.0%; wrong values 8.3% | 12 letters, 108 facts, invented (`denial_letters_heldout4_synthetic.jsonl`) | 2026-12-16 | 97c8f22; **changed since**, no unseen score for the present version | none named for this run | `denial-letters-heldout4-result.json` | Written by a model agent that was told not to open the reader. Up to 3 of the 9 wrong values may be faults of the labels. |
| Rejection letter reader, set 3 (nine facts, typed text) | **unseen, scored once**: recall 57.0%; wrong values 5.6% | 12 letters, 108 facts, invented (`denial_letters_heldout3_synthetic.jsonl`) | 2026-12-15 | 7e5a64b; **changed since**, no unseen score for the present version | none named for this run | `denial-letters-heldout3-result.json` | The writer of the letters also knew the rules. The page names no commit; this is the last one before the result. |
| Rejection letter reader, set 2 (nine facts, typed text) | **unseen, scored once**: recall 60.6%; wrong values 4.6% | 12 letters, 108 facts, invented (`denial_letters_heldout2_synthetic.jsonl`) | 2026-12-13 | 3237e79; **changed since**, no unseen score for the present version | none named for this run | `denial-letters-heldout2-result.json` | The writer of the letters also knew the rules. |
| Rejection letter reader, set 1 (nine facts, typed text) | **unseen, scored once**: recall 64.7%; wrong values 6.7% | 10 letters, 90 facts, invented (`denial_letters_heldout_synthetic.jsonl`) | 2026-12-13 | 7ee007f; **changed since**, no unseen score for the present version | none named for this run | `denial-letters-heldout-result.json` | The writer of the letters also knew the rules. |
| Rejection letter reader, English scans and photos | **known data, not an unseen score**: scan: recall 48%, wrong values 28.3%; photo: recall 50%, wrong values 19.6% | 15 generated letters of each kind, invented | 2026-12-15 | 79e04f5; **changed since** | - | `denial-letters.md` | The rules were changed on these letters. Not repeated with the present reader. |
| Rejection letter reader, Hindi and Marathi scans and photos | **known data, not an unseen score**: Hindi scan 12 right, 13 wrong; Hindi photo 13, 5; Marathi scan 17, 11; Marathi photo 16, 10 | 8 generated letters of each kind, about 47 facts, invented | 2026-12-15 | 97c8f22; **changed since** | - | `denial-letters.md` | The rules were changed on these letters. Not repeated with the present reader. |
| Reader of policy schedules, second set (typed text) | **unseen, scored once**: recall 77.6%; wrong values 0.0% | 7 papers, 84 fields, invented (`case_documents_test2_synthetic.jsonl`) | 2026-12-29 | 486ea01; **changed since**, no unseen score for the present version | none fixed before the run | `case-documents-test2-result.json` | The writer of the papers also wrote the reader. The rules were changed after this score. |
| Reader of discharge summaries, second set (typed text) | **unseen, scored once**: recall 71.1%; wrong values 4.8% | 7 papers, 42 fields, invented (`case_documents_test2_synthetic.jsonl`) | 2026-12-29 | 486ea01; **changed since**, no unseen score for the present version | none fixed before the run | `case-documents-test2-result.json` | The writer of the papers also wrote the reader. The rules were changed after this score. |
| Reader of printed prescriptions, second set (typed text) | **unseen, scored once**: recall 92.9%; wrong values 0.0%; medicine lines right 69.0%; lines left out 1 | 7 papers, 14 fields, 29 lines, invented (`case_documents_test2_synthetic.jsonl`) | 2026-12-29 | 486ea01; **changed since**, no unseen score for the present version | none fixed before the run | `case-documents-test2-result.json` | The writer of the papers also wrote the reader. The rules were changed after this score. |
| Reader of policy schedules, first set (typed text) | **unseen, scored once**: recall 80.4%; wrong values 3.6% | 7 papers, 84 fields, 3 lines, invented (`case_documents_test_synthetic.jsonl`) | 2026-12-29 | cfcdaea; **changed since**, no unseen score for the present version | none fixed before the run | `case-documents-test1-result.json` | The writer of the papers also wrote the reader. The rules were changed after this score. |
| Reader of discharge summaries, first set (typed text) | **unseen, scored once**: recall 68.4%; wrong values 0.0% | 7 papers, 42 fields, invented (`case_documents_test_synthetic.jsonl`) | 2026-12-29 | cfcdaea; **changed since**, no unseen score for the present version | none fixed before the run | `case-documents-test1-result.json` | The writer of the papers also wrote the reader. The rules were changed after this score. |
| Reader of printed prescriptions, first set (typed text) | **unseen, scored once**: recall 85.7%; wrong values 0.0%; medicine lines right 92.9%; lines left out 0 | 7 papers, 14 fields, 28 lines, invented (`case_documents_test_synthetic.jsonl`) | 2026-12-29 | cfcdaea; **changed since**, no unseen score for the present version | none fixed before the run | `case-documents-test1-result.json` | The writer of the papers also wrote the reader. The rules were changed after this score. |
| Masking of personal details | **unseen, scored once**: missed 29.2%; needed content lost 0.3% | 36 documents, 513 personal details, 363 things to keep, invented (`masking_heldout_synthetic.jsonl`) | 2026-12-28 | cf99165; **changed since**, no unseen score for the present version | missed at most 5%, lost at most 2%: **not met** | `masking-heldout-result.json` | Masking lowers what leaves the server. It does not make a document anonymous. |
| Masking of personal details, rules changed after the score | **known data, not an unseen score**: missed 9.0% (46 of 513); needed content lost 0 | the same 36 documents, invented (`masking_heldout_synthetic.jsonl`) | 2026-12-28 | 99cb52c; not changed since | - | `masking.md` | The rules were changed after these documents were read. Even so the limit of 5% is not reached. An unseen score needs a new set (K5b). |
| Hospital bill reader, second set (item codes) | **unseen, scored once**: lines read 76.5% (771 of 1008); wrong amounts 5; weakest kind: scan, small print, 26.0% | 48 bills of 12 kinds, 1008 lines, invented | 2026-12-26 | 6517897; **changed since**, no unseen score for the present version | none fixed before the run | `bill-reading-codes-result.json` | English only. The bills come from scripts/synthetic_corpus/bill_formats.py. The commit holds the reader together with its result. |
| Hospital bill reader, first set (scans, columns, photos) | **unseen, scored once**: lines read 72.5% (731 of 1008); wrong amounts 5; weakest kind: scan, small print, 26.9% | 48 bills of 12 kinds, 1008 lines, invented | 2026-12-26 | 2a65ea4; **changed since**, no unseen score for the present version | none fixed before the run | `bill-reading-result.json` | English only. The bills come from scripts/synthetic_corpus/bill_formats.py. The commit holds the reader together with its result. |
| Telling alike names apart, harder pairs (no language model) | **unseen, scored once**: different things joined 0 of 60; one thing joined without asking 17 of 18 | 78 pairs, invented (`entity_pairs_hard_heldout2_synthetic.jsonl`) | 2027-01-02 | 252a955; not changed since | no two different things joined: **met** | `entity-resolution.md` | A first unseen half had 1 of 65 and led to a fix; this set was written before that fix. One author wrote the pairs, the labels and the matcher. 0 of 60 still allows a true rate of up to about 5%. |
| Matching two names of one thing (no language model) | **known data, not an unseen score**: merges that were right 100.0%; true pairs merged 67.8%; false merges 0 | 100 pairs, invented (`entity_pairs_curated_synthetic.jsonl`) | 2027-01-02 | 252a955; not changed since | - | `entity-resolution.md` | The matcher was built on these pairs. |
| Bill lines in plain text, without a language model | **known data, not an unseen score**: lines F1 100.0% | 28 bills, invented (`pea_synthetic.jsonl`) | on every pull request | the present code | - | `phase4_baseline.json` | A floor: below it the check fails, and the code may do better. |
| Finding the right passage | **known data, not an unseen score**: right passage among the first three 64.3% | 63 questions, invented (`retrieval_queries_synthetic.jsonl`) | on every pull request | the present code | - | `phase4_baseline.json` | A floor: below it the check fails, and the code may do better. The limits of the search were chosen on these questions. |
| Finding the right passage, questions not used for tuning | **known data, not an unseen score**: right passage among the first three 61.5%; rightly no answer 71.4% | 20 questions, 7 of them without an answer, invented (`retrieval_heldout_synthetic.jsonl`) | at every change of the search | the present code | - | `retrieval_results.json` | Unseen at the first run only; run again since. One author wrote the questions and the search. |
| Rejection letter reader on real letters | **not measured** | - | - | - | - | - | No real letter has been read. Needs letters with the owners' consent (I10, issue 186). |
| Hospital bill reader on real bills | **not measured** | - | - | - | - | - | No real bill has been tried. |
| Hospital bill reader on Hindi and Marathi bills | **not measured** | - | - | - | - | - | All measured bills are in English. |
| Policy schedules, discharge summaries and prescriptions as scans or photos | **not measured** | - | - | - | - | - | Only typed text was scored. Handwriting is not read. |

## DawaCheck, medicine prices

**What it covers**

| What | Count | Counted from | Remark |
|---|---|---|---|
| Medicines with an NPPA ceiling | 913 | `dawacheck.reference_table.current_table` | one row for each strength and form |
| Of these, rows a bill can be compared with | 759 | `dawacheck.reference_table.current_table` | the others are shown, never compared |
| Different ingredients | 368 | `dawacheck.reference_table.current_table` |  |
| Forms (tablet, capsule, ...) | 22 | `dawacheck.reference_table.current_table` |  |
| Prescription short forms explained | 16 | `dawacheck.prescription_translator.SHORTHAND_REFERENCE` |  |

**What was measured**

| What | Figure | Data | Scored | Version scored | Pass mark | Result file | Remark |
|---|---|---|---|---|---|---|---|
| Medicine name to NPPA ceiling | **known data, not an unseen score**: right 92.3% | 52 names, invented (`dawacheck_mapping_synthetic.jsonl`) | on every pull request | the present code | - | `phase4_baseline.json` | A floor: below it the check fails, and the code may do better. The names were written for the few medicines in the table, so this does not say how many common medicines are found. |
| Scheduled medicines from an unseen list | **not measured** | - | - | - | - | - | There is no unseen list yet (M8). |
| Photos of real strips and of prescriptions | **not measured** | - | - | - | - | - | Only drawn pictures of invented packs were scored (M8). |
| Reader of medicine packs, second set (typed text) | **unseen, scored once**: recall 85.7%; wrong values 7.3%; packs with a wrong name or strength 4 of 22 | 22 packs, 98 values, invented (`medicine_packs_test2_synthetic.jsonl`) | 2026-12-30 | b485115; **changed since**, no unseen score for the present version | recall at least 80%, at most 0 packs with a wrong name or strength: **not met** | `medicine-packs-test2-result.json` | The writer of the packs also wrote the reader. The rules were changed after this score. The person confirms every value before it is compared. |
| Reader of medicine packs, second set (drawn pictures) | **unseen, scored once**: recall 84.7%; wrong values 7.3%; packs with a wrong name or strength 5 of 22 | 22 packs, 98 values, invented (`medicine_packs_test2_synthetic.jsonl`) | 2026-12-30 | b485115; **changed since**, no unseen score for the present version | recall at least 65%, at most 1 packs with a wrong name or strength: **not met** | `medicine-packs-test2-result.json` | The writer of the packs also wrote the reader. The rules were changed after this score. The person confirms every value before it is compared. |
| Reader of medicine packs, first set (typed text) | **unseen, scored once**: recall 81.6%; wrong values 4.5%; packs with a wrong name or strength 3 of 22 | 22 packs, 98 values, invented (`medicine_packs_test_synthetic.jsonl`) | 2026-12-30 | c2455eb; **changed since**, no unseen score for the present version | recall at least 80%, at most 0 packs with a wrong name or strength: **not met** | `medicine-packs-test1-result.json` | The writer of the packs also wrote the reader. The rules were changed after this score. The person confirms every value before it is compared. |
| Reader of medicine packs, first set (drawn pictures) | **unseen, scored once**: recall 76.5%; wrong values 4.5%; packs with a wrong name or strength 3 of 22 | 22 packs, 98 values, invented (`medicine_packs_test_synthetic.jsonl`) | 2026-12-30 | c2455eb; **changed since**, no unseen score for the present version | recall at least 65%, at most 1 packs with a wrong name or strength: **not met** | `medicine-packs-test1-result.json` | The writer of the packs also wrote the reader. The rules were changed after this score. The person confirms every value before it is compared. |

## SchemeSetu, government schemes

**What it covers**

| What | Count | Counted from | Remark |
|---|---|---|---|
| Schemes | 2 | `schemesetu.thresholds.SCHEME_CRITERIA` | PMJAY, MJPJAY |
| Official pages cited | 6 | `schemesetu.thresholds.SCHEME_CRITERIA` |  |
| Treatments in the Maharashtra list | 2,399 | `schemesetu.treatments` |  |
| Schemes with an open gap in the sources | 1 | `schemesetu.thresholds.SCHEME_CRITERIA` |  |

**What was measured**

| What | Figure | Data | Scored | Version scored | Pass mark | Result file | Remark |
|---|---|---|---|---|---|---|---|
| Eligibility for unseen households | **not measured** | - | - | - | - | - | There is no unseen set of household profiles yet. |

## DaaviSetu, before admission

**What it covers**

| What | Count | Counted from | Remark |
|---|---|---|---|
| Fields on our own information sheet | 6 | `daavisetu.schema.FORM_SECTIONS` | our own layout, not an insurer's form |
| Fields of the standard cashless form | 92 | `daavisetu.standard_form.FIELDS` | 20 for the family, the others stay empty for the doctor and the hospital |
| Insurers' forms in the package | 0 | PDF files in packages/daavisetu/daavisetu |  |
| Items on the general checklist | 7 | `daavisetu.readiness.BASELINE_ITEMS` | written by the team, not reviewed |

**What was measured**

| What | Figure | Data | Scored | Version scored | Pass mark | Result file | Remark |
|---|---|---|---|---|---|---|---|
| Pre-authorisation package for unseen admissions | **not measured** | - | - | - | - | - | No billing-desk person has looked at one. |

## Reference data

Every list the app relies on. No source read so far names an end date, so each "look again by" date is **our own choice**, with its reason. From that day on the tests warn and no release can be made until someone has looked at the source again. "Checked by" means a qualified person outside the team.

| Data | Source | In force from | Rows | Rows with their place in the source | Ends, says the source | Look again by | Reason for that date | Checked by | Remark |
|---|---|---|---|---|---|---|---|---|---|
| CGHS rates, Tier I cities | CGHS Office Memorandum F.No.5-16/CGHS(HQ)/HEC/2024(PartI), 3 October 2025, effective 13 October 2025 | 2025-10-13 | 1,998 | 1,998 (code and page) | not stated | 2027-04-01 | Our own yearly check. The memorandum names no end date; a new one would replace it | nobody yet | 40 random rows were compared with the page inside the team: no error |
| CGHS rates, Tier II and Tier III cities | CGHS Office Memorandum F.No.5-16/CGHS(HQ)/HEC/2024(PartI), 3 October 2025, effective 13 October 2025 | 2025-10-13 | 3,996 | 3,996 (code and page) | not stated | 2027-04-01 | Our own yearly check. The memorandum names no end date; a new one would replace it | nobody yet |  |
| Everyday names tied to one CGHS rate | CGHS Office Memorandum F.No.5-16/CGHS(HQ)/HEC/2024(PartI) | 2025-10-13 | 48 | 48 (page, with the code or the sentence) | not stated | 2027-04-01 | Our own yearly check. The memorandum names no end date; a new one would replace it | nobody yet |  |
| What a CGHS package includes | Annexures II to IV of the same memorandum | 2025-10-13 | 48 | 48 (annexure, no page) | not stated | 2027-04-01 | Our own yearly check. The memorandum names no end date; a new one would replace it | nobody yet | The words that recognise a line are the team's own |
| Hospital words and other names of CGHS rows | The team's own list; no outside source | not applicable | 567 | 0 (none) | not stated | 2027-04-01 | Our own yearly check. The list waits for a review by a qualified person | nobody yet | Marked in the files as not clinically reviewed |
| Diagnosis and expected operations | The team's own list; no outside source | not applicable | 6 | 0 (none) | not stated | 2027-04-01 | Our own yearly check. The list waits for a review by a qualified person (B9) | nobody yet |  |
| Provisions the letters may cite | IRDAI guidelines and acts, each with its link | each row has its own | 5 | 1 (clause, read in the source) | not stated | 2027-03-12 | Our own choice: 180 days after the text was read | nobody yet | Rows that were not read in the source are not used as citations |
| IRDAI rules with their dates | Circulars, guidelines and regulations of IRDAI, listed in data/legal_sources/README.md | each row has its own | 9 | 9 (circular and clause) | not stated | 2027-03-27 | Our own choice: 90 days after the text was read. News articles of 2026 speak of a newer health circular that nobody here has found (ADR-042) | nobody yet | 3 of them are replaced and kept for older letters |
| Periods for a complaint | IRDAI circular 117/9/2024, IRDAI's page for policyholders, Insurance Ombudsman Rules 2017 | each row has its own | 3 | 3 (clause, rule or page) | not stated | 2027-03-27 | Our own choice: 90 days after the text was read. News articles of 2026 speak of a newer health circular that nobody here has found (ADR-042) | nobody yet |  |
| Offices of the Insurance Ombudsman | Page of the Council for Insurance Ombudsmen, copied by hand | undated page, read on 2026-12-29 | 18 | 18 (page) | not stated | 2027-03-29 | Our own choice: 90 days after the page was read. Offices move without notice | nobody yet |  |
| NPPA ceiling prices | Orders of NPPA in the Gazette, 2026-03-25 to 2026-11-02 | 2026-04-01; the later orders name no start date | 913 | 913 (order, serial number and page) | not stated | 2027-04-01 | Our own date: NPPA revises the ceilings every 1 April | nobody yet | Compared with NPPA's own table inside the team: no row missing; 42 prices differ by 1 or 2 paise, and the order's price is used |
| Brand names of listed medicines | The team's own list; no outside source | not applicable | 32 | 0 (none) | not stated | 2027-04-01 | Our own yearly check. The list waits for a review by a qualified person | nobody yet |  |
| Highest GST on medicines | Reports of the 56th GST Council meeting, not the notification itself | 2025-09-22 | 1 | 0 (none) | not stated | 2027-04-01 | Our own date: checked again together with the NPPA ceilings | nobody yet |  |
| Prescription short forms | Usual medical short forms; no document is recorded | not applicable | 16 | 0 (none) | not stated | 2027-04-01 | Our own yearly check. The list waits for a review by a qualified person | nobody yet |  |
| Who can use a scheme | Government pages, each with its link | each row has its own | 2 | 2 (link to the page) | not stated | 2027-03-12 | Our own choice: 180 days after the last look at a page, or at once when a page was found changed | nobody yet | 3 of 7 pages have a fingerprint to compare with. 1 scheme has an open gap: its order does not say whether a family living in another state is covered |
| Treatments in the Maharashtra scheme | Government of Maharashtra order (GR) No. MaPhuYo-2025/E-1044494/MJPJAY & AB-PMJAY (in Marathi) | 2025-11-04, the date of the order; it names no start date | 2,399 | 2,399 (serial number and page) | not stated | 2027-06-27 | Our own choice: 180 days after the last look at the order, or at once when it was found changed | nobody yet | 156 rows were compared with the page inside the team: no error. The press reported a newer order in October 2026 that nobody here has found |
| Everyday words for the treatments | The team's own list; no outside source | not applicable | 266 | 0 (none) | not stated | 2027-04-01 | Our own yearly check. The list waits for a review by a qualified person | nobody yet | Marked in the file as not clinically reviewed |
| Fields and checklist before admission | The team's own list; no outside source | not applicable | 13 | 0 (none) | not stated | 2027-04-01 | Our own yearly check. The list waits for a review by a qualified person (a hospital billing desk) | nobody yet |  |
| Fields of the standard cashless form | IRDAI circular IRDA/HLT/REG/CIR/86/05/2019, Part C | 2019-05-27 | 92 | 92 (page of the circular) | not stated | 2027-04-01 | Our own yearly check. We have not found a statement that this version is still in force. Your hospital or insurer may use another one. | nobody yet |  |

Word lists that only help to recognise wording (rejection reasons, names, kinds of charges) are not in this table.

## Result files not shown

| File | Why |
|---|---|
| `docs/evaluation/stress-load-heavy.json` | speed and stability under load. Its figures for reading letters come from generated letters the rules were made with; the rows on scans and photos are newer |
| `docs/evaluation/stress-load-standard.json` | speed and stability under load. Its figures for reading letters come from generated letters the rules were made with; the rows on scans and photos are newer |
| `docs/evaluation/stress-smoke.json` | speed and stability under load. Its figures for reading letters come from generated letters the rules were made with; the rows on scans and photos are newer |
