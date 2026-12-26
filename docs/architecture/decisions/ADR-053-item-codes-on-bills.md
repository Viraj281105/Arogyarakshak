# ADR-053: Item codes beside the names on a bill

- **Status:** Accepted (2026-12-26). The maintainer asked for this step after the measurement of ADR-051.

## Context
Many hospitals print a code beside each item: "SR1040  Serum Urea", or a tax code (HSN, SAC) behind the name. The reader kept it as part of the name. On the
unseen bills of ADR-051 this was the largest cause of lines with a right amount and a wrong name, and the CGHS lookup mostly failed: of 12 common items, 10
got a rate without a code and 2 with one.

Looking into it showed two more faults:
- On bills that print the rate before the quantity, the two were swapped: "Serum Urea  480  3  1,440" became "Qty 480". The CGHS comparison multiplies by the
  quantity, so an overcharge could look fair.
- "RBS 100" and "HIV 400" were dropped without a word, because names under four letters count as noise unless they are on a list.

## Decision
1. **The table decides what is a code, not the name** (`kadi/item_codes.py`). "CA125" is a test and "LB012" is not, and nothing in the words tells them apart. A
   code goes when the heading names a code column, or when at least three lines, and at least half of the lines with an amount, begin with one.
   When in doubt it stays: "RAD-107" without a heading has the same form as "DOLO-650".
2. **A line is read with its code, and the code is taken off the finished name.** Taking it out first lost charges: "LB1040 RBS 100" became "RBS 100", which was
   dropped as too short. Amounts are never touched, and a code stays when no name would be left.
3. **Codes that OCR misread go too** ("SRIOS4"), when they stand in the code column or begin like at least three other codes.
4. **The order of quantity and rate comes from the heading.** With two prices ("MRP  Qty  Rate") the last one counts. When the heading does not tell and both
   orders are possible, the line has no quantity, and the app asks for the count where it matters (ADR-043). Below a heading with a discount or a
   tax no quantity is worked out from the amount.
5. **A printed note or a section title is not a heading**: "Medicines are billed at MRP, other charges as per tariff".
6. **Twelve common tests with three letters are charges, but only below the heading of a bill.** In a discharge summary "RBS 140" is a result.

The code is not stored and not shown. There is no new route, migration, dependency or language model.

## Consequences
- On 48 new unseen bills 771 of 1,008 lines were read (76%), 584 before (58%). Wrong quantities fell from 37 to 4. The number of right amounts did not change.
  Details: `docs/evaluation/bill-reading.md`.
- **Bills added earlier must be added again.**
- Two lines with the same name, the same charge and different codes now look like a repeated line, and the app asks about them.

## Known limits
Found by the measurement and left as they are, because changing the reader afterwards would make the result worthless:
- **A date behind the name, and a discount column, stay in the name** and stop the CGHS lookup.
- A tax code stays in the name when a photo's heading could not be read.
- A heading that ends in "Net Payable" does not open a table, so the order of its columns is unknown.

## Alternatives rejected
- **A list of code patterns, applied to each name alone.** It cuts "CA125 Tumour Marker" to "Tumour Marker".
- **Taking the code out only when a rate is looked up**, as is done with a date. The date tells two days of the same charge apart; a code tells the person nothing, and
  the medicine check, the kinds of charges and the letters would each have to remember it.
