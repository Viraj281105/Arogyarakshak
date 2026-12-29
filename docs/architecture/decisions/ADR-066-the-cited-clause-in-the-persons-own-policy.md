# ADR-066: Find the cited clause in the person's own policy, and quote it exactly

- **Status:** Accepted (2026-12-29). Plan item I5.
- **Date:** 2026-12-29
- **Builds on:** ADR-038 and ADR-063 (reading the letter), ADR-059 (the clause named in the letter), ADR-018 (where code lives)

## Context
A rejection letter names a clause, often with a title: "Clause 7.1 (Disclosure of Information)". The person cannot tell whether that
clause is in their policy, or says what the insurer claims. A policy runs to many pages, repeats its numbers in a table of contents and
in cross references, and often starts numbering again in each section. A wrong clause in a letter to the insurer is worse than none.

## Decision
1. **Rules, not a model.** `kadi.policy_document` takes pages of text and the insurer's reference. It finds headings and list items, and
   leaves out contents pages, running headers and footers, and lines that only mention a clause.
2. **Every returned text is a slice of the uploaded text.** The finder checks this again before it answers, and drops what fails. A
   property test tries it on random documents. A clause over a page break is given as one passage for each page.
3. **Four answers.** `found`; `several` (the number stands in more than one place); `mismatch` (the number and the title or code lead
   to different clauses, and all are shown); `not_found`, with a reason and the pages that mention the clause. Nothing is picked for the person.
4. **Doubt is said.** `end_unsure` when the end of the clause is not clear, `cut_short` after 6,000 characters, `partly_read` when pages
   were not read. A page whose two columns were mixed is not quoted.
5. **One route,** `POST /api/v1/bimanyay/policy-clause/find`, with the letter reader's upload checks. It needs a signed-in person, takes no
   case, stores nothing, and logs only the outcome and counts.
6. **The parser also returns `page_texts`,** the text of each PDF page. This is an added key; the other keys are unchanged.
7. **On the web, an optional panel** shows the insurer's words beside the policy's. The person ticks that they compared them, and only then can
   the text go into the clause field. That field takes 300 characters: a longer clause gives whole sentences marked "[...]", or its heading.
   The insurer's reference stays in front, so the letter never presents the policy's words as the insurer's.
8. **No rule of BimaNyay changed.** The rules read codes such as Excl01 in the clause field, so words that name the code of another
   exclusion are left out of it.

## Alternatives
- **Ask a language model for the clause.** It can reword or invent one, and the policy would leave our server.
- **Similarity search.** It always returns something, also when the clause is not there.
- **Choose the likeliest of several places.** The letter often does not say enough. The person or the insurer has to say.

## Consequences
- Once used, the chosen words are saved with an open case like the rest of the clause field. The panel says so. The policy is not saved.
- Weak spots: columns whose lines are offset, tables with the title before the number, unusual numbering. Of a scanned policy only the first
  pages are read by OCR (the existing limit of 6), and OCR errors are quoted as they were read.
- Only invented policies were tried. There is no accuracy figure for real ones.
- The Hindi and Marathi words for clauses, and the panel's Hindi and Marathi text, are unreviewed.
- The phone has the panel since 29 December 2026 (`PolicyClauseCheck.tsx`), with a file or one photo. No panel has a box for pasted text; the route takes it.
