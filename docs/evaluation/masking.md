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

## The result (2026-12-28, scored once, rules frozen in `cf99165`)

**The pass mark is not met.** The masking misses far less than before, but still too much.

| | Before | After | Limit |
|---|---|---|---|
| Personal details missed | 357 of 513 (69.6%) | **150 of 513 (29.2%)** | 5% |
| Needed content lost | 0 of 363 | 1 of 363 (0.3%) | 2% |
| Documents with nothing missed | 0 of 36 | 1 of 36 | |

| Missed, by type | Labelled | Before | After |
|---|---|---|---|
| Patient and family names | 155 | 104 | 46 |
| Staff names | 107 | 79 | 22 |
| Record numbers | 134 | 109 | 41 |
| Home addresses | 46 | 31 | 18 |
| Phones | 35 | 21 | 16 |
| Government IDs | 16 | 7 | 3 |
| Birth dates | 13 | 6 | 4 |
| Email | 7 | 0 | 0 |

By language, after: English 58 of 185, Hindi 47 of 163, Marathi 45 of 165. Full lists: `docs/evaluation/masking-heldout-result.json`.

**Why it still missed:** names that are not common ones and stand in a sentence; numbers under words the rules did not know (tag, voucher, council registration); phones and addresses written in unusual groups, with letters for figures; a birth date with no label.

## After the score

The misses were read, and the general causes were fixed with tests on other examples. The first repair hid things a reader needs: the words after "नामंजूर" (rejected, which begins with "नाम", name), platelet counts ("प्लेटलेट संख्या"), a parent's diagnosis, "R. Knee". The frozen rules also hid "X Ray Chest" and normal ranges ("Ref. range 13000-17000"), which the 363 things on the score's list did not show. All were fixed before the commit. Two tests now hold them: 82 ordinary lines, and every name on the CGHS procedure list ("MR Enteroclysis" and "DR Molecular Typing" are still read as a title and a name, as before K5).

On the same documents the masking now misses 46 of 513 (9.0%) and loses nothing. **This is not a score:** the rules were changed after reading these documents. It only shows that even on documents we have read, the limit is not reached. On the 222 older letters, 1 of 217 policy numbers and 0 of 176 claim numbers now pass (before: 92 and 65).

**What still passes:** names that are not common ones, with nothing beside them that shows a person; a single first name; a name inside a file name; short numbers without a label ("OPD 1147"); an address with no word for a home; a birth date in a sentence.

**What follows from this:** masking lowers what leaves the server; it does not make a document anonymous. Rules on word lists will not reach 5%. The next step with a real chance is a small name-finding model that runs on our own server, and it needs a new unseen set. This set is spent.
