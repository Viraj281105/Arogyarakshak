# ADR-047: Bill checks that need no rate

- **Status:** Accepted (2026-12-25). The maintainer asked for this step (B4 in `docs/planning/module-depth-plan.md`).

## Context
BillNyay could only say something about a line it could compare with a CGHS rate. Many problems on a bill need no rate: the same line twice, a total
the lines do not add up to, more days than the stay, or care billed next to a package that usually includes it. The document is not kept (ADR-003),
so the printed total and the dates of the stay were lost after the upload.

## Decision
1. **When a bill is uploaded, a few facts are read and kept:** the stated totals, the taxes, discounts and payments, the admission and discharge
   dates, and whether the whole document was read (`kadi/bill_facts.py`). They are stored in the `meta` of the document's first bill line, so there
   is no new table, and they are deleted with the case. No name or text is kept with them.
2. **Four checks** in `billnyay/bill_checks.py`, each inside one document. A finding is a question for the hospital, never a verdict.

| Check | Asks when | Says nothing when |
|---|---|---|
| Repeated line | The same name and amount is there more than once | It normally repeats (room, visits, medicines, syringes) and the lines carry no date |
| Total | No stated total fits the lines, also after any tax, discount or payment | The gap is up to ₹2, the document was only partly read, or the bill may list charges twice (a summary and its details) |
| Days | More room or nursing days than the stay allows | The dates are missing or unclear. The first and the last day both count, and a day of moving between ward and ICU may be in both |
| Package | A line says "package" and care from the CGHS definition is billed too | The package is for chemotherapy or a health check, or the item is an implant, medicine or test |

3. **What a package includes** comes from Annexure II of the CGHS rate list ("Definition of CGHS Package Rate"). That definition does not bind a
   private hospital, so the app asks what this hospital's package includes. A surgery line that does not say "package" is never treated as one.
4. **A check that could not be made is reported**, with the reason, so silence is not read as "the bill is right".
5. The questions are in the audit result (`bill_checks`), on web and phone, in the claim pack and in the letter to the hospital that is written
   without AI. That letter is now also written when no line is above the CGHS reference. If the case has a letter from an insurer, a question alone does not
   replace the appeal to the insurer.

## Consequences
- Bills uploaded before this change have no stored total or dates. Repeated lines and packages are still checked; the total has to wait for a new
  upload, and the app says so.
- The total check depends on every line being read. The app tells the person to compare the lines with the paper bill first.
- Labels are read in English for totals, and in English, Hindi and Marathi for dates. Bill lines themselves are still read in English only.
- An AI-drafted letter does not carry these questions.
- A section total such as "Pharmacy Total 5000" is still read as a charge by the line reader and counts in the amount billed. That is older behaviour;
  the total check stays silent for such a bill.

## Checks
- 45 synthetic bills in the repository: no false question. 26 totals fitted; 19 bills state no total. All of them were written by this project, and no
  real bill has been tried.
- The Hindi and Marathi wording is machine-written.
