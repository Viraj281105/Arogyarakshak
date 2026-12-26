# Bill reading (B6): how many lines of a bill are read

**Status: the reader of ADR-053 was measured once on new unseen invented bills (2026-12-26): 771 of 1,008 lines read (76%), 584 before (58%). No real bill has
been tried.**

A line that is not read is missing from every later check. This page counts the lines Kadi reads, for each kind of file a person
may upload. What was built: ADR-051 (scans, two columns, photos) and ADR-053 (item codes).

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

**Three sets of bills.** The `dev` bills are for improving the reader. The `heldout` bills were unseen until the run for ADR-051 and are practice bills since then. The
`unseen_2` bills were unseen until the run for ADR-053. The `heldout` bills have other hospitals, other item names and some other
table layouts and fonts, and are for one final measurement. They are not different in every way: both sets use the simple two-column table (item and amount) and the Helvetica font, all
bills with two lists side by side use that table, and the scans and photos are spoiled by the same code.

## Second set of unseen bills: item codes (ADR-053, 2026-12-26, one run)

`unseen_2` has other hospitals, 56 other item names and 8 other table layouts: codes in front of the name, tax codes behind it, the rate before the quantity, a
discount column, a date behind the name. A model agent wrote it, told not to open the reader, its tests or its documents. The agents that changed and reviewed
the reader did not open it before the run. The reader was frozen before the run and not changed because of it. "Before" is the reader of ADR-051 on the
same bills.

| Kind of file | Before | Now | Wrong amounts, before and now |
|---|---|---|---|
| pdf | 31 of 56 (55%) | 55 of 56 (98%) | 0, 0 |
| pdf, several pages | 52 of 144 (36%) | 106 of 144 (74%) | 0, 0 |
| pdf, two columns | 101 of 104 (97%) | 104 of 104 (100%) | 0, 0 |
| scan | 39 of 56 (70%) | 47 of 56 (84%) | 0, 0 |
| scan, small print | 10 of 104 (10%) | 27 of 104 (26%) | 1, 1 |
| scan, two columns | 83 of 96 (86%) | 84 of 96 (88%) | 0, 0 |
| scan, stamped | 57 of 72 (79%) | 67 of 72 (93%) | 0, 0 |
| scanned pdf, several pages | 78 of 120 (65%) | 97 of 120 (81%) | 0, 0 |
| photo | 36 of 64 (56%) | 46 of 64 (72%) | 0, 0 |
| photo, dim with a shadow | 15 of 64 (23%) | 24 of 64 (38%) | 1, 4 |
| photo, page not flat | 42 of 64 (66%) | 52 of 64 (81%) | 0, 0 |
| photo, sideways | 40 of 64 (62%) | 62 of 64 (97%) | 0, 0 |
| **All** | **584 of 1008 (58%)** | **771 of 1008 (76%)** | **2, 5** |

All results: `docs/evaluation/bill-reading-codes-result.json`. The 76% cannot be compared with the 73% below: these are other bills.

- **The names got better, not the amounts.** 901 of 1,008 amounts were right before and now (digital PDFs 304 of 304, pictures 597 of 704).
- **Wrong amounts did not really rise.** The three new ones were misread before too. With the code in the name they matched no line, so they
  counted as "not on the bill".
- **Quantities**, on the 704 lines whose amount occurs once on its bill: 442 right and 4 wrong, against 383 right and 37 wrong before. The rest had no quantity.
  This was counted after the run, from the same saved OCR results.
- **What still goes wrong**: on digital PDFs, 39 names. 26 have a discount column and 12 a date behind the name. One is "ABG Analysis 999316", in a row that
  lost a cell. In pictures it is mostly small print (26%) and dim photos (38%).

| Table layout | Lines | Before | Now |
|---|---|---|---|
| Code in front, rate before quantity | 250 | 129 | 225 |
| Code with letters in front | 164 | 100 | 151 |
| Date and code in front | 122 | 62 | 82 |
| Code in front, no quantity | 102 | 86 | 90 |
| Tax code behind the name | 92 | 52 | 68 |
| Quantity and amount only | 98 | 98 | 98 |
| Discount column | 92 | 32 | 32 |
| Date behind the name | 88 | 25 | 25 |

## First set of unseen bills: scans, two columns and photos (ADR-051, 2026-12-26, one run)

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

- **An item code in front of the name was kept as part of it** (changed by ADR-053): "SR1040 Serum Urea". No bill used for building had a column of codes. On digital PDFs this is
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
- **Not covered: a discount column, and a date behind the name.** They stay in the name and stop the CGHS lookup.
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

**Both sets of unseen bills have been used** (`--split heldout --bills 4 --out docs/evaluation/bill-reading-result.json`, and `--split unseen_2` for
`bill-reading-codes-result.json`). Running them again shows whether something
broke, but it no longer says how the reader does on bills it was not built for. After the next change, invent new ones.
