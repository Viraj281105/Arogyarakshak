# Synthetic denial-letter evaluation set (186 letters in eleven splits)

**These letters are synthetic. They measure nothing about real insurer letters.** Every insurer, person,
hospital, policy number, claim number and amount is invented (for example "Example General Insurance
Co. Ltd."). A score on this set only shows that an extractor can read letters written the way we imagined
them; it says nothing about how it behaves on letters from real insurers, whose wording, layout and scan
quality we have not yet seen. Accuracy on real letters stays unmeasured until consented letters exist
(issue 186).

## Purpose

A fixed, labelled set for scoring the rejection-letter extractor that fills `DenialLetterFacts`
(ADR-038, `packages/kadi/kadi/denial_letter/models.py`): week plan task 1.7, used by task 2.7. The labels
were written by hand before any extractor existed, so no label was tuned to an extractor's output.

## Files and splits

| File | Split | Letters | English | Hindi | Marathi |
|---|---|---|---|---|---|
| `denial_letters_dev_synthetic.jsonl` | dev | 20 | 8 | 6 | 6 |
| `denial_letters_heldout_synthetic.jsonl` | heldout | 10 | 4 | 3 | 3 |
| `denial_letters_heldout2_synthetic.jsonl` | heldout2 | 12 | 5 | 4 | 3 |
| `denial_letters_heldout3_synthetic.jsonl` | heldout3 | 12 | 4 | 4 | 4 |
| `denial_letters_heldout4_synthetic.jsonl` | heldout4 | 12 | 4 | 4 | 4 |
| `denial_letters_heldout5_synthetic.jsonl` | heldout5 | 12 | 4 | 4 | 4 |
| `denial_letters_heldout6_synthetic.jsonl` | heldout6 | 12 | 4 | 4 | 4 |
| `denial_letters_heldout7_synthetic.jsonl` | heldout7 | 12 | 4 | 4 | 4 |
| `denial_letters_heldout8_synthetic.jsonl` | heldout8 | 12 | 4 | 4 | 4 |
| `denial_letters_heldout9_synthetic.jsonl` | heldout9 | 36 | 12 | 12 | 12 |
| `denial_letters_heldout10_synthetic.jsonl` | heldout10 | 36 | 12 | 12 | 12 |
| `denial_letters_heldout11_synthetic.jsonl` | heldout11 | 36 | 12 | 12 | 12 |
| Total | | 186 | 65 | 61 | 60 |

The table above is the current list; the first two rows are the original 30 letters (ids `en-01`..`en-12`,
`hi-01`..`hi-09`, `mr-01`..`mr-09`; held-out ids `en-09`..`en-12`, `hi-07`..`hi-09`, `mr-07`..`mr-09`). Each later
split has its own section at the end of this file. Every held-out split is spent once scored.

**Use of the splits.** Build and tune rules and prompts on the dev split only. The held-out split must be
**scored once**, when the extractor is frozen, and the result reported as it is. If you read held-out
letters to fix a rule and then score again, the number is no longer a held-out number; say so in the
report. Do not add held-out letters to prompts, few-shot examples or tests.

## Record format

One JSON object per line:

```json
{"id": "en-01", "split": "dev", "language": "en", "synthetic": true,
  "text": "...full letter text, line breaks as OCR would give...",
  "labels": {"insurer_name": {"state": "found", "value": "...", "quote": "...", "candidates": []}, "...": "..."}}
```

`language` is `en`, `hi` or `mr`. `text` is 120 to 300 words with OCR-style line breaks.

## Label schema (ADR-038)

Each of the nine fields in `labels` is a `LetterFact`: `{state, value, quote, candidates}`.

- `found`: `value` and `quote` both present; `quote` occurs in `text` (case and whitespace insensitive, as
  `kadi.denial_letter.models.quote_appears_in` checks); `candidates` empty.
- `not_found`: `value` and `quote` are null, `candidates` empty. The letter does not state the fact.
- `unclear`: `value` null, two or more different `candidates` (canonical form). Used when the letter gives
  competing readings and does not say which one is the answer.

Fields: `insurer_name`, `policy_number`, `claim_number`, `letter_date`, `claimed_amount`, `paid_amount`,
`denied_amount`, `stated_reason`, `clause_cited`.

Canonical value forms:

- Dates: ISO `YYYY-MM-DD` (`04 November 2026`, `०५ दिसंबर २०२६` and `19/11/2026` all become ISO; numeric
  dates are day first).
- Amounts: plain ASCII digits with an optional decimal point, no commas or currency (`1,25,000` and
  `१,२५,०००` become `125000`; amounts in words become digits; "Nil", "शून्य" and `Rs. 0` become `0`).
- Text fields (`insurer_name`, `policy_number`, `claim_number`, `stated_reason`, `clause_cited`): as written,
  including Devanagari digits and OCR noise (the label does not repair the text). `clause_cited` is the clause
  reference as the letter writes it (for example `Clause 2.21` or `अपवर्जन खंड ७.४ (दंत उपचार)`); it is
  `not_found` when the letter names none.
- `stated_reason` is the insurer's own words for the main reason, not a category.
- `denied_amount` is `found` only when the letter states a denied or deducted amount; a full refusal with no
  figure leaves it `not_found`.

## Case mix

A letter can carry several of these.

| Case | Dev (20) | Held-out (10) | Total |
|---|---|---|---|
| Reason: pre-existing disease not disclosed | 4 | 2 | 6 |
| Reason: room-rent cap, proportionate deduction | 4 | 2 | 6 |
| Reason: admitted for investigation only / no hospitalisation | 2 | 0 | 2 |
| Reason: claim intimated late | 2 | 2 | 4 |
| Reason: policy exclusion (cosmetic, dental, bariatric, waiting period) | 4 | 2 | 6 |
| Reason: not medically necessary | 3 | 1 | 4 |
| Reason: non-payable items / consumables deducted | 0 | 1 | 1 |
| Letter cites a clause number | 12 | 7 | 19 |
| Letter cites no clause | 7 | 3 | 10 |
| Part payment (paid > 0) | 4 | 3 | 7 |
| Full denial with an explicit denied amount | 3 | 2 | 5 |
| No claim number in the letter | 3 | 1 | 4 |
| Two competing amounts, field labelled unclear | 3 | 1 | 4 |
| Amount written in words | 3 | 0 | 3 |
| Devanagari digits | 4 | 0 | 4 |
| Indian digit grouping (1,25,000) | 7 | 3 | 10 |
| Mixed Devanagari and Latin lines | 1 | 2 | 3 |
| OCR-like noise (O for 0, l for 1, broken words) | 1 | 2 | 3 |
| Amounts with decimals | 1 | 1 | 2 |
| Numeric date (dd/mm/yyyy, dd-mm-yyyy, dd.mm.yyyy) | 1 | 1 | 2 |
| Waiting-period exclusion | 0 | 2 | 2 |

Field states across the original 30 letters (dev and the first held-out set; later splits are not included):

| Field | found | not_found | unclear |
|---|---|---|---|
| insurer_name | 30 | 0 | 0 |
| policy_number | 30 | 0 | 0 |
| claim_number | 26 | 4 | 0 |
| letter_date | 30 | 0 | 0 |
| claimed_amount | 27 | 0 | 3 |
| paid_amount | 28 | 2 | 0 |
| denied_amount | 22 | 7 | 1 |
| stated_reason | 30 | 0 | 0 |
| clause_cited | 19 | 11 | 0 |

## Known limits and judgement calls

- **Hindi and Marathi text is machine-written and has not been reviewed by a native speaker.** Phrasing may
  be stilted or contain errors. Treat Hindi and Marathi scores as indicative only until a reviewer checks the
  letters and labels.
- Insurer, policy and claim formats are invented and far more regular than real letters. Real letters have
  logos, tables, stamps and handwriting that are not reproduced here; only a few letters carry OCR-like noise
  (`en-08`, `hi-09`, `mr-09`).
- Some labels are judgement calls (for example reading `1O.12.2O26` as 10 December 2026 in a noisy letter,
  or treating two deduction lines as an `unclear` denied amount in `en-11`). Where a miss by an extractor turns
  out to be a doubtful label, record it as "label in doubt" rather than editing the held-out file.
- A letter text is exactly what the extractor should be given; nothing here is a scan, a PDF or an image.
- No real personal data is present, and the files must not be mixed with real letters.

## Checking the files

Every line must parse, ids must be unique, every label must satisfy the ADR-038 rules, and every `found`
quote must satisfy `quote_appears_in(quote, text)`. Run the check inside Docker (no host installs), from
the repo root, with `packages/kadi` on `PYTHONPATH`.

## Held-out status

The held-out split was scored once, on 2026-12-13, with the rules at commit `7ee007f`: see `docs/evaluation/denial-letters.md`. It is **spent**: do not tune on it or rescore it as a held-out result. New rules need new held-out letters.

## Second held-out set (`heldout2`)

`denial_letters_heldout2_synthetic.jsonl`: 12 letters (5 English `en-13`..`en-17`, 4 Hindi `hi-10`..`hi-13`, 3 Marathi `mr-10`..`mr-12`), written on 2026-12-13 after the first held-out set was spent. They were written without opening the spent set and committed before any reader change. Same schema and rules as above. The scorer refuses them unless `allow_heldout=True`. **Score once**, when the reader is frozen; then this set is spent too. Nothing from these letters may go into rules, prompts or tests.

Differences from the first sets: several letters are short (about 60 to 130 words, shorter than the 120 to 300 above); the reason is placed among other plausible sentences (a clause recital, a notice rule, an annexure list, a sentence before the decision) so a reader that takes the first or the most clause-like sentence gets it wrong; one letter has no claim number and several have no clause; Hindi and Marathi mix scripts and digits. Labels are judgement calls where a letter has two reason-like sentences (for example `en-13`, `en-15`, `hi-11`); the gold is the sentence that states the cause. Hindi and Marathi are machine-written and unreviewed.

The second held-out set (`heldout2`) was scored once on 2026-12-13 with the reader at `3237e79`: see `docs/evaluation/denial-letters.md`. It is **spent** as well.

## Third held-out set (`heldout3`)

`denial_letters_heldout3_synthetic.jsonl`: 12 letters (`en-18`..`en-21`, `hi-14`..`hi-17`, `mr-14`..`mr-17`), written on 2026-12-15 before any reader change that day, in layouts the earlier sets lack. Scored once the same day with the reader as it stood after the second set: see `docs/evaluation/denial-letters.md`. It is **spent**.

## Fourth held-out set (`heldout4`)

`denial_letters_heldout4_synthetic.jsonl`: 12 letters (`en-22`..`en-25`, `hi-18`..`hi-21`, `mr-18`..`mr-21`), written on 2026-12-16 by a model agent given the format and labelling rules only, not the reader, earlier sets or docs. Scored once the same day with the reader at `97c8f22`: see `docs/evaluation/denial-letters.md`. It is **spent**.

## Fifth held-out set (`heldout5`)

`denial_letters_heldout5_synthetic.jsonl`: 12 letters (`en-26`..`en-29`, `hi-22`..`hi-25`, `mr-22`..`mr-25`), written on 2026-12-17 by a model agent given the format and labelling rules only. Scored once the same day with the reader at `5060408`: see `docs/evaluation/denial-letters.md`. It is **spent**.

## Sixth held-out set (`heldout6`)

`denial_letters_heldout6_synthetic.jsonl`: 12 letters (`en-30`..`en-33`, `hi-26`..`hi-29`, `mr-26`..`mr-29`), written on 2026-12-17 by a model agent given the format and labelling rules only. Scored once the same day with the reader at `a6abe23` (which includes the stated-reason fix of PR 245): see `docs/evaluation/denial-letters.md`. It is **spent**.

## Seventh held-out set (`heldout7`)

`denial_letters_heldout7_synthetic.jsonl`: 12 letters (`en-34`..`en-37`, `hi-30`..`hi-33`, `mr-30`..`mr-33`), written on 2026-12-17 by a model agent given the format and labelling rules only. Scored once the same day with the reader at `cfccb2c`, which includes the fixes made from reading sets 4 to 6: see `docs/evaluation/denial-letters.md`. It is **spent**.

## Eighth held-out set (`heldout8`)

`denial_letters_heldout8_synthetic.jsonl`: 12 letters (`en-38`..`en-41`, `hi-34`..`hi-37`, `mr-34`..`mr-37`), written on 2026-12-19 by a model agent given the format and labelling rules; it reports also reading the rest of this file, and no other repository file. Scored once the same day with the reader at `d087e43` (after PR 247): see `docs/evaluation/denial-letters.md`. It is **spent**.

## Ninth held-out set (`heldout9`)

`denial_letters_heldout9_synthetic.jsonl`: 36 letters (`en-42`..`en-53`, `hi-38`..`hi-49`, `mr-38`..`mr-49`), written on 2026-12-27 by three model agents working apart, given only the letter mix and the label rules. They report opening nothing else; each had the project's general instructions and a list of note titles in its context, which do not describe the reader's rules. SHA-256 prefix `8b0d25c8669fd884`. Checked by script for format and for real company names, phone numbers and web addresses; not read before scoring. Labels the authors flagged as doubtful, noted before the score: claimed amount `en-43`, `en-47`, `en-52`, `hi-44`, `hi-46`, `mr-41`, `mr-44`, `mr-48`; paid amount `hi-46`; refused amount `mr-49`; claim number `mr-47`; clause `hi-38`, `hi-49`; reason `en-51`, `hi-43`, `hi-45`, `mr-42`. Scored once the same day with the reader at `5d5f1ab`: see `docs/evaluation/denial-letters.md`. It is **spent**.

## Tenth held-out set (`heldout10`)

`denial_letters_heldout10_synthetic.jsonl`: 36 letters (`en-54`..`en-65`, `hi-50`..`hi-61`, `mr-50`..`mr-61`), written on 2026-12-27 by three model agents working apart, given only the letter mix and the label rules. They report opening nothing else of the project. Their starting context did hold the project's general instructions, recent commit titles and a list of note titles; these say that insurer name, date and clause were worked on and that amounts are the weak point, but no rule and no wording. SHA-256 prefix `02e7ce5ee50e576c`. Checked by script for format and for real company names, phone numbers and web addresses; not read before scoring. Labels the authors flagged as doubtful, noted before the score: insurer name `en-61`, `hi-56`, `mr-60`; clause `en-61`, `hi-51`, `hi-60`; reason `en-56`, `en-62`, `en-63`, `hi-51`, `hi-52`, `mr-59`. For a cashless request the amount requested or estimated is the claimed amount. Scored once the same day with the reader at `60a02bd`: see `docs/evaluation/denial-letters.md`. It is **spent**.

## Eleventh held-out set (`heldout11`)

`denial_letters_heldout11_synthetic.jsonl`: 36 letters (`en-66`..`en-77`, `hi-62`..`hi-73`, `mr-62`..`mr-73`), written on 2026-12-28 by three model agents working apart, from the same brief as `heldout10`. They report opening nothing of the project. Their starting context did hold the project's general instructions, recent commit titles and one-line note titles; these say how earlier sets scored and that the stated reason is the weak point, but give no rule and no wording. The writers marked these labels as doubtful: stated reason in `en-69`, `en-70`, `en-77`, `hi-62`, `hi-69`, `hi-70`, `mr-66`, `mr-69`, `mr-70`; clause in `hi-65`; paid amount in `hi-72`. The labels were not changed. Scored once: `docs/evaluation/denial-letters.md`.
