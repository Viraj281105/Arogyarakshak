# ADR-043: Compare bills with the full CGHS list, and let the person settle what a line means

- **Status:** Accepted (2026-12-22). The maintainer asked for this step (B1 and part of B3 in `docs/planning/module-depth-plan.md`, issue 13).
- **No clinician has reviewed the matching words.**

## Context
BillNyay compared bill lines with 48 hand-picked CGHS names, so most lines were not compared. The government's list has 1,998 rows for Tier I.
With so many rows a careless match gives a confident wrong rate, which is worse than none. Many bill lines ("MRI Brain", "Consultation") do not
say which row they mean.

## Decision
1. `scripts/import_cghs_rates.py` reads the PDF by its printed grid into `cghs_full_tier1.json`. Each row keeps its code and page.
2. The 48 hand-picked names are tried first and behave as before. Then `billnyay/full_list.py` looks at the full list.
3. **A rate is set without asking only when every word that matters fits exactly one row.** A piece of an official name, a word that is also a
   medicine, or an unknown word is never enough.
4. When a few rows may fit, the app shows them and compares nothing until the person picks one, says none fits, or leaves it. When more than
   eight fit equally well it offers none.
5. The answer is one code in the bill line's own `meta` (`cghs_choice`), so it is deleted with the case. Only a row offered for that line is
   accepted, and it is checked again on every audit. The audit, the letter and the claim pack all use it, and each names the row and code.

## Consequences
- More lines get a rate, and the person can see and check which row was used.
- A person can pick a wrong row. The claim pack says the person chose it.
- Rows priced per visit, day or eye still need a number. See the addition below.
- A letter drafted before a choice stays in the claim pack until it is drafted again. The screens say it is out of date.
- Only accredited (NABH) hospitals in Tier I cities were covered at first; ADR-044 adds the others. Rates still do not cap what a private hospital may charge a private patient.
- Results: `docs/evaluation/cghs-full-list.md`.

## Addition, 2026-12-22: how many visits, days or eyes
Many rates are for one visit, day or eye, and many bill lines do not say how many they cover, so those lines were never compared.

1. The app asks only when the rate needs a number **and the bill line states none**. A number printed on the bill always wins.
2. The answer is saved in the line's `meta` as `line_count`, together with its unit. If the person later picks a row with another unit it is
   ignored, so visits are never read as days.
3. Whole numbers only, up to 999, and lower where more is impossible: 2 eyes, 2 arches, 4 quadrants, 32 teeth.
4. The explanation, the claim pack and the built-in letter say that the number came from the person and is not on the bill.

A person can still give a wrong number, and one that is too low makes a fair charge look high. That is why the hospital's letter says where the
number came from.
