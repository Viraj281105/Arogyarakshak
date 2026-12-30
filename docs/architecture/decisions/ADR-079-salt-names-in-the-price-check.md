# ADR-079: A salt in a medicine's name is read past only in a known pair

- **Status:** Accepted (2026-12-30)
- **Date:** 2026-12-30
- **Builds on:** ADR-067 (exact matching), ADR-072 (price list), ADR-078 (medicines from a photo)

## Context
Strips print "Metformin Hydrochloride" or "Amlodipine Besylate". The price list says "Metformin" and "Amlodipine", so the check refused these
names. Dropping every salt word would be wrong: "vitamin D3 calcium" is two ingredients, and a salt can change the dose or the medicine.

The orders of NPPA say nothing about salts. The price control list is the National List of Essential Medicines 2022, and its report does
([PDF](https://www.cdsco.gov.in/opencms/resources/UploadCDSCOWeb/2018/UploadPublic_NoticesFiles/reportnlem2022.pdf), read 30 December 2026, SHA-256
`806d2ed8b43f28214cc74d8a193a102eb603013fce08564704f069305cd15705`):
- Page 27 of the file: a medicine is listed by its active part, without the salt, and then all its salts are included in that form and strength.
  Its example is diclofenac sodium and potassium. Where a salt differs in effect, the list names it, as in betamethasone valerate.
- Page 28: isomers (S-amlodipine) and prodrugs are other medicines and are not included.
- Page 58: "Modified Release" in the list stands for controlled, sustained, prolonged and extended release tablets and capsules.

## Decision
1. **Pairs, not words.** `dawacheck/salt_names.py` holds which salts belong to which listed medicine. Any other word after a name still stops the match.
2. **The salt must stand right after the medicine.** After "+", a comma, "and" or a strength it is read as an ingredient.
3. **Still refused:** esters and prodrugs (cefuroxime axetil, clindamycin phosphate, hydrocortisone acetate), isomers, and salts we do not know.
   Metoprolol succinate too: it is always a slow-release tablet, and its strength is often printed as the weight of the salt (47.5 mg for 50 mg).
4. **No conversion.** The printed strength is compared as it stands. "Amlodipine besylate 6.94 mg" is refused, not turned into 5 mg.
   "Amlodipine besylate equivalent to amlodipine 5 mg" is 5 mg, because it has one amount.
5. **Nothing is read past in silence.** The answer names the salt and says which of two printed amounts to use (`salt_in_name`, web and phone).
6. **A salt word is never corrected into a medicine** ("hydrochloride" sounds like "hydrochlorothiazide"), and "losartan potassium" no longer
   shows potassium chloride as a near row.
7. **A row that says "modified release" also fits SR, ER, PR and CR** (11 rows, such as metformin 1000 mg). ADR-067 kept these words apart until an official
   source joined them. Only "modified release" stands for the others: a row that says SR does not fit ER. Delayed release and enteric coating are not on that page and stay apart.

## Alternatives
- **Drop all salt words.** Short, and wrong for supplements, esters and slow-release salts.
- **Ask the person each time.** Most people cannot say whether a salt matters, and the national list already answers it.
- **Convert salt weights to the medicine's weight.** That needs a factor for every salt, and a wrong one gives a wrong price.

## Consequences
- 122 listed medicines have at least one salt or hydrate. For every pair and strength in the list the answer is the same as without the salt, and a test holds this.
- **The pairs are the team's own, from general pharmacy knowledge. No pharmacist has checked them.**
- Someone who types the salt's weight as the strength could match another strength by chance. We know of no such case among the pairs. The note tells them which amount to use.
- Not tried on a real strip. "Elemental iron" and similar stay refused. Hindi and Marathi wording is unreviewed.
- A medicine that has no ceiling, such as losartan, is still not found. Its salt does not change that.
