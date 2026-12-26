# Human validation plan (Phase 4)

**Status, 2026-12-09:** prepared, not started. Nobody outside the engineering team has reviewed any
Hindi or Marathi text, clinical message, legal wording or accuracy figure in this project. Every
accuracy number in `docs/evaluation/` comes from synthetic data written by the team.

Until a row below is signed off, the product keeps its current wording: machine translated,
unreviewed, not legal or medical advice, not tested on real documents.

| Who | What they review | Materials | Ready? | Signed off |
|---|---|---|---|---|
| Native Hindi speaker x2, native Marathi speaker x2 | Every sentence the apps show | Review sheet (below), terminology worksheet | Yes | No |
| Billing-desk or claims practitioner | Whether the flow matches real bills, denials and desks | Demo scenarios A to E (`docs/JUDGE_DEMO.md`) | Yes | No |
| Licensed clinician | Medicine messages, safety rules, "needs a doctor" wording | Safety rules and clinical review (`docs/architecture/clinical-review.md`, ADR-011) | Partly | No |
| Lawyer, with data-protection experience | Consent, retention, appeal letters, disclaimers | Question list (below) | Yes | No |
| People with their own documents | Accuracy on real documents | Study protocol (below) | Needs your decisions | No |
| Someone outside the team | Accuracy on documents the team never saw | Test set protocol (below) | Needs your decisions | No |

## 1. Native-speaker review

Generate the sheet from the real dictionaries so it cannot drift from the app:

```powershell
node --import tsx scripts/export-translation-review.mjs
```

It writes `docs/validation/translation-review-sheet.csv` (not committed): 2,743 rows, about 237,000
characters of Hindi and Marathi, with blank columns for "ok", correction and notes. A reviewer
reading steadily needs several days per language, so split it by `area` (web 1,930 rows, mobile
289, the rest older module copy). The sheet does not include the generated appeal letters; render
those with `python scripts/terminology_audit.py` and review them together with the lawyer.

Also give reviewers `docs/evaluation/terminology-audit.md`: it lists 18 concepts that are written
with more than one word within one language and asks them to pick one. Their choices go into
`data/terminology/glossary.json`, then the dictionaries are corrected and the sheet regenerated.

The words used to read Hindi and Marathi bills (ADR-049) have their own sheet, about 200 rows. A wrong one can put a bill line beside the wrong rate, so
ask for these first:

```powershell
$env:PYTHONPATH='packages/kadi'; python scripts/export_bill_words_review.py
```

It writes `docs/validation/bill-words-review-sheet.csv` (not committed). Ask whether each wording means the English beside it on a hospital bill, whether it can
mean something else, and which common wordings are missing.

Ask each reviewer to check meaning, tone toward a worried patient, and whether a hospital or
insurer clerk would understand the term. Two reviewers per language, working separately; keep the
rows where they disagree for a third opinion.

## 2. Practitioner

Run scenarios A to E with them at the screen, not by email. Questions: is each bill line named the
way their desk names it; which insurers and TPAs do they actually see; is the order of steps what
they would do; what would they never tell a patient; what is missing. Record answers in
`docs/validation/practitioner-notes.md` with the date and their role (no names without consent).

## 3. Clinician

BillNyay's medical wording and its diagnosis table have their own pack to print and sign:
[`clinician-review/`](clinician-review/README.md) (ready 2026-12-26, not reviewed). The rest of this section is about
the medicine and safety messages, which are not in that pack.

Give them the safety rules and the messages shown for medicines and for "this needs a doctor".
Ask whether any message could lead a patient to delay care or change a dose, and whether the
wording of every rule is clinically right. In the app, a reviewer is self-declared and no registry
check exists (`clinical-review.md`); a clinician's sign-off here is outside the app and must be
recorded as such.

## 4. Questions for the lawyer

These are questions, not conclusions; nothing here has been decided.

1. Which obligations under India's data-protection law apply to a tool that reads a person's health
   documents, and who is the fiduciary: the maintainer, a college, or a company that does not exist yet?
2. Is the consent text (opt-in, not pre-ticked) enough? What must a notice say, in which languages?
3. Masked text is sent to an outside language-model service (Groq). Does that need disclosure or a
   contract? Is it a transfer outside India?
4. The planned server setup keeps backups, so a deleted case survives in them for up to 7 days. Is that acceptable, and what must a
   privacy policy say?
5. The appeal letters cite IRDAI circulars and statutes. Is each citation correct and current? Does
   a draft letter from software count as giving legal advice? What disclaimer is needed?
6. The signature on generated PDFs proves integrity only; it is not a digital signature certificate.
   Is the wording clear enough that nobody mistakes it for one?
7. What must happen if a data breach is found, and who must be told?
8. May a college project run a study with real patients' documents without further approval?

## 5. Study with real documents (needs your decisions)

The app promises not to keep documents (ADR-003), so a study must not quietly break that promise.
Proposed design, for you and the college to approve:

- Volunteers use their own documents on their own device and tick a separate study consent.
- Nothing from the document is stored. After the run the volunteer, not the system, records
  whether each extracted field was right (a short form), without typing the document's contents.
- Results are counts per field type; no document text, name or number leaves the session.
- A college ethics or similar committee approves before anyone is recruited.

Decisions needed: who approves, how many volunteers (the figure sets how wide the uncertainty is;
30 documents give very wide ranges), and which document types.

## 6. Independent test set (needs your decisions)

The synthetic sets were written and labelled by the team, then used to tune the code, so they
cannot show how it behaves on documents nobody planned for. Proposed:

1. A person outside the team collects or writes 50 or more documents across the five scenarios,
   in English, Hindi and Marathi, and labels the right answers before the system runs on them.
2. They seal the labels (a file and its hash held by them) and hand over only the documents.
3. The system is run once. Results are reported as they are, with ranges, including failures.
4. If the code is changed afterwards, the set is no longer independent for that change.

Decisions needed: who the person is, and the pass mark. Do not pick the mark after seeing results.

## 7. After each sign-off

Record the date, reviewer role, what changed and what stayed open in this file's table, update
`docs/localization.md` or the relevant evaluation page, and only then change the product's wording.
