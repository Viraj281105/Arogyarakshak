# ADR-050: An operation is compared together with what was billed beside it

- **Status:** Accepted (2026-12-26). The maintainer asked for this step (B5 in `docs/planning/module-depth-plan.md`).

## Context
The CGHS document prices an operation as "an all-inclusive lump sum cost, applicable from the time of admission to the time of discharge". The audit
compared only the operation line with that rate. A bill with the operation at a fair price, and the theatre, the anaesthetist and the medicines on
top, looked fine line by line. The check of ADR-047 helps only when the hospital itself writes "package".

## Decision
1. **When a bill line is matched to an operation in the CGHS list, the audit adds a view** (`packages`, `billnyay/package_view.py`), one for each
   document. It changes no line and no total.
2. **Each other line of that document goes where the CGHS document puts it**, with the document's words beside it:

| Group | Source | Counts in the sum |
|---|---|---|
| Counted in the price: room, ICU, theatre, anaesthesia, surgeon, visits, nursing, medicines, consumables, equipment, paperwork | Annexure II, item 1; Annexure IV, items 3 and 5 | Yes |
| May be counted: tests ("related routine and essential"), ventilator ("as routinely required"), blood, a bed for the attendant | Annexure II, item 1; Annexure IV, item 5 | No |
| Billed on top: implants, and what the name of the operation leaves out ("excluding the cost of mesh and tacker") | Annexure II, item 4; the row's name | No |
| Personal items | Annexure IV, items 2 and 4 | No |
| Not named | none | No |

3. **The operation and the counted lines are compared with the package rate** of the person's hospital and ward (ADR-044). With several operations the
   highest rate and 75% of each other one are used. That is the most the document allows; in one session it pays 50% and 25%.
4. **There is no comparison**, and the view says why, when the stay is longer than the package covers, the operation line needs a count, or the bill
   may list charges twice.
5. **The letter to the hospital asks one question** when the sum is above the rate: what does your price for the operation include? It is left out when
   the bill calls its price a package, because that question is already there.
6. The screens, the letter and the claim pack say that the rate does not bind a private hospital. The screens and the claim pack also say that the
   view fits only a stay for this operation.

## Rules of this project, not of the document
- **Which rows are operations a person is admitted for** (677 of 1,998): the surgical groups, from ₹15,000 in the Tier I list, without biopsies, dialysis,
  add-ons and care such as a temporary pacemaker. Below that are mostly plasters, dressings, taps and tubes, which are also done in a stay for
  something else. For such a stay the document has no package. So a small operation, such as a circumcision, gets no view.
- **How long a package lasts.** The document says 12 days for super-specialities, 7 for other major surgery, 3 for laparoscopic surgery, angioplasty
  and normal delivery, but does not label the rows. Heart, kidney and nerve surgery, joint replacement and transplants get 12. In doubt the shorter
  one is used, so a long stay is not compared.
- **The words that recognise a line.** A Hindi or Marathi line with an unknown word is "not named".

## Consequences
- The app cannot tell whether the person was admitted for the operation. It says so instead of guessing.
- Lines on a separate document, such as a pharmacy bill, are not added.
- An operation the list cannot match has no view until the person picks its row.
- The words from the document are shown in English in every language.
- An AI-drafted letter does not carry the question.

## Checks
- Invented bills only; no real bill has been tried. A person who knows hospital billing should check the word lists and the three rules above.
- The Hindi and Marathi wording is machine-written.
