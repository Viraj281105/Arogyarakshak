# ADR-065: Masking names, numbers and home addresses that have no usual label

- **Status:** Accepted (2026-12-28). Plan item K5.
- **Date:** 2026-12-28
- **Builds on:** ADR-003 (what is stored), ADR-027 (the privacy package), ADR-038 (the optional model pass)

## Context
Masking knew labels and a few digit shapes. On 36 unseen invented documents it missed 70% of the personal details, and in the older letters four in ten policy and claim numbers passed although they had a label.

## Decision
1. **Names by three signs:** a cue or title (as before), a common Indian name inside a run of name-like words, and the place on the page (above a job title, after "Prepared by", under "Regards,", after "his wife").
2. **Organisations stay readable.** A run that belongs to a hospital, company, road or scheme name is not masked, also when it holds the patient's surname.
3. **Numbers by label or shape.** A label is a word from a list of papers and records. "Any word before no." was tried and hid counts ("Platelet no."). Dates, amounts, strengths and public references (IRDAI, UIN, GST, `DEN-` codes) are never taken.
4. **Home addresses, not office addresses.** An address is masked when it is labelled, stands under a person's name, or names a home (flat, house number, village).
5. **What the modules read must stay,** also at the cost of a missed name: a relation or a post before a gap or comma counts only with a common name or an initial after it ("Father   Diabetic" is no name). Misses and losses are both counted.
6. **The word lists are general knowledge,** in `name_words.py`, not taken from any test document.

## Alternatives
- **Mask every capitalised word.** Medicines, tests and hospitals would go too.
- **A name-finding model on our server.** Likely better on uncommon names. It needs a download, memory and its own test; left for a later decision.
- **Ask the language model to find the names.** It would need the unmasked text.

## Consequences
- Scored once: missed 29.2% (before 69.6%, limit 5%), lost 0.3% (limit 2%). **The limit is not met.** General causes were fixed afterwards; there is no unseen score for the rules as they are now.
- Nothing may say that names or numbers are "never sent" to the language model. Masking lowers what is sent.
- The rules are in four files of `kadi/privacy`: `names.py`, `name_runs.py`, `record_numbers.py`, `addresses.py`. Each is timed on long odd text.
- The Hindi and Marathi word lists are unreviewed. Never tried on a real document.
