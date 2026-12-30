# Loading NPPA's new prices (every April)

NPPA revises all ceilings on 1 April. In 2026 the orders were dated 25 March. From 1 April on, every screen with a ceiling, the read-aloud summary and the
download pack say that the prices are out of date, and `scripts/release/data-dates.mjs` refuses a release. Decision: ADR-080.

The Python commands run in the project's container, for example the API image with the repository mounted. `<folder>` is the folder with the new files.

## Steps

1. **Download** the new orders from [NPPA](https://www.nppa.gov.in) by hand into `data/official_downloads/<date>/nppa/` (not in git). Take every order of the yearly
   revision: scheduled medicines of each national list, stents, and packs with special features. Take NPPA's price table too, as `ceiling-prices.csv` and `special-packs.csv`, if it can be saved.
   Name each order `so-<number>.pdf`. Add the links to `data/official_downloads/README.md` and the hashes to `data/official_downloads/sha256.txt`.
2. **Draft the table of orders:** `python scripts/import_nppa_prices.py <folder> --draft`. Compare every line with its PDF: number, date, start date, number of rows, column of the price.
   A line marked `LOOK`, or a comment, needs a person: a scan has no text, and an order may have no price in it.
3. **Edit `scripts/nppa_readings.py`:** set `READ_ON` and `FOLDER`, and replace `ORDERS` with the draft (add `nlem`). Empty `HAND_READ`, `HAND_READ_ORDERS` and
   `MORE_STRENGTHS`: they name rows of the old orders. In `NO_PRICE` keep only orders that still hold. Keep `NAMES`, `SAME_WORDS` and `PRINT_FIXES`; the next step says which entries of the first two no longer hold.
4. **Check:** `python scripts/import_nppa_prices.py <folder>`. It stops and names each problem: a missing row, a name with a remark nobody has read, a replaced price that differs,
   a note about last year's order. Read the PDF and correct the readings until there is none. Never edit a price.
5. **Write:** the same command with `--write`. It writes the list, `docs/evaluation/nppa-price-list.md` and `docs/evaluation/nppa-changes-<date>.md`.
6. **Look at the page with the changes.** Nearly all prices move by one percentage, which the orders print as the change of the wholesale price index (0.64956% in 2026).
   The usual change must agree with it. Look up every price that moved otherwise, and every row that is gone, in the PDF. This is where a reading fault shows.
   A row that stands under both "gone" and "new" was printed otherwise, often a misprint: add it to `PRINT_FIXES`.
7. **Correct the sentences** the command lists under "still states the old list": README, public pages with their Hindi and Marathi, `referenceSnapshot.ts`, API docs.
   In the app itself nothing has to be changed. Also read the note on NPPA's table in `apps/api/app/evaluation/reference_sets.py`, and the GST rate in `reference_data.py`.
8. **Tests that hold this year's figures** will fail and must be read, not just renumbered: `test_price_list.py`, `test_reference_currency.py`, and the scorecard. Compare a handful of prices with the PDF by eye.
9. **Regenerate** the API contract and client (`python scripts/export_openapi.py`, `npm run generate`) and the scorecard, run all tests, then release the server.
   Phones need no new version: dates, count and prices come from the server.

A later order in the year (one medicine, a review) is loaded the same way: add its line to `ORDERS`, keep the rest. To compare with a list other than the one in the app, pass `--old <file>`.

## What was rehearsed, and what was not
- The draft gives the same 14 lines as the table made by hand in December 2026, and the import gives the same file, byte for byte.
- `packages/dawacheck/tests/test_price_reload.py` loads an invented order of March 2027 from a drawn PDF, with one later order.
- **Not rehearsed:** a real second year. The orders of 2027 do not exist yet, and those of 2025 were not downloaded. New wording or a new table layout may need changes to the script.

## Known limit
Only one list is kept. After the reload a bill from before 1 April is compared with the newer ceilings, and the screens say that an older bill had other ones.
