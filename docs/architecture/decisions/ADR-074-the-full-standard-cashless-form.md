# ADR-074: The full standard cashless form, on our own paper

- **Status:** Proposed (2026-12-29). Plan item P1.
- **Date:** 2026-12-29
- **Builds on:** ADR-069 (only confirmed values, each file read back)

## Context
The information sheet has six boxes. The form a hospital desk uses, "Request for Cashless Hospitalisation, Part C (Revised)", has 92.
A family cannot see from our sheet what is still missing, or which boxes are theirs.

## Decision
1. **The fields are data.** `daavisetu.standard_form` holds all 92 fields with their printed words, order, page and boxes, copied by hand
   from IRDA/HLT/REG/CIR/86/05/2019 of 27 May 2019, pages 3 to 8. `tests/test_standard_form.py` holds the same list a second time.
2. **Our own paper.** The PDF has the form's fields, words and order in our layout, and says on every page that it is not an IRDAI or insurer form.
3. **The family fills only its own boxes.** An answer to a box of the doctor, the hospital or a declaration is refused with 422, whoever
   sends it. A diagnosis or cost on the information sheet is not copied into the doctor's boxes.
4. **Three values come from the confirmed sheet:** patient, policy number and hospital, so the two papers cannot differ.
5. **An unanswered box stays empty.** Nothing becomes "No", 0 or a date. One value is proposed, the insurer confirmed for the case, and it waits for a yes.
6. **No signature on this paper.** The declarations are not reprinted; the PDF asks the person to read and sign the hospital's own form.
7. **Every field is read back**, the empty ones too: a box that should be empty and is not stops the file.
8. **Answers are not stored or logged.** They exist for the one request. No table changed.
9. The six labels of the information sheet now use the words of the standard form.

## Alternatives
- **Print onto the circular's own pages.** They are a scan, and the result would look official.
- **Store the answers.** Phone numbers, address and occupation are not needed for anything else.

## Consequences
- We have not found a statement that the 2019 version is still in force. The PDF, the screen and the API say so.
- "Who fills this" is our division: the form names nobody for its first part, and says "Treating Doctor/Hospital" without dividing them.
- The answers are lost when the page is closed.
- The printed form is in English, as the official one is. The help on the screen is in three languages; Hindi and Marathi are not reviewed.
- No hospital desk has seen it.
