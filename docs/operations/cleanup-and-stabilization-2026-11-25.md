# Cleanup and stabilization, 2026-11-25

Branch `phase/stabilization`, created from `security/dependency-triage` (pull request 181), so it
contains the dependency upgrades. Nothing on this branch has been committed or pushed.

## Scope and rules

- Remove only what is verified unused: no importer, no script or workflow reference, and a known
  replacement or no purpose. Preserve behaviour and recorded architecture decisions.
- Correct documents that describe the current system. Dated records (transformation reports,
  restructuring notes, design specs, handoffs, the changelog) stay as written.
- Do not touch Hindi/Marathi localization or mandatory sign-in beyond fixing defects.
- Report every check as PASS, FAIL, BLOCKED or NOT TESTED.

## Audit method

Run over all tracked files: junk artifacts, `TODO`/`FIXME`, relative Markdown links, Python modules
with no importer, TypeScript files unreachable from an entry point, unused npm and Python
dependencies, unreferenced assets, large files, and a search of current documents for claims that
no longer match the code.

## Audit result

| Check | Result |
|---|---|
| Tracked junk artifacts (archives, databases, logs, caches) | None found |
| `TODO` / `FIXME` / `HACK` comments | None found |
| Broken relative links in Markdown | None found |
| Unreferenced web assets | None found |
| Python runtime dependencies | All have a use (import, driver or instrumentation) |

## Plan

1. Delete verified dead code and hazardous one-off scripts.
2. Remove the unused mobile dependency.
3. Correct stale statements in current documents.
4. Fix the denial-result wording that overstated certainty.
5. Implement open issues that are feasible now and not deferred.
6. Run all verification gates.
7. Update the project context and the issue tracker.

## Changes

### Removed (verified unused)

| Removed | Evidence |
|---|---|
| `apps/web/app/components/CaseTimeline.tsx`, its styles and 17 translations | No importer; replaced by `workspace/TimelineExplorer.tsx` |
| `apps/web/app/components/ModuleTabs.tsx`, its styles, one translation and two tests | Only a test imported it; replaced by workspace navigation |
| `apps/web/app/shell/Page.tsx`, `.shell-section` and one test | Only a test imported it |
| `apps/web/app/motion/index.ts` | A barrel with no importer; the individual files stay |
| `create_github_issues.sh`, `sync_issues.py`, `data/assign_issues.py` | One-off scripts with no reference; running them again would create or reassign issues |
| `@shopify/flash-list` (mobile) | No screen imports it |

### Corrected product output

| Change | Why |
|---|---|
| Denial result wording in three languages, including read-aloud; mobile shows the score out of 100 | It read as odds and, in Marathi, as proof of illegality |
| Jan Aushadhi prices and savings percentages removed | No source or date existed for them |
| Bill results say the CGHS rows predate 13 October 2025 and do not cap private charges | Several rows differ from the notification in `data/raw/` |
| Medicine results say ceilings are undated and partly older than April 2026 | At least two differ from the republished April 2026 list |
| Bima Bharosa portal link beside the second-tier draft | Open issue 52 |
| Optional Gmail secrets in the Kubernetes manifests | The manifests could not configure account email |

The price **values** and the denial **rules** are unchanged. Both need decisions and expert input
(issues 183, 184 and 185).

### Documents corrected

Component and module readmes (capabilities that do not exist: edge-detection scanning, push
notifications, insurer claim templates, cashless turnaround checks, city-tier rates, bioequivalent
substitutes), web readme and routes, runtime versions, API and configuration wording from before
mandatory sign-in, the older mobile blueprint (now marked as a blueprint), ADR-013 note,
contributing and agent guides. Dated records were not rewritten.

## Left in place on purpose

| Item | Why |
|---|---|
| `data/download_actual_data.py`, `data/download_datasets.py` | They record where data came from. They contact hosts outside the network boundary in `AGENTS.md`, so do not run them without an explicit decision |
| `data/raw/invoices_receipts_ocr/invoices_metadata.csv` (about 35 MB), `docs/architecture/diagrams/archive/` (about 27 MB) | Large and not read by the application. Removing them does not shrink history, so it needs the owner's decision |
| `apps/web/app/shell/icons/actionIcons.ts`, `apps/web/app/shared/i18n/index.ts` | Parity contract and generated copy |
| `apps/mobile` `slaReminders.ts`, `theme/contrast.ts` | Tested logic waiting for a caller (tracked as an issue), and a contrast check used by tests |
| Evaluation modules in `apps/api/app/evaluation` and the packages that only tests import | They are the measurement harnesses |

## Verification

On `phase/stabilization` (current `main` plus the uncommitted changes above), 2026-11-25.

| Check | Result | Notes |
|---|---|---|
| Backend and package tests, one run, PostgreSQL 16 | PASS | 2,548 passed, 8 skipped |
| Alembic upgrade, drift check, downgrade, upgrade | PASS | Head `0004_case_actions` |
| Ruff gate, `lint-imports` (6 contracts), CI guardrails | PASS | |
| Infrastructure policy tests | PASS | 237 |
| Evaluation regression gate | PASS | Synthetic data, offline |
| Compose configuration (both files), Kubernetes render | PASS | Nothing deployed |
| Root tooling tests, generated-file check | PASS | 79 |
| Web type check, lint, tests, production build, bundle budget | PASS | 352 tests; largest route 168.74 KB of 170 KB |
| Mobile type check, tests, Android export, budget | PASS | 235 tests; 2,501,683 B of 2,600,000 B |
| Mobile tooling smoke script (plist, certificates, globs, compression) | PASS | After the dependency upgrades |
| Runtime workflow smoke against a local API and PostgreSQL | PASS | 60/60, including sign-in, demo scenarios and reset |
| API health and rejection of unauthenticated requests | PASS | `401` |
| Public web pages and the sign-in redirect in a browser | PASS | Only the expected `401` console entries |
| Signed-in screens in a browser (the changed result views) | NOT TESTED | The session was not permitted to read the demo credentials file. Covered by unit tests and the build only |
| Mobile on a device or emulator, `expo prebuild` | NOT TESTED | |
| Language model and Gmail calls | NOT TESTED | No keys used |
| Lighthouse CI, container image builds, load tests | NOT TESTED | Run in GitHub CI after a push |
| Screen readers, native-language review | NOT TESTED | Needs people |

## Code analysis

Archify, local, update check disabled: `apps/api/app` 0 errors, 3 warnings, 13 info (unchanged);
`apps/web/app` 1 package-level cycle error, 31 warnings, 45 info (first run, nothing changed).
Reports are in `docs/architecture/code-analysis/`.

## Issue tracker

All 52 open issues were reviewed and commented. Closed as completed: 15, 20, 34, 40, 94, 101, 102,
107, 109, 112. Closed as a duplicate: 48 (into 78). Opened and assigned to the maintainer: 183 to
195. Open afterwards: 54.

## Later the same day: reference prices replaced (ADR-032, issues 183 and 184)

The two interim warnings above were superseded: the tables now hold the CGHS rates of 13 October 2025 (NABH,
Tier I, exact names only) and the NPPA ceilings of 1 April 2026. Along the way: the earlier audit's
laparoscopic appendectomy comparison was wrong (the matching code is AG095, NABH ₹33,000, not AG045); NPPA
ceilings exclude GST, which the old check ignored; the old code scaled a ceiling to other strengths; stored
brand mappings could bring back old prices; and mobile claimed pharmacies must dispense generics on request.

Checks after this change: backend 2,689 passed, 8 skipped (PostgreSQL 16); web 352, mobile 236, tooling 79,
infrastructure 237; Ruff, import contracts, guardrails, evaluation gate (new baseline), web build and budget,
Android export (2,502,979 B), runtime smoke 60/60; public BillNyay and DawaCheck pages checked in a browser in
English and Marathi. Signed-in result screens were not checked in a browser.

## Still open

- Practitioner review of the denial rules (185). Have someone independent check the new values and relabelled sets.
- `apps/api/test_temp*.db` and root `test_temp_*.db` files from earlier test runs are untracked and
  were left in place.
- Large data files and the off-policy download scripts await a decision (195).

## Later the same day: denial rules replaced (ADR-033, issue 185)

The denial check now answers "grounds found", "more information needed" or "no ground found", states a ground
only for the moratorium (60 months, fraud not alleged) or a letter naming no policy term, and cites only
provisions read at the source. The score and the "wrongful" flag are gone from the API, web, mobile,
read-aloud and drafts; migration `0005_denial_outcome` adds the stored outcome. Evaluation scores fell against
the unchanged gold labels (see ADR-033) and the baseline was rewritten. No practitioner has reviewed the rules.

Checks after this change: backend 2,687 passed, 8 skipped (PostgreSQL 16); migration upgrade, drift check and
downgrade; web 346, mobile 236, tooling 79, infrastructure 237; Ruff, import contracts, guardrails, evaluation
gate, web build and budget, Android export (2,506,270 B), runtime smoke 60/60; public BimaNyay page checked in a
browser. The signed-in denial result was not checked in a browser. Archify was not rerun for this change.

