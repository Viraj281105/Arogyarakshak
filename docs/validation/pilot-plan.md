# Pilot plan (Phase 5)

**Status, 2026-12-09:** not started and not startable. The stage thresholds and the reasons for a
staged rollout are in `docs/business/BUSINESS_STRATEGY_2026-11-25.md` section 12; what to measure
is in `docs/BUSINESS_MODEL.md` section 7. This page adds the gate that must be passed before any
real person uses the app, and who does what.

## 1. Gate: every line must be true before a real document is used

| # | Condition | Today |
|---|---|---|
| 1 | Hindi and Marathi text reviewed by two native speakers each, corrections applied (`human-validation-plan.md` section 1) | No |
| 2 | A practitioner has walked through the flow and their changes are made | No |
| 3 | A clinician has reviewed the medicine and "needs a doctor" messages | No |
| 4 | Written legal advice on consent, retention, third-party processing and the appeal letters | No |
| 5 | A privacy notice and consent text approved by that lawyer (draft: `docs/legal/privacy-notice-draft.md`) | Draft only |
| 6 | The app runs on a server behind TLS, with a rehearsed restore (`docs/operations/runbook.md`) | Rehearsed on one laptop only |
| 7 | Someone other than the maintainer has tried to break it (`docs/security/external-review-brief.md`) | No |
| 8 | A named person receives problem reports and has time to answer them | No |
| 9 | An approval route for the study exists (college committee or similar) | Not asked |

If any line is "No", the pilot waits. Do not reword a line to make it true.

## 2. Who

- **Maintainer:** runs the server, fixes defects, never looks at a participant's document.
- **Helper (an agent, counsellor or advocate):** uses the tool for their own clients, with the
  client's written consent. Two or three helpers, as in the strategy.
- **Expert checker:** an independent person who checks each output against the real papers. Needed
  for the "expert agrees" measure; it cannot be the maintainer.

## 3. Written terms to give each helper and client

Plain language, in the client's language, agreed with the lawyer. At least: what the tool does and
does not do (it is not legal, medical or insurance advice); what is kept and for how long (the
extracted facts and generated letters for up to the case lifetime, backups for up to 7 days
longer; the uploaded file itself is not kept); that masked text is sent to an outside
language-model service; how to delete a case or account; who to contact; that taking part is
optional and does not change their claim.

## 4. During the pilot

- Record per case, with consent and no document text: reached a sent letter, whether the expert
  agrees, whether the deadline was met, and the outcome as the user reports it.
- Weekly: the maintainer lists every defect and every "unable to assess", and whether each was a
  tool error or an unusual document. Publish counts, not stories about individuals.
- Stop at once and tell the lawyer if a participant's data is exposed, a letter gives wrong advice
  that was sent, or a participant says the tool made them miss a deadline.

## 5. Ending

Write what happened, including cases where the tool was wrong or unused. Delete every case from the
pilot server and its backups after the retention period, and record that this was done.

## 6. What this page does not decide

The number of clients, the length (the strategy suggests 8 weeks), the committee, and the
expert checker. Those are yours to set before anyone is recruited.
