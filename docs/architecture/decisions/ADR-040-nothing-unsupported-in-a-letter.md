# ADR-040: Nothing unsupported in a letter, and honest AI consent

- **Status:** Accepted (2026-12-20, maintainer approved items A1 to A4 of the 2026-12-19 strategy audit)
- **Date:** 2026-12-20

## Context
The audit of 2026-12-19 found that BillNyay's AI letter could carry invented facts. The Judge scored a letter with a
false policy number, amount, statute and doctor's certificate the same as a clean one. Unverified and repealed law was
given to the model as "verified". When the AI call failed, an invented denial code and clause became the insurer's
"reason". Names also reached Groq unmasked, and the consent text promised "Zero-Retention" without naming Groq.

## Decision
- **A gate, not a score.** `billnyay/agents/letter_gate.py` lists every checkable detail in an AI letter (amounts,
  numbers, dates, periods, laws, court cases, clinicians' opinions, concessions) that none of its sources contains.
  Any such detail blocks approval. If it survives the revisions, the draft is discarded and the standard letter is
  sent instead, with `ai_draft_blocked: true` and a notice.
- **Only verified law** reaches the drafting model. Unverified entries stay in `law_library.json` and are counted.
- **Quote or nothing** for denial facts: a field whose wording is not in the document reads "not specified".
- **The standard letter** asks for reasons and states nothing about the case.
- **Consent** names Groq, the United States and the 90 days. The server reads it from the stored case; without it,
  only local rules read the document.
- **Names** are found by what stands beside them (title, label, "Dear", address block) and then masked everywhere.
- **Insurer letters are not bills.** They add nothing to the case total or the bill lines.
- **Dispute letters are stored** for a record linked to a case (migration 0006), so the claim pack carries them. They
  are deleted with the case. Records without a case now expire after `CASE_TTL_DAYS`.

## Consequences
- The gate cannot see an invention with no checkable detail ("the patient was on a ventilator"), and does not judge
  whether an argument is right. A person must still read the letter.
- How often it blocks a good AI letter is unknown: no live model output has been scored.
- Masking misses a name with no cue beside it. It is not anonymisation.
- Stored file names are replaced by "Document 1 (.pdf)", so old cases keep the names they already have.
- Uploading is slightly less convenient to trace back, and older clients still work (new fields are optional).

## Alternatives
- *Replace the AI letter with templates only.* Safer still, and the fallback already does it. Kept as an option if the
  gate blocks most drafts.
- *Raise the Judge's pass mark.* Rejected: an average can always hide one invented fact.
