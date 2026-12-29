# ADR-069: Only confirmed values on the cashless sheet, each file read back, and what follows the request

- **Status:** Accepted (2026-12-29). Plan items P2, P4 and P7.
- **Date:** 2026-12-29
- **Builds on:** ADR-011 (readiness), ADR-018 (services), ADR-041 (claim record), ADR-046 (refused cashless requests)

## Context
DaaviSetu filled empty fields by itself from the uploaded documents and the bill total. The person could sign a sheet with a value
they never saw. The finished PDF was not checked: letters the font lacks came out blank, and nothing said so. When the insurer
asked a question or refused, the app had no next step.

## Decision
1. **A proposal is not a value.** `GET /cases/{id}/claim/progress` lists for each field what the case holds and where it came from.
   A value reaches the sheet only when the person sends it: typed, or accepted with "Yes, use this".
2. **The server refuses the rest.** `POST /cases/{id}/claim` answers 422 and names `unconfirmed_fields` and `missing_fields`.
   Diagnosis, treatment and cost can be left for the hospital on purpose; the box then says so.
3. **Older sheets are not printed.** They may hold values nobody confirmed. A confirmed row has the status `confirmed`; for any
   other row the downloads answer 409 and ask the person to check the values again. No table changed.
4. **Every file is read back.** `sheet_readback.py` finds each box by its ruled lines, compares the text, and checks that it lies inside the box.
   Joined Hindi and Marathi letters cannot be read from the drawing, so the stored words are compared, and the drawn glyphs
   are counted and measured against the same words shaped again. If one value fails there is no file, and the answer names the field, not the value.
5. **A filled insurer template follows the same rule:** a wrong, cut off or unprintable value means no file. A template that has no box for
   a value is still returned, and the header names that value.
6. **Questions.** Fixed words suggest what the question is about; the person can change it. The draft holds only confirmed details, a list of
   papers to attach, and a request for the treating doctor's signed note where a doctor must answer. It states nothing medical.
   The question and the draft are not stored or logged.
7. **Refusals.** `POST /cases/{id}/claim/refused` writes the confirmed details into the claim record as `CASHLESS_REFUSED`, where BimaNyay already
   reads them. BimaNyay did not change. If the case holds another kind of rejection, the answer is 409 and nothing is overwritten.

## Alternatives
- **Fill the boxes and ask for one yes at the end.** People accept a full form without reading it.
- **Compare a picture of the page (OCR).** Slower, and OCR errors would block correct sheets.
- **A language model for the reply.** It could add a medical reason nobody gave.

## Consequences
- **The phone app must change before its next release.** It has no box for diagnosis or cost and relied on the automatic filling, so its request
  is refused until it has a confirm step. *Done on 29 December 2026; a phone with an older version still gets the refusal, so server and app go out together.*
- The server cannot see a click. It treats a value that is sent as confirmed; each app must ask.
- `FactSource` has no value for "read from a document, then confirmed", so such values are kept as `typed`.
- The sheet is still not an official form. The official one is plan item P1.
- The check covers the file, not a printer, and was tested on invented values only.
