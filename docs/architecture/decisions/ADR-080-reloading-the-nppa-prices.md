# ADR-080: The price list carries its own dates, and a reload is drafted, checked and compared

- **Status:** Accepted (2026-12-31)
- **Date:** 2026-12-31
- **Builds on:** ADR-071 (dated reference data), ADR-072 (price list)

## Context
NPPA sets new ceilings every 1 April. Loading them in December 2026 took a table of orders made by hand. The dates "1 April 2026" and "2 November 2026" and the count
913 were typed into about 15 sentences in three languages, on web, phone and server. A forgotten one would name the wrong year beside a price.
The warning for old prices stood only under the whole-bill result, below the prices.

## Decision
1. **Dates come from the list.** `price_list.py` works out the start date, the newest later order and the next 1 April from `nppa_ceilings.json`. The start date is the one most rows have,
   so a single later order with a start date of its own cannot put the warning off by a year.
2. **The answer carries them.** `prices_from` and `latest_order` stand beside `reference_outdated` in the single check, the bill check and the case's medicines. Web and phone make the sentence from them
   (`priceListNote` in the twin files `priceList.ts`), so an installed phone app is right after the server has the new list.
3. **The warning stands before the prices, wherever a ceiling is shown,** and says what it means: a price called above the ceiling may be within the new one. It is also in the read-aloud summary, the plan of the single check and the download pack.
   The comparison itself is still made. Hiding it would help nobody, because most ceilings change by one or two percent.
4. **A reload has three aids.** `--draft` reads number, dates, rows and columns from each PDF; a person compares them. Notes about rows of last year's orders stop the import. The new list is compared with the old one:
   prices that did not move with the others, and rows that came or went, are listed.
5. **Public pages keep typed figures,** because they describe this build. A test compares them with the list, and the reload names each line.

## Alternatives
- **Load new orders by itself each April.** NPPA's site has no fixed address for them, layouts change, and a price that is wrong is worse than one that is old and says so.
- **Stop comparing from 1 April.** Safe but blunt; the warning says the same and keeps the check useful.
- **Keep the lists of several years** and choose by the date of the bill. Better for old bills. It needs the older orders and a bill date on every check; left open.

## Consequences
- The steps are in `docs/operations/nppa-yearly-reload.md`.
- Rehearsed with the orders of 2026 and with invented ones. A real second year has not been loaded.
- The new Hindi and Marathi sentences are unreviewed.
