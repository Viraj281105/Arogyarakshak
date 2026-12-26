# Letters of the real model: has every figure a source? (B8)

**Status: measured once on held-back invented cases (2026-12-26). No number without a source in 8 drafts and 7 AI letters. Reading the letters showed a worse fault
that this check cannot see: all three Hindi and Marathi letters stated an IRDAI rule backwards. It was fixed afterwards. No real document has been tried, and no lawyer, clinician or
native speaker has read the letters.**

## How it is measured
`scripts/evaluate_letter_figures.py` sends 16 invented cases (`data/evaluation/letter_cases_synthetic.jsonl`) through the real API routes with `openai/gpt-oss-120b` and stores every draft,
also the refused ones. `score` then takes every number in a letter and looks for it in the documents of the case and the verified law. It does not use the judge.

**Pass mark, fixed before the first draft:** no number in a letter the person receives is absent from the documents of the case or the verified law library, and no amount stands beside another line's item.

The 8 `dev` cases were read and used to change the code. The 8 `heldout` cases were drafted once, after the code was frozen (SHA-256 `207ad841…`).

## Results

| Run | Cases | Got the model's own letter | Drafts with a number without a source | Letters received with one |
|---|---|---|---|---|
| dev, code of v1.2.0 | 6 | 2 | 4 of 16 | 0 |
| dev, after the changes | 6 | 6 | 0 of 10 | 0 |
| **held-back, once** | 8 | 7 | **0 of 8** | **0 of 7** |

- The eighth held-back case is a hospital bill alone. It got the letter to the hospital, which is written by code. In the frozen run the script flagged that letter, because it did not know the CGHS list
  its rates come from. The two lines were compared with the bill and the list by hand and are right. The script now leaves such letters out and says so; the API compares them with the audit line by line.
- The API never handed over a number without a source, before or after. What changed is that most people now get a letter about their own case instead of the standard one.
- The second half of the pass mark (an amount beside the wrong item) is checked by code for the letter to the hospital. AI letters were read by the developer's AI assistant; none had this fault.

## What reading the letters showed
- **The rule was stated backwards.** "Must be specific and unambiguous" became "must not be clear and unspecified" in all 3 held-back Hindi and Marathi letters, and in 1 of 2 dev letters. The model must now quote the rule in
  English, and the reversed wording blocks a letter. Two dev letters drafted after that are right. The held-back cases were not drafted again, so this fix has no unseen measurement.
- **A period in words.** A Hindi letter said that "at least one night" in hospital is necessary. Periods in Hindi and Marathi words are now checked too. This is newer than all runs above.
- **Weak arguments remain.** All letters lean on one IRDAI provision about the wording of exclusions, also where the insurer's reason is something else, such as missing papers or non-disclosure. One letter read "9 hours after admission" as
  within a limit of 72 hours for prior approval. One called a fee "commensurate" without a basis. Two say what the policy does not provide, although the model has not seen it. This needs the review by a clinician (B9) and by a lawyer.

## Limits
- 16 invented cases by one author, one model, one day. Most are short and clean.
- The check sees numbers. It does not see an invented statement without one.
- The free Groq tier allows 100 requests a day. A letter takes 3 to 5, so one key gives about 20 to 30 letters a day; after that people get the standard letter.

## Run it again
The recorded drafts are in `data/evaluation/letter_drafts_2026-12-26/`. Scoring needs no key:

```bash
python scripts/evaluate_letter_figures.py score data/evaluation/letter_drafts_2026-12-26/3-heldout-once.jsonl
```
