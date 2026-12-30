# ADR-078: Read a medicine strip or a printed prescription from a photo, and compare only what the person confirmed

- **Status:** Accepted (2026-12-30). Plan item M4, issue 24.
- **Date:** 2026-12-30
- **Builds on:** ADR-059 (nothing unconfirmed is used), ADR-067 (exact matching, whole bill), ADR-072 (price list), ADR-077 (papers of a case)

## Context
To check a price, a person had to type the ingredient, its strength and the form from small print. A photo saves that typing. But a wrong or
half-read name gives the price of another medicine. Pull request 145 had a reader that made medicines out of lines it did not understand, so
none of its code is used.

## Decision
1. **The person says what the photo shows:** a pack, or a printed prescription. A prescription goes to the reader of ADR-077.
2. **Rules, not a model** (`kadi.medicine_pack`). The name is the ingredient, not the brand, because the price list goes by ingredient. Where a
   pack says "equivalent to", the strength belongs to the ingredient after it. Preservatives and buffers are no part of the name.
3. **Half a combination is never named.** If one ingredient or its amount is not read, no name is given and the line is shown as printed. The same
   holds when the title names more ingredients than were read, or the text is longer than a pack's.
4. **Two packs in one photo give nothing.** Two readings of a strength or price are both offered, and none is chosen.
5. **The printed price (MRP) is only proposed as the amount paid,** and the screen says that it is the most the pack may cost.
6. **"Plain" is never assumed.** If the pack does not state the release form, the bill check asks for it.
7. **Name, strength and amount each get their own tick** beside the words of the photo. A value the person types or picks needs no tick. The
   comparison stays closed until all are settled. The rules are the same on web and phone (twin files).
8. **One route,** `POST /api/v1/dawacheck/medicines/read`, for signed-in people. It stores nothing and logs only the kind of photo and counts.

## Alternatives
- **Merge pull request 145.** It invents medicines, and holds an archive and debug files.
- **Ask a language model or a paid image service.** It can "correct" a medicine, and the photo would leave our server.
- **One tick for the whole line.** A wrong strength is easily missed beside a right name.
- **Look the brand up.** We know 11 brands (M2). The composition is printed on every pack.

## Consequences
- **The pass mark was not met on either unseen set.** Enough was read (77% to 86%; needed 80% typed, 65% drawn), but 3 to 5 of 22 packs got a wrong name or
  strength, where none (typed) or one (drawn) was allowed. The faults are fixed; the present reader has no unseen score. See `docs/evaluation/medicine-packs.md`. This is why every value waits for a tick.
- No photo of a real strip was read. Shiny foil, curved bottles and print cut by a tear are harder than our drawn pictures.
- If a photo ends between two ingredients and nothing else on it names the second, the reader cannot know. Only the person can see it.
- A salt name such as "Metformin Hydrochloride" is read correctly but not found in the price list, which has "Metformin" (open since ADR-072). Solved the same day by ADR-079.
- Handwriting is not read. Hindi and Marathi texts are unreviewed.
- The phone's old button "Scan strip" is gone: it opened the prescription scanner.
