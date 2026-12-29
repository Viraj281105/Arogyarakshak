# Readers of policy schedules, discharge summaries and prescriptions (plan item K4, ADR-077)

**All numbers here are on invented papers, written by the author of the readers.** They show how the rules do on layouts that author
could imagine. They are not a figure for real papers. No real paper has been read. The Hindi and Marathi papers are unreviewed.

## What was scored
Two sets of 21 papers, 7 of each type, in English, Hindi and Marathi. Each set was committed before it was scored, and scored once.

| | First set | Second set |
|---|---|---|
| Papers | `case_documents_test_synthetic.jsonl` | `case_documents_test2_synthetic.jsonl` |
| Readers | commit `cfcdaea` | commit `486ea01`, after the faults of the first set were fixed |
| Scored | 29 December 2026 | 29 December 2026 |
| Full result | `case-documents-test1-result.json` | `case-documents-test2-result.json` |

No pass mark was named before the runs. The first run's output was only kept as text; its file was made again from the same commit and set,
and the counts are the same. The papers are typed text: no scan and no photo was scored.

## Result
Recall is the share of the values stated in the papers that were read. A wrong value is one the paper does not state, or states otherwise.

| Paper | Set | Recall | Wrong values | Medicine lines right | Lines left out |
|---|---|---|---|---|---|
| Policy schedule | second | **77.6%** (38 of 49) | **0** of 84 fields | | |
| | first | 80.4% (45 of 56) | 3 of 84 (3.6%) | | |
| Discharge summary | second | **71.1%** (27 of 38) | **2** of 42 (4.8%) | | |
| | first | 68.4% (26 of 38) | 0 of 42 | | |
| Prescription | second | **92.9%** (13 of 14) | **0** of 14 | **69.0%** (20 of 29) | **1** |
| | first | 85.7% (12 of 14) | 0 of 14 | 92.9% (26 of 28) | 0 |

The second set is the one to quote. Seven papers of a type are few: one paper more or less moves these figures by several points.

## What went wrong in the second set
- **A medicine "On hold" was shown like a prescribed one,** and **one medicine line was left out** without a word. For a prescription these
  are the two worst faults. Both are fixed, with tests: a medicine to stop, avoid or hold is always shown as unread, and every line after
  "Rx" comes back.
- The two wrong values of the discharge summary: the second of two diagnoses was cut off, and "(Neurology)" was kept with the doctor's name.
- Most misses are labels and layouts the rules did not know: a card instead of a schedule, dates in a sentence, values in table columns.

## After the scores
The rules were changed on what both sets showed, and once more when the app was tried (a limit named after its treatment, such as "Cataract
limit"). On the same papers they now read 47 of 49, 36 of 38 and 14 of 14 values of the second set, 28 of its 29 lines, and leave none
out. **That is not a score.** The present readers have no score on unseen papers.

The labels of the second set leave out one limit for cataract in a policy. The present reader finds it, and the scorer counts it as an extra line.

## What is not read
- Handwriting. Most Indian prescriptions are still written by hand.
- A diagnosis inside the sentences of a certificate, and a strength without a unit ("0.4"): the line comes back unread.
- Tables whose columns lost their order in the text. Of a scanned paper, the first pages only (the existing limit of the text recognition).

## Next
Papers written by someone who has not seen the rules, then real papers with consent (plan item I10).

## Run it
`load_documents("dev")` and `score_documents(...)` in `apps/api/app/evaluation/case_documents.py`. The 20 papers of the development set are
in `case_documents_dev_synthetic.jsonl`.
