# ADR-051: Reading scanned PDFs, two-column bills and phone photos

- **Status:** Accepted (2026-12-26). The maintainer asked for this step (B6 in `docs/planning/module-depth-plan.md`).

## Context
The bill checks (ADR-043 to ADR-050) are only as good as the lines that reach them. On invented bills many lines did not:
- A scanned PDF gave no lines, only the advice to upload an image.
- Two lists of charges printed side by side were joined into one row.
- A photo of a page that was sideways or did not lie flat gave no lines, and other photos gave a quarter of them.
- "Carried forward" and "Page 2 of 3" could count as charges.
- A date in front of a name stopped many CGHS matches. "ECG" got a rate and "06/09/2026 ECG" did not.

## Decision
**The rule behind all of it: a wrong amount is worse than a missing one.** What can be read in two ways is left out and the bill is marked as partly read. A page that
read well before must read the same.

1. **A PDF page that is a picture is read as a picture**: a scan, also in strips, with the mark of a scanner app or a long typed footer, a photo of a receipt on
   part of a page, and a page of letters drawn as shapes. Typed charges are never replaced by OCR. When few of them stand over a picture of a whole page and
   do not add up to a typed total, the picture is reported as not read (`picture_behind_text`). `OCR_MAX_PAGES` goes from 3 to 6 (at most 10). The limit of 120
   seconds for each document stays, and now also holds for a single picture. Each page is looked at by itself, so a damaged one does not lose the others, and
   every page that was not read is reported.
2. **Two lists side by side are read one after the other** (`kadi/layout.py`), in digital PDFs and in pictures, when one heading row names the item column twice and
   at least three rows have a name and an amount in every list. Without such a heading nothing is split. An earlier rule that judged by the
   rows alone split 16 of 23 ordinary tables.
3. **A picture is prepared before it is read** (`kadi/ocr/page_image.py`). Each step acts only when it is sure of what it sees:

| Step | Acts when |
|---|---|
| Cut out the page | One bright area with four corners stands out from a darker background, and no print lies outside it |
| Even the light | The paper is clearly brighter in one part than in another |
| Turn the page | See item 4 |
| Level the lines of print, also on a page that does not lie flat | The print falls into clearly sharper rows, in each part of the page |
| Smooth the grain | The grain is measured and is above that of a clean picture; never for the Hindi and Marathi reader, whose letters it joins |
| Enlarge small print | Capital letters are lower than 14 pixels |

If this fails, the picture is read as it came. Pictures under 500 pixels on a side are not changed. The engine is used at most 9 times for one picture.

4. **The turn is chosen by the words that can be read**, not by the engine's mean confidence: an upside-down page is read as a few very certain 8s and 0s. A strip
   that reads well upright settles it.
5. **Figures from a picture are put back into their printed form** (`kadi/ocr/figures.py`) when only one reading is possible: "1, 500 . 00" becomes "1,500.00".
   Quantity times rate settles an amount only if its digits are exactly the digits that were read. "3 180.00" may be 3 and 180.00 or 3,180.00: it is shown
   with a "?", gives no charge, and marks the bill as partly read. Text from a digital PDF does not go through this.
6. **What a bill repeats is not a charge** (`kadi/line_items.py`): page numbers, totals carried forward, totals of parts, payments, phone numbers. A
   running total that does not fit the lines above is left out when they make up between half and twice its amount; the bill's own total
   can bring it back, and otherwise the bill is marked as partly read. An amount that no bill prints ("36,84") gives no charge either.
7. **A date or serial number in front of a name is left out when the rate is looked up.** It stays in the stored name, because it tells a repeated line from the
   same test on two days.
8. **A PDF is examined before it is drawn** (`kadi/ocr/pdf_pictures.py`). 2 KB can hold forms that draw each other until one thing is drawn ten million times,
   and a picture can hide its size. Such a page is refused and reported before anything is decoded or listed. Looking at the pages has a time limit of its own.

There is no new route, migration, dependency or language model. Pictures stay in memory (ADR-003).

## Consequences
- **Bills added earlier must be added again.**
- A photo or scan takes longer when it has to be turned, since parts of it are read again. On 4 processor cores a scan takes 11 seconds (8 before), small print 12 (5), a photo 12 (11) and a
  sideways photo 19 (11). A long scan on a slow machine can
  reach the 120 seconds before the sixth page.
- The second reading in Hindi and Marathi (`OCR_FALLBACK_LANGUAGES`) now also covers scanned PDF pages. It covered image uploads only.
- Rejection letters and other uploads go through the same reader. On 3 invented letters in each language the share of words read wrongly went from 67% to 27% in
  English and hardly changed in Hindi (42%, before and after) and Marathi (84% to 80%). These are the letters used for building; the figures in
  `docs/evaluation/denial-letters.md` were not measured again.
- A short typed bill on a full-page letterhead picture is marked as partly read unless its lines add up to its total.

## Known limits
- A leading "1," that the engine misses cannot be recovered. The total check (ADR-047) then asks why the lines and the stated total differ.
- "HIV I & II" is read as "HIV | & Il".
- A rupee sign printed right against the figure can be read as a digit: "₹2,000.00" became 22,000. This was so before. "₹ 2,000.00" and "Rs.2,000.00" are read.
- Two lists without a heading over each, or with different item words over them, are still joined.
- Paise in a column of their own: "250 50" is read as 50.
- A quantity and an amount in narrow columns without a rate are left out, with the mark "partly read".
- **An item code in front of a name ("SR1040 Serum Urea") is kept as part of it and mostly stops the CGHS lookup.** This is the next thing to fix.
- A running total is counted as a charge when too many lines above it were misread (1 of 4 unseen scanned PDFs).
- No handwriting, and no pharmacy layouts with batch and expiry columns.
- A sideways photo of a Hindi or Marathi bill is not turned reliably, because the English reader judges the turn.
- An upside-down page is only turned when its first reading has few words.
- The reader needs up to 3.7 GB for one A4 page (3.6 GB before), above the 3 GB in the Kubernetes example.
- Small print and dim photos with a shadow are the weakest kinds: 27% and 39% of the lines on unseen bills.
- Two columns of prose are still joined across the columns.

## Checks
- How it is measured, with the results before and after: `docs/evaluation/bill-reading.md`.
- On 48 invented bills not used for building, 731 of 1,008 lines were read (73%), 317 before (31%); wrong amounts fell from 28 to 5. Digital PDFs 94%, scans and
  photos 63%. On the bills used for building it is 96%: the unseen ones had item codes, which none of those had.
- On 23 of the 36 scans and photos the lines read do not add up to the real total. The app asks about it or says why it cannot check, on every one.
- Invented bills only, made by the team that wrote the reader. No real bill has been tried.
