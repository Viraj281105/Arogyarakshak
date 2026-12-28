# Rejection-letter reader: held-out results (week plan task 3.6)

Eight held-out sets have been scored, each once: the first below, then one section each for the second to the eighth
("Second held-out set" to "Eighth held-out set"). The figures in the first section (10 letters) are for the first set only.

**All numbers on this page are on synthetic letters** (written by us, not real insurer letters): 94 held-out letters across the eight sets (10, then 12 each), plus the 20-letter dev split. They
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

---

## Second held-out set (scored 2026-12-13, after one rule change)

The first set was spent, so 12 new synthetic letters (5 English, 4 Hindi and 3 Marathi: `en-13`..`en-17`,
`hi-10`..`hi-13`, `mr-10`..`mr-12`) were written without opening it and committed (`233b2fe`) before any rule
change. The reader was then changed once and frozen at `3237e79`: sentences that only point at a list or
annexure, or only recite a rule, now rank one step below the sentence that states the reason. The change was
tuned on the dev letters only and was **neutral there** (12 of 20 reasons correct before and after; wrong-value
rate unchanged at 4.4%), so it was not shown to help on dev. Scored once, rules only, file hash prefix
`f8bf763e14c8da9a`; full output in `denial-letters-heldout2-result.json`.

| | held-out 2 (12 letters, 108 fields) | held-out 1 (10 letters, 90 fields) |
|---|---|---|
| **Wrong-value rate** | **4.6%** (5 of 108) | 6.7% (6 of 90) |
| Recall | **60.6%** | 64.7% |
| Precision | 91.9% | 90.2% |
| Spurious | 0 | 0 |

By language (correct / wrong): English 29 / 3, Hindi 17 / 1, Marathi 11 / 1.

| Field | correct | wrong | missed | held back correctly |
|---|---|---|---|---|
| insurer name | 0 | 0 | 12 | 0 |
| policy number | 11 | 0 | 1 | 0 |
| claim number | 8 | 0 | 1 | 3 |
| letter date | 12 | 0 | 0 | 0 |
| claimed amount | 7 | 0 | 5 | 0 |
| amount paid | 6 | 0 | 4 | 2 |
| denied amount | 3 | 0 | 4 | 5 |
| **insurer's reason** | **5** | **5** | **2** | 0 |
| clause cited | 5 | 0 | 3 | 4 |

### What this says

- **This is not evidence that the change helped.** 4.6% against 6.7% is one wrong field fewer out of different
  letters in a different style (these are shorter, with the reason placed among other plausible sentences). That
  difference is well within noise at this size, and recall went slightly down.
- **The reason is still the weak field, and still the only one with wrong values:** 5 of 12 correct, 5 wrong, 2
  missed. The failures are of two kinds. (1) The reader asserts the one sentence that matches its word list even
  when that is a clause recital or a table line (`en-13`, `en-16`, `en-14`, `mr-12`), rather than saying it is not
  sure. (2) The real cause uses wording the list does not have ("neither condition was declared", "the notice
  arrived after seven days"), so it is missed (`hi-10`, `mr-11`) or a nearby sentence is taken (`hi-11`).
- **Every other field again made no false assertion.** Misses are many (32 of 108) but none is a false value.
- **Amounts and denied amount are missed often** (claimed 5 of 12, denied 4 of 7 stated). Wording such as "claim
  for", "Re: Claim", words for numbers ("पचास हजार रुपये") and a "total deduction" line are not all read.
- The insurer's name is still never read (0 of 12).

### Limits specific to this set

- The same person wrote these letters and then changed the rules, knowing the first set's failures, so they are
  less independent than a set written by someone else. They are not independent of the dev set's style either.
- 12 letters, 3 to 5 per language: do not compare languages.
- Several labels are judgement calls between two reason-like sentences (`en-13`, `en-15`, `hi-11`); a different
  author might label them differently and move the reason score either way.
- **This set is spent too.** Do not tune on it. Further reader work needs a third set, ideally written by someone
  who has not seen the rules.
- Synthetic letters, text only: nothing here speaks to real or scanned letters.

### What to do next

Two changes would address what these runs show, and both are about the reader being **too sure**: when the only
matching sentence is a clause recital or a header line, report the reason as unclear (or not found) instead of
asserting it, and widen the word list from real cause wording. Neither is done. The screen already shows the quote
and the person confirms it, so a wrong reason is visible, but it should not be asserted when the reader is guessing.

---

## After the second set: the reader now abstains on a guessed reason (not scored on held-out)

Both held-out sets showed the reader asserting a sentence that only cites a clause, points at a list or recites a
rule, because it was the only sentence matching its word list. The reader was changed again (this is **after** the
numbers above, so they describe the readers at `7ee007f` and `3237e79`, not this one):

- If every best-ranked sentence only cites a clause, points at a list or recites a rule, the reason is **not
  asserted**: two or more such sentences give `unclear` (the person chooses), a single one gives `not_found`.
- A sentence that gives a cause ("because", "therefore", "इसलिए", "क्योंकि", "म्हणून"…) is never treated as a mere
  mention, even if it cites a clause.

On the 20 dev letters (which the rules were tuned on, so not an accuracy figure): reasons asserted wrongly 8 to 5,
three of them now `not_found`, correct reasons unchanged at 12 of 20, overall wrong-value rate 4.4% to 2.8%, recall
unchanged. **It has not been scored on held-out letters** (both sets are spent); the effect on new letters is unknown.

Cost: the category suggestion is made from the asserted reason, so on three dev letters (`en-03`, `en-04`, `en-06`)
it now says "none" where it was right. A category is never suggested from a sentence the reader is guessing at, and
the confirm screen always shows the reason quote beside the category. A wrong reason shown with its quote is what
this change reduces; a missing one only means the person types it.

Next evidence needed: a third held-out set written by someone else, scored once.

---

## Third held-out set (scored once, 2026-12-15, reader unchanged since the second set)

12 new synthetic letters (`en-18`..`en-21`, `hi-14`..`hi-17`, `mr-14`..`mr-17`; file
`denial_letters_heldout3_synthetic.jsonl`, split `heldout3`) were written before any reader change that day and
scored once with the reader as it stood after the second set. They use layouts the earlier sets lack: a tabular
decision notice, a "Re:" letter, a OCR-noisy letter (`O` for `0`), a letter with no claim number, and one letter
with two competing claimed amounts. Labels were written by hand; Hindi and Marathi text is machine-written and
unreviewed. Full output: `denial-letters-heldout3-result.json`.

| | held-out 3 (12 letters, 108 fields) | held-out 2 | held-out 1 |
|---|---|---|---|
| **Wrong-value rate** | **5.6%** (5 wrong + 1 spurious) | 4.6% | 6.7% |
| Recall | 57.0% | 60.6% | 64.7% |
| Precision | 89.1% | 91.9% | 90.2% |

Weak points confirmed on a third independent set: the **insurer's name is never read (0 of 12)**, the stated reason
is correct in 4 of 12 and wrong in 2, and a clause is wrong in 3 of 7 asserted. These are the next fixes, to be made
on the dev split only; this set is now spent and a fourth is needed before the next held-out score.

## Photographed and scanned letters (2026-12-15, dev-style check, not a held-out score)

The stress run showed photographed letters as the weakest case (wrong-value rate 42.9 percent on photos). To find
out why, 15 English letters were generated per kind (scan and phone photo, the generator's own noise and tilt, read
by the real OCR engine in the API image) and every wrong value was traced to the OCR text. The same seeds were read
before and after each change. These letters come from the same generator as the rules were written against, so this
is a regression signal and a way to find defects, not a held-out score and not a statement about real phone photos.

**What was wrong.** Mean OCR confidence was 0.78 to 0.79 on letters that still carried wrong values, so the retake
gate (0.55) did not fire: confidence does not predict these errors. Every wrong *amount* was the same defect: the
engine returns `95,000` as `95 , 000`, `95 000` or `1,37 ,900` and the reader stopped at the first space and showed
`95` or `1,37` as the amount. Two more: `07.06.2026` came back as `07 06.2026` and the date was missed, and the
word `Officer` read as `Of4icer` right after the word `policy` was taken as a policy number.

**What changed** (`packages/kadi/kadi/denial_letter/fields.py`, tests in `test_denial_letter_ocr_slips.py`):
- A thousands group split by a space is joined only when the digits are all there (`95 , 000`, `95 000`,
  `1,37 ,900`, `1 , 20 , 000`). Two digits after a space (`5, 25`) are not joined.
- A number that stops at a comma followed by a garbled group of three characters with a digit in it (`32,BO0`) is
  now left unread instead of showing `32`.
- A date may lose its first dot (`07 06.2026`). A day that is gone (`Ach June 2026`) is still not guessed.
- Without the word "Number" or a colon, a policy or claim number needs at least four digits.

**Result on the same 6 letters per kind, before to after:**

| | wrong-value rate | correct values of 35 to 37 |
|---|---|---|
| Scan | 56.5% to 34.8% | 10 to 15 |
| Phone photo | 37.5% to 16.0% | 15 to 21 |

On all 15 letters per kind after the changes: scan 28.3% wrong, recall 48%; photo 19.6% wrong, recall 50%. No wrong
amount or date is left on these. What remains is the insurer's name and the policy and claim numbers with one
character misread (`Mucual` for `Mutual`, `HA/CL` for `HH/CL`, `Tm-IND` for `TH-IND`). They are shown as read, with
the letter's own words as the quote, and the person corrects them; guessing the right letter would break the rule
that nothing is shown that is not on the page. Other misses are values the engine dropped (`Rs` with no number, the
rupee sign read as a `2`, `4th` read as `Ach`).

### Hindi and Marathi photographs (2026-12-15, same kind of check)

**Before:** with `OCR_LANGUAGES=en` the OCR engine cannot read Devanagari. On generated scans and photos the mean
confidence was 0.22 to 0.29, nothing was found (0 correct of 107 fields, 0 wrong) and the reader said "try a clearer
photo", which is the wrong advice for that cause.

**Why not just load `hi,mr,en` for every image:** it reads Devanagari, but English letters get worse (mean
confidence 0.79 to 0.55; correct values on 8 English scans 22 down to 6). So the English reader runs first and the
Devanagari reader runs only when that reading is garbage (`OCR_FALLBACK_LANGUAGES=hi,mr,en`, below
`OCR_FALLBACK_CONFIDENCE=0.4`); the better reading is kept (`packages/kadi/kadi/ocr/ocr_parser.py`, tests
`test_ocr_fallback.py`). English results with the fallback on are unchanged (confidence 0.81, 22 correct).

**Reader rules for what the Devanagari model gets wrong** (`fields.py`, tests
`test_denial_letter_devanagari_ocr_slips.py`, every case taken from real OCR output on a generated letter): a dropped
anusvara or vowel sign in a label (`क्रमांक` read `कमाक` or `करमाक`, `संख्या` read `सख्या`, `मंजूर` read `मंजर`), spaces
around the date separators, the rupee sign read as `र` or `रे`, a comma read as a dot (`95 . 000`), and an amount that
comes right after its label with no rupee sign at all (`दावा रक्कम 35, 500`, taken only when it has a digit group or
four digits, so `Claim 12345` and `3 items` are not amounts).

**Result, 8 generated letters per kind** (correct values / wrong values / of about 47 fields each):

| | before (English OCR only) | fallback on, first rules | fallback on, final rules |
|---|---|---|---|
| Hindi scan | 0 / 0 | 6 / 12 | 12 / 13 |
| Hindi photo | 0 / 0 | 11 / 5 | 13 / 5 |
| Marathi scan | 0 / 0 | 14 / 8 | 17 / 11 |
| Marathi photo | 0 / 0 | 13 / 8 | 16 / 10 |

On 20 Hindi and Marathi letters by field, final rules: claimed amount 11 correct (was 5), letter date 12 (was 6),
claim number 5, policy number 6, paid amount 4. The dev-split text letters did not move (wrong-value rate 2.8 percent).

**What is still wrong or missed.** Wrong values are mostly one-character misreads shown as read: the insurer name
(`लिमिटेड` with a stray nukta) and the Latin letters of the policy number (`PH-LED` for `PH-MED`); and three claimed
amounts where the engine misread a digit or read the rupee sign as a digit (`15000` for `95000`, `270000` for
`70000`). Misses: the paid amount of `0` is usually dropped by the engine (16 of 20), and a label whose first word is
garbled (`दावा` read `GIa|`) is left unread rather than guessed, because `की गई राशि` alone could be the claimed or the
paid amount. The person confirms every value against the quoted words either way. These are generated letters with
the generator's noise, not real phone photos.

## Fourth held-out set, written blind (scored once, 2026-12-16, reader at `97c8f22`)

12 synthetic letters (`en-22`..`en-25`, `hi-18`..`hi-21`, `mr-18`..`mr-21`; `denial_letters_heldout4_synthetic.jsonl`,
SHA-256 prefix `5bef54abc16f3b6d`). Unlike sets 1 to 3, they were written by a model agent that was given only the
letter format and labelling rules, and told not to open the reader, the earlier sets or the docs (it reports that it
did not; project notes and recent commit titles were in its context automatically). The format was checked without
reading the letters, and the reader was not changed. Full output: `denial-letters-heldout4-result.json`.

| | held-out 4 (blind) | held-out 3 | held-out 2 | held-out 1 |
|---|---|---|---|---|
| **Wrong-value rate** | **8.3%** (8 wrong + 1 spurious) | 5.6% | 4.6% | 6.7% |
| Recall | 58.0% | 57.0% | 60.6% | 64.7% |
| Precision | 85.0% | 89.1% | 91.9% | 90.2% |

By field (correct / wrong or spurious / missed, out of 12 letters): insurer name 6/2/4, policy number 9/0/3, claim
number 9/0/2, letter date 5/0/7, claimed amount 8/1/3, paid amount 3/0/2, refused amount 3/0/1, stated reason 6/2/4,
clause 2/4/3.

**Reading it.** This is the worst wrong-value rate of the four. The clause is the weakest field (4 wrong of 6
asserted), and the letter date is missed in 7 of 12 (never wrong). The sets differ in author and layout, and 12
letters are few, so the difference from set 3 is not evidence that the reader got worse. It is still synthetic,
model-written text with unreviewed Hindi and Marathi, on typed text rather than photographs: it says nothing about
real insurer letters. **This set is now spent.** The clause and date fixes are to be made on the dev split only.

**Labels in doubt (found after scoring; the scored file and figures are left as they were).**

- `en-25` `claimed_amount` is labelled `unclear`, but the letter names Rs. 67,850 as the "Claimed amount"; Rs. 76,580 is
  the hospital bill. The one spurious value counted above rests on this label.
- 2 of the 4 "wrong" clauses differ from the label only by the bracketed name that this project keeps after the number
  (counted without reading the letters). The brief given to the blind author did not say to keep it. The other 2 are
  real: the reader returned part of the reference.

So up to 3 of the 9 wrong or spurious values may be faults of the labels and not of the reader.

## Date and clause forms (2026-12-16, not scored on held-out)

Set 4 showed the clause and the letter date as weak. The dev letters show neither problem (clause 12 of 12, date 20
of 20), so the change was made from common Indian letter forms, written as invented lines in
`packages/kadi/tests/test_denial_letter_date_and_clause_forms.py`, not from any held-out letter:

- Date: `12-Nov-2026`, "Date of letter / issue / notice", "Pune, 12 November 2026". A date labelled as an admission,
  discharge, intimation or other event, or as "your ... dated", is no longer taken as the letter's date.
- Clause: "Clause No. 4.2", "खंड क्रमांक 4.2", "कलम क्र. 4.2", IRDAI "Code Excl01". A provision of an Act, Rules,
  Regulations or Circular is no longer offered as a policy clause.

Dev figures are unchanged, and **the effect on new letters is unknown**: a fifth held-out set is needed to measure it.

## Fifth held-out set, written blind (scored once, 2026-12-17, reader at `5060408`)

12 synthetic letters (`en-26`..`en-29`, `hi-22`..`hi-25`, `mr-22`..`mr-25`; `denial_letters_heldout5_synthetic.jsonl`,
SHA-256 prefix `0a84216fd4c07010`), written by a model agent given only the letter format and labelling rules and told
not to open the reader, the earlier sets or the docs (as for set 4). I did not read the letters; the format was checked by
script, and the reader was not changed. It was written after the 16 December date and clause changes, to measure them.
Full output: `denial-letters-heldout5-result.json`.

| | held-out 5 (blind) | held-out 4 (blind) | held-out 3 | held-out 2 | held-out 1 |
|---|---|---|---|---|---|
| **Wrong-value rate** | **8.3%** (9 wrong, 0 spurious) | 8.3% | 5.6% | 4.6% | 6.7% |
| Recall | 74.4% | 58.0% | 57.0% | 60.6% | 64.7% |
| Precision | 88.2% | 85.0% | 89.1% | 91.9% | 90.2% |

By field (correct / wrong or spurious / missed / abstained, of 12 letters): insurer name 10/1/1/0, policy number
9/0/3/0, claim number 8/0/1/3, letter date 10/2/0/0, claimed amount 7/0/4/1, paid amount 7/0/0/5, refused amount
5/0/2/5, stated reason 3/6/3/0, clause 8/0/0/4.

**Reading it.** Recall is higher than on any earlier set, and the clause and date fields, the two weak ones in set 4,
are better here (clause 8 correct and none wrong, against 2 of 6 before; date 10 of 12 correct, against 5, and 2 wrong,
against none). The wrong-value rate is unchanged at 8.3%, and 6 of the 9 wrong values are the **stated reason**. Different
authors and layouts, 12 letters and synthetic, unreviewed Hindi and Marathi mean this does not show that the changes
helped; it is a consistent signal only. The reader's date rule returned a wrong date for `hi-23` and `hi-25`.

**Labels in doubt (from the author's report, before scoring; the file and figures are left as written).** `en-27`: the
letterhead is a TPA acting for the insurer, labelled as the insurer. `en-29` and `hi-25`: the letter gives two reasons and
the author picked one; `en-29`'s clause is cited only for the second reason. `mr-25` `paid_amount`: two figures labelled
`unclear`. So some of the 6 stated-reason and the one insurer-name errors may be faults of the labels; I did not check which.

**This set is now spent.** Next: fix the stated-reason rule and the two date failures on the dev split only, then a
sixth set.

## Stated-reason rule: notice blocks and advice (2026-12-17, not scored on held-out)

After the fifth set, I read the six wrong `stated_reason` values (predicted against label) to see why. That means I read
parts of the spent set 5, and nothing from it was copied into a test or the rules. Two were real reader faults; the other
four were two-reason letters where the reader picked a defensible sentence and the author a different one, so they are
label choices, not faults, and the rule was not changed for them.

- **Notice blocks.** A "Label : value" block has no sentence ends, so the whole block was read as one sentence and the quote
  was cut at the length limit. Each such line is now its own unit, and only a line labelled as the reason (Remarks, Reason,
  Grounds, Basis, कारण, टिप्पणी, शेरा, नोंद, आधार) is a candidate; its label is not part of the quote. The value of any other
  label ("Policy Type : Exclusion Plus") is ignored.
- **Advice.** "You may submit a fresh claim after the waiting period ends" repeats the reason's words and was chosen over the
  sentence that states the reason. Advice about resubmitting or re-applying (English, Hindi, Marathi) is never the reason.

Tests: `packages/kadi/tests/test_denial_letter_reason_forms.py`, written from invented lines before the change (4 of 5
failed first). All 156 `test_denial_letter_*` tests in `packages/kadi/tests` pass, and so do the `apps/api` denial-letter tests (39 passed, 2 skipped). **Dev figures are identical before and
after** (wrong-value rate 2.8%, stated reason 12 correct / 5 wrong / 3 missed of 20), so the change is not tuned to dev and
**its effect on new letters is unknown**: a sixth held-out set is needed. Not run here: the full suite on PostgreSQL (CI does that).

A first version of the rule cut after every "Label : value" line and so split a sentence that wraps onto a second line (demo letter D's "Decision: ..."); CI's end-to-end test caught it. A label line now ends its unit only when it ends a sentence or the next line starts a new one (a label, a blank line, a capital or a digit); a lower-case or Devanagari next line is a continuation. In a Hindi notice block, a label line without a full stop followed by another Devanagari line is therefore read as one sentence.

## Number and amount forms (2026-12-17, not scored on held-out)

After sets 4 to 6 the facts the reader still held back were mostly the policy number, claim number and the three amounts: 35 of them on sets 4 to 6. Reading them showed four shapes: Hindi and Marathi abbreviations ("नं.", "सं.", "न०", a bare "पॉलिसी:"), amount labels the reader did not know, an amount that sits inside a sentence, and an amount written in words.

The rules were changed from invented lines (`packages/kadi/tests/test_denial_letter_recall_forms.py`, 50 cases). Words are read by `kadi/denial_letter/number_words.py`: a table of 0 to 99 in Hindi and Marathi listed by value, plus सौ/शे, हजार, लाख and करोड़/कोटी; a leading scale, two counts in a row or any word outside the table refuses the whole amount. A wrong amount harms the person more than a held-back one, so a misspelt word is never rounded to something smaller.

| Check | Before | After |
|---|---|---|
| Dev facts correct (of 180) | 145 | 148 |
| Dev wrong | 5 | 5 (all stated reason) |
| Dev missed | 7 | 4 |
| Held back on sets 4 to 6, these five fields | 35 | 3 (not evidence: those sets were read to write the rules) |
| New wrong or spurious on sets 1 to 6 | | none (checked with the classifier; the scorer refuses a second score) |

**Limit.** The spent sets were read to find these shapes, so their figures cannot be used for this change. The effect on new letters is unknown until an eighth set, written blind, is scored once. The number-word table was written from memory of the two languages and is checked only by tests; a Marathi or Hindi speaker should read it (human review item).

## Sixth held-out set, written blind (scored once, 2026-12-17, reader at `a6abe23`)

12 synthetic letters (`en-30`..`en-33`, `hi-26`..`hi-29`, `mr-26`..`mr-29`; `denial_letters_heldout6_synthetic.jsonl`,
SHA-256 prefix `adb1bdda937a574e`), written by a model agent given only the letter format and labelling rules (the
same brief as set 5; it reports opening no other file). I did not read the letters; the format was checked by script, and
the reader was not changed. The reader is the one with the stated-reason fix of PR 245 (notice blocks and resubmission
advice), so this is the first held-out score after that change. Full output: `denial-letters-heldout6-result.json`.

| | held-out 6 (blind) | held-out 5 | held-out 4 | held-out 3 |
|---|---|---|---|---|
| **Wrong-value rate** | **7.4%** (7 wrong + 1 spurious) | 8.3% | 8.3% | 5.6% |
| Recall | 67.1% | 74.4% | 58.0% | 57.0% |
| Precision | 88.1% | 88.2% | 85.0% | 89.1% |

By field (correct / wrong or spurious / missed / abstained, of 12 letters): insurer name 11/0/1/0, policy number 11/0/1/0,
claim number 8/0/1/3, letter date 10/1/1/0, claimed amount 5/1/5/1, paid amount 4/0/3/5, refused amount 2/0/4/6, stated
reason 3/5/4/0, clause 5/1/2/4.

**Reading it.** The stated reason is still the weak field: 3 correct and 5 wrong, the same as set 5 (3 and 6), and all four
English letters are wrong. So the PR 245 fix did not move this number on new letters; it addressed two faults seen on set
5, and these letters fail in other ways. I have not read the six wrong values and did not tune anything. The wrong-value
rate (7.4%) is within the range of the earlier sets, and 12 letters are too few to call it better or worse. Recall is lower
than on set 5 (67% against 74%): the refused and paid amounts are often not read (4 and 3 missed, with 6 and 5 abstentions).

**Labels in doubt (from the author's report, before scoring; the file and figures are left as written).** Several letters
give two reason-like sentences and the author chose the one stating the cause (`en-30`, `en-33`, `hi-26`, `hi-29`, `mr-26`,
`mr-28`, `mr-29`); `hi-28`, `en-33` and `mr-29` carry an `unclear` amount the reader could argue about (`hi-28`'s
`claimed_amount` counts as the one spurious value); `mr-28`'s clause is an annexure item, not a numbered clause; `en-30` and
`hi-26` have a `denied_amount` taken from the sentence that restates the claimed figure. I did not check how many of the 8
wrong or spurious values are label faults.

Synthetic, model-written, unreviewed Hindi and Marathi, typed text and 12 letters: it says nothing about real insurer
letters. **This set is now spent.** Next: read why the reason fails on the dev split's lookalikes before changing the rule, and
write a seventh set before the next score.

## Stated-reason rule: claim recitals, and what the dev failures really are (2026-12-17, not scored on held-out)

I listed the five wrong and three missed `stated_reason` values on the **dev** split (predicted against label); I did not
read the wrong values of sets 5 or 6 for this. They are not all the same kind of failure:

- **Style, not fault (`en-02`, `hi-02`, `hi-06`, `mr-03`):** the author labelled the factual sentence ("you were admitted
  for investigations only") and the reader picked the sentence that states the rule and its consequence ("... is not
  within the definition of hospitalisation, therefore not payable"), or the other way round. Both are defensible
  statements of the reason, but the scorer only accepts a prediction that contains the label (or the reverse), so these
  count as wrong. Changing the rule to match the author's taste would be tuning to the labels, so I left them.
- **A fault (`mr-02`):** the reader picked "you have claimed Rs. 1,85,000 for treatment at Example Aesthetic Hospital",
  which only recites the claim and matched the reason words through the hospital's name. A sentence that recites the claim
  (an amount plus "claimed" or "दावा केला") and does not say the claim is refused or give a cause now ranks one step lower.
  "With reference to your claim for Rs. ..., we found you had pre-existing hypertension" is not touched (an existing test
  caught a first, broader version). `mr-02` now picks a different, defensible sentence about the surgery being aesthetic,
  so the dev count does not change (still 12 correct / 5 wrong / 3 missed of 20).
- **Deliberate abstentions (`en-03`, `en-04`, `en-06`):** the best sentence cites a clause, points at a list or recites a
  rule, so the reader returns nothing rather than guess (the abstention rule added after the second held-out set).

Tests: four new cases in `packages/kadi/tests/test_denial_letter_reason_forms.py`, written first (3 failed). All 160
`test_denial_letter_*` tests in `packages/kadi/tests` pass, and so do the `apps/api` denial tests (40 passed, 2 skipped).

**Decision for the maintainer.** Four of the five dev "wrong" values, and probably many on the held-out sets (the author's
labels were often the other of two defensible sentences), are label choices. If the scorer also accepted the sentence that
states the cause, or if the label allowed two quotes, the stated-reason wrong-value rate would measure the reader and not
the author's taste. That changes what the number means across all six sets, so it needs your decision before I change it.

## Accepting either defensible reason sentence: the same-kind measure (2026-12-17)

Decision (maintainer): the scorer should not penalise the reader for picking the other defensible sentence. The strict figures
are kept exactly as they were, so every number above stays comparable and the regression gate does not move. Beside them
`evaluate_denial_extraction` now returns `stated_reason_same_kind`: of the strict stated-reason "wrong" values, how many are a
sentence of the **same kind of reason** as the label (the lexicon kinds in `kadi/denial_letter/reason.py`, for example both
about an exclusion or both about a late intimation), and the wrong-value rate if those were accepted. The kind is the
reader's own lexicon, so it can over-credit. Tests: three new cases in `apps/api/tests/test_evaluation_denial_extraction.py`
(13 pass).

I applied it without changing any reader: dev with the current reader, and sets 4, 5 and 6 with the reader as it was when each
was scored (`97c8f22`, `5060408`, `a6abe23`). Sets 1 to 3 were not recomputed (no reader commit was recorded for them). This
is a second reading of existing outputs under a metric chosen after the results were known, not new evidence.

| Split | Strict stated-reason wrong | Same kind as the label | Different kind | Wrong-value rate, strict | If same kind accepted |
|---|---|---|---|---|---|
| dev (current reader) | 5 | 5 | 0 | 2.8% | 0.0% |
| held-out 4 | 2 | 1 | 1 | 8.3% | 7.4% |
| held-out 5 | 6 | 1 | 5 | 8.3% | 7.4% |
| held-out 6 | 5 | 2 | 3 | 7.4% | 5.6% |

**What this shows.** On dev, all five "wrong" reasons are the label-style kind, so accepting either sentence takes dev to
zero. On the held-out sets only 4 of 13 are (1, 1 and 2), and **9 of 13 are a different kind of reason from the label**: the
reader chose a sentence about something else (a rent limit where the cause was a waiting period, a fact where the cause was
non-disclosure, and so on). So the held-out stated-reason problem is mostly real, not the author's taste, and dev hides it
because the rules were tuned on dev. Accepting either sentence helps by about one to two points of wrong-value rate and leaves
a rate of 5.6% to 7.4%. I have not read those nine letters; they are the thing to read next, on a fresh set rather than these.

## The nine different-kind reason errors, read (2026-12-17; sets 4, 5 and 6 are spent and now also read)

I read the nine stated-reason values on held-out sets 4 to 6 that the same-kind measure called a different kind of reason
(predicted against label). Those sets were already spent; reading them means they can no longer say anything about a rule
fixed because of them, and no letter text was copied into a test or the rules.

| Group | Letters | What happened |
|---|---|---|
| Appeal-route sentence taken as the reason (real fault) | `mr-20`, `en-30`, `en-31` | "you may represent your case to the Grievance Cell within 30 days", "write to the Grievance Officer ... within 15 days", "notify in writing within 15 days". The late-notice pattern `within N days` matched the appeal deadline. |
| A ground the letter disclaims (real fault) | `en-33` | The reader chose "intimation reached us nine days after admission"; the letter says the delay "is not treated as the ground". |
| Already fixed before this change | `en-27` | A "Label : value" notice block read as one sentence (set 5 was scored before the PR 245 fix). |
| Two defensible reasons, or a lexicon gap | `en-29`, `mr-25`, `hi-24`, `hi-25` | The letter gives two reasons and the author labelled the other one, or the label's wording is not in the lexicon (Hindi "आनुपातिक" for proportionate, "भुगतान देय नहीं") so the kind check could not match. Not reader faults; the same-kind figure under-credits them. |

So four of the nine were real faults still open and one was already fixed. The same-kind measure's "different kind" bucket
over-states real faults by the lexicon gaps; it is not a count of faults.

**Rule changes** (`kadi/denial_letter/reason.py`, tests in `test_denial_letter_reason_forms.py`, written first, 6 failed):

- A sentence that tells the person how to appeal ("you may represent ... / write to the Grievance Officer", "if you disagree",
  an Ombudsman or grievance-cell line; Hindi and Marathi equivalents) is never the reason, like resubmission advice.
- A sentence that says a matter "is not treated as the ground / not the basis" (and Hindi and Marathi forms) is not a
  candidate, and neither are the other sentences of that kind in the same letter.

166 `test_denial_letter_*` tests in `packages/kadi/tests` and the `apps/api` denial tests (43 passed, 2 skipped) pass. Dev
figures are unchanged (12 correct / 5 wrong / 3 missed). **The effect on new letters is unknown**: a seventh held-out set,
written before anyone reads the reader's output on it, is the next measurement. The lexicon gaps were left alone: adding the
words seen in the spent letters would be tuning to them.

## Seventh held-out set, written blind (scored once, 2026-12-17, reader at `cfccb2c`)

12 synthetic letters (`en-34`..`en-37`, `hi-30`..`hi-33`, `mr-30`..`mr-33`; `denial_letters_heldout7_synthetic.jsonl`,
SHA-256 prefix `8f9e427168f304fa`), written by a model agent given only the letter format and labelling rules (the same brief
as set 6, plus the line "write them the way real letters are written, including whatever such letters usually contain
besides the decision"; it was not pointed at appeal paragraphs or disclaimed grounds). It reports opening no other file. I
checked the format by script and did not read the letters. The reader is the one after the appeal-line and disclaimed-ground
fixes, **which were made from reading sets 4 to 6, so this is the first held-out set the fixes were not designed on**. Full
output: `denial-letters-heldout7-result.json`.

| | held-out 7 (blind) | held-out 6 | held-out 5 | held-out 4 |
|---|---|---|---|---|
| **Wrong-value rate** | **3.7%** (3 wrong + 1 spurious) | 7.4% | 8.3% | 8.3% |
| Recall | 66.7% | 67.1% | 74.4% | 58.0% |
| Precision | 93.6% | 88.1% | 88.2% | 85.0% |

By field (correct / wrong or spurious / missed / abstained, of 12 letters): insurer name 11/0/1/0, policy number 8/0/4/0,
claim number 6/0/3/3, letter date 12/0/0/0, claimed amount 5/0/5/2, paid amount 4/1/2/5, refused amount 3/0/4/5, stated
reason 5/3/4/0, clause 4/0/3/5. All four wrong or spurious values are in the three Marathi letters (stated reason in
`mr-30`, `mr-31`, `mr-33`; a spurious paid amount in `mr-33`); the English and Hindi letters have none.

Same-kind reading (see "Accepting either defensible reason sentence"): of the 3 strict wrong reasons, 2 are the same kind of
reason as the label, so the rate would be 1.9%.

**Reading it.** This is the lowest wrong-value rate of the seven sets and the first on letters the fixes were not made from,
which is encouraging; the fixes (appeal lines, disclaimed grounds, claim recitals, notice blocks) are all things such letters
contain. It is **not** shown that they caused it: a different author wrote these letters, 12 letters are few, a difference
of four to five values is within the spread between sets (4.6% to 8.3% before), and none of the four errors was read. Recall
is unchanged (66.7%): the reader still holds back on about a third of the facts, mostly the policy number (4 missed), the
claimed amount (5) and the refused amount (4). Marathi is the weak language on this set, with the reason in three of four
letters. Labels the author flagged: `mr-32`'s reason spans two sentences, `hi-33`'s clause is an annexure, `en-37`'s amount
quote includes words, and several letters give two reason sentences.

Synthetic, model-written, unreviewed Hindi and Marathi, typed text: it says nothing about real insurer letters. **This set is
now spent.** Next: read the four errors and the missed policy numbers on the dev split's lookalikes, and an eighth set before
the next score.

## Eighth held-out set, written blind (scored once, 2026-12-19, reader at `d087e43`)

12 synthetic letters (`en-38`..`en-41`, `hi-34`..`hi-37`, `mr-34`..`mr-37`; `denial_letters_heldout8_synthetic.jsonl`,
SHA-256 prefix `a7d9a0279fee484e`), written by a model agent with the same brief as set 7. The reader is `main` after PR 247
(more policy and claim number labels, more amount forms, amounts in words). Format checked by script; the letters were not
read. Full output: `denial-letters-heldout8-result.json`.

**A lapse in the blinding:** the author was told to read only the format sections of `denial_letters_README.md` but reports
reading all of it, including the case mix and the notes on earlier sets. It reports opening no other repository file. The
README does not describe the reader's rules, so the set was kept.

| | held-out 8 | held-out 7 | held-out 6 | held-out 5 |
|---|---|---|---|---|
| **Wrong-value rate** | **7.4%** (6 wrong + 2 spurious) | 3.7% | 7.4% | 8.3% |
| Recall | 76.7% | 66.7% | 67.1% | 74.4% |
| Precision | 89.6% | 93.6% | 88.1% | 88.2% |

By field (correct / wrong or spurious / missed / abstained, of 12 letters): insurer name 10/1/1/0, policy number 12/0/0/0,
claim number 10/0/0/2, letter date 10/1/1/0, claimed amount 6/2/3/1, paid amount 7/1/2/2, refused amount 4/0/2/6, stated
reason 6/3/3/0, clause 4/0/3/5. Errors by language: English 3, Hindi 2, Marathi 3. Same-kind reading: 1 of the 3 wrong
reasons is the same kind as the label, so the rate would be 6.5%.

**What PR 247 did, on these same letters.** Comparing with set 7 mixes new letters with a new reader, so after the score the
reader from just before PR 247 (`eecf021`) was run on this set too:

| Reader | Correct | Wrong + spurious | Missed | Recall | Wrong-value rate |
|---|---|---|---|---|---|
| Before PR 247 (`eecf021`) | 68 | 7 | 17 | 75.6% | 6.5% |
| After PR 247 (`d087e43`) | 69 | 8 | 15 | 76.7% | 7.4% |

PR 247 gained one policy number and turned one missed claimed amount into a wrong one (`mr-35`). So most of the recall gain
over set 7 comes from the letters, not from the change, and the large gain seen on sets 4 to 6 did not carry over.

**A defect found: "lakh" after a decimal figure is dropped.** The author's report says `mr-35` writes amounts as "रु. 4.25 लाख".
Invented lines confirm the fault: `Claimed amount: Rs. 6.75 lakh` is read as `6.75`, not `675000`, in English, Hindi and
Marathi. It is older than PR 247, which made one more Marathi phrasing reach it. It is the likely cause of the `mr-35` error
(not checked against the letter). The person would be shown a rejected claim of Rs. 6.75. The score above includes the fault; the fix is in the next section.

**Reading it.** The wrong-value rate is back in the range of sets 4 to 6, so set 7's 3.7% should not be quoted as the
reader's level. Neither of the proposed pass marks in `docs/planning/module-depth-plan.md` is met (recall 80%, wrong-value
rate 3% or lower). The stated reason is still the weakest field. Labels the author flagged: `hi-37`'s paid amount is labelled
unclear but could be read as its second figure (it counts as a spurious value), and `en-39` comes from a TPA and is labelled
with the insurer (its insurer name counts as wrong).

Synthetic, model-written, unreviewed Hindi and Marathi, typed text, 12 letters: it says nothing about real insurer letters.
**This set is now spent.** Next: fix the "lakh" defect from invented lines, tests first, then the stated reason; a ninth set
before the next score.

## Amounts with a unit: "Rs. 6.75 lakh" (2026-12-19, after set 8 was scored)

`kadi/denial_letter/amount_units.py` applies the unit that follows a figure: thousand, lakh or lac, crore, हजार, लाख, करोड़,
कोटी, with Marathi case endings ("लाखांचा"), units joined to the digits ("6.75lakh") and two-part amounts ("4 lakh 25
thousand", "4 lakh, 25 thousand"). If something that looks like a unit follows and the amount is not certain, the amount is `not_found`, never the
bare figure: "6.75 L", "1.2 Cr", "2 million", "4 lakh 25", "4-5 lakh". A figure cut at its decimal point ("6" from "6.75L") is
refused too.

51 cases in `packages/kadi/tests/test_denial_letter_scaled_amounts.py`, from invented lines and written first (39 of the
first 46 failed; the last five, for a comma between the parts, were added on 2026-12-20 after "10 lakh, 50 thousand" read as 10 lakh).
Same letters before and after: dev and sets 1 to 7 unchanged; set 8 goes from 69 to 70 correct and 6 to 5 wrong (`mr-35`).
Set 8 was already spent and led to this fix, so that is a check that the fault is gone, **not** a new score: set 8's figures
stay 7.4% and 76.7%.

## Letting the person pick the reason (2026-12-20)

The stated reason was the weakest field: over the eight held-out sets it was found 38% of the time, and 53% of the reasons
it named were right. `kadi/denial_letter/reason_options.py` now ranks every sentence and offers up to three. It adds cues
that work for any reason (because, therefore, refusal words, what the records show) to the reason words. With two or more
options the apps ask the person and name none; `stated_reason` itself, and every score above, is unchanged.

| Letters | Reader names the right reason | Right reason among the options | First option right |
|---|---|---|---|
| Dev and sets 1 to 6 (90), used to build the ranking | 43 | 82 | 57 |
| **Sets 7 and 8 (24), set aside and checked once** | **11** | **22** | 20 |

About 2.6 options are shown per letter. Afterwards one filter was added for footers and headings ("This is a computer
generated document"), found on the demo letter; it changed the options of one letter and none of the counts.

**Reading it.** Sets 7 and 8 were not used to build the ranking, but their scores as whole sets were already known. Twenty-four
letters is few: 22 of 24 is compatible with a true rate from about 74% to 98%. All letters are synthetic and the Hindi and
Marathi cues are unreviewed. Whether people pick the right sentence has not been tested. A floor in
`apps/api/tests/test_evaluation_denial_extraction.py` (104 of 114 in the options) guards against a silent drop.

## Check after the new rejection types (2026-12-23)

The reader learned to name waiting periods and missing papers (ADR-045). On the 20 development letters every figure is the
same before and after. There is no new held-out score.

## Check after the last three rejection types (2026-12-24)

The reader learned to name high charges, a refused cashless request and a policy limit (ADR-046). On the 20 development
letters every figure is the same before and after. There is no new held-out score.

## Proposed answers (2026-12-27, not a held-out score)

`read_answers` (ADR-059) proposes answers to the questions the rules ask. It was run over all 114 synthetic letters (dev and the
eight spent held-out sets). These letters were also used while writing it, and the sets have no labels for these answers, so this
is a description, **not an accuracy figure**.

- 11 letters got a proposal, 12 proposals in all: a waiting period in 10 letters, a co-payment and its size in one. Each was read
  against its sentence and fits it. The co-payment sentence (en-11) says the share "has already been applied", so it is a fact of
  the claim, not the reason.
- No letter got a proposal for the hospital's papers, a sub-limit or fraud. Those are covered by written test sentences only.
- "A waiting period of 24 months" for a named operation is proposed as a listed disease or operation. A disease the patient already
  had can have a waiting period of the same length, which is one reason the person must confirm it.
- One wrong proposal was found and fixed: a sentence that only mentions "co-payment ..., if any" (en-39).

## Ninth held-out set: the plan, written before the rules changed (2026-12-27, plan item K3)

**What changes.** Rules for three facts: insurer name, letter date and clause. Sets 1 to 8 are all spent; from now on they are development
letters together with `dev`, and I have read the letters these three facts failed on. A score on them is not evidence.

**The new letters.** 36 letters (12 English, 12 Hindi, 12 Marathi), three times the size of earlier sets, from three model agents who worked apart.
Each got only a brief with the letter mix and the label rules, and was told not to open the repository. The label rules are the same as before, with
three points spelled out because earlier labels differed on them: with a letter from a TPA the label is the insurer; a clause's title is part of the label only if it
follows directly in brackets; a law or circular is not a policy clause. I check the format by script and do not read the letters before the score.

**The score.** Once, with the reader frozen and committed. The reader from before K3 (`7bfcb05`) is run on the same letters, so the effect of the
change is not mixed up with the letters being different.

**Pass mark** (`docs/planning/module-depth-plan.md`, unchanged): over all nine facts, recall 80% or more and wrong values 3% or less.
Reported beside it, decided now:

- the three K3 facts together and one by one, old reader against new;
- the eight facts without the stated reason, because since 2026-12-20 the apps ask the person to choose the reason. This does **not** replace the pass mark;
- how often the labelled reason is among the options offered.

**Expected.** On the development letters most wrong values are stated reasons (28 of 51), which K3 does not touch. So the wrong-value half of the
pass mark may well fail even if the three facts are read well. If it does, that is the result.

## Ninth held-out set: the result (scored once, 2026-12-27, reader at `5d5f1ab`)

**The pass mark is not met.** Wrong values are 2.8%, inside the 3% limit. Recall is 68.8%, below 80%. The three facts K3 was about improved clearly.
Full output of both readers: `denial-letters-heldout9-result.json`.

| Recall / wrong values, same 36 letters | Reader before K3 (`7bfcb05`) | Reader after K3 (`5d5f1ab`) |
|---|---|---|
| **All nine facts (the pass mark)** | 56.9% / 3.7% | 68.8% / 2.8% |
| Insurer name, date and clause | 55.3% / 6.5% | 87.2% / 3.7% |
| Eight facts without the stated reason | 61.3% / 2.4% | 75.1% / 1.4% |

| Correct / wrong / missed / rightly left empty | Before | After |
|---|---|---|
| Insurer name | 19/2/15/0 | 32/1/3/0 |
| Letter date | 19/3/12/2 | 29/1/4/2 |
| Clause | 14/2/8/12 | 21/2/1/12 |
| Policy number | 31/0/3/2 | 31/0/3/2 |
| Claim number | 28/0/1/7 | 28/0/1/7 |
| Claimed amount | 11/0/24/1 | 11/0/24/1 |
| Paid amount | 8/0/7/21 | 8/0/7/21 |
| Refused amount | 3/0/7/26 | 3/0/7/26 |
| Stated reason | 11/5/20/0 | 11/5/20/0 |

The labelled reason was among the options offered in 29 of 36 letters. The authors flagged 17 doubtful labels before the score (README); nothing was relabelled.

**Reading it.**

- The change itself is measured on the same letters: 30 more of 94 facts read correctly, and wrong values down from 7 to 4.
- These letters are harder for the reader than set 8 was: the old reader finds 57% here and found 77% there. So a score on 12 letters from one author said little.
- **The claimed amount is the largest gap: 24 of 35 missed.** It stands under words the rules do not know ("Estimated cost", "Amount requested", "Total bill", "Bills submitted", "अनुमानित खर्च", "मागणी") or in
  the total row of a table without "Rs.". The expectation written before the score was wrong here: it named the stated reason as the obstacle.
- The stated reason: 5 wrong and 20 missed. Not touched by K3.
- 36 letters are still few. For 9 wrong values in 324 the true rate can lie on either side of 3%.

**After the score** I read the errors and fixed plain faults from invented lines, tests first: a clause title that wraps to the next line, "क्र ." with a space, a short weekday ("सोम,"), a date at the right edge of
a line, a "From:" row with a company, and a payment date after "NEFT,". On these letters the three facts then reach 89 of 94 with 1 wrong value. That is a check that the faults are gone, **not** a score.

Synthetic, model-written, unreviewed Hindi and Marathi, typed text: it says nothing about real insurer letters. **This set is now spent.** Next: the amounts, then a tenth set.

## Tenth held-out set: the plan, written before the rules changed (2026-12-27, plan item K3b)

**What changes.** Rules for the claimed, paid and refused amounts. Sets 1 to 9 are spent and serve as development letters.

**The new letters.** 36 letters, written the same way as set 9: three model agents apart from each other, 12 letters each (4 per language), with only the letter mix and the label rules. One label rule
is spelled out more than before, because authors of set 9 flagged it as doubtful: for a cashless request the amount requested or estimated is the claimed amount. Format checked by script, not read before the score.

**The score.** Once, with the reader frozen and committed, and the reader from before K3b on the same letters.

**Pass mark**, unchanged: over all nine facts, recall 80% or more and wrong values 3% or less. Reported beside it, decided now: the three amounts together and one by one, old reader against new; the
eight facts without the stated reason; how often the labelled reason is among the options. None of these replaces the pass mark.

**Expected.** With the K3 reader, set 9 had 70 facts missed: 38 were amounts and 20 were stated reasons. If the stated reason stays at 11 of 36, the other eight facts must reach about 87% for recall to reach
80%. That is possible but not likely at the first attempt. Amounts are also the easiest fact to get wrong, so the wrong-value rate may rise.

## Tenth held-out set: the result (scored once, 2026-12-27, reader at `60a02bd`)

**The pass mark is not met.** Recall is 82.1%, above 80% for the first time. Wrong values are 4.3%, above the 3% limit. The amounts, which K3b was about, are read well.
Full output of both readers: `denial-letters-heldout10-result.json`.

| Recall / wrong values, same 36 letters | Reader before K3b (`4649ba3`) | Reader after K3b (`60a02bd`) |
|---|---|---|
| **All nine facts (the pass mark)** | 72.1% / 4.0% | 82.1% / 4.3% |
| The three amounts | 43.1% / 0.0% | 86.2% / 0.9% |
| Eight facts without the stated reason | 80.0% / 0.4% | 91.6% / 0.7% |

| Correct / wrong / missed / rightly left empty | Before | After |
|---|---|---|
| Claimed amount | 14/0/20/2 | 31/1/2/2 |
| Paid amount | 10/0/6/20 | 11/0/5/20 |
| Refused amount | 1/0/7/28 | 8/0/0/28 |
| Insurer name | 34/0/2/0 | 34/0/2/0 |
| Letter date | 32/0/3/1 | 32/0/3/1 |
| Clause | 22/1/1/12 | 22/1/1/12 |
| Policy number | 33/0/1/2 | 33/0/1/2 |
| Claim number | 26/0/2/8 | 26/0/2/8 |
| Stated reason | 9/12/15/0 | 9/12/15/0 |

The labelled reason was among the options offered in 26 of 36 letters. Labels the authors flagged as doubtful, six of them stated reasons, were noted before the score (README); nothing was relabelled.

**Reading it.**

- **The stated reason alone keeps the reader from the pass mark: 12 of the 14 wrong values.** K3b did not touch it, and both readers get the same 12 wrong. With the other two wrong values, at most 7 wrong
  reasons would fit the limit. Leaving the reason out whenever it is unsure would not do either: without its 9 correct ones recall is under 80%. So the choice itself must get better.
- In the apps the person picks the reason whenever there are two or more options (`docs/design/denial-letter-confirm.md`), so a wrong one is not used unseen. That does not change the score.
- On set 9 the halves were the other way round: wrong values passed, recall did not. No set has passed both. The two sets must not be combined into a pass.
- The expectation written before the score was too low for recall. The one new wrong value is an approved sum read as the claimed one ("आपला दावा रु. ... मंजूर").
- The letters come from the same kind of author as set 9, and set 9 was studied for these rules. That may flatter the amounts.
- The writers' starting context named the amounts as the weak point (README). They saw no rule and no wording.

**After the score** I read the errors and fixed plain faults from invented lines, tests first: that wrong value, "निरंक" for nil, "Amount transferred", "हॉस्पिटलचे बिल", "claim papers for Rs.", "Date & Time:", "सूचना दिनांक". That is
**not** part of the score. One gap stays on purpose: "no amount is payable under this claim" is labelled 0 paid in this set and "not stated" in the development set, so it is not read.

Synthetic, model-written, unreviewed Hindi and Marathi, typed text: it says nothing about real insurer letters. **This set is now spent.** Next: the stated reason, then an eleventh set.

## Eleventh held-out set: the plan, written before the rules changed (2026-12-28, plan item K3c)

**What changes.** How the stated reason is chosen, and which sentences are offered as options. Sets 1 to 10 are spent and serve as development letters.

**The new letters.** 36 letters, written the same way as sets 9 and 10, with the brief of set 10 word for word: three model agents apart from each other, 12 letters each (4 per language). Format checked
by script, not read before the score. The writers' starting context holds note titles that name the stated reason as the weak point, but no rule and no wording.

**The score.** Once, with the reader frozen and committed, and the reader from before K3c on the same letters.

**Pass mark**, unchanged: over all nine facts, recall 80% or more and wrong values 3% or less. Reported beside it, decided now: the stated reason alone, old reader against new; how often the labelled
reason is among the options and how often it is first; the eight other facts. None of these replaces the pass mark.

**Expected.** On set 10 the reason was right 9 times, wrong 12 and missed 15. The limit of 3% allows 9 wrong values in all 324. The other facts had 2 wrong. So the reader has to be more careful as well as
better: about 20 right and at most 6 wrong would do. Which sentence states the reason is partly a matter of opinion (a finding, or the refusal that repeats it), and some wrong values will be of that kind.

## Eleventh held-out set: the result (scored once, 2026-12-28, reader at `55955a0`)

**The pass mark is met, for the first time.** Recall is 84.6% (needs 80%) and wrong values are 1.5% (limit 3%). Full output of both readers: `denial-letters-heldout11-result.json`.

| Recall / wrong values, same 36 letters | Reader before K3c (`c38a6e1`) | Reader after K3c (`55955a0`) |
|---|---|---|
| **All nine facts (the pass mark)** | 77.2% / 2.2% | 84.6% / 1.5% |
| Eight facts without the stated reason | 84.9% / 0.7% | 84.9% / 0.7% |

| Correct / wrong / missed / rightly left empty | Before | After |
|---|---|---|
| **Stated reason** | 11/5/20/0 | 30/3/3/0 |
| Claimed amount | 23/0/11/2 | the same |
| Paid amount | 11/0/6/19 | the same |
| Refused amount | 8/0/3/25 | the same |
| Insurer name | 34/1/1/0 | the same |
| Letter date | 32/0/3/1 | the same |
| Clause | 20/1/1/14 | the same |
| Policy number | 32/0/3/1 | the same |
| Claim number | 25/0/4/7 | the same |

The labelled reason was among the options in 34 of 36 letters (34 before) and first in 30 (25 before), with fewer options shown (68, before 103).

**Reading it.**

- **It is a pass on 36 invented letters, not proof about real ones.** The 95% interval for recall is 79.7% to 88.6% and for wrong values 0.7% to 3.6%, so another set could fall on the other side of either limit.
- This set is milder for the reason than set 10: the old reader got 5 wrong here and 12 there. The gain on the same letters (11 to 30 right) is the fairer figure.
- 2 of the 3 wrong reasons (`hi-69`, `mr-70`) are in letters whose author marked the label as doubtful: the reader named the finding, the author the rule. Nothing was relabelled.
- **The claimed amount is now the weakest fact:** 11 of 34 missed, against 2 of 34 on set 10. Missing: a cashless request in lakh, a total row headed "TOTAL (Rs.)" in a wider table, "bills amounting to Rs.".
- The letters come from the same kind of author as sets 9 and 10, and those were studied for these rules. The authors knew from note titles that the stated reason was the weak point.

**After the score** I read the errors and fixed plain faults from invented lines, tests first: a label alone on its line ("Reason for deduction:"), rows that hold only a sum, a system footer in Hindi, "Remarks:" weighing as much as "Reason:",
a sentence the letter sets aside, "सूचना की तिथि". That is **not** part of the score.

Synthetic, model-written, unreviewed Hindi and Marathi, typed text: it says nothing about real insurer letters. **This set is now spent.** What would tell more is a few real letters with the owners' consent.

## After the eleventh set: the claimed amount (K3d, 2026-12-28, no new score)

The 11 missed claimed amounts were read, and the causes fixed with tests in other words. **There is no unseen score for this change:** the letters it was checked on are the letters it was made from.

| Why it was missed | Letters |
|---|---|
| A cashless request or an estimate, in Hindi and Marathi sentences | `hi-64`, `hi-68`, `mr-68` |
| A total row headed "TOTAL (Rs.)" | `en-68`, `en-75` |
| "Bills amounting to", "medical expenses claim", and "clairn" for "claim" | `en-66`, `mr-70`, `en-69` |
| A form with a number before each label ("7. \| Amount claimed \| ...") | `mr-65` |
| "Total bill of hospital and medicines" | `hi-71` |
| "The whole claimed amount of X is refused": X was read only as the refused amount | `hi-73` |

On all 222 letters read so far (development and the eleven spent sets), before and after:

| Correct / wrong or invented / missed | Before | After |
|---|---|---|
| Claimed amount | 193/0/11 | 204/0/0 |
| Paid amount | 123/1/7 | 125/1/5 |
| Refused amount | 89/0/3 | 92/0/0 |

No letter got a new wrong value; the one invented paid amount (`mr-33`) was there before. "None missed" is what a reader shows on letters it was fitted to, so it is not a recall figure. The last unseen figure stays 23 of 34.

The new sentence rules are the weakest ones and are used only when no other rule reads the figure. They stay silent beside words for missing, returned, earlier or requested bills, deposits and single items. The first version did read
such sums as the claimed amount on lines written to mislead it; those lines are now tests.
