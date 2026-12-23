# Full CGHS rate list: import and matching test

**Plan, written on 2026-12-22 before the full list was read and before the new matcher existed.**

BillNyay compares bill lines with 48 hand-picked CGHS names. The government's list has about 1,900 rows for each city tier. This step loads
the whole Tier I list and lets the person choose when a line could mean several rows.

**CGHS rates do not cap what a private hospital may charge a private patient.** They are a public reference. Every screen keeps saying so.

## Is the import right?
The PDF is read by its printed grid lines, not by text order: plain text extraction puts prices on the wrong rows. Pass when:

| Check | Pass |
|---|---|
| Serial numbers run without a gap in each of the three tier lists | no gap |
| Every row has a code, a name and three whole-rupee rates | all rows |
| Rates follow the document's own rules: Tier II is 10% below Tier I, Tier III 20% below, non-accredited 15% below accredited | every exception looked at and listed |
| The 24 distinct rates already in use, checked by hand earlier | all agree |
| 40 random rows compared by eye with the page image | 0 errors |

## Does matching work?
110 bill lines (`data/evaluation/bill_lines_heldout_synthetic.jsonl`), worded as Indian hospitals write them. Labels are added after the import
and before the matcher is run. The set is scored once.

| Measure | Pass |
|---|---|
| A line gets a **wrong rate** without asking the person | at most 1% of lines |
| A line is **handled**: the right rate; or, when several rows could be meant, a list that includes a right one; or, when CGHS has no row, no rate | at least 60% of lines |

A line with one right row that is only offered in a list is reported separately, not as handled.

**What this cannot show:** the lines, the labels and the matcher have one author, and no real bill is used.

## Result, 2026-12-22
The matcher was committed first (`bfc29df`). The 110 lines were then scored once.

| Measure | Result | Pass mark |
|---|---|---|
| Wrong rate without asking | **0 of 110** | at most 1% |
| Handled | **108 of 110 (98.2%)** | at least 60% |

- The 108: 69 right rates, 23 questions that include a right row, and 16 lines where CGHS has no row and no rate was given.
- Two lines with one right row were only offered as a choice: "Vitamin B12" (also a medicine) and "CT Scan Brain Plain" (offered among five or more rows).
- Two of the 16 lines with no CGHS row still showed a suggestion that does not fit: "MRD Charges" (medical records, offered a cancer test) and "Monitor Charges" (offered a brain-pressure monitor). The person has to say that none fits.
- With the 48 hand-picked names alone, 2 of these 110 lines got a rate. The test lines were chosen for the full list, so this does not measure how much a real bill gains.

**Read the 98% with care.** One author wrote the lines, the labels and the matcher. Zero errors in 110 lines still allows a true rate of up to about 3%.
On 135 other lines found in this repository's older test files, all written before this matcher, the full list set a rate on 8 more lines and asked about 19.
All 8 rates looked right when read by eye. Common real lines such as "Room Rent" and "Operation Theatre Charges" still get no rate, because CGHS prices them inside packages or by entitlement.
The import checks all passed: 1,998 rows in each tier list, 0 errors in 40 random rows. Since 2026-12-23 the Tier II and Tier III rates are used too (ADR-044); the matcher did not change, so this test was not run again.
