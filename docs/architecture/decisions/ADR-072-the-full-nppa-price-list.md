# ADR-072: The full NPPA price list, read from the orders

- **Status:** Accepted (2026-12-29). Plan item M1.
- **Date:** 2026-12-29
- **Builds on:** ADR-032 (dated prices, never scaled), ADR-067 (exact matching), ADR-071 (dated reference data)

## Context
DawaCheck knew 11 products. NPPA has a ceiling for about 900. NPPA's website has a table of all of them, but every row there is dated 25 March 2026: the orders of May to November 2026 are missing, some strengths are cut short ("150 mg" for "150 mg/ml") and some prices differ by a paisa or two from the order.

## Decision
1. **The orders are the authority.** `scripts/import_nppa_prices.py` reads the Gazette PDFs, offline, after checking each file's hash. A later order replaces the row it names. NPPA's own table is only compared with the result, and `docs/evaluation/nppa-price-list.md` lists every difference.
2. **What a person decided is in one file.** `scripts/nppa_readings.py` holds the one row read by hand from a scan, two printing faults that were put right, and extra strengths printed in a note. Nothing of this kind is hidden in the reader.
3. **Every row carries its order, date, serial number and page**, and the result shows them. The list is `packages/dawacheck/dawacheck/data/nppa_ceilings.json`: 913 ceilings and 22 for packs with special features.
4. **A row that cannot be read in full is never compared.** 759 can be compared. 31 have a price for one pack size only, and for 123 the unit, strength or form is not one the check reads (vaccines "as licensed", drips by kind of bottle, gases, combined packs).
5. **With the full list, a missing form is a real question.** The form is taken from the list only for a tablet or capsule. Before, pantoprazole 40 mg, listed only as an injection, would have been compared with a tablet's price.
6. **A name that fits several products is asked about.** "Insulin" alone, and amphotericin B, where the list also has a liposomal kind with another ceiling. Answers name the rows that exist.
7. **Packs with special features** (a dual chamber bag) have a higher ceiling of their own. The ordinary one is used, and a price above it comes with a sentence to check the pack.
8. **Brand names stay at the 11 products known before.** Each must fit exactly one row, or the list does not load. Other brands need plan item M2.

## Alternatives
- **Take NPPA's table as it is.** One download, but it lacks the later orders and the serial numbers.
- **Reuse the rows of pull request 150.** They cite orders of 2024. Only its idea of a script and a data file was kept.
- **Read the PDFs when the app starts.** Slower, and a reading fault would reach people before anyone saw it.

## Consequences
- The list needs a new reading in April 2027, and after any order in between. The scorecard shows the date.
- The labelled set of 52 names was labelled again from the orders. It is known data: 92.3% right (94.2% before, on 11 products and other labels, so the two are not comparable). Nothing was tried on a real bill.
- Refused although a ceiling may exist: salt names ("amlodipine besylate"; read since ADR-079), most brands, sublingual tablets. Aspirin 150 mg and penicillamine 250 mg have two ceilings in two orders, so none is chosen.
- Not read: six orders of May to August 2026 on drips of single companies, and the revised prices of cancer medicines under the margin cap. The list holds the general orders, and the result says so.
- The Hindi and Marathi text is unreviewed.
