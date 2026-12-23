# ADR-044: Use the CGHS rate for the hospital's city, accreditation and ward

- **Status:** Accepted (2026-12-23). The maintainer asked for this step (B2 in `docs/planning/module-depth-plan.md`).

## Context
The government prints a different CGHS rate for each of three city groups (tiers) and three hospital types. BillNyay always used one of them:
an accredited (NABH) hospital in one of the eight biggest cities. That is the wrong rate for most hospitals. In the smallest places the right
rate is 20% lower, so real gaps were understated; for a super-speciality hospital it can be 15% higher, so a gap could be overstated.

## Decision
1. **Rates are looked up, not calculated.** `scripts/import_cghs_rates.py` also writes `cghs_other_cities.json`: the printed rates and pages for
   Tier II and Tier III, and the cities the document names.
2. **The app asks three questions**: city, type of hospital and ward. "I don't know" is always an answer.
3. **What is not known is assumed and said to be assumed**: a Tier I city, an NABH hospital, a semi-private ward. With no answers every rate is
   the one used before.
4. **Another place** counts as Tier III. In the North-East, Jammu & Kashmir and Ladakh it counts as Tier II, as the document says (page 2).
5. **Ward: 5% is added for a private ward, and nothing is taken off for a general ward.** The document takes 5% off for a general ward, but not
   for day care or minor procedures, and it does not say which rows those are. Taking 5% off the wrong row would invent an overcharge. Tests,
   radiotherapy, ICU, consultations, blood and implants are the same in every ward.
6. Room rent and ICU have one figure in the document, so it is used everywhere.
7. The answers are facts in the shared claim record (ADR-041): `hospital_city`, `hospital_accreditation`, `ward_type`. There is no new table or
   route, and they are deleted with the case.
8. The screens, the explanation, the built-in letter and the claim pack name the city group, hospital type and ward used. The version label
   follows them, for example `CGHS-2025-10-13-NON-NABH-TIER2`.

## Consequences
- A person can give a wrong answer. The letter lists the three details and asks the hospital to correct them.
- For a general ward the reference can be up to 5% too high, so a small gap may be missed. The screen says so.
- City names stay in English letters, as in the document. Nine cities also show the name used today, such as Allahabad (Prayagraj).
- The app cannot check whether a suburb belongs to a listed city. It tells the person that a suburb or a joined town counts as that city.
- A letter drafted before an answer is out of date; the screens say so.
- CGHS rates still do not cap what a private hospital may charge a private patient.

## Checks
- All three lists have the same 1,998 codes in the same order. Every Tier II and III rate is the Tier I rate less 10% or 20%, or the same.
- Rows on four pages chosen at random were compared by eye with the page image: no differences.
