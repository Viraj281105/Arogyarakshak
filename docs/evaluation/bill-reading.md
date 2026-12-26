# Bill reading (B6): how many lines of a bill are read

**Status: measured once on unseen invented bills (2026-12-26): 731 of 1,008 lines read (73%), 317 before. No real bill has been tried.**

A line that is not read is missing from every later check. This page counts the lines Kadi reads, for each kind of file a person
may upload. What was built: ADR-051.

## How it is measured

`scripts/synthetic_corpus/bill_formats.py` makes invented bills and knows which lines are on them.
`scripts/evaluate_bill_reading.py` gives the files to the same reader the app uses and compares.

**A line counts as read** when its amount is exactly right and its name is at least 80% the same, by letters and digits. A date or serial
number in front of the name is ignored. Each line that was read can stand for one line of the bill only.

| Kind of file | Lines on a bill | How it is made |
|---|---|---|
| pdf | 14 | Digital PDF, one page |
| pdf, several pages | 36 | Three pages, with totals carried forward |
| pdf, two columns | 26 | Two lists side by side |
| scan | 14 | Slightly tilted, blurred and grainy, 150 dpi |
| scan, small print | 26 | The same at 100 dpi |
| scan, two columns | 24 | The same at 170 dpi, two lists side by side |
| scan, stamped | 18 | A round stamp and a signature over the lines |
| scanned pdf, several pages | 30 | Three scanned pages in one PDF, without text |
| photo | 16 | A page on a table, at an angle, with uneven light |
| photo, dim with a shadow | 16 | Darker, more blurred and grainy, with the shadow of a hand |
| photo, page not flat | 16 | The page is curved |
| photo, sideways | 16 | Turned a quarter to the left or right |

**Two sets of bills.** The `dev` bills are for improving the reader. The `heldout` bills have other hospitals, other item names and some other
table layouts and fonts, and are for one final measurement. They are not different in every way: both sets use the simple two-column table (item and amount) and the Helvetica font, all
bills with two lists side by side use that table, and the scans and photos are spoiled by the same code.

## Result on unseen bills (2026-12-26, one run)

Four bills of each kind, chosen before the run. The reader was finished before it and was not changed because of it. "Before" is the reader as it was before
ADR-051, run afterwards on the same bills with the same scoring.

| Kind of file | Before | Now | Wrong amounts, before and now |
|---|---|---|---|
| pdf | 37 of 56 (66%) | 37 of 56 (66%) | 0, 0 |
| pdf, several pages | 144 of 144 (100%) | 144 of 144 (100%) | 0, 0 |
| pdf, two columns | 7 of 104 (7%) | 104 of 104 (100%) | 1, 0 |
| scan | 32 of 56 (57%) | 37 of 56 (66%) | 0, 0 |
| scan, small print | 13 of 104 (12%) | 28 of 104 (27%) | 2, 1 |
| scan, two columns | 4 of 96 (4%) | 90 of 96 (94%) | 0, 2 |
| scan, stamped | 35 of 72 (49%) | 44 of 72 (61%) | 0, 0 |
| scanned pdf, several pages | 0 of 120 (0%) | 85 of 120 (71%) | 0, 0 |
| photo | 21 of 64 (33%) | 49 of 64 (77%) | 10, 0 |
| photo, dim with a shadow | 15 of 64 (23%) | 25 of 64 (39%) | 8, 1 |
| photo, page not flat | 9 of 64 (14%) | 43 of 64 (67%) | 7, 1 |
| photo, sideways | 0 of 64 (0%) | 45 of 64 (70%) | 0, 0 |
| **All** | **317 of 1008 (31%)** | **731 of 1008 (73%)** | **28, 5** |

All results: `docs/evaluation/bill-reading-result.json`.

**Why it is lower than on the bills used for building.** This was looked up after the run, in the saved results:

| Unseen bills | Name and amount right | Amount right |
|---|---|---|
| Digital PDFs | 285 of 304 (94%) | 304 of 304 (100%) |
| Scans and photos | 446 of 704 (63%) | 597 of 704 (85%) |

- **An item code in front of the name is kept as part of it**: "SR1040 Serum Urea". No bill used for building had a column of codes. On digital PDFs this is
  the only cause. The code also stops the CGHS lookup: of 12 common items, 10 got a rate without a code and 2 with one.
- In pictures, a serial number, a date or letters read wrongly in the name have the same effect.
- **Small print and dim photos lose the most**: 40 of 104 and 26 of 64 amounts were not read or were wrong.
- Two lists side by side did well (94%), but those bills all use the simple table, without codes or dates.

**Does the person see it?** The lines read do not add up to the bill's real total on 23 of the 36 scans and photos. The app's own total check (ADR-047) was
run on the saved results: on 16 it asks why the lines and the stated total differ, on 7 it says why it could not check (4 partly read, 1 without a
readable total, 1 unclear, 1 where nothing was read). It was silent on none. On the scanned PDF marked unclear, a running total
("Carried forward 1,77,595") was counted as a charge, because too many lines above it were misread. The column `lines_missing_without_saying_so` in the
JSON file does not include this check.

"Amount right" means that a line with the right amount and a similar name was read, with something in front of the name or letters wrong in it.

## Result on the bills used for building

The same bills and scoring before and now. The reader was improved on these bills, so the last column shows only that the known problems are fixed.

| Kind of file | Before | Now |
|---|---|---|
| pdf | 56 of 56 (100%) | 56 of 56 (100%) |
| pdf, several pages | 144 of 144 (100%) | 144 of 144 (100%) |
| pdf, two columns | 7 of 104 (7%) | 104 of 104 (100%) |
| scan | 35 of 56 (62%) | 53 of 56 (95%) |
| scan, small print | 32 of 104 (31%) | 96 of 104 (92%) |
| scan, two columns | 7 of 96 (7%) | 90 of 96 (94%) |
| scan, stamped | 8 of 72 (11%) | 69 of 72 (96%) |
| scanned pdf, several pages | 0 of 120 (0%) | 116 of 120 (97%) |
| photo | 48 of 64 (75%) | 62 of 64 (97%) |
| photo, dim with a shadow | 8 of 64 (12%) | 50 of 64 (78%) |
| photo, page not flat | 24 of 64 (38%) | 63 of 64 (98%) |
| photo, sideways | 0 of 64 (0%) | 61 of 64 (95%) |
| **All** | **369 of 1008 (37%)** | **964 of 1008 (96%)** |

Wrong amounts: 45 before, 7 now.

## Time

Seconds for one page with 4 processor cores and no other reading job running, average of two runs, both readers taking turns:

| Page | Before | Now |
|---|---|---|
| scan | 8 | 11 |
| scan, small print | 5 | 12 |
| photo | 11 | 12 |
| photo, sideways | 11 | 19 |

## Limits
- **This is not accuracy on real bills.** The team that wrote the reader also invented the bills, their layouts and the damage to them. Real bills have
  layouts, fonts, stamps and creases that nobody here thought of.
- **All bills are in English.** Hindi and Marathi bills are not measured here. A sideways photo of one is not turned reliably, because the English reader
  judges the turn.
- **A leading "1," that the OCR engine misses cannot be recovered**: "1,500.00" becomes "500.00". On the 3 such bills among those used for building, the total
  check then asked why the lines and the stated total differ.
- **Some characters are mixed up**: "HIV I & II" is read as "HIV | & Il".
- **Not covered:** handwriting, and pharmacy bills with batch and expiry columns.
- **Not covered: a column of item codes.** This is the next thing to fix. It needs a new set of unseen bills, since this one has been used.
- A rupee sign printed right against a figure can be read as a digit, and a quantity and amount in narrow columns without a rate are left out and reported.
- An agent that helped to build the reader had seen the item names used in the unseen bills. No rule was made for them, but the run was not fully blind.
- Bills added to the app before this change must be added again.

## Running it
It works offline and needs the OCR weights, which the API image has (`OCR_BAKE_LANGUAGES`). Run it from the root of the repository.

```
# the table above
python scripts/evaluate_bill_reading.py --bills 4

# one kind of file, with the lines that went wrong
python scripts/evaluate_bill_reading.py --bills 4 --only "photo, dim" --show

# keep what the OCR engine returned, to score a change to the later rules in seconds
python scripts/evaluate_bill_reading.py --bills 4 --cache <folder>
```

Without `--bills` it makes 3 bills for each kind. `--jobs` sets how many are read at once (5). The script also prints wrong amounts, lines that
are not on the bill, totals that are right, lines missing without a warning, and the slowest bill.

The columns "Before" used the reader of commit 7035957 with today's script. The commands above do not reproduce them.

**The unseen bills have been used** (`--split heldout --bills 4 --out docs/evaluation/bill-reading-result.json`). Running it again shows whether something
broke, but it no longer says how the reader does on bills it was not built for. After the next change, invent new ones.
