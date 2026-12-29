# ADR-077: Read a policy schedule, a discharge summary and a printed prescription, and let the person confirm

- **Status:** Accepted (2026-12-29). Plan item K4.
- **Date:** 2026-12-29
- **Builds on:** ADR-038 (reading a letter), ADR-041 (the claim record), ADR-059 (nothing unconfirmed is used), ADR-066 (pages and exact quotes)

## Context
Kadi read rejection letters and bills. The policy period, the sum insured, the days of the stay and the diagnosis had to be typed, though they
stand on papers the family already holds. A date typed or read wrongly can change what a rule says. A medicine shown wrongly can do harm.

## Decision
1. **The person says which paper it is.** It is not guessed.
2. **Rules, not a model** (`kadi.case_documents`). Each value is `found`, `unclear` with its candidates, or `not_found`. A found value comes with its
   exact words and page. A value whose words are not in the paper is dropped.
3. **A prescription is copied, not explained.** Every line after "Rx" comes back. A line that is not read for certain, and every medicine
   to stop, avoid or hold, is shown as an unread line. A combination is never shortened to its first part. Nothing of a prescription is saved.
4. **Of a long policy file only the pages that look like the schedule are read.** The wording around them states rules for everybody.
5. **One route,** `POST /api/v1/kadi/cases/{case_id}/papers/read`, for the owner of the case, with the letter reader's upload checks. It stores
   nothing and logs the type of paper and counts.
6. **Differences are named, not decided.** The answer lists where the paper contradicts itself, the confirmed facts of the case, or the
   dates of a stay from an imported health record. It never says which side is wrong. Without the case's consent nothing is compared.
7. **Each value is confirmed by its own tick** beside its words. Ticked values go to the claim record with the source `policy_schedule` or
   `discharge_summary`. Values without a place there (room limit, co-payment, waiting periods, procedure, doctor) are only shown.
8. **Four new facts:** `admission_date`, `discharge_date`, `policy_start`, `policy_end`. They may lie in the future. Migration `0009`.

## Alternatives
- **Guess the type of paper.** A wrong guess gives wrong labels to right words.
- **Ask a language model.** It can invent or "correct" a medicine, and the paper would leave our server.
- **Save everything that was read.** The claim record holds what the person confirmed, and a health paper holds more than a claim needs.
- **Leave out medicine lines that are not understood.** The person would believe that the list is complete.

## Consequences
- The score on unseen invented papers is in `docs/evaluation/case-documents.md`: recall 71% to 93%, wrong values 0% to 5% by type, and one medicine
  line left out. The rules were changed after it and have no new score. No real paper was read. Handwriting is not read.
- No module uses the four new dates in a rule yet. They are shown, and compared with other papers.
- The case holds no patient name (ADR-041), so the person must see for themselves that a paper is theirs.
- An older phone app shows a saved date of the stay without its name. Since 29 December 2026 the phone reads a paper too, in BimaNyay.
- Going back to migration `0008` keeps the values but forgets which paper they came from.
- Hindi and Marathi texts and labels are unreviewed.
