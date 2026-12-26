# ADR-055: A case keeps its letter to the hospital and its appeal to the insurer

- **Status:** Accepted (2026-12-26). The maintainer asked for it after ADR-054.

## Context
`billnyay_appeals` had room for one letter per case. BillNyay writes two: the appeal to the insurer, and the letter with questions for the hospital. The second replaced
the first, and the claim pack then showed the letter to the hospital as "Appeal draft", written by AI. It is neither. ADR-054 made the letter to
the hospital the main result of an audit, so this would happen often.

## Decision
1. **One row for each case and kind** (`kind`, unique with `case_id`). Writing a letter again replaces only the letter of the same kind.
2. **`GET .../appeal/pdf` and `.../appeal/verify` take an optional `letter_kind`.** Without it they serve the letter written last, as before, so an installed phone app
   keeps working. `pdf_download_url` names the kind.
3. **Migration `0008_two_billnyay_letters` reads the kind of a stored letter from its first line.** Fixed code writes the letter to the hospital, so its subject is
   one of six known lines. A downgrade keeps the letter written last.
4. **The claim pack has a section for each letter.** The letter to the hospital is `07_letter_to_hospital.txt`, marked as read from the bill, typed in and computed
   by rules, not as drafted by AI. The case timeline and the reports page name both.
5. **Only the letter to the hospital goes out of date with the audit.** The appeal is written from the documents. Both apps use one shared reducer
   (`packages/api-client/src/billLetters.ts`).
6. A doctor's statement that is added or withdrawn changes the annex of both PDFs, as it did for one.

## Consequences
- A letter to the hospital that has gone out of date leaves the screen, but stays stored until it is written again. The claim pack says so in the file.
- `created_at` is now the time the stored text was written. The timeline shows that time.

## Alternatives rejected
- **A second table.** The two letters are stored, signed, checked and deleted in the same way.
- **Deleting the stored letter when the audit changes.** A person may already have sent it and need the copy.
