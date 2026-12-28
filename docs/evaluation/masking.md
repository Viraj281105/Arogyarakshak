# Identifier masking: how much it misses

Plan item K5. Masking (`kadi.privacy.redaction.redact_pii`) replaces personal details before text is stored or sent to the language model. Until now nobody had counted what it misses.

## The plan (written 2026-12-28, before the documents were read and before any rule changed)

- **Set:** 36 invented documents (12 English, 12 Hindi, 12 Marathi): 12 insurer letters, 12 bills, 6 discharge summaries, 3 prescriptions, 3 lab reports. Written and labelled by three separate model authors who were told not to open the project. File: `data/evaluation/masking_heldout_synthetic.jsonl`.
- **Labels:** every personal detail (names of patients and staff, home addresses, phones, email, government IDs, birth dates, record numbers), and 6 to 12 things per document that must stay (amounts, dates, diagnoses, medicines, organisations, clauses, public references).
- **Missed:** more than a quarter of the detail's letters and digits can still be read, in any place it stands. **Lost:** any part of something that must stay is masked.
- **Pass mark:** at most **5%** of the personal details missed and at most **2%** of the needed content lost.
- **Scored once,** old and new masking on the same documents, with the new rules frozen in a commit. The rules are built on the older rejection letters and on invented lines, not on this set.
- **What it cannot show:** invented text says nothing about real papers, and the authors may think alike. The Hindi and Marathi are unreviewed.

**What was known before:** in the 222 older letters, 92 of 217 labelled policy numbers and 65 of 176 claim numbers pass the present masking, although each has a label the reader finds.

**Before scoring I knew this much of the set:** the authors' closing notes, which gave counts per type and named a few examples (doctors' registration numbers, a cheque number, a payment ID, two misread names, a name inside a file name). 513 personal details are labelled.
