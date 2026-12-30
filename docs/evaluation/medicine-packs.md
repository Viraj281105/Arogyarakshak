# Reader of medicine strips, boxes and bottles (plan item M4, ADR-078)

**All packs here are invented, and written by the author of the reader.** The figures are not figures for real packs. No photo of a real strip has been read.

## What was scored
Two sets of 22 packs, each committed before it was scored, and scored once. The pass mark was written before the first score.
Each pack was scored as typed text, and as a drawn picture (tilted, blurred, noisy, saved as JPEG) through the real text recognition.

| | First set | Second set |
|---|---|---|
| Packs | `medicine_packs_test_synthetic.jsonl` | `medicine_packs_test2_synthetic.jsonl` |
| Reader | commit `c2455eb` | commit `b485115`, after the faults of the first set were fixed |
| Scored | 30 December 2026 | 30 December 2026 |
| Full result | `medicine-packs-test1-result.json` | `medicine-packs-test2-result.json` |

## Result: the pass mark was not met
Name, strength, form, contents and price count as one value each; 98 are stated in each set. The last column counts packs where a wrong name or
strength was filled in.

| Set | Input | Values read | Needed | Wrong values | Packs with a wrong medicine | Allowed | Met |
|---|---|---|---|---|---|---|---|
| second | typed | **85.7%** (84 of 98) | 80% | 7.3% | **4 of 22** | 0 | **No** |
| second | drawn | **84.7%** (83 of 98) | 65% | 7.3% | **5 of 22** | 1 | **No** |
| first | typed | 81.6% (80 of 98) | 80% | 4.5% | 3 of 22 | 0 | No |
| first | drawn | 76.5% (75 of 98) | 65% | 4.5% | 3 of 22 | 1 | No |

Enough was read each time. The part about wrong medicines is the one that failed.

## What went wrong
- **Second set, the worst fault:** "Lactic Acid Bacillus 150 million spores" has no strength the rules know, and was dropped without a word. Only the zinc was named.
- Preservatives under one shared remark, a salt in brackets, "equivalent t0" (a zero read for an o), and "Contains:" without "Each" gave wrong names.
- First set: preservatives and buffers were taken as ingredients, and "sachet of 21.8 g" as a volume.

## After the scores
All these faults are fixed, with tests. One test now breaks each ingredient of 120 invented combinations in seven ways and in five layouts: the reader must
then name nothing. It found more faults of the same kind, and reading the code found others (text cut at the limit, an ingredient in brackets).

On the same packs the present reader gets 97 and 95 of 98 values typed, and 95 and 92 drawn. One drawn pack still counts as wrong: it reads 2% w/w where the label says
20 mg/g, which is the same strength. **That is not a score.** The present reader has no score on unseen packs.

The labels of `t04` and `u21` leave out the form, which the pack does state. The files stay as scored.

## What is not measured
Real strips: foil that reflects, curved bottles, worn print, a photo out of focus. Prescriptions as photos. Handwriting is not read at all.

## Next
Photos of real packs, labelled by someone who has not seen the rules (M8, issue 108).

## Run it
In `apps/api`: `python -m app.evaluation.medicine_packs dev typed`. `drawn` needs the image with text recognition.
