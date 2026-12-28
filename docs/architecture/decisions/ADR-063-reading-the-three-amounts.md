# ADR-063: How the claimed, paid and refused amounts are read from a letter

- **Status:** Accepted (2026-12-27). Plan item K3b.
- **Date:** 2026-12-27
- **Builds on:** ADR-038 (nothing is guessed), ADR-059 (the rules use these amounts once confirmed)

## Context
On held-out set 9 the reader missed 24 of 35 claimed amounts. They stood under words it did not know ("Estimated cost", "अनुमानित खर्च") or in the total row of a table without "Rs.".
A wrong amount is worse than a missing one: once confirmed, it stops grounds and is printed in a letter.

## Decision
1. **A row counts only when every word of its label is known and its words name one role.** This reads "Total approved amount" in any word order. It refuses "Amount payable by you", "Premium paid" and "Room rent deduction".
2. **A table is read only at its total row,** when the heading names every column and claimed = paid + refused (within a rupee). With two columns neither may exceed the claimed amount.
3. **A stated total goes before single deductions.** Two or more single deductions without a total give no refused amount. They are never added up.
4. **In sentences only the words right beside an amount decide.** If two roles fit, or the words name a premium, a limit, a daily rate or what the patient paid, nothing is read.
5. **Two different readings of one amount stay a choice for the person.** "81,500" and "81,500.00" are one reading.
6. **"No amount is payable" is not read as 0 paid.** Two label sets disagree on it, and a miss costs less.

## Alternatives
- **A list of whole labels.** Tried first. It failed on every wording not on the list.
- **Work out the third amount from the other two.** Refused in ADR-038: the letter would seem to say what it does not.
- **A language model.** Exists as an optional pass (`model_pass.py`) and stays off by default.

## Consequences
- Held-out set 10, scored once: amounts recall 86.2% (43.1% before), one wrong value in 108. The reader as a whole does not meet the pass mark, because of the stated reason.
- **Added 2026-12-28 (K3d):** a second, weaker group of sentence rules for the claimed amount ("bills amounting to", a cashless request, an estimate). They count only when no other rule reads the figure, and never beside words for missing, returned, earlier
  or requested bills, deposits or single items. "The whole claimed amount of X is refused" gives X for both the claimed and the refused amount, because the letter says both.
- A label with one unknown word is missed. The word lists will need additions when real letters are seen.
- The Hindi and Marathi word lists are unreviewed. Never tried on a real letter.
