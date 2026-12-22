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
