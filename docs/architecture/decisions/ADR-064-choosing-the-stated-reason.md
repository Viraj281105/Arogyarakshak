# ADR-064: How the insurer's stated reason is chosen

- **Status:** Accepted (2026-12-28). Plan item K3c.
- **Date:** 2026-12-28
- **Builds on:** ADR-038 (nothing is guessed), ADR-063 (the amounts)

## Context
On held-out set 10 the reader named a wrong reason in 12 of 36 letters and none in 15. It counted reason words. Insurers use words no list holds, and advice, tables, headings and hospital names use the same words.
The options offered to the person had their own, better ranking, so the two could disagree.

## Decision
1. **One ranking for both.** `reason_rank.ranked_sentences` orders the sentences. `reason_options` shows the first three; `stated_reason` names the first one or none.
2. **What a sentence does counts more than its words.** Highest: a label or phrase that says "the reason is", and a cause together with a refusal ("cannot be paid since ..."). Next: a finding, more so when it is about this claim or a sentence after it only concludes ("Hence the claim is rejected.").
3. **Some sentences never compete:** advice, thanks, contact details, the claim told back, headings, table rows, questions, and a ground the letter itself sets aside.
4. **A sentence that only cites a clause or concludes is never named.** A clause recital can still be offered.
5. **One is named only when it is clearly ahead** (`MIN_SCORE`, `MIN_LEAD`, set on the ten spent sets). Otherwise the person chooses. This also holds for two sentences about the same kind of reason: naming the first added as many wrong ones as right ones.

## Alternatives
- **More reason words.** That was the approach of the last three rounds. Each new set brought new wording.
- **Always name the best sentence.** On the old letters: ten more right, but eight more wrong. A wrong value costs more than a miss.
- **A trained ranker or a language model.** 186 invented letters are too few to train on, and the model pass stays optional and off (ADR-038).

## Consequences
- Held-out set 11, scored once: reason right 30, wrong 3, none 3 (before: 11, 5, 20). The whole reader meets the pass mark for the first time: recall 84.6%, wrong values 1.5%.
- Of the 3 wrong ones, 2 are letters whose author marked the label as doubtful: the finding was named instead of the rule.
- `reason.py` is split: words and sentence shapes are in `reason_lexicon.py`, the ranking in `reason_rank.py`.
- The Hindi and Marathi cues are unreviewed. Never tried on a real letter.
