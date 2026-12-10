# Production, launch and mobile readiness, 4 December 2026

Measured on the local stack on this date. Legal points are leads to take to a lawyer, not legal advice.

## Verdict

**Not production grade yet, and not ready to take real patients' documents.** The engineering base (tests,
migrations, sign-in, monitoring) is far stronger than a typical student project. Reading table-layout bills,
the largest failure found in the morning, was fixed the same day, on invented documents only.

## Measured today

| Check | Result |
|---|---|
| Synthetic bills, one "description amount" line per charge | 23/23 lines read, 15/15 problem lines flagged, 1 wrong flag |
| The same charges as a table: digital PDF, scan, phone photo, before the fix | **0/23 lines read in all three** |
| The same, after the fix | 23/23 read and 15/15 problem lines flagged in all three, 0 wrong flags |
| Playwright suite (`tests/e2e`), 46 tests, after the fixes | 44 passed, 2 failed (landing page colour contrast, desktop and phone); the table-bill tests now pass |
| Python tests | 2,719 passed, 2 failed in the full run: a port safety check broken by the port change (fixed, rerun passes) and a telemetry import test that only passes when run from `apps/api` |
| Mobile type check and unit tests | clean; 236 passed |
| Mobile browser preview | signs in, all module tabs open |
| Latest CI on `main` | passing |

Details: [synthetic-e2e.md](synthetic-e2e.md). The documents are invented and clean, so real ones will be harder.

## Blockers, in order

1. **Some identifiers are not redacted.** UHID, bill, claim and policy numbers reach the stored excerpt.
   *Update: fixed 2026-12-08 (failure register O3) and extended to more labels 2026-12-10. Unlabelled
   names and numbers are still not masked.*
2. **Table reading is proven on invented, clean, one-page bills only.** Two columns of prose side by side are
   joined; a quantity the scanner misses is worked out only when amount ÷ rate is a whole number.
3. **No evidence on real documents.** All accuracy figures are synthetic. Needs consented, de-identified
   real bills, which needs item 7 first.
4. **Small reference data.** 28 distinct CGHS services and 11 NPPA entries; matcher synonyms are marked
   not clinically reviewed. Most lines on a real bill would show "not benchmarked".
5. **AI path not exercised here.** No `GROQ_API_KEY`; everything above is the rule-based path.
6. **Not deployed.** One process by design (ADR-019), no hosting, domain, TLS, backup-restore drill or load
   test run for this stack; development signing secret and database password; Kubernetes validated only.
7. **Legal and policy.** No privacy policy or terms page found in the web app.
8. **No email delivery configured**, so no password reset or email verification.
9. **Hindi and Marathi unreviewed**; accessibility not audited with assistive technology.

## Can this be a company?

Registering a company is separate from launching, and can be done when the team is ready. Operating a
service on real documents should wait for blockers 1-4 and 7, and for written advice on:

- **Data protection.** Sources found by search place the main DPDP Rules duties (notice, security, breach
  reporting, retention, user rights) at 13 May 2027
  ([timeline](https://www.bitscore.in/tools/dpdp-commencement)). Check the gazette. Health data deserves
  that standard from the first user.
- **Medical device software.** CDSCO issued final guidance in July 2026
  ([CDSCO PDF](https://www.cdsco.gov.in/opencms/export/sites/CDSCO_WEB/Pdf-documents/Guidance-document-on-Medical-Device-Software-under-MDR-2017.pdf),
  not read here). Whether any module (clinical plausibility, safety rules) falls under it is open.
- **Insurance intermediation and legal practice.** Whether charging for claim help or appeal drafting
  needs a licence was not settled by search (see `docs/business/BUSINESS_STRATEGY_2026-11-25.md`).
- **Ownership.** The repository was MIT licensed up to 1.0.0-rc.3 and is AGPL-3.0-only from then on (ADR-037). Agree
  ownership among the five members in writing and ask the college about its IP rules.

Suggested order: redaction and real-bill evidence → advice and policies → a small partner pilot with written consent
→ hosting and operations → company and pricing once the pilot shows people use it.

## Mobile

Behind the web app, and never run on a device or emulator.

- **Works:** type check, 236 unit tests, browser preview at `http://localhost:47102` (sign-in and five modules).
- **Not found among its screens:** case list, reports viewer, timeline, evidence graph, account settings and
  account deletion (app stores require in-app deletion).
- **Release gaps:** no app icon in `app.json`, no signed build, no store listing; Expo SDK 52 with 17 known
  build-tool advisories.
- **To test natively:** an Android emulator and system image (a download of roughly 1.5-2 GB from Google,
  not yet approved), or a physical Android phone with USB debugging.

## Not tested today

Native mobile, demo mode, LLM extraction and letters, Devanagari documents, handwriting, multi-page bills,
discharge summaries, denial letters and prescriptions end to end (generated, not scored), load, security.
"A/B testing" here means comparing document variants; there are no users to split.
