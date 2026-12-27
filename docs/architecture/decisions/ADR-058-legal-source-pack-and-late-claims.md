# ADR-058: A source pack for the legal rules, and the 2024 rule on late claims

- **Status:** Accepted (2026-12-27). Not reviewed by an insurance lawyer (plan item I9).

## Context
Plan item I1 asked for the official text behind every BimaNyay rule. Reading them again showed two faults:

- Letters about a late claim quoted IRDA/NL/CIR/MISC/149/06/2017 as current. IRDAI replaced it, and the 2011 guidance it points to, on 5 September 2024 (IRDAI/PP&GR/CIR/MISC/117/9/2024, Chapter IX, items 7 and 18).
  That same circular says: "No claim shall be rejected or closed for want of documents or for delayed intimation of claim." The app did not know this and told people it had no ground.
- The 15 days for Bima Bharosa had no source at all. IRDAI's own page gives the insurer two weeks and names no period for IRDAI.

## Decision
1. **`data/legal_sources/README.md` has one row per rule and deadline**: file, link, clause, page. The files themselves are git-ignored, like the public Hindi and Marathi documents; `sha256.txt` proves which copy was read.
   A test fails if a rule has no row, or a deadline names no outside source.
2. **New dated rule from 5 September 2024** for late claims and missing papers. It gives a ground only when:
   - the letter is from that day or later (unknown date: the app asks for it, as in ADR-042), and
   - nothing was paid. The text says "rejected or closed", so a part deduction only gets a question.
3. **The old circular is kept for older letters only**, and only as a question, as before.
4. **The Bima Bharosa step is 14 days** and is described as the insurer's time to answer.

## Consequences
- More people get a ground. The answer still asks whether the letter gives another reason, because this rule answers only these two.
- A person must still report a claim as early as possible and send the papers only they have; the rule does not say what happens if they never do. A lawyer should look at this (review sheet, rows 7 and 25).
- The circular names no starting day; its own date is used.
- IRDAI's current list of circulars could not be opened, so a later change cannot be ruled out.

## Alternatives rejected
- **Commit the PDFs:** about 20 MB in a public repository, and the links are stable enough with a hash.
- **Use the rule for part deductions too:** the text does not say that.
