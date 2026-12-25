# ADR-048: Bill lines by kind of charge, and section totals

- **Status:** Accepted (2026-12-25). The maintainer asked for this step (bill line categories, Kadi, in `PROJECT_CONTEXT.md`).

## Context
A long hospital bill does not show where the money went. The audit listed every line and compared some with a CGHS rate, but could not say "half of
this is medicines". Separately, a section total such as "Lab Total 1500" was read as one more charge, so the amount billed was too high (ADR-047).

## Decision
1. **Nine groups:** room, nursing and food; doctor visits; operations and treatment; tests and scans; medicines; supplies and equipment; implants;
   registration, records and ambulance; and "not sorted". They are this project's own, not an official grouping.
2. **How a line gets its group.** If the line is matched to a row of the CGHS list and that row's speciality settles it ("ENT Investigation" is a
   test), that is used (`billnyay/line_kinds.py`). Otherwise the words on the line decide (`kadi/line_categories.py`). A line that no word settles is
   "not sorted"; it is never put into the nearest group.
3. **The group changes nothing else.** No rate, comparison, question or letter depends on it. It is worked out when the audit is made and not stored,
   so bills uploaded earlier have it too.
4. **Where it is shown:** `by_kind` and the `kind` of each line in the audit result, on web and phone, and in the claim pack. The screens say that a
   line can be in the wrong group, and each line shows its group so that a mistake can be seen.
5. **A section total is left out of the charges** when its name says so ("Lab Total", "Total Pharmacy Charges", "Carried forward") **and** its amount
   equals the lines right above it, within ₹1. One that does not fit is kept, because the lines it sums up may be missing from the bill or may not
   have been read. The total check of ADR-047 then answers "unclear".

## Consequences
- Bills uploaded before this change keep their section totals as charges until they are added again.
- If a real charge is named like a section total and happens to equal the line or lines above it, it is left out by mistake.
- Groups are read from English words only. Hindi and Marathi item names are the rest of B3.
- The person cannot move a line to another group.

## Checks
- **CGHS list, 1,986 rows whose speciality gives an expected group, words alone:** the first version agreed on 1,162 (58.5%), was wrong on 129 (6.5%) and
  left 695 (35.0%) unsorted. After correcting mistakes seen there: 1,334 (67.2%), 94 (4.7%) and 558 (28.1%). The second figure was tuned on this
  list, so it is not a test on unseen names. Both describe official procedure names, not the wording of hospital bills.
- With the speciality used, 10 of the 1,998 rows are left unsorted.
- 45 synthetic bills in the repository: no section total was left in the charges, and the bill checks gave no false question.
- No real bill has been tried. The Hindi and Marathi wording is machine-written.
