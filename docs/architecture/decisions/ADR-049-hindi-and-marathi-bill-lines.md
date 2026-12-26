# ADR-049: Bill lines written in Hindi or Marathi

- **Status:** Accepted (2026-12-25). The maintainer asked for this step (rest of B3 in `docs/planning`).

## Context
A bill line written only in Hindi or Marathi was dropped when the bill was read, without a word to the person. Its amount was missing from the audit,
the kinds of charge and the bill checks. A line with some English in it ("CBC (रक्त तपासणी)") was kept but never compared with a rate, because the
matcher refuses words it cannot read.

## Decision
1. **Read the words in English, then use the rules that exist.** `kadi/bill_words.py` turns "खोली भाडे ३ दिवस" into "room rent 3 days". The rules for
   charges, totals, names, kinds, counts, rates and questions stay as they are and are written once. The matchers keep refusing Devanagari text.
2. **The bill's own wording is what is stored and shown**, in letters too. The English reading is worked out each time and never saved.
3. **Every word must be understood before a rate is used.** One unknown word may be the one that changes the price, so such a line is "not compared"
   and says why. It also gives no question about repeats, days or packages.
4. **Words with two meanings on a bill are left out**, for example "भूल" (anaesthesia in Marathi, a mistake in Hindi) and "पैर" (leg or foot).
5. **What counts as a charge is stricter than in English.** A line without Latin letters is a charge if its words name one, or if the amount is written as
   a price ("₹500", "1,500", "500.00"). A line with a person's label and an unknown word (a name) never is.
6. **An amount that could not be placed marks the bill as partly read**, so the total check says so instead of asking why the lines do not add up.
7. **The person sees the reading** (`read_as`) under the line on web and phone, in the "why am I seeing this" trail and in the claim pack, with the advice not
   to rely on the line's result if it is wrong.

No language model is used: a wrong translation would be hard to notice, and the text would leave the server.

## Also fixed
"Chest X-Ray PA view 2 nos" was matched with the rate for one X-ray and compared as one, in English too, so a correct bill could be shown as above the
reference. "2 nos", "nos 2", "2 films", "2 units", "2 days" and similar now multiply a rate for one service. Hours do not ("Holter 24 hours" is one test).

## Consequences
- **The word list is unreviewed.** It was written by the engineering team, about 590 wordings. No published Hindi or Marathi hospital rate list was found to
  check it against. `scripts/export_bill_words_review.py` writes a sheet for native speakers.
- Words outside the list are common on real bills. They lead to "not compared", not to a wrong rate.
- As in English, a line such as "कमरा 302" is read as a charge of ₹302.
- Bills added before this change must be added again.
- Reading depends on the text layer or the OCR. Old non-Unicode Hindi fonts in a PDF, and poor photos, are not solved here (B6).

## Checks
- Eleven lines get exactly the same row, rate, question and kind as their English wording (`apps/api/tests/test_bill_hindi_marathi.py`).
- Invented bills only. No real Hindi or Marathi bill has been tried.
