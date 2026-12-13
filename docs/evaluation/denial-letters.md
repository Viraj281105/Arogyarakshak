# Rejection-letter reader: held-out result (week plan task 3.6)

**All numbers on this page are on synthetic letters** (written by us, not real insurer letters), 10 of them. They
show how the reader does on letters written the way we imagined them. They are **not** an accuracy figure for real
insurer letters and must not be quoted as one (issue 186). The Hindi and Marathi letters and their labels are
machine-written and unreviewed.

## What was scored

| | |
|---|---|
| Reader | `kadi.denial_letter.read_letter`, rules only (the optional model pass was off), repository commit `7ee007f`, clean working tree |
| Letters | `data/evaluation/denial_letters_heldout_synthetic.jsonl`: 10 letters (4 English, 3 Hindi, 3 Marathi), file hash prefix `045be9aea45023f9` |
| Scorer | `apps/api/app/evaluation/denial_extraction.py` (definitions in its header) |
| Scored | **Once**, 2026-12-13, after the rules were frozen. Full output: `denial-letters-heldout-result.json` |

The rules were tuned on the 20 dev letters only. The held-out letters were not read or scored before this run.

## Result

| | held-out (10 letters, 90 fields) | dev (20 letters, rules tuned on them) |
|---|---|---|
| **Wrong-value rate** (a false value shown to the person) | **6.7%** (6 of 90) | 4.4% |
| Recall (facts the letter states that it got) | **64.7%** | about 80% |
| Precision (of the values it asserted, right) | 90.2% | n/a |
| Values asserted where the letter does not clearly say (spurious) | 0 | 0 |

The wrong-value rate is the number to read first: a wrong value is the costly error, a missed one only means the
person types it. It is higher than on the dev letters, as expected when rules were tuned on those.

| Field | correct | wrong | missed | held back correctly |
|---|---|---|---|---|
| insurer name | 0 | 0 | 10 | 0 |
| policy number | 9 | 0 | 1 | 0 |
| claim number | 7 | 0 | 2 | 1 |
| letter date | 10 | 0 | 0 | 0 |
| claimed amount | 8 | 0 | 2 | 0 |
| amount paid | 6 | 0 | 4 | 0 |
| denied amount | 5 | 0 | 4 | 1 |
| **insurer's reason** | **4** | **6** | 0 | 0 |
| clause cited | 6 | 0 | 1 | 3 |

By language (correct / wrong of that language's fields): English 20 / 3, Hindi 16 / 2, Marathi 19 / 1.

## What the numbers say

- **Every wrong value is the insurer's reason** (6 of 10 letters: en-09, en-10, en-11, hi-08, hi-09, mr-08). In each,
  the reader chose a supporting sentence from the right letter (a notice rule, a pointer to an annexure, "see the
  exclusion list") rather than the sentence that states the decision. None is an invented fact. The reason is also the
  field the rules were tuned on most, and it still fails on new letters, so this is a weak field, not a tuned one.
- **Every other field has no wrong value** on these letters. Policy number, claim number, letter date, amounts and
  clause make no false assertions; they miss (24 misses in total) rather than guess.
- **The insurer's name is never read** (0 of 10). It is not extracted by the rules; the person types it, or the optional
  model pass may supply it (unscored).
- **The scorer's reason match is lenient** (containment either way). A stricter match would score the reason lower.

## What this does not tell us

- It says nothing about real letters, scanned letters or OCR errors (the reader was given text).
- 10 letters, 3 per non-English language: one more or fewer wrong field moves a rate by about 1 point, and per-language
  rows are too small to compare.
- The same author wrote the dev and held-out letters in one sitting, so they are less different from each other than
  two real sources would be.
- **The held-out set is now spent.** Changing the reason rules because of these six cases and rescoring on the same
  letters would not be a held-out result. A rule change needs new held-out letters, written without reading these.
- The optional model pass (`DENIAL_LETTER_LLM_ENABLED`) has never been scored.

## What this means for the product

The person confirms every value, and sees the quote beside it, so a wrong reason is shown with the words it came from
and can be corrected. Even so, 6 of 10 is too many to ask them to correct. The reason picker is the next thing to
improve, with new held-out letters set aside first.
