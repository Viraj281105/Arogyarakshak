# ADR-067: Matching a medicine by separate facts, and checking a whole bill

- **Status:** Accepted (2026-12-29). Plan items M3 and M5.
- **Date:** 2026-12-29
- **Builds on:** ADR-012 (price basis), ADR-032 (dated prices, never scaled), ADR-011 (trust gate), ADR-018 (layers)

## Context
The old matcher compared one string. "Glycomet GP 500", a combination, was priced as plain metformin. Slow-release tablets were kept out by a list of words. Only one medicine could be checked at a time. The list has 11 rows now and will have about 1,000 (plan item M1), with many strengths and forms of one medicine.

## Decision
1. **Four facts must agree:** the set of ingredients, the strength of each, the dosage form and the release form. Combinations match in any order. If one fact differs there is no price: the answer says which, and lists the rows that exist.
2. **A missing fact is asked for.** The bill check asks for every one. The single check may take the form, release, unit or spelling from the list when exactly one row fits, and then says so (`assumption_note`).
3. **An unknown word stops the match.** "GP", "Forte" or "Plus" may mean another product.
4. **Release forms are kept apart** (SR, ER with XR and XL, MR, CR, PR, DR, EC, DT, ODT). No source saved here says the list treats any two as one.
5. **The unit is explicit.** A quantity is compared only when it converts to the ceiling's unit: strips with a stated size, bottles with ml, tubes with grams, inhalers with doses. A ceiling that depends on the pack size is not compared.
6. **Money is exact.** Decimal rupees. The allowed amount (ceiling, units, plus 5% for tax) is rounded up to a paisa for the whole line. `total_above` is the sum of the lines shown; a cheap line never offsets a dear one. The count of lines not compared stands beside it.
7. **One engine.** Both checks and the case page use `matching.py`. `POST /api/v1/dawacheck/check-bill` stores nothing. Case medicines arrive as `bill_line`, only when their reading is settled, and the person confirms the lines.

## Alternatives
- **Take the nearest strength or the only form for a bill too.** A wrong price inside a total is harder to notice than one asked question.
- **Treat SR, ER, MR, CR and PR as one group.** Plausible, but it needs an official source.
- **Ignore unknown words.** That is how the wrong medicine was priced.

## Consequences
- More lines are asked about or refused than before. Salt names ("hydrochloride"; known pairs are read since ADR-079, which also lets a "modified release" row fit SR, ER, PR and CR) and brands outside the list are refused.
- An older learned mapping is used only for a name the list does not know, so it cannot bring back a refused product.
- `table_from_records` loads rows with name, strength, form, unit and price. Rows it cannot read in full are kept, listed by `unread_rows`, and never compared.
- The DawaCheck mapping set scores as before (accuracy 0.9423, F1 0.9434, ceiling 1.0). It is synthetic. Tests of the new shapes use invented rows. Nothing was tried on a real bill.
- The Hindi and Marathi text is unreviewed. No complaint address is shown, because none with a source is saved here.
