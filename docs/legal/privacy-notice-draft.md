# Privacy notice: DRAFT for a lawyer, not for publication

**This is not legal advice and is not approved.** It states what the software does today so a
lawyer can say what must change. Text in [square brackets] is unknown. Nothing here may be shown
to users until a lawyer has rewritten and approved it, in English, Hindi and Marathi.

## Who is responsible
[Name of the person or organisation responsible, address, and a contact for questions and
complaints. Not decided; see the lawyer question list in `docs/validation/human-validation-plan.md`.]

## What you give us
Photos, scans or files of hospital bills, insurer letters, prescriptions and similar papers, and
details you type (such as a policy age or a claimed amount). You also give an email address and
a password to make an account.

## What we do with it
- The file you upload is read in memory and is not kept.
- We keep what was read from it: names of items, amounts, dates, medicines, short redacted
  excerpts, the checks that were run, and the letters and forms we generate for you.
- To read documents we may send the document text, with names, phone numbers, email addresses and
  recognised record numbers masked, to an outside language-model service (Groq) [country,
  contract and terms: for the lawyer]. Masking works by patterns and does miss some details: in our
  own test on invented papers, about three in ten were still readable. Do not rely on it to hide who you are.
- Compared prices and rules come from public reference data; nothing about you is sent to build them.
- No advertising, no analytics about your documents, and we do not sell data.

## How long we keep it
A case and everything derived from it is deleted [90] days after it was last used, or sooner when
you delete it. You can delete a case or your whole account yourself. Backups of the database are
kept for up to [7] days longer, so a deleted case can still exist in a backup until it expires.

## Cookies
One cookie keeps you signed in. One remembers your language. Neither is used for tracking.

## Who can see it
You. The maintainers can reach the database but are not meant to read cases and have no routine
reason to. A clinician or hospital desk sees only what you assign to them [confirm].

## Your choices
Delete a case, delete your account, choose a language. [Rights to access and correct, and how to
ask: for the lawyer.]

## What this tool is not
It does not give legal, medical or insurance advice. Letters it drafts are drafts for you to check.

## If something goes wrong
[What we tell you and when, and who we tell, if your data is exposed: for the lawyer.]
