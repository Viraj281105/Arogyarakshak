# Project Context — ArogyaRakshak (आरोग्यरक्षक)

> **The single authoritative, continuously updated engineering context, living memory, and operational state for human developers and AI coding agents.**

---

## 1. Project Identity

- **Project Name:** ArogyaRakshak (आरोग्यरक्षक — "Healthcare Protector")
- **Purpose:** A patient-facing, decision-support platform designed to protect Indian citizens from hospital bill overcharging, wrongful insurance claim repudiations, scheme unawareness, and pharmaceutical price gouging.
- **Academic Context:** B.E. Computer Engineering Final Year Project | PES Modern College of Engineering, Pune | SPPU 2019 Pattern.
- **Team Lead:** Viraj Jadhao | Team of 5.
- **Core Mission:** Empower patients at hospital billing desks and insurance claim stages with immediate, plain-language legal/medical audits, automated appeal packages, and scheme discovery in **English, Hindi, and Marathi**.
- **Repository Purpose:** Production-grade modular monorepo containing backend services (`apps/api`), web client (`apps/web`), cross-platform mobile client (`apps/mobile`), shared intelligence layer (`packages/kadi`), and domain reasoning packages (`billnyay`, `daavisetu`, `bimanyay`, `schemesetu`, `dawacheck`).

---

## 2. Current Project Status

- **Current Phase:** Phase 4 (Multilingual, QA & Production Hardening) in progress, with the post-foundation roadmap ("Wave 1": WS1 observability, WS2 LLM reliability, WS4-shell web shell, WS5-shell mobile shell) merged on branch `wave1/integration` (2026-11-19, not yet merged to `main`; see the 2026-11-20 bullet below and section 18). WS0 Foundation was merged to `main` via PR #161 (2026-11-15). Phases 1–3 complete: all assigned Phase-1/2/3 GitHub issues closed as of 2026-09-13; see `docs/academic/presentations/ArogyaRakshak_Current_State_Audit.md` for the full audit trail.
- **Overall Status:** Production Engineering & System Hardening.
- **System Stability:** Functional Production Alpha (All 5 user-facing domain modules wired to real backend endpoints on both Web and Mobile — with the disclosed exception that `POST /billnyay/.../appeal` and `/grievance` are not yet called by either client, tracked separately as #20; figures as of 2026-10-20 were 1,119 backend pytest tests passing, 7 skipped; 126 mobile; 133 web; those are superseded by the totals measured on `wave1/integration` on 2026-11-20, in the bullet below: apps/api 609 passed / 1 failed / 3 skipped, packages 709 passed / 6 skipped, web 233, mobile 194, import-linter 5/5 kept, guardrails passing).
- **Newest (2027-01-02, plan item K8, simpler functions — branch `refactor/simplify-complex-functions`, on top of PR 292):** five complex functions taken apart with the same answers, and endless numbers in a request are refused. Details in section 8.
- **Before that (2027-01-02, plan item K7, alike names, PR 292):** two names in a case are joined only when every word and number has its partner; anything else is asked (ADR-086). Details in section 8.
- **Before that (2027-01-01, plan item S8, sources, PR 291):** each scheme answer shows what its official page says and when we last looked, and warns when the page changed, is gone or was not looked at for 180 days (ADR-085). Details in section 8.
- **Before that (2027-01-01, plan item K6, one set of facts, merged as PR 290):** a fact confirmed in one module stands in the forms of the others, and the state and the day of the complaint are kept with the case (ADR-084). Details in section 8.
- **Before that (2026-12-31, plan item P5, coverage warnings — branch `feat/daavisetu-coverage-warnings`, PR 289):** before admission, DaaviSetu compares the ticked values of the policy schedule with the planned stay, and every warning quotes the policy (ADR-083).
  Not measured on unseen papers. Details in section 8.
- **Earlier (2026-12-31, rest of plan item S3, the Antyodaya card — branch `feat/schemesetu-antyodaya-card`, PR 288):** in Maharashtra an Antyodaya ration card makes the whole family a PM-JAY family (order of 28 July 2023, page 3; ADR-082).
  Such a family heard "you do not qualify" before when it was not on the list. Details in section 8.
- **Before that (2026-12-31, plan item M6, Jan Aushadhi — branch `feat/dawacheck-jan-aushadhi`, merged as PR 287):** a card on the DawaCheck screen points to the government's app and helpline for a cheaper generic. Their price list, their shop list and even a link to their site need written permission (ADR-081); the request is drafted in `docs/operations/jan-aushadhi-permission.md`, not sent.
- **Before that (2026-12-31, plan item M7, ready for the prices of April 2027 — branch `feat/dawacheck-price-reload`, merged as PR 286):** the reload of NPPA's orders is drafted, checked and compared by script, the list carries its own dates into every answer,
  and from 1 April a warning stands before the prices everywhere (ADR-080). The new prices themselves wait for NPPA. Details in section 8.
- **Before that (2026-12-30, salt names — branch `feat/dawacheck-salt-names`, PR 285):** the price check finds "Metformin Hydrochloride" as "Metformin", for 122 medicines, only in known pairs (ADR-079). The rule is from the national list's own report;
  the pairs are the team's and no pharmacist has checked them. Details in section 8. Next: the rest of M, S, P and K in January; M2 waits for a download by hand.
- **Before that (2026-12-30, plan item M4, medicines from a photo — branch `feat/dawacheck-strip-photo`, merged as PR 284):** DawaCheck fills a bill line from a photo of a strip or a printed prescription, and the person ticks name, strength
  and price before anything is compared (ADR-078). Scored once on each of two unseen invented sets: 77% to 86% read, but 3 to 5 of 22 packs with a wrong name or strength, **pass mark not met**. Faults fixed, no new score, no real photo. Details in section 8.
  Next then: salt names in the price matcher.
- **Before that (2026-12-29, the phone's missing screens — branch `feat/mobile-missing-screens`, merged as PR 283):** the phone has the whole medicine bill, the policy clause, the dispute path and the
  papers of a case, and takes files as well as photos. **Uploads failed on every phone since the Expo SDK 58 upgrade (1.0.0-rc.3 to 1.2.0); fixed here, so phones need a new release.** Details in section 8. Next then: M4.
- **Before that (2026-12-29, plan item K4, papers of a case — branch `feat/kadi-document-readers`, merged as PR 282):** Kadi reads a policy schedule, a discharge summary or a printed prescription, and the
  person ticks each value before it is kept (ADR-077). Second unseen invented set: recall 77.6%, 71.1% and 92.9%, wrong values 0%, 4.8% and 0%. Changed since, no new score, no real paper. Details in section 8.
  Next then: the phone's missing screens.
- **Before that (2026-12-29, plan item M1, the full NPPA price list — merged as PR 281):** DawaCheck compares with the 913 ceilings of NPPA's general orders, 11 before (ADR-072). Details in section 8.
  Next then: K4 (readers for policy, discharge summary and prescription).
- **Before that (2026-12-29, plan item I6, the whole dispute — merged as PR 280):** after the first complaint the web gives one next step, its letters and papers,
  the Ombudsman's conditions with their rules, the office for the state, and hearing notes (ADR-076). Details in section 8. Hindi, Marathi and the legal steps are unreviewed. Next then: M1.
- **Before that (2026-12-29, plan items S2, S4 and the phone's scheme questions — merged as PR 279):** MJPJAY rests on the order of 28 July 2023 itself, treatments can be looked up in the list of 4 November 2025,
  and the phone asks the same six questions as the web (ADR-073). Details in section 8. The rest of this branch (ADR-066 to ADR-071, ADR-074) was tried in the running app and reviewed on 29 December; see section 8.
- **Before that (2026-12-28, plan item K3d, claimed amount — branch `feat/kadi-claimed-amount`, on top of PR 276):** the 11 claimed amounts missed on the eleventh set are now read, with no new wrong value on the 222 letters read so far.
  **No unseen score for this change.** Details in section 8. Next: I5 (the clause in the person's own policy); K5b needs a decision.
- **Before that (2026-12-28, plan item K5, masking — branch `feat/kadi-masking-unlabelled`, on top of PR 275):** names, record numbers, phones and home addresses without a usual label are masked (ADR-065). Scored once on 36 unseen invented documents:
  29.2% of personal details missed (69.6% before; limit 5%, **not met**), needed content lost 0.3% (limit 2%). Improved after the score, without a new unseen score. Details in section 8. Next then: K3d.
- **Before that (2026-12-28, plan item K3c, stated reason — branch `feat/kadi-letter-reason`, on top of PR 274):** one ranking chooses the insurer's reason and orders the options (ADR-064). Scored once on 36 unseen letters:
  recall 84.6% (needs 80%), wrong values 1.5% (limit 3%): **the pass mark is met for the first time**, on invented letters only. Details in section 8. Next: K5 (masking), K3d (claimed amount), I5.
- **Before that (2026-12-27, plan item K3b, amounts — branch `feat/kadi-letter-amounts`, on top of `feat/kadi-letter-reader-k3`):** claimed, paid and refused amounts are read from rows, tables and more sentences (ADR-063). Scored once on 36 unseen letters:
  recall 82.1% (needs 80%, met), wrong values 4.3% (limit 3%, **not met**, 12 of 14 are the stated reason). Details in section 8. Next then: K3c.
- **Before that (2026-12-27, plan item K3, letter reader — branch `feat/kadi-letter-reader-k3`, on top of PR 273):** insurer name, letter date and clause are read in more forms. Scored once on 36 unseen letters: wrong values 2.8%
  (limit 3%, met), recall 68.8% (needs 80%, **not met**, mostly amounts). Details in section 8. Next then: K3b.
- **Before that (2026-12-27, plan item I8, part payment from the policy's limits — PR 273, then branch `feat/bimanyay-more-policy-limits` on top of it):** the part-payment panel now works out what the limits in the policy
  would cut, step by step: room limit and co-payment (ADR-061), then deductible, limit on the claim or one item, and two rooms (ADR-062). Details in section 8. Never tried on a real settlement. Next then: K3.
- **Before that (2026-12-27, plan item I4, one missing fact at a time — branch `feat/bimanyay-ask-missing`, on top of `feat/bimanyay-letter-facts`):** after a check, web and phone ask only what can still
  change the result, one question at a time, and check again (ADR-060). Details in section 8. Hindi and Marathi wording and the rules are unreviewed. Next: I8.
- **Before that (2026-12-27, plan item I3, rules use the letter's own facts — branch `feat/bimanyay-letter-facts`, on top of `feat/bimanyay-source-pack`):** a value read from the letter reaches a rule only
  after the person confirms it (ADR-059). Paid amount and clause are now sent; five answers are proposed with their sentence. Details in section 8. Hindi and Marathi wording and the rules are unreviewed. Next: I4, I8.
- **Before that (2026-12-27, plan item I1, source pack for BimaNyay — branch `feat/bimanyay-source-pack`):** every BimaNyay rule and deadline was read again in the official text; link, clause, page and hash are in
  `data/legal_sources/README.md` (the PDFs are git-ignored). Two faults found and fixed (ADR-058): letters quoted circular 149/06/2017, replaced on 5 September 2024, and the 15 days for Bima Bharosa had no source (now 14).
  New ground: a claim refused in full for a late report or missing papers, letters from 5 September 2024 on. Not reviewed by a lawyer. IRDAI's current circular list could not be opened. Next: I3, I4, I8.
- **Previous (2026-11-25, stabilization phase — branch `phase/stabilization`, uncommitted):** repository cleanup,
  accuracy disclosures, a Bima Bharosa link, optional Gmail secrets in Kubernetes, a business strategy
  (`docs/business/BUSINESS_STRATEGY_2026-11-25.md`: not viable as a consumer business today; test a narrow
  claim-dispute preparation tool first) and an issue-tracker review. Record:
  `docs/operations/cleanup-and-stabilization-2026-11-25.md`. **Not safe for real users:** reference prices were
  replaced with dated, cited values later that day (ADR-032), and BimaNyay no longer marks denials wrongful
  by category: it returns one of three outcomes (ADR-033). Neither has had independent or practitioner review.
- **Previous (2026-11-25, dependency triage — branch `security/dependency-triage`):** fixed the dependency findings that have compatible upgrades; `npm audit` shows root 0, web 0, mobile 17 (all build tooling, none in the shipped app, waiting on an Expo SDK upgrade). Do not merge Dependabot PR 177: it moves `react-native` out of SDK 52. Record: `docs/operations/dependency-triage-2026-11-25.md`.
- **Previous (2026-11-25, product evolution — merged to `main` by PR #180):** sign-in is now required for every case and module (ADR-029; the guest flow is gone, old guest cases can only be claimed); optional Gmail delivery for account email (ADR-030, never run against Google); a synthetic demo account (`docs/DEMO_GUIDE.md`); user-recorded action and outcome tracking (ADR-031, migration `0004_case_actions`) with an outcome-led result layout on the web; Hindi and Marathi for all marked web and mobile strings (**machine translation, unreviewed**); accessibility fixes from automated checks (**screen reader not tested**). Not production-ready: see section 18.
- **Latest (2026-11-25, review follow-ups — branch `wave3/transformation`):** fixed the open items from the review: (1) the API's 429 responses now carry CORS headers and expose `Retry-After` (rate limiter registered before `CORSMiddleware`; preflights no longer rate-limited; 2 tests, both fail on the old order); (2) `MetricCard` has a third basis, `"document"` ("From your document"), used for BillNyay's "Total billed". Also exercised what the first pass had not: DaaviSetu PDF and ZIP downloads (ZIP holds manifest, form, redacted summary, readiness; no original document; wrong token 403); `/reset-password` and `/verify` with a `#token=` link (token removed from the address bar; invalid link reported; "email cannot be sent" notice); `/review` refuses a wrong credential; and every account/ownership/deletion/no-retention check plus the ICD, CGHS and reasoning endpoints against **PostgreSQL 16 with Alembic migrations** (`0003_accounts`) in a throwaway local container. Still needs people: native-speaker hi/mr copy for the new strings, a screen-reader pass, Stitch parity (needs the maintainer's sign-in). Details: `docs/transformation/IMPLEMENTATION_STATUS.md` section 5.
- **Previous (2026-11-25, post-Antigravity independent review and hardening — branch `wave3/transformation`, uncommitted):** Antigravity built the pages (24 files on top of foundation commit `1080110`); Claude Code reviewed every change and fixed what it found. Full record: `docs/transformation/IMPLEMENTATION_STATUS.md` section 4.
  - **Fixed:** two critical contract defects (the ICD-10 audit and SchemeSetu reasoning views read invented response fields, so a "mismatched" result and the whole reasoning trace never showed); false evidence labels (static "human-reviewed"/"provisional"/"AI-generated" badges on page headers and on every extracted field); overstated privacy copy on the sign-in panel; a duplicate DaaviSetu step strip that marked a step done too early; sidebar label overflow; dark-mode header/footer emblem (foundation defect); a bundle regression (brand code in client modules), now every route is 1.2–2.6 KB smaller (`/app` 167.14, `/app/settings` 166.04).
  - **Verified:** web lint 0, tsc 0, tests 312/312 (7 new regression guards in `tests/transformation_review.test.ts`), `next build` OK, `check:web-budget` PASS, root 79/79, tokens 21/21, `check:generated` 3/3, mobile tsc 0 and 215/215; a 192-load headless Chrome sweep (16 routes × 6 widths × 2 themes) with zero overflow, clipping, broken-image or heading defects; reduced motion; ownership, deletion, account deletion and no-retention checks over HTTP against a local API (SQLite). Backend pytest not run (no backend change).
  - **Open:** hi/mr copy for the new strings; the API's 429 responses lack CORS headers (troubleshooting.md); `MetricCard` lacks a "read from your document" basis; reviewer workflow, email-token pages, PDF/ZIP downloads, screen reader, Postgres and Stitch parity not checked in this pass. Recommendation: ready to commit and PR, not yet production-ready.
- **Latest (2026-11-24, Deep Forest / Warm Ivory transformation, foundation — branch `wave3/transformation`, from `wave3/m3m4-integration`, uncommitted):** the maintainer supplied a planning package (`docs/transformation/`, 21 documents) and Google Stitch mockups (<https://stitch.google.com/projects/847521722700511340>, needs a Google sign-in; screen IDs in `docs/transformation/README.md`). **Split agreed with the maintainer: Claude Code builds the foundation, Antigravity builds the pages from `docs/transformation/ANTIGRAVITY_HANDOFF.md`, Claude Code then reviews and corrects.** Decisions in ADR-028.
  - **Tokens:** `packages/design-tokens/tokens.json` rebranded navy/teal → Deep Forest / Warm Ivory with every existing name kept; new `palette-*`, `semantic-*`, `module-*`, `chart-ai`/`chart-human`, `shadow-sm/md/lg`. Light is the default for everyone (server-rendered `data-theme="light"`; the OS dark preference is no longer followed). Ninth evidence state `human-reviewed` (web, mobile, icons, glyph). Deliberate deviation: `#64766C` fails AA as small text on the ivory surfaces, so text tokens use `#52635A`/`#55665D`.
  - **Type:** Manrope (display/headlines) + Inter via `next/font/local`; Fraunces and Plus Jakarta Sans removed (`@fontsource-variable/manrope` added).
  - **Brand:** `app/components/brand/` (`geometry.ts` single source; `ArogyaEmblem`, `ArogyaWordmark`, `ArogyaLogoAnimated`, `ArogyaLoader`, CSS-only motion); `scripts/brand-assets.ts` writes `public/brand/*.svg` (primary, dark, mono-dark, mono-light, compact, wordmarks) and `public/icons/*` (favicon SVG/PNG 32, app icon SVG, maskable SVG, PNG 192/512/maskable 512, apple-touch 180). Wired into the header, footer, metadata icons and manifest.
  - **Illustrations and backgrounds:** `app/components/illustrations/` — 15 illustrations (anatomy, DNA, heartbeat, cell, molecule, capsule, tablets, prescription, hospital, patient, record, insurance, scan, OCR, evidence) and 5 ambient backgrounds (molecular network, scientific grid, botanical geometry, medical waveform, document intelligence); SVG + CSS, server-rendered, no JS, token colours, reduced-motion safe. Dev gallery `/brand` (development only).
  - **Verified 2026-11-24:** token tests 21/21 (every contrast pair AA, both themes); web lint 0, tsc 0, tests 305/305, `next build` OK, `check:web-budget` PASS (`/app` 167.71 KB, was 166.27: about 2 KB headroom); root tests 79/79, `check:generated` 3/3; mobile tsc 0, tests 215/215; browser: landing, workspace and `/brand` at 1280 px in light and dark (two animation bugs found and fixed: CSS transforms replacing SVG transform attributes; a CSS comment that broke parsing). **Not verified:** visual parity with the Stitch mockups (not viewable without the maintainer's sign-in), PWA install, widths other than 1280 for the new gallery, backend (untouched, pytest not run). Nothing committed.
  - **Next:** Antigravity implements pages on a branch from `wave3/transformation`; then Claude Code reviews the diff against the handoff's ground rules and re-runs every gate.
- **Latest (2026-11-22, Wave 2 implementation — branch `wave2/integration`, one PR to `main`):** seven streams built by parallel agents in separate worktrees, each reviewed by independent reviewers (correctness, security, architecture, test-evidence, policy) and re-verified by me before merging. Plan `docs/superpowers/plans/2026-11-21-wave2.md`; per-stream handoffs `docs/superpowers/handoff/wave2-*.md`. **One combined `pytest` on the integrated branch: first combined run on the integrated branch: 2,237 passed, 1 failed, 9 skipped; the one failure was a test expectation changed by stream G's intended 500-handling fix, since updated (its file now passes, 5 passed); a full re-run was started and is not yet reported here** (baseline 1411 passed, 9 skipped); Ruff gate, `lint-imports` 5/5, `ci_guardrails`, `check_eval_regression.py`, root `npm test` 63/63 all pass. Local Docker build of the API image: built OK (2.87 GB); baked English weights verified present; an English reader builds in a read-only container with no network; asking for Hindi/Marathi without baked weights refuses instead of downloading. Not run on GitHub CI yet.
  - **A Devanagari OCR** (`kadi/pdf_text_quality.py`, `ocr_parser.py`, `scripts/devanagari_ocr_baseline.py`, `scripts/fetch_ocr_models.py`): a text-layer quality gate (clean / corrupted / not_devanagari) routes corrupted PDF pages to OCR; `OCR_LANGUAGES` (default `en`, unchanged behaviour); readers are built with `download_enabled=False` (an upload can never trigger a model download), one OCR job at a time, page cap 3 (hard ceiling 10), 120 s budget, 10 MP/8000 px raster limits. **Under the default `en`, a corrupted page is skipped and reported, never read with the English model.** Results carry `pages_total/pages_read/pages_skipped`, `partial` and `partial_reason`; ingestion now surfaces them. Real check: the six real PDFs' per-page verdicts are asserted by a committed test; a real IRDAI form with `hi,mr,en` gave 75 segments in 26 s. **No WER/CER exists** (no reference transcription); gate thresholds were tuned on the same six PDFs; false positives on real clean Devanagari are unmeasured.
  - **B Retrieval** (`kadi/retrieval/`, `schemesetu/{ranking,citations,explain_i18n}.py`, `evaluation/retrieval.py`): linear-time BM25 chunker and index with size limits, locks and `purge()`; citation verifier with `supported / scheme_only / unsupported / uncheckable` (a figure attributed to the wrong scheme and number-words are no longer "supported"); templated hi/mr explanations (UNREVIEWED). Measured on SYNTHETIC hand-labelled sets written by the retriever's author: tuning set n=63 MRR 0.717, abstention 0.941; held-out n=20 MRR 0.733, abstention 0.800. Optimistic; nothing calls the index in production yet.
  - **C Context reuse (#112)** (`services/case_context.py::load_case_entities`, `telemetry/context_metrics.py`, `evaluation/context_reuse.py`): one instrumented reader for stored case context plus an architecture test that fails on any other `select(KadiEntity)`; outcomes `served|empty`; modelled DPR 0.8421 on scenarios A-E (n=5, 22 reads; was 0.8286 on 20 before the 2026-12-10 offline bill letter added one audit read in A and one in D — a re-measurement, not a gain). The hit rate (~1.0) measures non-emptiness and is not gated. No SQL runs in a hook.
  - **D Localised letters + injection v2** (`bimanyay/catalogue.py`, `kadi/injection.py`): hi/mr appeal letters no longer embed English grounds text (English output verified byte-identical to the pre-change code on 6 scenarios by me); the detector's regexes were quadratic (20.5 s on 96k characters of `नियम`, measured on the merged code) and are now bounded with a 20k scan cap (16 ms at 400k); invisible-character and combining-mark bypasses closed; the detector returns pattern names, never document text. Red-team corpus is synthetic and written by the detector's authors: headline 86/121, held-out 0/30, benign false positives 5/102; it is not a detection rate. A report-only `terminology-audit` CI job was added.
  - **E Platform (WS3)** (`tests/load`, `tests/chaos`, `infrastructure/policy`, `supply-chain.yml`, `load-test.yml`, `policy-test.yml`, ADR-025 PROPOSED, `.github/dependabot.yml`): k6 scripts, Kyverno/Rego/Python policy checkers that agree on a shared fixture corpus (49 cases), a signing workflow that only runs for semver tags on `main` in `environment: release`. **Executed for real on 2026-11-22 against the official images: OPA 1.22.4 (3/3 over 14 good + 35 bad fixtures) and Kyverno CLI v1.19.0 (232/232 generated tests); both found first-run problems that are fixed (OPA cannot load a directory of per-case data files; the Kyverno action's default CLI predates the tests). Kyverno 1.20 removed the legacy `kyverno.io/v1` ClusterPolicy type these policies use, so the CLI is pinned and migrating to ValidatingPolicy (CEL) is an open follow-up. NOT executed: k6, cosign, syft and the three new workflows on GitHub.** No latency figure exists. A maintainer must SHA-pin the actions in `supply-chain.yml` before the first release.
  - **F Matcher fixes** (`billnyay/matching.py`, `kadi/line_items.py`, `dawacheck/`): whole-word matching with modifier and ambiguity refusal, a small UNREVIEWED synonym table, hyphen/trailing-text line items, combination products refused rather than priced as one ingredient. Synthetic harnesses: BMA 0.705 -> 0.885, anomaly line F1 0.810 -> 0.930 (precision 1.0), PEA procedure F1 0.942 -> 1.000, DawaCheck 0.865 -> 0.923. These are development-set figures on hand-written data, not real-world accuracy.
  - **G API error-path hardening** (found by E's chaos tests): unhandled 500s carry `X-Request-ID` and the hardening headers, 500/429 carry `message`, a full disk during an upload returns 507, the 500 log line names only the exception type, and the test database is now per process (`test_temp_<pid>.db`).
  - **Process lessons**: an agent-reported test count was wrong once (C reported 1,571, my run gave 1,430), so every claim was re-checked; one real defect in code already on `main` was found by review and then measured (the quadratic injection regexes), and the English false-positive misfire in stream A's gate was reproduced and fixed before merge.
  - **Still open**: native-speaker review of every Hindi/Marathi string and phrase list; a held-out, independently labelled retrieval set; real clean Devanagari documents; a real Groq run; the web and mobile apps were not touched in this wave.
- **Previous (2026-11-21, PR #162 CI fixes, real-document downloads, Phase 4 expansion plan — merged):**
  - **CI**: PR #162 had two failures, both fixed. A gitleaks false positive (a fake password in `test_telemetry_tracing.py`) is allow-listed in `.gitleaksignore`. Eight API tests failed only in CI because WS2's `packages/kadi/tests/conftest.py` and `apps/api/tests/conftest.py` both import as the top-level module `conftest`; the API tests now use `from tests.conftest import ...`. `test_real_image_ocr_upload_and_persistence` runs the real EasyOCR reader (model download) and is now marked `allows_model_download` so the no-live-network guard skips only that test. A single combined `pytest` (as CI runs it) gives 1411 passed, 9 skipped. Lesson: run the suites in one invocation before pushing.
  - **Downloads (verified TLS only; the user approved them)**: EasyOCR `devanagari.pth` (215 MB, Hindi + Marathi) plus `craft_mlt_25k.pth` and `english_g2.pth` in `D:\Installed\Caches\easyocr\model` (`EASYOCR_MODULE_PATH`, not in the repo). Six real official public PDFs in `data/raw/devanagari_public_docs/` (git-ignored; manifest with URLs and sha256 in its `README.md`). Not obtained: `www.jeevandayee.gov.in` (no connection), `www.policyholder.gov.in/uploads` (expired certificate, not bypassed), Finance Ministry host (404 page), NHA Adhikar Patra (HTML instead of PDF). A request to disable certificate checking was blocked and was not repeated.
  - **Findings**: the real PDFs' text layers are corrupted (wrong glyph maps; legacy font encodings), so they give no automatic OCR ground truth and a text-layer-first PDF path would feed garbage to extraction. One probe (page 1 of a Marathi GR, 200 dpi, `["hi","mr","en"]`, CPU) read headings correctly: 86 segments, 32 s, mean confidence 0.65, 26 below the 0.5 review threshold. A probe, not a benchmark: no reference transcription exists, no WER/CER claimed.
  - **Plan**: `docs/planning/phase4-expansion-plan.md` (decisions D1-D9, workstreams A-G, sequence, risks, what needs a human). Decision: expand, not shrink. #96, #105, #110, #111 stay open and are re-scoped around building the missing retrieval/ranking/multilingual-explanation capability; #112 is defined (context request, CRR, DPR). Decision comments were posted on #96, #105, #110, #111, #112.
- **Previous (2026-11-21, multilingual QA #94, #37, #35, #96 — uncommitted on `wave1/integration`):** full write-up and honest limits in `docs/evaluation/multilingual-qa.md`. Nothing here was reviewed by a native Hindi or Marathi speaker.
  - **#94 built**: `packages/kadi/kadi/injection.py` (shared) — `sanitise_for_prompt` removes invisible/reordering characters (ZWSP, BOM, bidi controls, tag characters, C0 controls; ZWJ/ZWNJ kept only between Devanagari characters) and `detect_injection_markers` scans a normalised view with English + Hindi + Marathi + romanised-Hindi phrases. Used by `kadi.extraction` (sanitised text goes to the model; hits are disclosed in `extraction_warnings`) and BillNyay `wrap_untrusted` (count-only log). It also closes a gap in the existing English detector (zero-width splitting, full-width Latin, bidi controls). 46 new tests, 8 mutations caught. Heuristic only: reworded/translated attacks and homoglyphs are not caught; phrase lists unreviewed.
  - **#37 mechanical audit built, QA not done**: `apps/api/app/evaluation/terminology.py`, `scripts/terminology_audit.py`, `scripts/terminology/dump_ts_copy.mjs`, `data/terminology/glossary.json` (UNREVIEWED), generated worksheet `docs/evaluation/terminology-audit.md`. Findings: 18 concepts rendered with more than one term in one language (e.g. Marathi शासकीय/सरकारी, Hindi अस्वीकृति/अस्वीकार/इनकार/निरस्त), 3 Hindi spelling-variant pairs (जाँच/जांच...), no Hindi-in-Marathi leakage, no untranslated strings, no placeholder mismatches; and the generated hi/mr appeal letters embed English grounds/statute text (53 of 58 stray Latin words) because the rule engine's output is English-only. A native-speaker reviewer must settle every item.
  - **#35 corpus only**: `data/evaluation/devanagari_ocr_corpus.jsonl` (24 invented hi/mr reference lines, 8 categories; scores through `evaluate_ocr(rows, hypotheses=...)`). No images and no OCR run: **Kadi's image OCR is `easyocr.Reader(["en"])`, so it cannot read Devanagari today**; supporting it needs reader-language changes and an EasyOCR model download (network, needs approval); Pillow here lacks Raqm so Devanagari cannot be rendered correctly; the real/self-donated documents half needs donors, consent and a retention decision.
  - **#96 not built**: SchemeSetu has no retrieval and produces no Hindi/Marathi text or citations, so there is nothing to verify; placeholder parity of the hi/mr strings is covered by the #37 audit (zero mismatches). No comment posted on the issue.
  - Verified 2026-11-21: `pytest packages` 755 passed, 6 skipped; `pytest apps/api` (with `PYTHONPATH=apps/api`) 648 passed, 3 skipped; Ruff gate, `lint-imports` 5/5, `ci_guardrails`, `check_eval_regression.py` pass. The audit script needs Node + root `npm install`.
- **Previous (2026-11-21, Phase 4.5 evaluation harnesses #107 and #115 — uncommitted on `wave1/integration`):** two new offline, deterministic harnesses on SYNTHETIC data, following the existing pattern (pure scorer in `apps/api/app/evaluation/`, wired to the production BimaNyay drafting path in `runner.py`, gated by the committed baseline). Details and honest limits in `docs/evaluation/phase4-harnesses.md` sections 7 and 8.
  - **#107 appeal completeness** (`appeal_completeness.py`): the issue's weighted checklist (patient 15 / policy 20 / clauses 30 / justification 25 / references 10 %) over the 75 BimaNyay GRO letters (25 CRMA scenarios x en/hi/mr). **Mean 0.888; the best a letter can reach today is 0.900**, because every template leaves the policyholder name unfilled (BYOD) and has no claim number (`ClaimDenialInput` has no such field): 75/75 letters fail those two checks, a disclosed gap not a bug. 6 letters cite an `UNVERIFIED` clause and are counted, not hidden.
  - **#115 hallucination rate and grounding score** (`grounding.py`): extracts amounts, policy numbers, clause references, percentages, day counts, dates and clinician assertions (en/hi/mr, Devanagari digits) and checks them against the letter's own facts plus a small team-stated static reference (not verified law). BimaNyay drafts: **0 ungrounded of 1,484 claims over 225 documents (hallucination 0.000, grounding 1.000)**, which is close to guaranteed for filled templates and works as a regression check only. The detector is validated on 18 hand-written letters with injected hallucinations (`data/evaluation/letter_grounding_synthetic.jsonl`): precision 1.000, recall 0.882 (tp 15, fp 0, fn 2; the two misses, an amount in words and a case-law citation, are kept on purpose). **No hallucination figure exists for LLM-written letters** (no labelled LLM output, no live Groq run).
  - Gate: `regression.py` now has 25 headline metrics and 10 dataset sizes; baseline regenerated (the 17 earlier metrics are unchanged). Verified 2026-11-21: `pytest apps/api` (with `PYTHONPATH=apps/api`) **631 passed, 3 skipped**; new tests `apps/api/tests/test_evaluation_appeal_grounding.py` (18), mutation-checked (six deliberate breaks, all caught after one missing test was added); Ruff gate, `lint-imports` 5/5, `ci_guardrails`, `check_eval_regression.py` all pass.
  - **Deliberately not built**: #105 (policy-clause retrieval), #110 (MRR) and #111 (RAG precision/recall) assume retrieval or ranking, which does not exist (SchemeSetu is rule-based; DaaviSetu has no retrieval step); #112 (CRR/DPR) needs a definition of a "context request" first. No comment has been posted on those GitHub issues.
- **Previous (2026-11-20, Wave 1 integration — branch `wave1/integration` @ `04acb3b`, 56 commits ahead of `main`, merge-base `cde50bc` = PR #161):** four parallel streams (plan `docs/superpowers/plans/2026-11-18-wave1.md`; per-stream handoffs in `docs/superpowers/handoff/wave1-*.md`) were merged in the order WS2, WS1, WS4, WS5, then the integrator glue commit registered `record_llm_event` as the resilient LLM client's observer. What each stream shipped:
  - **WS1 observability (ADR-023, `docs/operations/observability.md`)**: `app.telemetry` package; private-registry Prometheus `/metrics` (route-template labels, closed label sets, PHI-fuzz tested); OTel tracing (off by default, `OTEL_ENABLED=false`) with a `ScrubbingExporter` plus a collector scrub stage after a review found PHI (case id, query string, SQL parameters) in spans; `trace_id` in JSON logs; `docker-compose.observability.yml` + `infrastructure/observability/**` (Prometheus, Alertmanager, Loki, Tempo, OTel Collector, Grafana; loopback-only; 4 generated dashboards, 22 alert rules, SLO burn rates).
  - **WS2 LLM reliability (ADR-024)**: `packages/kadi/kadi/llm/` resilient client (timeout, jittered retries, per-model circuit breaker, optional `GROQ_FALLBACK_MODEL`, per-pipeline-run token budget, opt-in in-memory cache, overall deadline `LLM_TOTAL_DEADLINE_SECONDS`), observer hook, prompt-version registry, opt-in shadow runs; Kadi extraction and BillNyay `GroqClient` migrated with their offline fallbacks unchanged; offline CI evaluation regression gate (`scripts/check_eval_regression.py`, committed baseline, new `eval-regression-gate` CI job). It measures the offline paths on synthetic data, not LLM accuracy. Tests now forbid live network calls and clear `GROQ_API_KEY`.
  - **WS4-shell web shell**: root-layout shell (`apps/web/app/shell/`: skip link, header with language and theme controls, modal-dialog drawer, footer, `ModuleTabs` with WAI-ARIA keyboard model and `#module-<id>` deep links), view-transition navigation, static `manifest.webmanifest` (installability NOT verified; no service worker), `next/dynamic` code splitting, font fix (metric-matched fallbacks + latin-ext face) and a bottom-fixed demo banner. Recorded by the stream (Windows, Node 24.19, local Chrome): initial JS gzip KB `/` 254.24 -> 222.26, `/clinical-review` 201.87 -> 190.32 (the stream's own targets of 215 and 190 were missed; all routes remain above the 170 KB budget, ceilings ratcheted down); CLS on `/` 0.0964 -> 0 (lhci, 3 runs) and 0 across 375/768/1024/1280 with the demo banner.
  - **WS5-shell mobile shell**: `react-native-web` browser preview (`npm run web`, dev-only; not device-faithful), themed shell (header, custom animated tab bar, status bar, navigation theme), `Button`/`Card` on the motion system, `Skeleton`/`EmptyState`, real font-family helper (`src/theme/fontFamily.ts`, Devanagari uses the system face), `useAppFonts` 6 s timeout, `Pressable`/`Reveal` fixes. The motion system stays on React Native `Animated`; `react-native-reanimated` and `react-native-gesture-handler` were removed from `package.json` (re-adding needs a concrete screen, a measurement and a budget ruling). Android export 2,397,558 B against the new 2,600,000 B budget (was 2,900,000).
  - **Measured by me on 2026-11-20 on the merged branch** (Windows, Python 3.11 `.venv` after `pip install -r apps/api/requirements.txt`; the existing venv predated WS1 and lacked `prometheus_client`): `pytest packages` **709 passed, 6 skipped**; `pytest apps/api` (with `PYTHONPATH=apps/api`, as CI sets it) **611 passed, 3 skipped** after the wiring-test fix below (609 passed / 1 failed before it); web `npm test` **233/233**, web lint 0; mobile `npm test` **194/194**, `tsc --noEmit` 0; `lint-imports` 5 kept, 0 broken; `scripts/ci_guardrails.py` all passed; `npm run check:generated` 3/3.
  - **Fixed 2026-11-20 (uncommitted) — it had been a test-isolation bug, not a runtime defect**: `apps/api/tests/test_llm_metrics_wiring.py::test_resilient_client_events_reach_prometheus_llm_metrics` passes alone but fails in the full run, because `test_billnyay_llm_client.py` calls `clear_llm_observers()` and that wipes the registration made once when `app.main` is imported. Fix applied in `test_llm_metrics_wiring.py`: an autouse fixture re-registers the recorder (idempotent), and a new test checks the import-time registration in a fresh subprocess. Also: `test_telemetry_tracing.py::test_importing_telemetry_does_not_import_opentelemetry_sdk` spawns a subprocess and fails when `PYTHONPATH=apps/api` is not set (run `pytest apps/api` with it set).
  - **Also re-run and passing on 2026-11-21**: web `tsc` 0, lint 0, `next build` OK (after deleting a stale gitignored `.next`; a first build failed on stale generated types, and as WS4 saw, Next's upgrade-nudge text can abort a build that passes on re-run), `check:web-budget` PASS (`/` 222.26, `/clinical-review` 190.32, `/_not-found` 179.84, `/_global-error` 171.94 gzip KB), mobile Android export 2,397,694 B vs 2,600,000 B budget PASS, root `npm test` 61/61, Ruff gate clean, `docker compose config` for the base and observability files; against the already-running `arogya-obs` stack: `amtool check-config` accepts the Alertmanager config, Prometheus has 5 rule groups / 22 rules all healthy, Grafana health 200.
  - **Not re-run by me / not verified**: Lighthouse; the CI workflow on GitHub (neither the new `eval-regression-gate` job nor the WS0 jobs have ever run there; no PR is known to exist, GitHub not checked); anything on a device or emulator; real Groq (retry, breaker, fallback and token accounting are unproven against the live API); dashboard panels visually, the containerised API log path (fluentd driver on the real API's logs) and LLM metric series from real traffic (the WS1 stack was verified live on 2026-11-19 by the controller only for images, health, rules, scrape, trace scrubbing and one Loki line); View Transition visuals, reduced motion, screen readers and PWA install on web; hi/mr copy added by WS4 (flagged `NEEDS NATIVE-SPEAKER QA`).
  - **Still open from the plan**: whole-wave review, `CHANGELOG.md` entry, and the single PR to `main` (plan "Review and integration"). Wave 2 (WS3 platform: job queue + SSE, k6, chaos, SBOM/cosign, policy-as-code; WS6 anomaly detection) and Wave 3 (page-by-page UI loops) have not started. A stray untracked `apps/api/test_temp.db-journal` is left over from a test run (safe to delete, do not commit).
- **Previous (2026-10-21, per-page design pass — page 1: `/` landing + intake):** The user asked for one page at a time with approval between pages. Page inventory: (1) `/` landing + intake — done; (2) `/` case-processing flow (stream visualizer, case timeline, claim pack, safety banner, entity review); (3–7) the five module tabs BillNyay, DaaviSetu, BimaNyay, SchemeSetu, DawaCheck; (8) `/clinical-review`; (9) demo banner/controls; (10) no `not-found`/`error` route exists yet. Page 1 removed fabricated content from the uncommitted 2026-10-20 pass (fake clinician + MCI number, "₹14.8 Cr reclaimed", "WASM/100% client-side", "Max 60MB", "Devanagari OCR", dead "Form VI" button) and rebuilt the landing in `apps/web/app/components/landing/`. All reference counts come from `app/lib/referenceSnapshot.ts`, test-locked to the packaged data. Verified: web lint 0, tsc 0, `next build` OK, web tests 138/138; browser-checked desktop 1440 and mobile 375 (no horizontal scroll), light and dark. Not verified: reduced-motion emulation (code path only); Hindi/Marathi landing prose is English pending native-speaker review; module descriptions in `translations.ts` (shown on the module cards) still overstate some capabilities — page 3–7 work. Page 2 (case-processing flow on `/`) done 2026-10-21: one "Your case" workspace (`#case-desk`) holding the stage tracker (indeterminate bar, no fake percentage), safety card, duplicate questions, Claim Pack and the case history. Browser-verified against a real local API (fresh SQLite, demo mode): upload → stages → 4 timeline events → duplicate question answered → Claim Pack password mismatch shown; add-document in-progress state sampled; light, dark, 1440 and 375 px. Not exercised in the browser: lost/timed-out stream and safety escalation cards (no active safety rules on the test DB). Known, deferred to page 9: the sticky demo banner overlaps content under the header on mobile. Page 3 (BillNyay tab) done 2026-10-21: action tiles, per-line audit list with bars and a status-based composition chart (`composeAudit`, unit-tested) replacing a misleading "% Inflation Flagged" bar; appeal letter as a paper document; plausibility facts list. Browser-verified against the local API with the synthetic Scenario-A bill (audit 9 lines, offline-template appeal, plausibility), light/dark, 1440/375 px, and the no-case empty state. Web: lint 0, tsc 0, build OK, 140/140 tests. Not exercised: an appeal with an attached clinician statement, and a failed PDF download. Other module views still use the old `card card-glass` shell until their pages. Page 4 (DaaviSetu tab) done 2026-10-21: three-step flow, honest labels ("Form VI" was wrong — the PDF is an Annexure-B-style pre-auth request), optional estimated-cost input (API already accepted it), readable structured errors via `normalizeErrorDetail`. Browser-verified against the local API: Scenario-B document → readiness 7 items (5 found / 1 needs a doctor / 1 not found) → form filled from the document; a receipt with no hospital/diagnosis → readable 422 listing the missing fields → recovered by typing them; light/dark, 1440/375 px. Web: lint 0, tsc 0, build OK, 141/141. Not exercised: PDF/ZIP downloads, password-protected download and unlock, institution playbook, doctor fact confirmation. Page 5 (BimaNyay tab) done 2026-10-21: rule score no longer shown as a probability percentage (now "rule-based starting estimate, NN / 100", test-guarded), deadlines disclose they are counted from today, `legal_remedy` shown per conflict, grouped form with denied-share bar, tablist for the three drafts. Browser-verified against the local API with the Scenario-D details, both unlinked and linked to an uploaded case (clinical review panel + "no finalized statement" notice), light/dark, 1440/375 px. Web: lint 0, tsc 0, build OK, 144/144. Hindi/Marathi `reversalScore` strings may still say "probability" — needs native-speaker review. Page 6 (SchemeSetu tab) done 2026-10-21: fixed the state select that showed Maharashtra while sending "" (all states/UTs now), removed an unsourced "1,356 procedures" claim, made category/medical need optional and labelled "not used to decide" (the engine decides on state only), and shows each result's decision basis. Browser-verified against the local API: Maharashtra → PM-JAY verification needed + MJPJAY provisionally eligible; Karnataka → PM-JAY only; opt-in income save on a case → background check queued; light/dark, 1440/375 px. Web: lint 0, tsc 0, build OK, 147/147. Page 7 (DawaCheck tab) done 2026-10-21: removed an unverified legal claim (DPCO offence / mandatory generic display), added a shared per-unit `PriceBar` (manual check + case medicines), basis note on manual results, labelled fields, token → meaning translator list. Browser-verified against the local API: Dolo 650 ₹33 per strip of 15 → ₹2.20/tablet within ₹2.30; Augmentin 625 ₹25/tablet → above (+24.38%); unknown medicine → refusal with the "not exempt" caveat; TDS explained, QHS listed as unknown; a receipt case → Paracetamol ₹30 for 10 → ₹3.00/tablet above; light/dark, 1440/375 px. Web: lint 0, tsc 0, build OK, 150/150. Not exercised: human-reading tasks (flag/assign/readings). Page 8 (`/clinical-review`) done 2026-10-21: new shell, sign-in split, profile card, descriptive tabs, queue | detail split view, audit timeline; "Medical Adjudication Portal" label removed. Browser-verified against the local API: registered a synthetic reviewer (one-time credential shown, "self-declared — not verified"), assigned a BillNyay review to it from a patient tab, refreshed the queue, opened it, declared independence, accepted, opened the shared evidence (patient name redacted) and statement editor; Transcriptions and Safety tabs load; light/dark, 1440/375 px. Web: lint 0, tsc 0, build OK, 150/150. Not exercised: drafting/finalizing a statement, fact confirmations, safety-rule approval and retirement. Inner section components (StatementEditor, EvidencePanel, FactConfirmations, ReviewSummary, SafetyTab internals) kept their existing layout. Page 9 (demo banner and controls) done 2026-10-21: banner no longer sticky (it covered content under the header on phones) with a persistent header "Demo" pill on both routes; scenario cards, persona credential cards, Simulated/Real grouping. Browser-verified against the local demo API with the generated operator key: reset (1 demo case removed, 2 safety rules restored, 4 personas issued), Scenario A loaded through the real pipeline, Scenario D loaded and the URGENT FAST safety escalation card rendered (the page-2 state that was previously unexercised); light/dark, 1440/375 px. Web: lint 0, tsc 0, build OK, 150/150. Page 10 (not-found and error pages) done 2026-10-21: `not-found.tsx`, `error.tsx` (Next 16 `retry`), `global-error.tsx`, shared `StatusPage`. Browser-verified: an unknown URL returns HTTP 404 with `noindex` and the designed page; a temporary throwing route (created and deleted) showed the error boundary without leaking the message, and Try again works; light/dark, 1440/375 px. `global-error` verified by type-check and build only. Web: lint 0, tsc 0, build OK, 153/153. **All ten pages of the design pass are complete.** *(Corrected 2026-11-20: this pass was later committed as `b2ba9a3` (2026-10-21) and is in `main` via PR #159; this line used to say nothing was committed.)* Open follow-ups: Hindi/Marathi review of new and changed copy (landing prose is English-only; hi/mr `reversalScore` still says "chance"); the reviewer workspace's inner components (StatementEditor, EvidencePanel, FactConfirmations, SafetyTab internals) kept their layout; module tabs still use emoji icons in `ModuleTabs.tsx`.
- **Previous (2026-10-20, Design Refinement — Sovereign Editorial & System-Wide Light Mode Overhaul):** Systematic refinement to eliminate cyberpunk/neon AI aesthetics and resolve broken light mode across Web (`apps/web`) and Mobile (`apps/mobile`). Refined Stitch MCP design system (`projects/10088274222863233022`, Design System `assets/14841168233921936765`, and screen `88d1182e3aee4c08a06e1b5762442414`). Established warm ivory canvas (`#F7F6F2`), primary white (`#FFFFFF`), soft sage (`#E9EEE7`), deep forest green (`#244C3A`), graphite text (`#252A27`), secondary text (`#69716B`), muted architectural border (`#E2E5DF`), restrained brass (`#A58A57`), and terracotta danger (`#B85D43`) in light mode; and deep forest-black (`#151B18`), elevated moss-slate (`#1D2520`), secondary forest shadow (`#252F28`), soft sage accent (`#A7BBA6`), clean linen text (`#F0F1EB`), mineral secondary text (`#B0B8B0`), subtle border (`#354139`), and muted brass (`#C2AD7D`) in dark mode. Eliminated all neon halos, cyber cyan/indigo gradients, and glowing card outlines. Fixed root causes of light-mode defects: added synchronous `<script>` in `layout.tsx` to restore `arogyarakshak_theme` before paint, replaced hardcoded dark inline styles with `.nested-surface-box` and semantic CSS variables, wired `useTheme` into `/clinical-review` with workspace theme toggle, and updated mobile palette in `colors.ts` and `HomeScreen.tsx`. Verification: 133/133 web tests passed, Next.js build clean (Turbopack 236ms), 126/126 mobile tests passed, mobile type-check clean (0 errors), 8/8 CI guardrails passed, real browser screenshots inspected in both themes across Landing, Console, Uploader, and Clinical Review.
- **Previous (2026-10-20, Sovereign UI/UX Transformation & Cinematic Scroll Storytelling):** Comprehensive creative overhaul driven by Stitch MCP design system (`projects/10088274222863233022`, Design System `assets/14841168233921936765`, and screen `906bc2f99ad24ea595765a574f7df11e`). Implemented editorial typography with Devanagari ambient watermark (`आरोग्यम् परमं भाग्यम्`), DPDP enclave badge, and statutory stat micro-grid. Implemented 4-Phase Cinematic Forensic Lifecycle narrative (*Raw Chaos* → *Translucent Lens* → *Benchmark Sync* → *Statutory Remedy*), Master Interactive Adjudication Console with live line-item discrepancy waterfalls for Scenarios A, B, and C, Recoverable Clawback banners, and a Statutory Foundations Bento Grid (Section 45, MCI/FRCS Clinical Governance, IRDAI 1-Hour Mandate, DawaCheck Jan Aushadhi generic arbitrage). Added mouse-tracking pointer-responsive specular illumination. Added Benchmark Coverage Gauge in BillNyay. Upgraded Mobile HomeScreen with 4-stage narrative chips and statutory authority pills. Verification: 133/133 web tests passed, Next.js build clean (Turbopack), 126/126 mobile tests passed, mobile type-check clean, 8/8 CI guardrails passed, full browser subagent session recorded (`cinematic_storytelling_demo_1792519190773.webp`).
- **Previous (2026-10-20, engineering closeout & restructuring verification — PR #158, commit `3e154d7`):** Complete verification of engineering foundation and modular restructuring pass. Backend suite: 1,119 passed, 7 skipped; web 133 passed, lint 0, tsc 0, build OK; mobile 126 passed, tsc 0; contracts 5/5 kept; guardrails 8/8 passed. CI: 11/11 passing runs on GitHub Actions. Browser verified: clinical reviewer workspace (`/clinical-review` — credential sign-in, error handling, reviews/transcription/safety tabs, reviewer registration). Measured production source: backend 177 files (26,915 lines), web 67 files (10,488 lines), mobile 68 files (7,679 lines); all oversized route/model/screen files split into cohesive sub-modules. Blockers: local Docker engine stopped (local container run / live backup-restore drill blocked). Full report: `docs/architecture/restructuring-2026-10.md` and `docs/architecture/engineering-foundation-2026-10.md`.
- **Previous (2026-10-19, engineering foundation pass — ADR-018…021, branch `arch/engineering-foundation`):** application service layer + import-linter contracts, Alembic migrations, persisted document-job state with restart reconciliation, production-profile refusal, request ids / JSON logs / hardening headers / liveness vs readiness, FastAPI 0.148 + Starlette 1.9 + python-multipart 0.0.32 + Next.js 16.4.2 (pip-audit and web `npm audit` clean), multi-stage images, kustomize base, CI security workflow. Full report: `docs/architecture/engineering-foundation-2026-10.md`.
- **Previous (2026-10-19, explanation trail — ADR-017):** every finding (BillNyay line, DawaCheck medicine, DaaviSetu readiness item, BimaNyay deadline) now carries a deterministic, no-LLM `explanation` (evidence + provenance, exact rule/row, trust, what could not be determined, "not recorded"). **Backend 1043 passed, 6 skipped; web 106; mobile 126; web lint 0, tsc 0; mobile type-check 0; CI Ruff gate OK.** Browser-verified on SQLite demo mode (Scenario C and A, DaaviSetu readiness); BimaNyay UI and mobile not run in a browser/device.
- **Latest (2026-09-30, Scenario E — Health-a-thon diabetes workflow):** demo Scenario E adds a paperwork-only diabetes admission path on existing machinery (upload → Kadi extraction → DaaviSetu readiness with a diabetes demo playbook → doctor confirmation of one clinical fact → missing-document list). Changes: `demo/documents/E_diabetes_admission_note.txt`, `DEMO_PLAYBOOK_DIABETES` in `apps/api/app/clinical/demo.py`, `SCENARIOS["E"]`, route accepts `E`, web tab mapping + playbook ID display, one new test. **Backend 1012 passed, 6 skipped; web 93, lint 0, tsc 0; guardrails 8/8.** Browser-verified on SQLite with rule-based extraction (not Postgres, not Groq, not mobile). The checklist wording is unsourced and needs clinical-lead sign-off.
- **Previous (2026-09-27, release-candidate pass — committed on `viraj-dev` as b0cd0eb..576abd1, merged to `main` via PR #149):** price-basis correctness in DawaCheck **and** BillNyay (ADR-012), a Postgres-only FK bug fixed (DaaviSetu doctor confirmation) and FK enforcement added to the test DB, demo kit controls (status / reset / Load Scenario A–D, DEMO MODE banner, "What is simulated?"), case timeline, "add a document to this case", honesty fixes across web/mobile, README + `docs/JUDGE_DEMO.md`. Totals: **1011 passed, 6 skipped backend, 93 web, 115 mobile**; web lint 0 / build OK; mobile type-check 0; CI Ruff gate OK; guardrails 8/8. **Runtime-validated:** PostgreSQL 16 (local API against the compose Postgres) and the full docker-compose stack (postgres + api + web images) — `scripts/demo_runtime_smoke.py` 49/49 on both; browser (containerised web: demo reset, Scenario A/C, BillNyay basis, reviewer workspace sign-in). **Not validated:** Android device/emulator (none installed), real Groq (no key configured).
- **Earlier (2026-09-27, demo-hardening pass — committed on `viraj-dev` (2eabd17..7a30f45)):** OCR trust pipeline hardened (single medicine trust gate; no uncertain reading dropped), plausibility honesty, four-eyes safety-rule retirement, explicit "Safety check unavailable", mobile processing lifecycle, deterministic demo kit (`demo/`). Current totals: **922 passed, 6 skipped backend, 88 web, 109 mobile**, mobile type-check 0 errors, web lint 0, web build OK, CI Ruff gate OK, CI guardrails 8/8. **Not validated:** mobile on a device/emulator (none available), Postgres (Docker engine did not start), real Groq path (no key configured).
- **Primary Focus (2026-09-15):** Phase 4 hardening — anti-fabrication UI fixes, lightweight security hardening (rate limiting, case-id entropy; full authentication deliberately deferred, see ADR-008), a DawaCheck prescription-shorthand translator, SchemeSetu regional state-name normalization, Hindi/Marathi BillNyay appeal letters, and an E2E latency monitoring harness (#116).
- **Known accepted risks (disclosed, not hidden):** no authentication layer (ADR-008); mobile dependencies carry unresolved advisories pending a major Expo SDK upgrade (see `npm audit` in `apps/mobile`); the evaluation harness now covers entity resolution, latency and (2026-10-19, synthetic data only) BMA, PEA, billing-anomaly P/R/F1, CRMA, an OCR WER/CER utility and DawaCheck price mapping — see `docs/evaluation/phase4-harnesses.md`. Those numbers are development-set figures on hand-written data, not real-world accuracy; CFMA and real-document OCR WER/CER remain unmeasured.
- **Active Blockers:** None for currently assigned work. The order-dependent wiring test failure found on 2026-11-20 is fixed.

---

## 3. Product / System Overview

ArogyaRakshak addresses five critical healthcare friction points through non-overlapping, harmonized modules connected by **Kadi**:

```mermaid
flowchart TD
    Doc["Patient Documents<br/>(Bill / Prescription / Denial Letter / Policy)"] --> Kadi["KADI Shared Intelligence Layer<br/>OCR · Entity Extraction · Rule-based Cross-Script Resolution<br/>(+ optional IndicSBERT; IndicXlit not used — ADR-006)"]
    
    Kadi <--> BN["1. BillNyay<br/>Hospital Bill Audit vs CGHS"]
    Kadi <--> DS["2. DaaviSetu<br/>Pre-Claim Form Automation"]
    Kadi <--> BMN["3. BimaNyay<br/>Denial Dispute & IRDAI Appeal Tracker"]
    Kadi <--> SS["4. SchemeSetu<br/>PMJAY / MJPJAY Welfare Eligibility"]
    Kadi <--> DC["5. DawaCheck<br/>Medicine Pricing & Generic Substitutes"]
```

1. **BillNyay (`packages/billnyay`)**: Audits hospital bills line-by-line against Central Government Health Scheme (CGHS) benchmark rates; drafts dispute representation letters to hospital billing management.
2. **DaaviSetu (`packages/daavisetu`)**: Pre-claim automation pre-populating cashless pre-authorization forms and reimbursement claim packages for major private insurers.
3. **BimaNyay (`packages/bimanyay`)**: Post-denial dispute engine auditing claim repudiations against the **IRDAI Master Circular (May 29, 2024)**; auto-generates 3-tier appeals (GRO, Bima Bharosa, Ombudsman Form VI) and tracks statutory SLAs.
4. **SchemeSetu (`packages/schemesetu`)**: Reports provisional **PMJAY** (national) and **MJPJAY** (Maharashtra) eligibility from official criteria cited in `schemesetu/thresholds.py`. Income is non-determinative (neither scheme defines an income ceiling); PMJAY is always `ambiguous` because its criteria (SECC-2011 listing, ASHA/AWW/AWH family, age 70+) are not collected. Empanelled-hospital location is *(planned — not implemented)*.
5. **DawaCheck (`packages/dawacheck`)**: Verifies medicine MRP against NPPA Schedule-I price control caps; says where to look for a cheaper generic (ADR-081).
6. **Kadi (`packages/kadi`)**: Central shared intelligence layer providing unified document parsing, entity resolution (edit distance, rule-based cross-script phonetics, optional **IndicSBERT** semantic matching; **IndicXlit** is not used — see ADR-006), ABDM FHIR bundle import, a case graph projection and consent-bounded module auto-triggering.

---

## 4. Architecture Snapshot

- **Backend Gateway (`apps/api`)**: FastAPI async application running under Uvicorn. Implements versioned `/api/v1` routing, async database engine (`asyncpg`), and real-time Server-Sent Events (SSE) status streams.
- **Database & Search**: PostgreSQL 16 (pgvector image; no vector columns or similarity queries are used). No FAISS/pgvector code exists (the unwired `kadi/vector_store.py` scaffold was removed 2026-10-19 as dead code). Entity-resolution candidates are blocked by case and entity type instead (ADR-006).
- **LLM Reasoning**: Groq API cloud client (Target model: `openai/gpt-oss-120b`). Deprecated models (`llama3-70b`) are strictly barred.
- **Frontend Clients**:
  - `apps/web`: Next.js 16 App Router, React 19, TypeScript, Vanilla CSS design tokens (Mobile-first, 320px–1280px+, WCAG 2.1 AA).
  - `apps/mobile`: React Native with Expo (TypeScript), client-side document scanner camera.
- **Privacy Architecture**: **Bring-Your-Own-Document (BYOD)**. Uploaded documents exist only in temporary RAM during extraction and are immediately expunged. Zero persistent storage of raw patient documents.

---

## 5. Repository Map

```text
arogyarakshak/
├── apps/
│   ├── api/                     # FastAPI backend application
│   │   ├── app/api/v1/          # Versioned REST endpoints (kadi, billnyay, bimanyay, etc.)
│   │   ├── app/config.py        # Pydantic Settings (DATABASE_URL, GROQ_MODEL)
│   │   ├── app/database.py      # SQLAlchemy async session management
│   │   ├── app/main.py          # FastAPI lifespan, CORS, and error handlers
│   │   ├── app/models.py        # Database ORM models (kadi_cases, bimanyay_cases, etc.)
│   │   └── tests/               # Backend integration test suite (test_api.py)
│   ├── web/                     # Next.js 16 App Router frontend application
│   │   ├── app/components/      # Mobile-first components & module views
│   │   ├── app/{generated,shared}/ # Vendored from packages/ (tokens.css, api-client, i18n); never hand-edit
│   │   ├── app/motion/          # WS0 motion system (+ (dev)/motion-lab, 404 in production)
│   │   ├── app/globals.css      # Design tokens, fluid typography, touch targets
│   │   ├── app/page.tsx         # Trilingual dashboard with BYOD intake & SSE stream
│   │   └── package.json         # React 19, Next.js dependencies
│   └── mobile/                  # React Native / Expo client (Expo SDK 58, `expo ~58.1.1`, TypeScript, BYOD scanner)
│       #   (src/generated, src/shared = vendored from packages/, never hand-edit; src/motion = WS0 motion system)
│       ├── App.tsx              # Root component (SafeArea, Theme, Navigation)
│       ├── src/api/             # Shared REST API client matching backend
│       ├── src/components/      # Accessible UI primitives (>= 44px)
│       ├── src/navigation/      # BottomTab + RootStack navigators
│       ├── src/screens/         # HomeScreen, CameraScanScreen, module shells
│       ├── src/services/        # Scanner service & BYOD upload payload
│       ├── src/theme/           # WCAG AA light/dark design tokens
│       └── src/translations/    # Trilingual dictionary (EN, HI, MR)
├── packages/                    # Python domain libraries (installed via pip -e)
│   ├── kadi/                    # Shared context: extraction, vector store, OCR
│   ├── billnyay/                # Hospital bill audit (5-agent reasoning chain)
│   ├── daavisetu/               # Pre-claim cashless pre-auth form generator
│   ├── bimanyay/                # Claim denial dispute & IRDAI appeal tracker
│   ├── schemesetu/              # PMJAY/MJPJAY rule-based eligibility (no RAG, no embeddings)
│   └── dawacheck/               # NPPA Schedule-I price verification & generics
├── packages/design-tokens|api-client|i18n  # TypeScript source packages (WS0, ADR-022): vendored, not installed
├── scripts/                     # Root Node tooling: sync-shared, generate, run-checks, run-tests, build-checks/ (+ Python helpers)
├── package.json                 # Root tooling only (tsx, openapi-typescript, @lhci/cli); no workspaces
├── data/                        # Government rate schedules (CGHS) and raw test sets
├── docs/                        # Complete documentation portal (architecture, guides, ADRs)
│   ├── architecture/            # Repository structure, components, data flow
│   └── ...                      # Development, API, and configuration guides
├── .github/                     # Workflows (ci.yml), templates, CODEOWNERS
├── PROJECT_CONTEXT.md           # Authoritative living engineering memory (this file)
├── AGENTS.md                    # Master operational manual for AI coding agents
├── CONTRIBUTING.md               # Contributor onboarding & lifecycle guide
├── docker-compose.yml           # Multi-service container orchestration
└── .env.example                 # Environment variable template
```

---

## 6. Technology Stack

| Layer | Component | Version / Provider | Notes |
|---|---|---|---|
| **Language Runtime** | Python | `3.11.x` | Production runtime & CI standard. |
| **Language Runtime** | Node.js | `20` | CI and web container; one Lighthouse CI job uses 22. |
| **Backend Framework** | FastAPI | `0.148.0` | Asynchronous REST & SSE endpoints. |
| **Database ORM** | SQLAlchemy | `2.0.38` | Async sessions with `asyncpg`. |
| **Database** | PostgreSQL | `pg16` | Containerized with `pgvector/pgvector:pg16`. |
| **Vector Engine** | FAISS | *planned* | No code (the unwired scaffold was removed). |
| **LLM Inference** | Groq API | `openai/gpt-oss-120b` | High-throughput cloud inference. |
| **Cross-Script Matching** | Rule-based (Kadi) | — | Devanagari romanization + Indic phonetic keys. IndicXlit is not used (#29). |
| **Embeddings** | IndicSBERT | L3Cube Pune, optional | Cross-lingual similarity; off unless `KADI_SEMANTIC_MATCHING=true`. |
| **Web Client** | Next.js | `16.4.6` / React `19.2.4` | App Router, mobile-first, trilingual UI. |
| **Mobile Client** | Expo / React Native | SDK `52` / `0.76.7` | Camera capture; no notifications; not published or device-tested. |

---

## 7. Implemented Features

| Feature | Status | Location | Documentation | Automated Tests |
|---|---|---|---|---|
| **Kadi Entity Extraction** | Complete | `packages/kadi/kadi/extraction.py` | `packages/kadi/README.md` | Yes (`test_api.py`) |
| **Kadi Vector Store** | Not implemented (scaffold removed 2026-10-19) | — | `docs/architecture/components.md` | — |
| **Kadi OCR Engine** | Complete | `packages/kadi/kadi/ocr/ocr_parser.py` | `packages/kadi/README.md` | Yes (`test_ocr.py`) |
| **BillNyay 5-Agent Pipeline** | Complete (all 5 agents wired) | `packages/billnyay/billnyay/agents/`| `packages/billnyay/README.md` | Yes (`test_agents.py`, `test_api.py`) |
| **DaaviSetu Pre-Auth Generator** | Complete | `packages/daavisetu/daavisetu/generator.py` | `packages/daavisetu/README.md` | Yes (`test_daavisetu.py`) |
| **SchemeSetu Eligibility Agent** | Complete (rule-based, not RAG) | `packages/schemesetu/schemesetu/agent.py` | `packages/schemesetu/README.md` | Yes (`test_schemesetu.py`) |
| **DawaCheck NPPA Benchmarking** | Complete | `packages/dawacheck/dawacheck/checker.py` | `packages/dawacheck/README.md` | Yes (`test_dawacheck.py`) |
| **SSE Real-Time Stream** | Complete | `apps/api/app/api/v1/endpoints/kadi.py` | `docs/architecture/data-flow.md` | Yes (`test_api.py`) |
| **FastAPI Gateway & Models** | Complete | `apps/api/app/` | `apps/api/README.md` | Yes (`test_api.py`) |
| **BimaNyay IRDAI Engine** | Complete | `packages/bimanyay/` | `packages/bimanyay/README.md` | Yes (`test_bimanyay.py`, `test_api.py`) |
| **Mobile-First Trilingual Web App**| Complete | `apps/web/` | `docs/architecture/repository-structure.md` | Yes (`npm run lint`, `npm run build`) |
| **ArogyaRakshak Mobile App** | Implemented; not device-tested or published | `apps/mobile/` | `docs/architecture/bimanyay-and-mobile.md` | Yes (`npm test`) |
| **Clinical Review Layer (ADR-011)** | Complete (no registry verification — adapter reports unavailable) | `packages/kadi/kadi/clinical_review/`, `apps/api/app/clinical/`, `endpoints/clinical_*.py` | `docs/architecture/clinical-review.md` | Yes (`test_clinical_review.py`, `test_clinical_security.py`, `test_clinical_demo_scenarios.py`) |
| **Clinical Safety Governance** | Complete (rules are a disclosed floor) | `kadi/clinical_review/safety.py`, `app/clinical/safety_service.py` | same | Yes (`test_clinical_safety.py`) |
| **Human OCR Resolution** | Complete (text-only, no image retention) | `kadi/clinical_review/transcription.py`, `app/clinical/transcription_service.py` | same | Yes (`test_clinical_transcription.py`) |
| **BillNyay Clinical Plausibility** | Complete (not a necessity determination) | `packages/billnyay/billnyay/plausibility.py` | same | Yes (`test_plausibility.py`) |
| **DaaviSetu Preauth Readiness & Private Playbooks** | Complete (no approval claims) | `packages/daavisetu/daavisetu/readiness.py`, `app/daavisetu_playbooks.py` | same | Yes (`test_readiness.py`, `test_daavisetu_readiness.py`) |
| **Price basis (DawaCheck per unit, BillNyay per day/visit/bottle)** | Complete (convert only from stated counts, else "cannot compare") | `packages/dawacheck/dawacheck/price_basis.py`, `packages/billnyay/billnyay/rate_basis.py`, `kadi.line_items.ground_medicine_source_lines` | ADR-012 | Yes (`test_price_basis.py`, `test_rate_basis.py`, `test_dawacheck_price_basis_pipeline.py`) |
| **Case timeline** | Complete (persisted records only) | `packages/kadi/kadi/timeline.py`, `apps/api/app/case_timeline.py`, web `components/workspace/TimelineExplorer.tsx` | `clinical-review.md` §10.7 | Yes (`test_case_timeline.py`, `test_case_timeline_api.py`) |
| **Demo kit controls** | Complete, demo-only | `apps/api/app/clinical/demo_control.py`, `endpoints/clinical_demo.py`, web `components/demo/*` | `docs/JUDGE_DEMO.md`, `demo/README.md` | Yes (`test_demo_control.py`, `scripts/demo_runtime_smoke.py`) |


---

## 8. Current Work

### Task (2027-01-02) — Simpler functions (K8, branch `refactor/simplify-complex-functions`)
Cyclomatic complexity by ruff (C901) before; each of the five, and every function made from them, is at 9 or less now:

| Function | Before | Where to look now |
|---|---|---|
| `audit_claim_denial` | 43 | one rule for each type of decision in `_RULE_BY_WORD` and `_RULE_BY_NAME` (`bimanyay/clause_auditor.py`). A new type is one function and one line there |
| `parse_fhir_bundle` | 33 | `_BundleReader`, one method for each resource (`kadi/fhir_import.py`) |
| `resolve_billed_price` | 27 | `_declared_price` and `_stated_price` (`dawacheck/price_basis.py`) |
| `assess_clinical_plausibility` | 20 | `_compare`, then one function for each verdict (`billnyay/plausibility.py`) |
| `_Reader.do` | 19 | `_OPERATORS`, one method for each PDF operator (`daavisetu/drawn_text.py`) |

- **How it was checked:** old and new code ran on 410,008 made-up inputs that reach every line of both, and gave the same answer or the same error. Eleven mistakes put in on purpose were all noticed. No existing test was changed.
- **Found on the way:** `1e999` and `NaN` in a request gave a server error; see `docs/development/troubleshooting.md`.
- **Left alone:** `double_metaphone` (47, a published algorithm), two scripts (36 and 25), and readers with a score on the scorecard, whose score would then count as older than the code.

### Task (2027-01-02) — Telling alike names apart (K7, branch `feat/kadi-harder-name-pairs`)
- **Where:** `kadi/resolution/same_name.py` (the doubts), the choice between candidates in `resolver.py`, `_NUMBERED` in `similarity.py`, `joined_names` in `evaluation.py`, `scripts/evaluate_entity_resolution.py --official-lists`. Decision: ADR-086.
- **Rules to keep:** a doubt is asked, never joined, whatever the score; a conflict with any name already joined counts; answers to doubts do not move the thresholds.
- **Scores:** wrong joins on the unseen pairs 10 of 65 before, 1 after (then fixed); on a second unseen set 8 of 60 before, 0 after. Details in `docs/evaluation/entity-resolution.md`.
- **Open:** the labels need a clinician's or pharmacist's eye. No real papers were used. Stored cases are not looked at again. A typing error in a consonant now costs a question.

### Task (2027-01-01) — Where an answer comes from (S8, branch `feat/schemesetu-source-tracing`)
- **Done:** `source_pages.py` (is a page still as it was read), `source_words.py` (what each source says, three languages), `data/source_pages.json` (fingerprints), `scripts/check_scheme_pages.py` (compare by hand), the warnings and "Where this answer comes from" on web and phone, the release check. Decision: ADR-085.
- **Rule to keep:** the app and CI never contact the official sites. A changed page never changes an answer by itself; a person reads it and sets `retrieved_on`.
- **Checked:** tests first; tried in the web app (English, Marathi, narrow screen) and the phone's browser build with an invented change, a page made to look gone and a shortened period.
- **Open:** `--fetch` has not been run against the real sites (the maintainer's decision). The two press releases and the Jalna page need one new reading before they can be compared, and before 12 March 2027. Hindi and Marathi words are unreviewed. Phone bundle: 5,344 B left.

### Task (2027-01-01) — One case, one set of facts (K6, branch `feat/kadi-one-set-of-facts`)
- **Where:** the two new keys in `kadi/claim_facts.py`, the list of states checked in `app/services/claim_facts.py`; the shared rules in `packages/api-client/src/reuse.ts`; `knownPlan` in the twin files `coverage.ts`; web hook `hooks/useCaseFacts.ts`; phone `hooks/useClaimFacts.ts` with `services/factLoads.ts`.
- **Rules to keep:** a known value stands in an ordinary field and what the person types wins (`{...empty, ...known, ...typed}`); the state is offered and still confirmed; a new fact needs a label in `ClaimDetails.tsx` (web) and `services/claimFacts.ts` (phone).
- **Also fixed:** a changed fact that no appeal rests on (for example the hospital's city) no longer makes the follow-up ask for the day of the first appeal.
- **Size:** Android bundle 2,290,636 B of 2,300,000 B, after leaving out five unused parts of the navigation and sharing libraries. Every web route stays within its limit.
- **Tried:** web and the phone's browser build, in English, with an invented case. **Not tried:** a real phone; the coverage form with a saved admission date was tested, not clicked through. Hindi and Marathi unreviewed.

### Task (2026-12-31) — DaaviSetu: coverage warnings (P5, branch `feat/daavisetu-coverage-warnings`)
- **Where:** words to figures in `kadi/case_documents/printed_limits.py`; the comparison in `daavisetu/coverage.py`; route `endpoints/daavisetu/coverage.py`; twin files `coverage.ts` (web `lib`, phone `services`) with the sentences; `daavisetu/PolicyLimits.tsx` in each app.
- **Rules to keep:** a finding carries the policy's words; unclear words are `unread`, never guessed; no "covered"; a wait "still runs" only from a known first policy; the server returns keys, the apps hold the sentences.
- **Size:** Android bundle 2,298,944 B of 2,300,000 B, after leaving out Expo's old file functions. Every web route stays within its limit.
- **Tried:** web (English, Marathi at 375 px) and the phone's browser build (English), with invented policies. **Not tried:** a real policy, a real phone. No unseen score, no billing-desk or lawyer review; Hindi and Marathi unreviewed.
- **Left out:** looking up the treatment in the list of diseases of the policy wording.

### Task (2026-12-31) — SchemeSetu: the Antyodaya card (rest of S3, branch `feat/schemesetu-antyodaya-card`)
- **S3 itself was built on 28 December** and merged with PR 279, but its plan row was never marked; nine rows of `module-depth-plan.md` are marked now.
- **Where:** `antyodaya_in_maharashtra` and `pmjay_family` in `rules.py`; `_too_early` in `household_questions.py` asks only after the state and the card are known. Both apps clear the answer when the ration card is no longer a yes (`withAnswer`).
- **Rule to keep:** the card counts only in Maharashtra. The passages that `docs/evaluation/retrieval.md` measures come from `thresholds.py`; its two scheme paragraphs were left as they are.
- **Size:** Android bundle 2,281,932 B of 2,300,000 B; web `/app/settings` 169.04 KB of 170.
- **Tried:** web (English, Marathi) and the phone's browser build (English), with yes, no and "I don't know". No help desk has confirmed how an unlisted Antyodaya family gets its card. Hindi and Marathi unreviewed.

### Task (2026-12-31) — DawaCheck: Jan Aushadhi (M6, branch `feat/dawacheck-jan-aushadhi`)
- **Rule to keep:** no link to janaushadhi.gov.in and no copy of its lists before permission; `apps/web/tests/jan_aushadhi.test.ts` guards web and phone. Nothing is called available: `generic_substitute_available` is always false.
- **Where:** twin files `janAushadhi.ts` (web `lib`, phone `services`), component `dawacheck/JanAushadhi.tsx` in each app, `where_to_ask` in `checker.py`. The marker of our own 11 brands in the table is now `our_brand` (was `generic_info`).
- **Also:** the phone's single check dropped the server's notes on assumptions and on a match by spelling; it shows both now, and the card does not name a medicine found by spelling only. The drawing beside "Check any medicine by name" filled the whole panel on the web; now 56 px.
- **Tried:** web (English, Hindi, Marathi) and the phone's browser build at 390 px. **Not tried:** the buttons on a real phone (app store, dialler). Hindi and Marathi unreviewed.
- **Size:** Android bundle 2,280,440 B of 2,300,000 B; web `/app/settings` 169.04 KB of 170.
- **Open:** the owner sends the request. Issue 74 (shop finder by PIN code) waits for it.

### Task (2026-12-31) — DawaCheck: ready for April 2027 (M7, branch `feat/dawacheck-price-reload`, on top of the salt names)
- **In April:** follow `docs/operations/nppa-yearly-reload.md`. Scripts: `import_nppa_prices.py` (`--draft`, `--write`, `--old`), `nppa_draft_orders.py`, `nppa_list_changes.py`, `nppa_readings.py`.
- **Dates:** `in_force_from`, `latest_order`, `next_revision` in `price_list.py`; answers carry `prices_from`, `latest_order`, `reference_outdated`. **Rule to keep:** no date or count of the list in a sentence of the app. Public pages may, and `reference_snapshot.test.ts` holds them to the list.
- **Words:** `priceListNote` and `outdatedNote` in the twin files `priceList.ts` (web `lib`, phone `services`).
- **Checked:** the draft equals the 14 lines made by hand; the import gives the same file; invented orders of 2027 load, also under the PyMuPDF that CI pins. Tried in both apps with the due date moved to the past: single check, whole bill, case medicines, download pack.
- **Not checked:** a real second year of orders, a real phone, the Hindi and Marathi wording. Only one list is kept, so after the reload older bills meet newer ceilings.
- **Size:** Android bundle 2,277,064 B of 2,300,000 B; web `/app/settings` 169.04 KB of 170.

### Task (2026-12-30) — DawaCheck: salt names (branch `feat/dawacheck-salt-names`)
- **Rule** in `packages/dawacheck/dawacheck/salt_names.py`: a salt right after a medicine is read past if the pair is written there. Every other word still stops the match.
- **Slow release:** a row that says "modified release" now fits SR, ER, PR and CR (`MODIFIED_COVERS` in `medicine_words.py`), 11 rows. Found when a drawn "Metformin Hydrochloride Prolonged-release" strip was refused in the app.
- **Source:** the report of the National List of Essential Medicines 2022, pages 27, 28 and 58 of the file. Link and hash are in ADR-079. NPPA's orders say nothing about salts.
- **To add a salt,** write the pair. Leave out esters, prodrugs, and salts whose weight is often printed as the strength. Tests hold that every medicine is in the price list and that a pair finds the same row as the plain name.
- **Shown to the person:** `salt_in_name` with one sentence (`saltNote` in the twin files `medicineBill.ts`), also in the single check's note.
- **Not checked:** the pairs by a pharmacist, a real strip, the wording in Hindi and Marathi. "Elemental iron" and "elemental calcium" stay refused.

### Task (2026-12-30) — DawaCheck: a strip or prescription photo (M4, branch `feat/dawacheck-strip-photo`)
- **Reader** in `packages/kadi/kadi/medicine_pack/` (rules only): `composition.py` for ingredients, `price.py`, `words.py`, `reader.py`. `dawacheck/photo_line.py` makes the bill line. Prescriptions go through `kadi.case_documents`.
- **API:** `POST /api/v1/dawacheck/medicines/read` (`services/medicine_photo.py`), signed in, stores nothing. **Web and phone:** `dawacheck/PhotoReader.tsx` above the bill lines; the ticks and the block are in the twin files `medicineBill.ts`.
- **Rule to keep:** a pack with one unread ingredient gets no name. `test_a_broken_ingredient_is_never_left_out_in_silence` breaks ingredients in many ways and holds this.
- **Score:** `docs/evaluation/medicine-packs.md`. Not met twice. The present reader has no unseen score.
- **Tried in the running apps** at 390 px with drawn strips through the real text recognition, in English and Hindi: read, two prices, a broken ingredient, a prescription, ticks, comparison. The server's log held only counts.
- **Pull request 145** was read and not used: it makes medicines out of lines it does not understand, and holds an archive and debug files.
- **Not checked:** a real strip, a real phone's camera, a screen reader, the wording in Hindi and Marathi. Archify code analysis was not run on this branch.
- **Open:** M8 needs photos of real packs. Android bundle 2,275,856 B of 2,300,000 B.

### Task (2026-12-29) — Phone: the four missing screens, and uploads (branch `feat/mobile-missing-screens`)
- **Uploads:** Expo SDK 58 replaces the phone's `fetch` with its own, which refuses React Native's `{ uri, name, type }` form part. Every upload now goes through `src/api/filePart.ts`. `tests/file_uploads.test.ts` runs the forms through Expo's own code. See `docs/development/troubleshooting.md`.
- **Screens:** `dawacheck/BillCheck.tsx`, `bimanyay/PolicyClauseCheck.tsx`, `bimanyay/DisputePath.tsx` (replaces `FollowUpLetter`), `tracking/PaperReader.tsx`. `hooks/usePaper.ts` with `components/PaperSource.tsx` chooses or photographs a paper, sends it and lets it go. The letter reader uses them too.
- **Twin files:** the rules in `medicineBill.ts`, `policyClause.ts`, `dispute.ts` and `casePaper.ts` are copies of the web's. `tests/web_twins.test.ts` fails when one side changes alone.
- **Privacy:** a paper goes up as `paper.pdf`, never under its own name. Our photo and the copy iOS makes are deleted once read. On Android the person's own file is only read; the system chooser gives the app a lasting right to read that one file, and Expo has no call to give it back.
- **Also fixed:** the phone checks a denial only with the eight details the web needs; the web's dispute path refuses an unreadable amount. On web and phone a plan is shown only for the answers it was made for.
- **Tried in the app's browser build** at 390 px with invented papers, in English and Hindi: all four screens, a refused file type, a failed request, a split state, hearing notes. The server's log held nothing that was typed.
- **Not checked:** a real phone (camera, file chooser, share sheet), a screen reader, Marathi on screen, the language itself. The treatment search (S4) and the 92-field form are still web only. Android bundle 2,267,272 B of 2,300,000 B.

### Task (2026-12-29) — Kadi: policy schedule, discharge summary and prescription (K4, merged as PR 282)
- **Readers** in `packages/kadi/kadi/case_documents/` (rules only): one file per paper, `slots.py` and `values.py` for labels and values, `places.py` for names, `agreement.py` for what does not match. **Facts:** four dates and two sources in `kadi/claim_facts.py`, migration `0009`.
- **API:** `POST /api/v1/kadi/cases/{case_id}/papers/read` (`endpoints/kadi/papers.py`, `services/case_papers.py`), stores nothing. `app/api/uploads.py` now holds the upload checks for this route and BimaNyay's. **Web:** `workspace/PaperReader.tsx` (loaded when needed) and `lib/casePaper.ts` on the case page.
- **Score:** `docs/evaluation/case-documents.md`. Two sets of 21 invented papers, each scored once, written by the readers' author. The present readers have no unseen score.
- **Tried in the browser** in Hindi and English, on a narrow screen, with text files and one photo: read, choose, tick, save, earlier value kept, differences named. The server's log held only counts.
- **Rule to keep:** a line of a prescription is never left out, and a medicine to stop, avoid or hold is always `unread`.
- **Open:** no module uses the new dates in a rule; confirmed medicine names are not handed to DawaCheck; handwriting; an independent test set; language review.

### Task (2026-12-29) — DawaCheck: the full NPPA price list (M1, merged as PR 281)
- **Data:** `scripts/import_nppa_prices.py` (reads the orders, checks hashes), `nppa_readings.py` (what a person decided), `nppa_table_check.py` (compares with NPPA's own table) write `dawacheck/data/nppa_ceilings.json` and `docs/evaluation/nppa-price-list.md`.
  No row is missing on either side; 42 prices differ by one or two paise from NPPA's table, and the order's price is used. To update: put the new orders in the download folder, add their hashes, run the script with `--write`, read the differences.
- **Code:** `price_list.py`, `reference_table.py`, `matching.py` (`NAME_INCOMPLETE`, `SEVERAL_KINDS`), `checker.py` (the form is assumed only for a tablet or capsule). `NPPA_REFERENCE_DATA` and `find_by_active_ingredient` are gone.
- **Found on the way and fixed, each with a test:** a tablet priced as the listed injection; ordinary amphotericin B's ceiling used without asking although a liposomal kind is listed at another price; near rows shown twice.
- **Checked:** see ADR-072 and the scorecard; both checks tried in the running app, in English and in Hindi at phone width, with invented purchases. **Not checked:** a real bill, the phone app on a phone.
- **Open:** brands (M2); 154 rows that are never compared; seven orders not read (single companies, cancer medicines); Hindi and Marathi wording unreviewed. The next revision is due in April 2027 (M7).

### Task (2026-12-29) — BimaNyay: the whole dispute (I6, branch `feat/bimanyay-whole-dispute`)
- **Rules** in `packages/bimanyay/bimanyay/`: `dispute.py` (next step), `ombudsman_check.py` (conditions), `ombudsman_offices.py` (18 offices), `dispute_papers.py`, `dispute_letters.py`, `hearing_notes.py`; wording in `dispute_wording.py` and `hearing_wording.py`.
- **API:** `POST /api/v1/bimanyay/dispute`, stores nothing; metric `arogya_dispute_plans_total{step}`. **Web:** `bimanyay/DisputePath.tsx` (loaded when needed) and `dispute.ts` replace the follow-up panel; `LetterActions.tsx` is shared with the first letters.
- **Tried in the browser** with an invented case: silence after 80 days, then a refusal with a new reason, court and state answered, papers ticked, up to the statement, three offices for Maharashtra and the hearing notes; Hindi and a 375 px screen too.
- **Found on the way and fixed:** with a new reason the statement was never reachable; a letter after silence called itself a reply; an unsent complaint used facts that had been corrected since; an old result stayed on screen after an answer changed.
- **Open:** the phone screen; complaint date and answer are not saved with the case; IRDAI's circular of 23 July 2026 not read; no review by a lawyer or native speaker.

### Task (2026-12-29) — Wave 1 as a whole: tried in the running app and reviewed (local branch `feat/sprint-wave-1`)
- **What is on the branch:** I5 the cited clause in the person's policy (ADR-066), M3 and M5 exact medicine matching and the whole bill (ADR-067), S3 and S7 scheme questions and desk visit (ADR-068), P2, P4 and P7 confirmed cashless sheet and what
  follows it (ADR-069), P1 the 92-field standard form (ADR-074), room in the phone bundle (ADR-070), F2 and F4 scorecard and dated data (ADR-071), S2 and S4 (ADR-073, entry below). New routes are in `CHANGELOG.md`.
- **Found by the review and fixed, each with a test that failed first:** a policy repeating one heading many times took minutes (`kadi/policy_document`: parents are worked out in one pass, items are followed one at a time; 3,000 random policies gave the
  same answers before and after); the name of an unlisted medicine reached the log (`app/main.py`, older than this branch); a refused form showed raw code on the web (`lib/apiFetch.ts`); medicine lines stayed when the person opened another case.
- **Evaluation gate:** the baseline was made again, because the scheme passages and their labels changed with the order (`docs/evaluation/phase4-harnesses.md`). The search code did not change.
- **Checked:** all API, package, web, phone and root tests, both size budgets, import contracts; DawaCheck, DaaviSetu and BimaNyay in a browser with invented documents, English and Marathi at phone width; every new route refuses a visitor who is not
  signed in; no typed text in the log or the database. **Not checked:** the phone app on a phone, a real policy, bill, form desk or scheme desk.
- **Watch out:** release server and phone app together (older phones get their cashless sheet refused). Hindi and Marathi wording is unreviewed. Server messages are in English (issue 189). A scanned policy is read for its first 6 pages.

### Task (2026-12-29) — SchemeSetu: the Maharashtra order, its list of treatments, and the phone (S2, S4, local branch `feat/sprint-wave-1`)
- **Rules** (`packages/schemesetu/schemesetu/rules.py`, `household.py`, `desk_visit.py`): ration card of any colour, certificate without one, special groups, one of the two schemes, no PM-JAY in West Bengal. Every rule was compared with the page image.
- **Search** (`POST /schemesetu/treatment-search`, `TreatmentSearch.tsx`): 2,399 entries as printed; never says "covered"; nothing typed is stored or logged (checked in the running app).
- **Phone** (`src/screens/schemesetu/`, `src/services/household.ts`): replaces the income form, its API call and its offline queue entry. Bundle 2,135,468 of 2,300,000 bytes.
- **Checked:** scheme, API, web, phone and root tests; web page tried in a browser in English and in Marathi at phone width, with an invented family. **Not checked:** the phone app on a phone, the printed page on paper, any real scheme desk.
- **Open:** Hindi and Marathi wording and the everyday search words are unreviewed; the October 2026 order reported by the press was not found; the list has no amounts. The retrieval set was labelled again (`docs/evaluation/retrieval.md`).

### Task (2026-12-28) — Letter reader: the claimed amount again (K3d, branch `feat/kadi-claimed-amount`)
- **Files:** `kadi/denial_letter/amounts.py` (weaker sentence rules `_CLAIMED_ELSE_*`, the guards `_NOT_THIS_CLAIM_*`, `_WHOLE_CLAIM`) and `amount_rows.py` (numbered forms, "TOTAL (Rs.)", "total bill of hospital and medicines"). Tests: `test_denial_letter_claimed_amount.py`.
- **Rules (note in ADR-063):** the weaker rules count only when nothing else reads the figure, and never beside words for missing, returned, earlier or requested bills, deposits or single items.
- **Checked** on the 222 letters read so far: claimed amounts missed 11 before, 0 after; no new wrong value for any amount. These are the letters the rules were made from, so this is not a score. The last unseen figure is 23 of 34.
- **Open:** no unseen score; never tried on real letters; Hindi and Marathi unreviewed.

### Task (2026-12-28) — Masking without labels (K5, branch `feat/kadi-masking-unlabelled`)
- **Files:** `kadi/privacy/name_runs.py` and `name_words.py` (names by common words and by place), `record_numbers.py`, `addresses.py`; `names.py` and `redaction.py` use them. Scorer: `app/evaluation/masking.py`.
- **Rules (ADR-065):** organisations, office addresses, dates, amounts, strengths and public references (also `DEN-` codes, which BillNyay reads) stay readable. Tests run every CGHS procedure name through the masking; run them after any change to a rule.
- **Measured** on `masking_heldout` (36 documents by three blind authors, plan and documents committed first): missed 150 of 513 (357 before), lost 1 of 363. The limit of 5% is not met. After reading the misses: 46 of 513 on the same documents, which is not a score. Write-up: `docs/evaluation/masking.md`.
- **The set is spent.** A next score needs new documents.
- **Open:** uncommon names, single first names, short numbers without a label (K5b); never tried on real documents; Hindi and Marathi lists unreviewed. Do not write that names or numbers are "never sent".

### Task (2026-12-28) — Letter reader: the stated reason (K3c, branch `feat/kadi-letter-reason`)
- **Files:** `kadi/denial_letter/reason_rank.py` (the ranking), `reason_lexicon.py` (words and sentence shapes, moved out of `reason.py`; also used by `answers.py`), `reason.py` and `reason_options.py` (thin, both use the ranking).
- **Rules (ADR-064):** a cause with a refusal, an explicit "the reason is" and a finding before a conclusion rank high; advice, tables, headings and the claim told back never compete; one is named only when clearly ahead.
- **Measured** on `heldout11` (36 letters by three blind authors, plan and letters committed first): reason right 30, wrong 3, none 3 (before 11, 5, 20). All nine facts: recall 84.6%, wrong values 1.5%; the pass mark is met. Write-up: `docs/evaluation/denial-letters.md`.
- **All eleven held-out sets are spent.** Small faults were fixed after the score; the reader as it stands now has no unseen score.
- **Open:** the claimed amount was missed in 11 of 34 (since fixed, K3d); never tried on real letters; Hindi and Marathi unreviewed.

### Task (2026-12-27) — Letter reader: claimed, paid and refused amounts (K3b, branch `feat/kadi-letter-amounts`)
- **Files:** `kadi/denial_letter/amount_figures.py` (what a figure is worth), `amount_rows.py` (rows and table totals), `amounts.py` (sentences, and which reading counts); all moved out of `fields.py`. `fact_from` and `quote_from` are in `models.py`.
- **Rules (ADR-063):** a label counts only when every word in it is known and names one role; a table's total row only when its heading names every column and the figures add up; a stated total before single deductions; no amount is worked out.
- **Measured** on `heldout10` (36 letters by three blind authors, plan and letters committed first): the amounts recall 43.1% to 86.2%, wrong 0.0% to 0.9%. All nine facts: 82.1% and 4.3%; the pass mark is not met. Write-up: `docs/evaluation/denial-letters.md`.
- **All ten held-out sets are spent.**
- **Open:** the stated reason (K3c) is what keeps the reader from the pass mark; an old and a new label disagree on "no amount is payable"; never tried on real letters; Hindi and Marathi unreviewed.

### Task (2026-12-27) — Letter reader: insurer name, date and clause (K3, branch `feat/kadi-letter-reader-k3`)
- **Date** (`kadi/denial_letter/letter_date.py`, moved out of `fields.py`): a date counts only with a bare label at the start of a cell, a label that names the letter, or alone on a line. A date in a sentence or beside another word never counts.
- **Insurer** (`insurer.py`): "Insurer :" row, then "on behalf of", letterhead, signature, sentence. A TPA, hospital, Ombudsman, regulator or policyholder is never the insurer.
- **Clause** (`clause.py`, moved out of `reason.py`): more words and numberings; a law, an appeal route and a form are not the clause; an annexure counts only when no clause is named. `reason.py` keeps its old pattern for ranking, so the stated reason did not change.
- **Measured** on `heldout9` (36 letters by three blind authors, plan and letters committed before the rules): the three facts recall 55.3% to 87.2%, wrong values 6.5% to 3.7%. All nine facts: 68.8% and 2.8%; the pass mark is not met. Write-up: `docs/evaluation/denial-letters.md`.
- **Set 9 is spent.**
- **Open:** amounts (done in K3b); the stated reason; never tried on real letters; Hindi and Marathi unreviewed.

### Task (2026-12-27) — BimaNyay: part payment from the policy's limits (I8, PR 273 and branch `feat/bimanyay-more-policy-limits`)
- **Where:** `bimanyay/part_payment.py` (arithmetic), used by `deductions.py`; `packages/api-client/src/partPayment.ts` (what both apps share); `PolicyCalculations.tsx` and `partPaymentWords.ts` in each app.
- **Works forwards from what the person typed.** Do not connect `settlement.py`, which guesses the policy; it waits for real settlements.
- **No ground and no legal source.** The 2020 circular on room rent was replaced and nothing in force was found, so all three ways are shown.
- **Order of the cuts:** lines not covered, limits on single items, room, same share, then deductible, limit on the claim, co-payment. Another order of the last three is shown only when it alone fits.
- **Two rooms** are kept apart only when the days on their lines add up to the stay. Limits and days are kept by `lineKey`, so two lines with one name stay apart.
- BillNyay's `kind` goes with each line. The person's own group wins. ICU is kept out of the room, in Hindi and Marathi too.
- **Checked:** Python, web and phone tests, 700 invented bills redone step by step; the web flow in Marathi at phone width with a bill from a case; the phone panel in the phone app's browser build, in Marathi. Not run on a device.
- **Phone bundle:** 2,289,488 B, 10.5 KB under the limit. The next feature with new wording must measure it first.
- **Open:** network tariffs and "reasonable and customary" cuts. The order, the groups and the wording are unreviewed (row 28 of the review sheet).

### Task (2026-12-27) — BimaNyay: one missing fact at a time (I4, branch `feat/bimanyay-ask-missing`)
- **Where:** `bimanyay/open_questions.py` finds what is worth asking by running every set of answers through the rules; `packages/api-client/src/openQuestions.ts` holds what both apps share; `NextQuestion.tsx` in each app shows it.
- **A new rule that uses a new fact** needs that fact in `_unknown`, `QuestionKey`, and the words in both `rejectionWords.ts` files. `packages/bimanyay/tests/test_open_questions.py` tries all types and combinations.
- **Never write a hint that says which answer helps.** The answers go into a letter.
- A check without a case now replaces the account's earlier one for the same policy number. No database change.
- **Checked:** Python, web and phone tests; the web flow in a browser (English, and Marathi at phone width), with a failed connection. The phone screens were not run on a device.
- **Phone bundle:** the new wording broke the size limit in CI. The build now packs the Hindi and Marathi text (`apps/mobile/scripts/pack-translations.js`); the limit is unchanged. See `docs/development/performance-budgets.md`.
- **Open:** the follow-up letter has no such questions. **Next:** I8 (part-payment matching fed by BillNyay).

### Task (2026-12-27) — BimaNyay: rules use what the letter says (I3, branch `feat/bimanyay-letter-facts`)
- **Where:** `kadi/denial_letter/answers.py` proposes; `packages/api-client/src/letterAnswers.ts` holds the confirm rules both apps share (`acceptedAnswers` is the only way out); `bimanyay/letter_facts.py` holds
  what the paid amount, clause and reason mean to the rules. Each can stop a ground or ask a question; none creates one.
- **New request fields:** `paid_amount`, `policy_clause_text`. New response field: `answers`. No database change.
- **Follow-up letters** keep the paid amount only while the refused amount is the same, and the clause only while the reason is the same.
  Confirming another letter clears both from the form and the saved case by the same rule (`outdatedByLetter`, `outdatedFacts`).
- **Checked:** Python, web and phone tests; the web flow in a browser (English, and Marathi at phone width). The phone screens were not run on a device. CRMA is unchanged at 0.520.
- **Next:** I4 (ask only what is missing, one question at a time) can build on the questions listed in `information_needed`.

### Task (2026-12-26) — BillNyay letters with the real model (B8) and readable PDFs (branch `feat/billnyay-letter-figures`)
- The letter pipeline was run with `openai/gpt-oss-120b` for the first time, on invented cases only. Held-back cases, once: no number without a source in 8 drafts. Results and limits: `docs/evaluation/letter-figures.md`; decision: ADR-056.
- `letter_gate.py` checks every number, attachment, unnamed study and guideline. `letter_points.py` compares the letter to the hospital with the audit line by line. `tidy_draft` in `barrister.py` writes the closing.
- The model drafts only when an insurer decided something and both treatment and reason were read (`DenialExtraction.insurer_decided`, `can_be_argued`). Otherwise: the letter to the hospital, or the standard letter.
- **Read the drafts, do not only score them:** the reversed IRDAI rule in Hindi and Marathi was found by reading. It was fixed after the held-back run, so that fix has no unseen measurement.
- **PDFs** (ADR-057): use `kadi.pdf_text.Text` and `FONT`, never `Paragraph` or Helvetica. New dependency `uharfbuzz`; the font is in `kadi/fonts`.
- `scripts/evaluate_latency.py` turns email off. Before, registering its test account tried to send an email when `.env` had Gmail switched on.
- Open: weak legal arguments need a lawyer; the Hindi and Marathi letters need a native speaker; no real document tried; a free Groq key gives about 20 to 30 letters a day.
- Next: a clinician reviews the medical wording (B9). The pack is ready in `docs/validation/clinician-review/`; a reviewer has to be found. Its README lists what to do with the answers.

### Task (2026-12-26) — Release v1.2.0 (branch `release/1.2.0`)
- All version files, both app lockfiles and `CHANGELOG.md` are at 1.2.0. It holds everything merged up to PR 267. No code changed.
- The tag starts `release.yml`: signed API and web images, six Python and three npm packages, SBOMs and the GitHub Release. The maintainer approves the `release` environment twice (images, then tags).
- Not part of it: PyPI and npm publishing (`PUBLISH_TO_PYPI`, `PUBLISH_TO_NPM` are unset), an APK (`MOBILE_API_URL` is unset) and a hosted deployment (no host chosen).
- Next: the letter pipeline with a real model key (B8).

### Task (2026-12-26) — BillNyay: two letters for a case (branch `feat/billnyay-two-letters`, on top of `feat/billnyay-result-screen`)
- `billnyay_appeals` keeps one row for each case and `kind`: the appeal to the insurer and the letter to the hospital. Before, one replaced the other. Decision: ADR-055. **Migration `0008_two_billnyay_letters`**, tried on SQLite and PostgreSQL with stored letters.
- `GET .../appeal/pdf` and `.../appeal/verify` take `letter_kind`; without it they serve the letter written last, for phone apps already installed. Read stored letters with `load_letters`, never with a query that expects one row.
- Claim pack: `07_letter_to_hospital.txt`, not marked as AI. Timeline event `hospital_letter`. Reports page: one card for each letter.
- Which letter is shown, and when it is out of date, is decided in `packages/api-client/src/billLetters.ts` for both apps.
- An out-of-date letter to the hospital leaves the screen but stays stored until it is written again.
- Android bundle 2,287,972 B of 2,300,000 B. Tried in the browser, not on a phone. The new Hindi and Marathi strings need a native speaker.
- Next: the letter pipeline with a real model key (B8).

### Task (2026-12-26) — BillNyay: the result screen (B7, branch `feat/billnyay-result-screen`, pull request open)
- The result starts with "Worth asking the hospital": biggest amount first, one plain question and a tick box for each point. Lines follow in three groups. The letter holds only the ticked points and uses no language model. Decision: ADR-054. No migration or dependency.
- **The list is built once, on the server** (`billnyay/question_list.py`, `questions` in the audit response). The apps only show it; the wording is in both `AskList.tsx` files, the shared logic in `packages/api-client/src/billQuestions.ts`. Do not add a point in one app only.
- `POST /billnyay/cases/{id}/appeal` takes an optional `{"include": [ids]}`. An id that is gone gives 409. Without the body the route works as before.
- **A letter must not outlive its audit:** send `{ type: "audit" }` to the shared `lettersReducer` when something new can change the audit.
- Never add up the amounts in the list: one line can be in two points.
- Tried in the browser with an invented bill (desktop, 375 px, dark, Hindi, Marathi, PDF). Not tried on a phone or with a new user. The new Hindi and Marathi strings need a native speaker.
- Android bundle: 2,287,168 B of 2,300,000 B, about 13 KB left. The next phone screen needs a larger budget or something removed.
- Next: the letter pipeline with a real model key (B8).

### Task (2026-12-26) — Web: My cases, cases first (branch `feat/one-page-home`, pull request 264)
- Step 3 of 3 of the one-page site (ADR-052). `/app` shows the account's cases as cards with a ring for the days left, then "which paper do you have?" with the upload box. The tool grid is gone. No API change.
- Code: `apps/web/app/components/workspace/` (`CaseDesk`, `OwnedCases`, `DaysRing`, `caseDays.ts`; `OlderCases` loads only when needed). The pictures are shared with Home through `landing/PaperPictures.tsx` and `landing/pictures.css`, which must load before `home.css`. `PictureTabs` has an `aside` for what belongs to the open tab.
- `/app` must not import `caseCopy`: that alone puts it over the 170 KB budget. Put its strings in `deskCopy.ts`.
- **Do not add a progress track** (read, checked, letter) before the case list returns it.
- Checked: web 575/575, root 141/141, lint, build, budget (`/app` 167.6 KB), axe on all five papers in both themes, widths 320 to 1280 in three languages, no case, one real case, nine invented cases with two ending soon, a failed list, a real upload. Not checked: a real phone, a screen reader, Playwright and Lighthouse.
- Three Playwright specs looked for the old consent text ("I consent"); they now look for "I agree" but were not run.
- Next: a native speaker for Hindi and Marathi, and the five-person check in the design document.

### Task (2026-12-26) — Web: one Help and privacy page (branch `feat/one-page-home`, pull request 264)
- Step 2 of 3 of the one-page site (ADR-052). `/help` replaces Platform, How it works, Security and About; the header has two links; the reviewer link is in the footer.
- Code: `apps/web/app/components/public/help/` (`HelpAsk`, `HelpPrivacy`, `HelpSources`, `HelpAbout`, `Row`, `help.css`) and `public/figures/` (`DataMap`, `ReferenceCoverage`). `OpenLinkedRow` is the only new client component: it opens the closed row that an address points into.
- **Limits must not get lost:** `tests/help_page.test.ts` compares the page with `tests/fixtures/published_statements_2026-12-26.json`. When a published fact changes, change both in one commit.
- Redirects are in `next.config.ts` (`ROUTE_REDIRECTS`), temporary until the July 2027 release.
- Checked: web 557/557, root 141/141, lint, build, budget (`/help` 149.0 KB of 170), axe with every row open in both themes, widths 320 to 1280 in three languages. Length with rows closed: about 6.5 desktop and 10 phone screens. Not checked: a real phone, a screen reader, Playwright (its specs are updated) and Lighthouse.
- Hindi and Marathi are machine-written. Step 3 is the entry above.

### Task (2026-12-26) — Web: the home page in pictures (branch `feat/one-page-home`)
- Step 1 of 3 of the one-page site (ADR-052, design in `docs/superpowers/specs/2026-12-26-one-page-visual-site-design.md`). Home: 1,404 words to 276, 10.8 to 4.0 desktop screens, 17.1 to 6.6 on a phone.
- Footer (`SiteFooter.tsx`, `FOOTER_ITEMS` in `shell/nav.ts`): each public page linked once, no columns; 702 to 207 px at 1440 wide. `PUBLIC_FOOTER_LINKS`, `PUBLIC_ROUTE_LABELS` and the unused footer `disclaimer` text are removed.
- Code: `apps/web/app/components/landing/` (`HomeStory`, `HomePapers`, `HomeQuestions`, `scenes/`, `papers/`, `home.css`); `PictureTabs` is the only new client component. The old landing sections, `useScrollMotion` and their styles are removed.
- `tests/home_page.test.ts` holds the word limits and the honest statements. Change the copy there and in `hi.ts`/`mr.ts` together.
- Checked: web 546/546, root 141/141, lint, build, budget (`/` 153.9 KB of 170), axe on all nine pictures in both themes, widths 320 to 1280 in three languages. Not checked: a real phone, a screen reader, the Playwright and Lighthouse suites, whether people understand it better.
- The README recording `docs/assets/readme/landing.webp` shows the new page (1280 wide, English, light theme, 20 seconds). Step 2 is the entry above.

### Task (2026-12-26) — Kadi: item codes beside the names (merged as PR 265)
- "SR1040 Serum Urea" is read as "Serum Urea", and a tax code behind the name goes too. The table decides (`kadi/item_codes.py`): a heading with a code column, or three lines that begin with one. Decision: ADR-053. No route, migration, dependency or language model.
- **Never take a code out before a line is read.** `find_item_codes` only finds it, `without_code` takes it off the finished name. The first version cut first and lost charges with short names ("LB1040 RBS 100").
- Also fixed: rate and quantity were swapped below "Rate  Qty  Amount"; "RBS", "HIV" and ten other short tests were dropped (they count only below the heading of a bill); a printed note could pass for a heading.
- Of 12 common items with a code, 10 get a CGHS rate, as without a code (2 before).
- Measured once on 48 new unseen bills: 771 of 1,008 lines (76%), 584 before (58%); wrong quantities 4, 37 before; right amounts unchanged (901). **`unseen_2` and `heldout` are spent.** Have the next set written by someone who has not seen the reader.
- Open: a discount column, a date behind the name, "Net Payable" as the last heading, a tax code on a photo without a readable heading. Bills added earlier must be added again. No real bill tried.
- `test_billnyay_grievance_reflects_this_case_not_a_fixed_template` failed by chance when the random case number held "900"; fixed.
- Next: the result screen (B7).

### Task (2026-12-26) — Kadi: scanned PDFs, two columns and phone photos (B6, PR 263, merged)
- Scanned PDF pages are read by OCR, two lists side by side are read one after the other, and a photo is cut to the page, evenly lit, turned and levelled before it is read. Decision: ADR-051. Builds on the package view (PR 262, merged). No route, migration, dependency or language model; pictures stay in memory.
- **A wrong amount is worse than a missing one.** What can be read in two ways is left out, and `has_unread_amounts` marks the bill as partly read. Every page that is not read has a reason in `skipped_reasons`.
- New: `kadi/ocr/page_image.py` (the picture), `kadi/ocr/figures.py` (figures from OCR only), `kadi/ocr/pdf_pictures.py` (what a PDF page would cost, before anything is decoded: keep new PDF calls behind it). Changed: `ocr_parser.py`, `layout.py`, `line_items.py`, `billnyay_audit.py`. `OCR_MAX_PAGES` is 6 (3 before); the skip reason `no_text_layer` is gone.
- **Look up a bill line with `without_leading_date(name)`, but store and show the full name.** The date tells a repeated line from the same test on two days. Before, many dated lines got no CGHS rate.
- Measured with `scripts/evaluate_bill_reading.py` on invented bills (`docs/evaluation/bill-reading.md`). 48 unseen bills, one run: 731 of 1,008 lines (73%), 317 before; wrong amounts 5, 28 before. Digital PDFs 94%, scans and photos 63%; bills used for building 96%. 11 to 19 seconds for one page. **The unseen bills are used up**: invent new ones before the next change to the reader is measured.
- Limits: a leading "1," that the engine misses is lost (the total check then asks), no handwriting, no batch and expiry columns, sideways Hindi and Marathi photos are not turned reliably. Bills added earlier must be added again. The photo figures for rejection letters (`docs/evaluation/denial-letters.md`) were not measured again. No real bill tried.

### Task (2026-12-26) — BillNyay: an operation and what was billed beside it (branch `feat/billnyay-package-view`, pull request open)
- When a line is matched to an operation, the audit adds `packages`: the lines the CGHS document counts in the price, those billed on top, and one comparison of the sum. No line or total changes. Decision: ADR-050. No route or migration.
- **Each group must cite the document** (Annexures II and IV, pages 315 to 327 of `data/raw/cghs_rates.pdf`). What it does not name stays "not named". Which rows are operations, how long a package lasts and the word lists are our own rules and need a check by someone who knows hospital billing.
- The view fits only a stay for that operation. The app cannot know this and says so.
- Also fixed: a hospital's PIN code after a city name was read as a charge (`_PLACE_AND_PIN_RE` in `kadi/line_items.py`). A town that is not in that list still needs an address word or "hospital" beside the PIN code.
- Android bundle 2,272,896 B of 2,300,000 B: about 27 KB left. Tried in the browser with an invented hernia bill, not on a phone. Next: bill reading, B6 (several pages, two columns, phone photos).

### Task (2026-12-25) — Kadi and BillNyay: bills in Hindi and Marathi (merged as PR 261)
- Lines written only in Hindi or Marathi were dropped at upload. `kadi/bill_words.py` now reads them in English bill wording, and the English rules do the rest. The stored name stays as printed. Decision: ADR-049. No route or migration; one new field, `audit_items[].read_as`.
- A rate is used only when every word is understood. An amount that could not be placed marks the bill "partly read" (`has_unread_amounts` in `kadi/line_items.py`).
- **New bill rules must read `read_in_english(name).text`, never the raw name.** `bill_checks.py` does it once, in `_worded`.
- Also fixed, English too: "2 nos" or "2 films" now multiplies a rate for one service (`rate_basis.py`).
- **The word list is unreviewed**: `scripts/export_bill_words_review.py` writes the sheet for native speakers. No real bill tried.
- Android bundle 2,261,724 B of 2,300,000 B. Next: the package view (B5).

### Task (2026-12-25) — Android size check measures what a release build contains (merged as PR 260)
- The check exports with `--source-maps` and refuses an export without one; the old way counted 486,467 B of debug data that React Native's release flags leave out. Limit lowered from 2,750,000 B to **2,300,000 B** (maintainer's ruling); 2,260,384 B measured, 39,616 B left. Evidence: `docs/development/performance-budgets.md`.
- No APK was built, so it rests on the Gradle plugin's default flags. **When an Android release build is set up, keep `hermesFlags` at its default** or change the check too.

### Task (2026-12-25) — Kadi and BillNyay: bill lines by kind of charge (merged as PR 259)
- Each bill line gets a kind (room, doctor, treatment, tests, medicines, supplies, implants, fees, unsorted): the matched CGHS row's speciality first (`billnyay/line_kinds.py`), else the line's words (`kadi/line_categories.py`). New audit fields `by_kind` and `audit_items[].kind`, both defaulted; worked out at audit time, nothing stored. Web, phone, claim pack. Decision and measurements: ADR-048. No new route or migration.
- A section total ("Lab Total 1500") is left out of the charges when it equals the lines above it (`names_a_section_total` in `kadi/line_items.py`); one that does not fit is kept. Bills added earlier keep theirs until they are added again.
- Android bundle: 2,746,851 B by the size check of that day, 2,260,384 B by the current one (see the entry above).
- Hindi and Marathi are machine-written. No real bill tried.
- Next: Hindi and Marathi item names (rest of B3), then the package view (B5).

### Task (2026-12-25) — BillNyay: bill checks that need no rate (merged as PR 258)
- B4: repeated lines, a total that does not add up, more days than the stay, care billed beside a package. Rules in `billnyay/bill_checks.py`; the totals and dates are read at upload by `kadi/bill_facts.py` and kept in the `meta` of the document's first bill line (`bill`); each line keeps its place (`line_number`). Decision: ADR-047. No new route or migration.
- `bill_checks` is a new field of the audit result. The offline letter to the hospital and the claim pack carry the questions; an AI-drafted letter does not.
- Tried in a browser on a throwaway Postgres (desktop, phone width, Hindi). No false question on 45 synthetic bills; no real bill tried. Not run: Playwright and a real phone. Hindi and Marathi are machine-written.
- **The Android bundle is about 7 KB under its budget.** Free space there before the next phone feature.

### Task (2026-12-24) — BimaNyay: high charges, cashless refused, sub-limit or co-payment (merged as PR 257)
- The last three types of I2. Rules in `bimanyay/clause_auditor.py`, wording in `charges_and_limits_wording.py`, letters for a refused cashless request in `drafter.py` (`_CASHLESS`); decision and sources: ADR-046. Only the limit type has its own ground.
- Four new claim facts, no new route or migration. `policy_limit_value` is the first answer that is a number; `changeAnswer` and `limitIsUnusable` in `rejectionTypes.ts` hold its rules for both apps.
- The letter reader's scores on the 20 development letters did not change. Held-out sets were not scored again.
- Not run: Playwright and a real phone. The Android bundle is about 16 KB under its budget, so the next phone feature may need space freed first. Hindi and Marathi are machine-written. No lawyer has reviewed the rules (`docs/validation/denial-rules-review.md`, rows 15 to 24).

### Task (2026-12-23) — BimaNyay: waiting periods, missing papers, non-payable items (merged as PR 256)
- Three new `denial_category` values with rules in `bimanyay/clause_auditor.py`, wording in `rejection_wording.py` and dates in `dated_rules.py`; decision and sources: ADR-045. Non-payable items have no ground, only questions.
- The questions each type needs, and which answers are sent and saved, are in `packages/api-client/src/rejectionTypes.ts`. The answers are four new claim facts, so there is no new route or migration. Add a new type there, in `DenialCategory`, in `claim_flow_metrics.CATEGORIES` and in both `rejectionWords.ts` files; `test_rejection_type_routes.py` fails when the server lists differ.
- The letter reader suggests the new types; its scores on the 20 development letters did not change. Held-out sets were not scored again.
- Tried in a browser on a throwaway Postgres (desktop, phone width, Hindi), before one last change: answers of another type now stay saved. Not run: Playwright and a real phone. The Android bundle is about 26 KB under its budget. Hindi and Marathi are machine-written. No lawyer has reviewed the rules (`docs/validation/denial-rules-review.md`, rows 15 to 21).

### Task (2026-12-23) — CGHS rates for the hospital's city, accreditation and ward (merged as PR 255)
- Web and phone ask three questions; the answers are claim facts (`hospital_city`, `hospital_accreditation`, `ward_type`), so there is no new route or migration. Rules: `billnyay/hospital.py`; data: `cghs_other_cities.json`, written by `scripts/import_cghs_rates.py`; decision: ADR-044.
- With no answers every rate is unchanged and marked as assumed. A private ward adds 5%; a general ward takes nothing off, because the list does not label the exceptions.
- Kadi checks the fixed answers; the API checks the city against BillNyay's list, because Kadi must not import a module.
- Tried in a browser on a throwaway Postgres (desktop, phone width, Hindi). Not run: Playwright and a real phone. Hindi and Marathi are machine-written.

### Task (2026-12-22) — How many visits or days a bill line covers (merged as PR 254)
- When a rate is per visit, day, eye and so on, and the bill line states no number, web and phone ask for it. `PUT /billnyay/cases/{id}/lines/{line_id}/count` saves it in the line's `meta` (`line_count`, with its unit). A number printed on the bill always wins. Rules: `billnyay/rate_basis.py`; decision: the addition to ADR-043.
- The letter, claim pack and explanation say the number came from the person.
- Tried in a browser on a throwaway Postgres (desktop, phone width, Hindi). Not run: Playwright and a real phone. Hindi and Marathi are machine-written.

### Task (2026-12-22) — BillNyay reads the full CGHS list (merged as PR 253)
- `scripts/import_cghs_rates.py` turns the government PDF into `cghs_full_tier1.json` (1,998 Tier I rows; 40 random rows checked by eye, 0 errors). `billnyay/full_list.py` matches after the 48 hand-picked names (ADR-043, issue 13).
- A rate is set without asking only when every word that matters fits one row. Otherwise the apps show the rows that may fit; the answer is kept in the line's `meta` (`cghs_choice`) through `PUT /billnyay/cases/{id}/lines/{line_id}/cghs-row`.
- One-time test, plan committed first: 0 of 110 lines got a wrong rate, 108 handled (`docs/evaluation/cghs-full-list.md`). Same author for lines, labels and matcher; no real bill.
- Three labels in the older anomaly set were wrong and were corrected against the official list (`docs/evaluation/phase4-harnesses.md`).
- Tried in a browser on a throwaway Postgres (desktop, phone width, Hindi). Not run: Playwright and a real phone. The matching words are not clinically reviewed; Hindi and Marathi are machine-written.
- The phone app now loads only the local-reminder parts of `expo-notifications` (84 KB smaller, no push-token code), which kept it within the bundle budget. **Try a reminder on a real phone before a release.**

### Task (2026-12-22) — Dated rules, B2 (merged as PR 252)
- `packages/bimanyay/bimanyay/dated_rules.py` records when each rule BimaNyay relies on was in force, read from IRDAI's own PDFs where possible (ADR-042). The auditor checks them against the insurer's letter date; no date means the app asks.
- **Demo change:** letter D has no date, so type one (2026) or the moratorium ground does not appear.
- Circular 151/06/2020 on room-rent deductions was replaced on 29 May 2024. The settlement explainer cited it as current; corrected in pull request 251 before it was merged.
- Open: a lawyer's review; whether IRDAI issued a newer health master circular in 2026 (two news articles say so, none was found).
- Next: BillNyay's and the deadline tracker's sources could use the same dates.

### Task (2026-12-22) — Settlement explainer prototype, B3 (merged as PR 251)
- `packages/bimanyay/bimanyay/settlement.py` lists every combination of common policy rules that gives exactly the amount an insurer paid, with sums to redo by hand and questions for the insurer. **Not wired to a route or a screen, and never run on a real settlement.**
- Test plan committed before the solver (`docs/evaluation/settlement-explainer.md`); one-time seed run after the solver was committed. With correct bill categories it passes: true combination missing in 0% to 5.8%, median one listed. With 10% of lines in the wrong category it fails: missing in up to 40.5%.
- Rule sources: IRDAI circulars 151/06/2020 (**replaced on 29 May 2024**) and 176/09/2019 (read as copies), and two insurers' policy wordings, which cut different charges for a room limit.
- Next: 30 to 40 real, consented settlements decide whether B3 goes on. Until then: categories a person can check, and a question about deductibles.

### Task (2026-12-20) — Shared claim record, B1 (merged as PR 250)
- ADR-041, approved by the maintainer. Table `kadi_case_facts` (migration `0007_case_facts`), service `app/services/claim_facts.py`, rules in `kadi/claim_facts.py`, routes `/api/v1/kadi/cases/{id}/facts`. Consent and owner checked; erased by `purge_case` and the 90-day sweep.
- BimaNyay and DaaviSetu save what the person confirms or types and fill the forms from it, on web and phone. The web case page lists, corrects and removes facts; the phone lists and removes them on the BimaNyay screen. The rules both apps share are in `packages/api-client/src/claimFacts.ts`.
- The follow-up letter starts from saved facts on a later visit. If a fact changed on a later day it needs the date of the first appeal.
- BimaNyay keeps one dispute row per case (it added one per check).
- Added beyond the approved list: years the policy has been held. Not stored: whether fraud was alleged, and the patient's name.
- Tried in a browser on a throwaway Postgres, including facts made 20 days old, deletion, and Marathi at phone width. Not run: Playwright and a real phone. Hindi and Marathi text is machine-written and unreviewed.
- Next: the settlement explainer (B3), which can read these facts.

### Task (2026-12-20) — The person picks the insurer's reason (merged as PR 250)
- `kadi.denial_letter.reason_options` offers up to three sentences; `POST /bimanyay/denial-letter/read` returns them as `reason_options`, each with its own type suggestion (additive). With two or more the apps ask and preselect nothing; with one they propose it for a tick.
- Right reason among the options: 22 of 24 on sets 7 and 8 (set aside, checked once), against 11 of 24 named right before. Synthetic letters only. `stated_reason` and past scores are unchanged.
- The rules live in `confirmFacts.ts` (`letterRows`, `letterCategory`, `picksAnotherReason`), identical on web and phone. Picking another reason clears a type already agreed; ticking does not.
- Checked in a browser against a throwaway API (English, and Marathi at phone width). Playwright and a real phone were not run; `tests/e2e/specs/denial-letter.spec.ts` gained one assertion.

### Task (2026-12-20) — Safety fixes A1 to A4 from the strategy audit (branch `fix/safety-a1-a4`, merged as PR 249)
- Source: `docs/strategy-audit-2026-12-19/` (untracked, in the main checkout). Decision record: ADR-040.
- **Letters:** `billnyay/agents/letter_gate.py` blocks any detail with no source; the shared extractor moved to `kadi/letter_claims.py`. The gate found 66 of 74 reworded inventions on its first run (`data/evaluation/letter_fabrications_synthetic.jsonl`); the eight misses were fixed, so the set is now a regression test. **No live model output has been scored.**
- **Law:** rule 13(1)(b) and 14(3)(a), 14(4) were read in the CIO PDF. The 14 days come from IRDAI's policyholder site; the 2024 circular itself was not read. The rest of RT-04 is still open.
- **Masking:** `kadi/privacy/names.py`. 480 of 480 grid cases; every cued name in letter set 7 (not looked at while building) was masked. Names with no cue are missed.
- **Totals:** `kadi/document_kind.py` recognises insurer letters: 102 of 102 synthetic letters, tuned on sets 1 to 6; set 7 scored 12 of 12.
- **Schema:** migration `0006_dispute_letters` (three nullable text columns). It ran on Postgres 16.
- **Maintainer still has to:** switch on Zero Data Retention in the Groq console and ask Groq in writing whether patient data needs an agreement; get the Hindi and Marathi consent text reviewed; ask a lawyer about DPDP rule 8(3).
- **Verified 2026-12-20 in Docker, offline:** Python 4,244 passed, 26 skipped (after merging main with PR 248); web 486, mobile 337; types, web lint, production build, 6 import contracts and `ci_guardrails.py` pass. The web journey (upload, letters, download, claim pack) was walked in a browser against a throwaway Postgres. Playwright was not run.
- **Known limits:** mobile was not run on a device; the BillNyay and BimaNyay letter engines are still separate; the reviewer workflow and safety board are unchanged.

### Result (2026-12-19) — Eighth held-out letter set (merged as PR 250)
- Scored once with the reader at `d087e43` (after PR 247): wrong-value rate 7.4% (6 wrong, 2 spurious of 108), recall 76.7%, precision 89.6%. On the same letters the reader before PR 247 gives 6.5% and 75.6%, so that change gained one policy number and added one wrong amount. The author read the whole data README, not only its format sections (disclosed). The set is spent.
- **Defect found and fixed (same branch):** "Rs. 6.75 lakh" was read as `6.75` in all three languages. New `kadi/denial_letter/amount_units.py` applies thousand/lakh/crore units or refuses the amount. 51 tests; dev and sets 1 to 7 unchanged, `mr-35` now right (a check, not a new score). Python suite 3,132 passed, 12 skipped. Web, mobile and Playwright not run (no change there); the running `api` image does not have the fix until rebuilt.
- **First unseen check of the 2026-12-20 safety work on set 8:** 12 of 12 letters recognised as insurer letters; real-looking names all masked ("Mr. Demo Name" was missed because "Name" is treated as a label). It exposed one gap, now fixed: an address under a name with no "To," line.
- Next: the stated reason (the weakest field), then a ninth set before the next score. Details: `docs/evaluation/denial-letters.md`.

### Task (2026-12-17) — SchemeSetu asks the two PM-JAY questions; BimaNyay says what it does not cover (branch `fix/scheme-age-and-unknown-denial`, committed, not pushed)
- SchemeSetu (plan item S1): optional `has_member_aged_70_or_above` and `is_asha_or_anganwadi_family` on the eligibility routes; a yes gives `eligible` for PM-JAY, anything else stays `ambiguous`. Web and phone ask both ("Not sure" is not sent). Not stored in the income profile, so the background re-check does not use them.
- BimaNyay (I7): `NO_GROUNDS_FOUND` keeps its wire value but now reads "not covered by these rules". Web and phone gained "Another reason (not listed)" (`OTHER`), and the letter reader no longer advises picking the closest type. New Hindi and Marathi strings are machine-written and unreviewed.
- Verified 2026-12-17 in Docker: Python 3,377 passed, 19 skipped, 1 failed only because the container has no `git` (its `git check-ignore` passes on the host); ruff gate and 6 import contracts pass; web 466, phone 334, shared 101 tests, types and web lint pass; both paths checked in a browser against a throwaway API. Phone screens were not run on a device.
- Follow-on the same day: the rejection type now starts empty on web and phone; web keeps the button off and the phone asks for it before sending or queuing. The web follow-up form also offers "Another reason", which it lacked. Web 468 and phone 335 tests, types and web lint pass; web checked in a browser. `tests/e2e/specs/walkthrough.spec.ts` now picks a type; the Playwright suite was not run.

### Task (2026-12-16) — Last mobile advisory (branch `security/semver-advisory`)
- `semver` 6.3.1 → 6.3.2 and 7.8.5 → 7.8.6 in `apps/mobile/package-lock.json` only (GHSA-rfgr-cjwv-66j6). `npm audit` reports 0; 330 tests, type check and Android export pass.

### Task (2026-12-17) — Web `semver` advisory (branch `security/semver-web`)
- `semver` 6.3.1 → 6.3.2 and 7.8.5 → 7.8.6 in `apps/web/package-lock.json` (GHSA-rfgr-cjwv-66j6, Dependabot alert 192); npm also brought the lockfile's own version up to `1.2.0-rc.1`. `npm audit` reports 0; 461 web tests, type check, lint and production build pass.

### Task (2026-12-16) — Dependency alerts 187 (`glob`) and 170 (`minimatch`) (branch `security/dependency-alerts`)
- `@lhci/cli` 0.16.1 → 0.17.0 (root); an override `@expo/fingerprint` → `minimatch ^11.0.8` (mobile), to be removed once Expo asks for 11. This replaces the "3 moderate `minimatch`" mobile status recorded below; one moderate `semver` advisory remains. No real Lighthouse, prebuild or device run.
### Task (2026-12-16) — Mobile part-payment deductions panel (branch `feat/mobile-deductions`)
- The web panel on the mobile BimaNyay screen (`DeductionMatch.tsx`, `services/deductions.ts`), with the same translations. 330 mobile tests and the type check pass. Not run on a phone or emulator, or against a live API.
- Android bundle 2,715,979 B; budget raised to 2,750,000 B (maintainer's ruling, `docs/development/performance-budgets.md`).
### Task (2026-12-16) — Case-bill check and two fixes (branch `fix/case-bill-lines`)
- "Use the bill in my case" is confirmed on an uploaded itemised bill (`tests/e2e/specs/case-bill-lines.spec.ts`: 7 lines, right amounts, matching works).
- Fixed: a table row opening with a single letter ("5 X Ray Chest", "C Arm") kept its serial number in the item name (`kadi/line_items.py`); the deductions panel showed an old answer after its inputs changed.
- Verified: 461 web tests, eslint, tsc; Playwright 71 passed against a web image built from this branch. The running `api` image does not include the bill-reader fix.

### Task (2026-12-16) — Letter date and clause forms (branch `fix/clause-and-date-reading`)
- `kadi/denial_letter`: more date forms and place-date lines; event dates and "your ... dated" are not the letter date; "Clause No.", Devanagari "क्रमांक / क्र.", IRDAI "Code Excl"; statutes are not policy clauses. Tests: `test_denial_letter_date_and_clause_forms.py`. Dev figures unchanged; not measured on held-out letters (needs a fifth set).

### Task (2026-12-16) — README with recordings and diagrams (branch `docs/readme-visuals`)
- `README.md` rewritten around screen recordings (`docs/assets/readme/*.webp`, synthetic data, web app), five hand-written SVGs and three Mermaid diagrams. Stale facts fixed (test totals, sign-in, mobile and deployment status). The recordings and figures are a snapshot of 2026-12-16 and need retaking when those screens or numbers change; the capture script was temporary and is not in the repo.

### Result (2026-12-17) — Fifth held-out letter set
- Written blind by a model agent (format rules only), scored once with the reader at `5060408` (after the 16 Dec date and clause changes): wrong-value rate 8.3% (9 wrong, 0 spurious of 108), recall 74.4%, precision 88.2%. Clause 8 correct / 0 wrong; date 10 correct / 2 wrong (`hi-23`, `hi-25`); stated reason is the weak field (3 correct, 6 wrong). Some wrong values may be label faults (TPA letterhead, two-reason letters). The set is spent; next, fix the reason rule and the date failures on the dev split, then write a sixth set. Details: `docs/evaluation/denial-letters.md`; output `docs/evaluation/denial-letters-heldout5-result.json`.

### Result (2026-12-17) — Seventh held-out letter set (branch `eval/heldout-7`)
- Written blind (format rules only), scored once with the reader at `cfccb2c` (after the appeal-line and disclaimed-ground fixes, which were designed from sets 4 to 6, so this is the first set they were not made from): wrong-value rate 3.7% (3 wrong, 1 spurious of 108), recall 66.7%, precision 93.6%; all four errors are in the Marathi letters. Lowest of the seven sets, not shown to be caused by the fixes (new author, 12 letters). The set is spent; next, read the errors on dev lookalikes and write an eighth set. Details: `docs/evaluation/denial-letters.md`; output `docs/evaluation/denial-letters-heldout7-result.json`.

### Result (2026-12-17) — Sixth held-out letter set (branch `eval/heldout-6`)
- Written blind by a model agent (format rules only), scored once with the reader at `a6abe23` (includes the stated-reason fix, PR 245): wrong-value rate 7.4% (7 wrong, 1 spurious of 108), recall 67.1%, precision 88.1%. Stated reason is still weak (3 correct, 5 wrong; all four English letters wrong), so the fix did not improve it on new letters. Nothing was tuned and the wrong values were not read. The set is spent; next, find why the reason fails (dev lookalikes only) and write a seventh set. Details: `docs/evaluation/denial-letters.md`; output `docs/evaluation/denial-letters-heldout6-result.json`.

### Change (2026-12-17) — Stated-reason rule: appeal lines and disclaimed grounds (branch `fix/reason-rule-2`)
- Read the nine "different-kind" reason errors on held-out sets 4 to 6: 3 were appeal-route sentences ("within 15 days") taken as a late-notice reason, 1 a ground the letter disclaims, 1 already fixed, 4 defensible alternatives or lexicon gaps. `reason.py`: appeal-route advice is never the reason; a disclaimed ground ("not treated as the ground") and its kind are not candidates. 6 tests written first; 166 kadi and the `apps/api` denial tests pass; dev unchanged. Effect on new letters unknown; seventh set needed. Sets 4 to 6 are now read as well as spent.

### Change (2026-12-17) — Stated-reason rule, claim recitals (branch `fix/reason-rule-2`, from PR 245)
- `reason.py`: a sentence that recites the claim (amount plus "claimed" / "दावा केला") without a refusal or cause ranks one step lower (it matched reason words through a hospital name). Dev count unchanged. Of the five dev stated-reason "wrong" values, four are label-style differences (both sentences defensible), one was this fault; three misses are deliberate abstentions. Decided 2026-12-17: the scorer reports a same-kind second reading (`stated_reason_same_kind`) beside the unchanged strict figures. Result: on dev all 5 "wrong" reasons are same-kind, but on held-out sets 4 to 6 only 4 of 13 are, so 9 of 13 are a different kind of reason from the label (real faults dev hides); held-out wrong-value rate 8.3/8.3/7.4% strict becomes 7.4/7.4/5.6%. Details: `docs/evaluation/denial-letters.md`.

### Change (2026-12-17) — Stated-reason rule (branch `fix/reason-rule`, PR 245)
- `kadi/denial_letter/reason.py`: a "Label : value" notice line is its own unit and only reason-labelled lines (Remarks, Reason, कारण...) are candidates; advice about resubmitting ("you may submit a fresh claim...", Hindi, Marathi) is never the reason. Test: `test_denial_letter_reason_forms.py`. Dev figures unchanged; 156 kadi and the `apps/api` denial tests pass; a wrapped `Decision:` line must stay one sentence (CI caught a first version that split it). Four of the six set-5 reason errors were label choices in two-reason letters and were left alone. Needs a sixth held-out set to measure.

### Result (2026-12-16) — Fourth held-out letter set (branch `eval/heldout-4`)
- Written blind by a model agent (format rules only), scored once, reader unchanged (`97c8f22`): wrong-value rate 8.3% (8 wrong, 1 spurious of 108), recall 58.0%, precision 85.0%. Weakest: clause (2 correct, 4 wrong), letter date (7 of 12 missed, none wrong). The set is spent. Next fixes go on the dev split only; details in `docs/evaluation/denial-letters.md`.
### Task (2026-12-16) — Deductions web screen (roadmap 4.4), branch `feat/deductions-screen`
- **What:** a "Paid only part of your bill?" panel in BimaNyay (`apps/web/app/components/modules/bimanyay/DeductionMatch.tsx`, `apps/web/app/lib/deductions.ts`): the amount deducted (starts from the form's refused amount, editable), the bill pasted one item a line, or taken from the case's bill lines (`POST /api/v1/billnyay/cases/{id}/audit`), then `POST /api/v1/bimanyay/deductions/match`. Lines without an amount or name are named, never dropped. Wording states arithmetic only. Hindi and Marathi are machine translated and unreviewed.
- **Verified:** 461 web tests, eslint, tsc; Playwright 68 passed (new `deduction-match.spec.ts` against the real API, an axe scan of the panel, a phone width, and a case-bill step in the walkthrough).
- **Open:** no mobile screen; a bill line whose last number is not the amount would be misread (the panel shows the count and total so the person can check); the walkthrough's case-bill step accepts either lines or the "no bill lines" message.

### Check (2026-12-16) — deferred checks run on `fix/photo-letter-number-slips`
- `lint-imports`: 6 contracts kept, 0 broken. Terminology audit: 0 placeholder mismatches, 0 untranslated, 0 leakage (17 multi-term concepts and 4 spelling variants are for the native-speaker review).
- Playwright (`tests/e2e`), run in `devinfra/node-dev:24` with Chromium (not Chrome) and apt system libraries, host networking, throwaway account deleted by teardown: 50 passed, 2 failed, 4 did not run. `mobile-preview.spec.ts` failed only because it hard-codes `channel: 'chrome'`. `walkthrough.spec.ts` step 4 expects the text `Tier 1: Insurer GRO Representation` but the page shows `Tier 1: Insurer GRO Appeal`; the spec dates from 2026-12-06 and this branch does not touch that text, but it was not re-run against `main` to confirm. Steps 5 to 8 of that walkthrough did not run because they depend on step 4. The retry and retake messages are not covered by any spec. **Fixed the same day:** the channel is now `PW_CHANNEL` (default `chrome`, empty for bundled Chromium) in `account.ts`, the config, the setup and `mobile-preview.spec.ts`; the walkthrough expects the current tab text `Tier 1: Insurer GRO Appeal`. Full rerun: 56 passed, 0 failed. **Specs for the new messages added** (`tests/e2e/specs/denial-letter-messages.spec.ts`, 7 tests, reader answers faked in the browser): the busy retry, the give-up message, and each retake sentence, seen in a real browser on the rebuilt web image. Full suite: 63 passed. Still not checked: the mobile app's messages on a device.

### Task (2026-12-15, night 2) — Retake wording names the real cause (uncommitted on `fix/photo-letter-number-slips`)
- **Found:** the apps never showed the API's `message`. They had their own fixed text: every poor photo got "only part of this document" and every unreadable one "a clearer photo usually helps", which is wrong for a Hindi or Marathi letter.
- **What:** the parser result has `ocr_second_pass` (`None`, `ran`, `off`, `unavailable`); the API response has `note` (`partial`, `low_quality`, `script_tried`, `script_not_enabled`) and a matching English `message`; web (`letterNoteKey` in `apps/web/app/lib/denialLetter.ts`, used by `LetterUpload` and `ConfirmFacts`) and mobile (`letterNoteKey` in `apps/mobile/src/services/denialLetter.ts`, used by `LetterReader`) pick the sentence. An older API without `note` keeps the old two sentences. `docs/api/openapi.json` and the vendored client types were regenerated. Hindi and Marathi for the 5 new sentences are machine translated and unreviewed.
- **Limit:** `script_not_enabled` is shown for any garbage reading when the second pass is off, so it says "if the letter is in Hindi or Marathi", not that it is. Not checked in a browser (sign-in needed).

### Task (2026-12-15, night) — Retry when the letter reader is busy (uncommitted on `fix/photo-letter-number-slips`)
- **What:** the API answers 503 + `Retry-After: 10` when the reader is occupied (one image at a time). Web (`readDenialLetterPatiently` in `apps/web/app/lib/denialLetter.ts`, used by `LetterUpload.tsx`) and mobile (`apps/mobile/src/services/denialLetter.ts`, used by `LetterReader.tsx`) now wait and retry up to 2 more times, showing "The letter reader is busy with another letter. Trying again in {seconds} seconds (attempt {attempt} of {attempts})." (Hindi and Marathi machine translated, unreviewed). Only 503 is retried; 429, offline and other errors show at once; leaving the screen aborts the wait. Web wait = Retry-After clamped to 2 to 15 s; mobile = 10 s (the shared api-client does not expose the header; changing it would mean regenerating vendored copies).
- **Verified:** new tests `apps/web/tests/denial_letter_busy_retry.test.ts` (16) and `apps/mobile/tests/denial_letter_busy_retry.test.ts` (14); all web (441) and mobile (305) tests pass, eslint and tsc clean, `scripts/run-checks.mjs` passes. Node tests run in `devinfra/node-dev:24` with web `node_modules` in the volume `aro_web_nm` (not on the host).
- **Open:** browser check of the message (see the entry below once done); real-device check on the phone; no server-side queue was added, so a long line of Hindi photos still ends in the busy message.

### Task (2026-12-15, evening) — Hindi and Marathi OCR for photographed letters (uncommitted on `fix/photo-letter-number-slips`, after PR 231's commits)
- **What:** `OCR_FALLBACK_LANGUAGES` / `OCR_FALLBACK_CONFIDENCE` second pass in `packages/kadi/kadi/ocr/ocr_parser.py` (English reader first; Devanagari reader only when mean confidence < 0.4; better reading kept; missing weights keep the first reading). Loading `hi,mr,en` for every image made English worse (0.79 to 0.55), so it is a fallback. Devanagari slip rules in `denial_letter/fields.py` (dropped anusvara in labels, spaces around date separators, rupee sign read as `र`, `95 . 000`, bare amount after an amount label). Compose bakes `en,hi,mr` and turns the fallback on; `.env.example`, `environment-variables.md`, `devanagari-ocr.md`, `denial-letters.md` (last section), troubleshooting updated; Docker mirror synced.
- **Result on generated letters (8 per kind):** correct values hi scan 0 to 12, hi photo 0 to 13, mr scan 0 to 17, mr photo 0 to 16; English unchanged; dev-split text letters unchanged (2.8 percent wrong). Wrong values remain (hi scan 13, mr 10 to 11 of about 47 fields): one-character slips in the insurer name and policy number, and 3 claimed amounts with a misread digit. The paid amount of 0 is usually dropped by the engine. Generated letters only, not real phone photos.
- **Defect found while building the image:** `scripts/fetch_ocr_models.py --languages en,hi,mr` downloaded only the Devanagari model (EasyOCR builds one model for en+hi+mr), so the English-only first-pass reader had no weights; the script now fetches English separately (test `test_english_and_devanagari_are_fetched_separately`). Rebuilt `arogyarakshak-api` (weights: detector, `english_g2`, `devanagari`) and checked live in the running container through `read_denial_letter`: a generated Hindi photo (12 s), Marathi scan (9 s) and English photo (3.5 s) each read with the right claimed amount and date.
- **Open:** a native speaker should check what the reader says for Hindi and Marathi photos; real-phone photos of letters; the `stress-api` image is built separately and was not rebuilt;

### Task (2026-12-15, later) — Poor-photo work for "Harden it" (uncommitted, on `week/2026-12-14`, whose PR 230 is merged: branch from `main` before committing)
- **Cause found:** photographed and scanned English letters were read with mean OCR confidence about 0.78, so the retake gate never fired, yet amounts were wrong because the engine writes `95,000` as `95 , 000` / `95 000` and the reader stopped at the first space. Also a lost dot in a date and the word "Officer" read as `Of4icer` taken as a policy number.
- **Fix** in `packages/kadi/kadi/denial_letter/fields.py` with tests `test_denial_letter_ocr_slips.py`: join a space-split thousands group (digits all present), leave a number cut short by a garbled group unread, accept a date that lost its first dot, require four digits for an unlabeled identifier. Same seeds before to after: scan wrong-value rate 56.5% to 34.8%, photo 37.5% to 16.0%; no wrong amount or date left. Remaining wrong values are one-character misreads in the insurer name and identifiers, shown as read.
- **Not fixed / open:** Hindi and Marathi photos are unreadable with `OCR_LANGUAGES=en` (confidence 0.22 to 0.29, nothing found) and the "try a clearer photo" message is wrong for that cause; needs `OCR_LANGUAGES=hi,mr,en` with baked weights, not measured. Everything above is on generated letters, not real phone photos. Details: `docs/evaluation/denial-letters.md`, last section.

### Task (2026-12-15) — Audit fixes, deductions, mobile follow-up, synthetic corpus, stress run, observability (branch `week/2026-12-14`, uncommitted)
- **Audit fixes:** four gitleaks fingerprints added to `.gitleaksignore` (a storage-key name and fake markers; not yet seen green on GitHub); follow-up letter no longer prints `"...".` (`_quote`); the reader now reads the insurer name from the letterhead (`kadi/denial_letter/insurer.py`; dev split 0 to 19 of 20 correct); photo-quality gate in `app/services/denial_letter.py` (mean OCR confidence below 0.55 asks for a retake, below 0.35 with nothing found refuses).
- **Third held-out set** (`denial_letters_heldout3_synthetic.jsonl`, 12 letters): scored once before the insurer rule: wrong-value rate 5.6 percent, recall 57.0 percent, insurer name 0 of 12. The set is spent; a fourth is needed before the next held-out score.
- **Deductions (roadmap 4.4):** `bimanyay/deductions.py` + `POST /api/v1/bimanyay/deductions/match` (stateless, no-store, sign-in required). No web screen yet.
- **Mobile:** "What to do today" card and the follow-up letter (`NextStep.tsx`, `FollowUpLetter.tsx`); hi/mr strings are machine-translated and unreviewed. Mobile bundle budget (2,700,000 B) not re-checked.
- **Synthetic corpus (ADR-039, `scripts/synthetic_corpus/`):** 50,000 users, 585,920 documents in MongoDB (`docker-compose.testdata.yml`, port 47110), accounts and cases in the separate Postgres database `arogya_stress`; `stress.py` drives a second API (`stress-api`, port 47111). Reports: `docs/evaluation/stress-findings-2026-12-15.md`.
- **Defects the stress run found, fixed with tests:** lost status log (`case_ingestion`), duplicate claim submission 500 and 8-character claim-reference collisions (`daavisetu/claims.py`, `generator.py`; new references are 16 characters).
- **Observability:** `app/telemetry/claim_flow_metrics.py` (9 metrics, 5 spans, closed labels), two dashboards (Rejected-claim flow, Load and stress), four alerts (`arogya-claim-flow`), Prometheus scrapes `stress-api` as `workflow="stress"`; docs in `docs/operations/observability.md`. Verified live: targets up, six dashboards provisioned, `promtool check` clean.
- **Hub (2026-12-15):** `infrastructure/hub/index.html` now links the load-test API, the two new dashboards and alert rules, 11 Archify diagrams/explainer (`docs/architecture/archify/`, served at `/diagrams/`), code analysis of 11 scopes (`docs/architecture/code-analysis/2026-12-15/`), stress and evaluation reports. Hub mounts added in `docker-compose.stack.yml`. Findings: web 1 error (was 1), mobile 1 (was 2), packages 13 warnings (same).
- **Not done (the user deferred them to the end):** native-speaker review of hi/mr text, practitioner review of the 14 rules, the real-phone checks (reminders, `.ics`, screen reader), lint-imports, terminology audit, Playwright, a single-invocation full run.

### Task (2026-12-13) — Audit batch 4: CHIEF-02, Judge, CHIEF-05, REG-03, REG-02 (branch `fix/audit-batch-4`, uncommitted)
- **CHIEF-02:** `kadi.line_items.looks_like_medicine` treats a drug name with a TRAILING route (IV, IM, SC) as a medicine ("Paracetamol IV"); a leading route ("IV Cannulation") stays a procedure.
- **Judge:** `run_judge_agent(letter_kind=...)`; `hospital_bill_query` is scored on itemised amounts, a written-explanation request, the CGHS "reference, not a cap" statement, placeholders and stray denial wording. The API passes it for the offline bill letter. Default unchanged; unknown kinds raise `ValueError`.
- **CHIEF-05:** rupee amounts in the stored check summary show ₹ (`summaryValueText`); the appeal download button reads "Download appeal PDF with tamper-check code" (web, mobile; hi/mr machine-translated, unreviewed). The default signing secret was already refused under `APP_ENV=production`.
- **REG-03:** the 5 percent above the NPPA ceiling is shown as a GST allowance with its source (`MEDICINE_GST_BASIS`; 56th GST Council decision, 3 Sep 2025, notification not checked).
- **REG-02:** offline letters (en/hi/mr) and the Barrister prompt no longer call 30 days an IRDAI mandate; they ask for a written reply within 30 days of the letter. Regulation 27 (2016) was repealed in 2024; a practitioner still has to check the rule.
- **Re-measurements, not gains:** demo scenario A now also triggers DawaCheck because "Paracetamol IV" is a medicine, so `context_reuse_synthetic.jsonl` was regenerated (22 → 24 reads, modelled DPR 0.8421 → 0.8571). The evaluation baseline was regenerated; five CRMA and appeal metrics had already risen on `main` after 1.1.0 (checked on a clean stash), unrelated to this batch.
- **Verified 2026-12-13 (Docker, Python 3.11, easyocr and opencv installed):** `pytest` 3,030 passed, 18 skipped, 0 failed; CI ruff gate, `lint-imports` 6 kept, `ci_guardrails` and the evaluation gate pass. Web 369 tests, tsc and lint clean; mobile 244 tests and tsc clean; root 101 tests; `check:generated` 3/3. Not run on a device; not run on GitHub CI.
- Still open from the audit: RT-04 and the regulatory claims (practitioner), CHIEF-02's NPPA-list lookup was not needed (route marker only), REG-02's law check.

### Task (2026-12-12) — v1.1.0 released; phone APK for home-network testing (no repo code changed)
- `v1.1.0` is tagged on `main` (`54c629f`) and `release.yml` ran successfully: wheels, npm tarballs, SBOMs, `SHA256SUMS`. No APK is attached because `MOBILE_API_URL` is unset (APK needs a hosted https API, still an open pilot-gate item).
- A throwaway APK was built locally in Docker (not by the workflow; no attestation) pointing at the maintainer's PC `http://192.168.1.10:47101`, with cleartext HTTP enabled by patching the generated `AndroidManifest.xml` in the build container only. File: `dist/apk/arogyarakshak-1.1.0-lan-test.apk` (git-ignored). Needs the API on a LAN-exposed port (override file kept outside the repo), same Wi-Fi, and possibly a Windows Firewall rule for 47101. Not installed or tested on a phone. Use synthetic documents only (plain HTTP, open to the LAN).
- A first APK pointed at a placeholder address was briefly published as pre-release `apk-preview-1.1.0`; it was deleted along with its tag.

### Task (2026-12-11) — Audit batch 3 (branch `fix/audit-2026-12-11`)
- **RT-08:** the BimaNyay moratorium ground (EN/HI/MR) now states tenure and "no fraud alleged" as the patient's reading ("as I read the insurer's letter…"), not as established fact.
- **RT-07:** the Bima Bharosa portal text shortens the quoted insurer reason (marked "…") instead of cutting off the request at 2,000 characters.
- **Mobile:** BimaNyay screen sends an optional insurer reply date (`YYYY-MM-DD` text field), and a `422` is shown as "check the details" instead of being queued for offline retry. Not run on a device.
- **CHIEF-03:** Kadi resolution adds `procedure_conflict`: two procedure names naming different operations (`-ectomy`, `-plasty`, `-scopy`, …) are never merged or offered as duplicates; spelling variants (appendicectomy/appendectomy) still match. Same-script only. `scripts/evaluate_entity_resolution.py`: zero false merges, merge P/R unchanged, ask rate 0.14 → 0.13.
- **CHIEF-04:** `AppealResponse.letter_kind` (`insurer_denial_appeal` | `hospital_bill_query`); web and mobile show the "fill in the denial details" notice only for denial appeals.
- Still open: RT-04 and the regulatory claims (need a practitioner), CHIEF-02, CHIEF-05, REG-02/03. The Judge agent still scores the offline bill query against denial criteria, so it may show "Automated check suggests revision".

### Task (2026-12-11) — Audit fixes CHIEF-01 and REG-01 (uncommitted, on `release/1.0.0` working tree)
- Read-only audit in `audit-2026-12-11/` (untracked; `REPORT.md` is the summary). Two P1 findings fixed test-first:
- **CHIEF-01:** `billnyay.agents.icd_audit` returned "consistent" when any one billed procedure matched the code, so an appendicitis bill that also billed a cholecystectomy read as consistent. New status `mixed` plus `conflicting_procedures` (procedures the table expects only for a different diagnosis). Procedures outside the table still do not count against the bill. `plausibility.py` treats `mixed` as before (it computes conflicts itself). Web label added (HI/MR machine-translated, unreviewed).
- **REG-01:** `bimanyay.tracker` counted the Ombudsman's one-year limit from the dispute start date, and the web/mobile apps always send today, so the shown deadline could be LATER than the real one (Insurance Ombudsman Rules 2017, r.14(3)(b), counts from the insurer's reply). New optional `insurer_reply_date` on `POST /api/v1/bimanyay/timeline` and an optional date field in the web form; without it the explanation and instructions say the real deadline may be earlier. Mobile still sends no reply date (gets the warning). The date is not stored (no migration).
- OpenAPI contract and vendored client types regenerated. Open from the audit: CHIEF-02/03/04/05, REG-02/03, nine unverified regulatory claims.
- A passed Ombudsman limit is `OVERDUE` whatever the current tier.

### Task (2026-12-11) — BimaNyay red-team batch 2 (uncommitted, same working tree)
- **RT-01/06:** `ClaimDenialInput` now refuses NaN/inf, tenure outside 0–100, claimed ≤ 0, negative denied, and denied > claimed (422 from `/bimanyay/analyze`). Before, NaN tenure produced a "grounds found" letter saying "nan years".
- **RT-02:** category text is normalised (`pre-existing disease` → `PRE_EXISTING_DISEASE`) so free-text categories reach the moratorium rule instead of "no grounds found". Not made an enum: variants such as `PRE_EXISTING` were already accepted.
- **RT-05:** `POST /bimanyay/timeline` refuses unreadable/impossible dates, a future reply date and unknown `current_tier` (422) instead of silently using today. The package function keeps its disclosed fallback for other callers.
- **RT-03:** the appeal-grounding check now extracts "paragraph N" / "पैरा" / "परिच्छेद" citations; the templates' own paragraphs (13, 17(a–c), 19) are listed in `STATIC_REFERENCE`, so an invented paragraph is now ungrounded. Clauses quoted from the insurer's own letter stay allowed by design.
- Still open: RT-04 (hard-coded citations need a practitioner to verify against IRDAI/Ombudsman texts), RT-07 (portal text cut at 2,000 chars), RT-08 (user's "no fraud alleged" answer is stated as fact). Report: `audit-2026-12-11/REPORT.md`.

### Task (2026-12-11) — Roadmap: one product focus, startup and government tracks (docs only)
- Added `docs/planning/roadmap-2026-12.md`: close the 1.0.0 release, lead with claim-rejection challenges (BimaNyay), interviews before more code, clear the non-code pilot gate, then the 30-case concierge test (also Term II), settle the name (LIC "Arogya Rakshak" risk) before incorporating, then a partner pilot. Government track: grants and fellowships first, link to public services, sell to government only after pilot results.
- No new features or modules during this period. Grant scheme terms have not been checked.

### Task (2026-12-11) — torch upgrade (branch `deps/torch-upgrade`, stacked on `ci/audit-package-deps`)
- `constraints-cpu.txt`: torch 2.14.1+cpu / torchvision 0.29.1+cpu (newest matched pair; 0.29.1 needs torch>=2.14). All nine accepted advisories are gone, and the `package-dependencies` audit ignores nothing.
- Checked: the clean-install audit has no findings; EasyOCR output on 4 sample images is identical to 2.7.1 (confidence ±0.001); in the new image kadi has 764 passed and the other packages 830 passed; `/health` returns 200. The local `.venv` still has 2.7.1; reinstall it with `-c apps/api/constraints-cpu.txt`.
- **Handoff:** PR 224 (targets the #221 branch; merge #221 first).

### Task (2026-12-10) — Audit everything the API image installs (branch `ci/audit-package-deps`)
- New blocking `package-dependencies` job in `security.yml`: installs requirements, the six packages and `kadi[semantic]` with the CPU constraints, then pip-audits a freeze (`--all`, `+cpu` stripped) so torch and setuptools are seen. Found setuptools 79.0.1 in the image venv; `requirements.txt` now sets `setuptools>=84.1.0`.
- Nine torch 2.7.1 advisories are accepted and documented in `docs/security/supply-chain.md` ("Accepted advisories (temporary)"); a test keeps the ignore list and the doc identical.
- **Next:** torch upgrade (>= 2.10, matching torchvision, check EasyOCR), then remove the ignores.

### Task (2026-12-10) — Relicense MIT → AGPL-3.0-only (branch `chore/relicense-agpl`, ADR-037)
- All five members consented (recorded by the maintainer). Root and package `LICENSE` files now hold the unmodified AGPL-3.0 text (from GitHub's licence API); `pyproject.toml` / `package.json` say `AGPL-3.0-only`; image label, README badge/footer, package READMEs, web footer and disclaimer (en/hi/mr) updated; `NOTICE` added; packaging tests updated.
- Releases up to 1.0.0-rc.3 stay MIT. PyMuPDF (`kadi` runtime dep) is AGPL-3.0, so the relicense also removes an existing licence mismatch.
- **Not in the repo on purpose:** ownership agreement, trademark and copyright filing packs live in the maintainer's git-ignored `legal-private/` folder. **Name risk:** LIC has sold a health plan "LIC's Arogya Rakshak" since 2021 — a trademark search and legal advice are pending before any filing; a rebrand may follow.
- **Handoff:** not pushed; the maintainer reviews and opens the PR. Hindi/Marathi strings changed only in the licence name.

### Task (2026-12-10) — Tagged releases (branch `release/publishing`, ADR-036)
- `.github/workflows/release.yml` replaces `supply-chain.yml`. On a `vX.Y.Z[-alpha|beta|rc.N]` tag on `main` with green CI it builds the API and web images (scan gate, SBOM, keyless cosign, provenance), six Python distributions, three npm packages, an optional test-signed APK, and a GitHub Release with checksums. PyPI and npm publishing are opt-in (`PUBLISH_TO_PYPI`, `PUBLISH_TO_NPM`) with trusted publishing. Every action is SHA-pinned.
- Python distributions are now `arogyarakshak-<module>` (`kadi` is taken on PyPI); import names unchanged. Each package has a LICENSE; billnyay declares `reportlab` and ships its data; kadi no longer ships its OCR tests.
- `packages/{design-tokens,api-client,i18n}` have npm manifests and a build (`scripts/release/build-npm.mjs`); the apps still use the vendored copies.
- One version for everything: `scripts/release/version.mjs set|check|show`; notes come from `CHANGELOG.md` (`scripts/release/notes.mjs`).
- Web: `NEXT_PUBLIC_API_URL=same-origin` makes one image work on any domain behind Caddy.
- Verified locally: packaging, version, npm and workflow tests; wheels installed in a clean venv; `twine check --strict`. **Not verified:** the workflow has never run on GitHub; nothing is published; the maintainer must configure environments, tag ruleset, PyPI/npm and `MOBILE_API_URL` (`docs/development/releasing.md`).
### Task (2026-12-10) — Phase 1, demo defects (branch `phase1/demo-and-tests`)
- Rate limits: a 429 or 5xx on `/auth/me` no longer shows "The server cannot be reached" to a signed-in user (likely cause of the unreproduced delete-step error); the demo status is asked once per tab and retried, so a 429 no longer hides the DEMO banner (`lib/session.ts`, `lib/demoSession.ts`).
- Demo credentials and the operator key survive page changes (tab memory only).
- Offline, a bill with lines above the CGHS reference gets a bill-query letter built from the audit (`billnyay/bill_query_letter.py`) instead of the insurer claim-rejection appeal; Scenario A now fits. The Judge still marks it "needs revision" (its checks assume an insurer appeal). Hindi and Marathi texts unreviewed.
- Footer names the 13 October 2025 CGHS rates; Scenario C's card quotes the ₹18.74 ceiling. Tests tie both to the data.
- Not verified in a browser: the banner retry and credential survival (the Docker stack's API only accepts port 47100). The footer was checked in the browser.

### Task (2026-12-09) — Phase 3, single-server deployment (branch `phase3/deployment`)
- Added `docker-compose.prod.yml` with a Caddy TLS proxy, `scripts/backup_db.sh` and ADR-035.
- Verified: infrastructure policy tests, `docker compose config`, backup and restore drill (see the runbook).
- Rehearsed on localhost with the Caddy proxy: 17/17 checks over verified TLS (see the runbook).
- **Not verified:** public certificate, browser session on this setup, server, domain, load test, signed release.
- Work now happens in one folder; the separate phase folders were removed at the maintainer's request.
### Task (2026-12-09) — Phase 5 and 6 readiness (branch `phase5/pilot-readiness`)
- Added `docs/validation/pilot-plan.md` (a nine-line gate; today every line but the draft notice and the laptop rehearsal is "No"), `docs/security/external-review-brief.md` and `docs/legal/privacy-notice-draft.md` (for a lawyer, not publishable).
- Corrected `SECURITY.md`: it claimed differential privacy (not implemented) and implied nothing derived from documents is stored; and the mobile audit row in `supply-chain.md`.
- **The pilot cannot start**: native-speaker, practitioner, clinician and legal review, a server, an outside security test and an approval route are all still missing.
### Task (2026-12-09) — Phase 4, preparing human validation (branch `phase4/validation-packs`)
- `docs/validation/human-validation-plan.md`: what each outside reviewer gets, questions for a lawyer, and proposed designs for a real-document study and an independent test set.
- `scripts/export-translation-review.mjs` writes a 2,743-row review sheet from the real dictionaries (not committed); `dump_ts_copy.mjs` now exports its loader.
- Verified: root tests 82 pass. **Nothing has been reviewed by a person yet.** Needs the maintainer: reviewers, a college approval route, the study size and the pass mark.
- Found: the terminology audit reads 485 strings but the app has about 2,700; the web gettext dictionaries are not in it.

### Task (2026-12-09) — Phase 1, progress stream O13 (branch `phase1/progress-stream`; PR 207 is merged)
- `SSE_TIMEOUT_SECONDS` default raised from 120 to 600 so the stream cannot close before a slow document finishes. Not checked with a real slow document.

### Task (2026-12-09) — Phase 2, mobile upgrade and layout fixes (branch `phase2/expo-upgrade`)
- Expo SDK 52 → 58, React Native 0.88.1, React 19.3.0; mobile CI, dependency scan and preview image on Node 22. Mobile `npm audit`: 3 moderate left (all `minimatch` inside Expo's tooling), no high or critical.
- File delete and download calls moved to `expo-file-system/legacy` (zero retention depends on them).
- Fixed: BimaNyay amount field overflow, truncated bill totals and header name, low-contrast status colours, emoji read aloud in labels, camera screens ignoring safe areas.
- Verified: type-check, 244 mobile tests, 79 root tests, Android bundle 2,465,700 B (budget 2,600,000), web preview at 375 px (sign-in, home, BimaNyay, camera permission). **Not verified:** any device or emulator, camera capture, file share, screen reader, the bill totals card on screen.
- Next: install a development build on a real Android phone, then a TalkBack pass.

### Task (2026-12-09) — Phase 1, API contract (branch `phase1/api-contract`; PR 206 is merged)
- `app/api/contract.py` declares the error envelope on every `/api/v1` operation; file and stream routes declare media types; account and case-action timestamps end in `Z`.
- Fixed: `/schemesetu/eligibility/trend` answered 500 or an invalid `null` for absurd years or incomes; `false` was accepted as a number (an income of 0) and non-booleans as consent.
- Fuzz (Schemathesis 4.35.0, signed-in routes, 115 operations): no schema violations and no 500s; 5 expected 503s (admin key unset) and 11 domain-rule rejections remain. Account routes were not re-fuzzed.
- Next in Phase 1: `price_basis` mutation survivors, the delete-step "server cannot be reached", the 120 s progress stream, branch cleanup, issue triage, dependency alerts.

### Task (2026-12-08) — Phase 1, identifier privacy (branch `phase1/privacy-redaction`)
- `redact_pii` masks labelled record numbers (UHID, MRN, bill, invoice, claim, policy, admission, registration, member, IP, OP; some Hindi and Marathi labels). Since 2026-12-10 also patient/hospital/IPD/OPD/"Reg." numbers, CCN, pre-auth, TPA, health and ration cards, PM-JAY beneficiary IDs, URN, lab, sample, employee, voter ID, passport and driving licence. "Ref No" is not masked (IRDAI circular citations use it).
- Both Groq call sites (Kadi extraction, BillNyay `GroqClient`) send masked text; the patient name is read locally by `labelled_patient_name`.
- BimaNyay's failure log no longer writes the policy number.
- Unlabelled identifiers were not masked then (since 2026-12-28 many are, see K5). No live Groq call or real document was checked.
- The exam checkout (`test/thorough-testing`, PR #205) and its running images do not have this change: for the exam, describe the old behaviour.

### Task (2026-12-08) — Phase 0, exam freeze
- Parallel OCR box reading removed; `pytest packages/kadi` 738 passed, 6 skipped.
- Backup deck gained a "Known limitations" slide; viva sheet `docs/academic/exam/viva-known-limits.md`. The college-format deck and report were not touched.
- Demo rehearsed (Scenarios A, D, E; two clean 20/20 runs, mail and Groq off; smoke 60/60). Run sheet `docs/academic/exam/demo-backup/RUNSHEET.md`; the backup video beside it is git-ignored. OCR on the new image: 13.9 s first read, 8.1 s after.
- Phone screens checked in the browser preview **against mock data** (the stack had real email on, so no account was made). Open, not fixed: BimaNyay "Claimed Amount" overflows; BillNyay total truncated; `#22c55e` text contrast about 2.3:1; doubled notice icons; dim step numbers in dark Home; on web, `expo-camera` loads `jsqr` from `cdn.jsdelivr.net` (breaks the network rule in AGENTS.md).
- Demo problems, not fixed: HTTP 429 hides the demo banner and controls; loading a scenario loses the one-time credentials; the offline appeal letter does not fit Scenario A; stale footer and Scenario C text.

### Task (2026-12-07) — Phone UI brought closer to the web (uncommitted, `apps/mobile`)
Header (emblem + wordmark, round 44 px buttons, language choice in a bottom sheet), tab bar icons, Home (dark forest
hero with one pill action, zero-retention row, numbered case journey, module cards with the web's icons and accent
colours) and Sign in (forest brand panel) now follow the web. Fonts switched to the web's Manrope (+ Inter,
JetBrains Mono); Fraunces and Plus Jakarta Sans removed. Icons and the emblem are small tintable PNGs rendered from
the web's lucide icons and brand geometry by `apps/mobile/scripts/build-visual-assets.mjs` (no `react-native-svg`,
which cost +227 KB of JS). Module screens (BillNyay, DaaviSetu, BimaNyay, SchemeSetu, DawaCheck) now start with a shared `ModuleHeader` (accent icon tile, Manrope title, badge) and use token colours for status text instead of hex literals; the BillNyay audit result card (stat tiles, status icons per line), the explain toggle and the camera screen (ivory-on-forest controls, line icons, pill tabs) were restyled the same way; the remaining cards (appeal, plausibility, medicines, clinical review and workflow, processing status) now use a shared `CardTitle` (headline face) and `Notice` (boxed, icon plus evidence-palette colours) instead of coloured emoji text; leftover rgba/hex literals in the module screens are tokens; emoji prefixes were removed from translation keys. Eligibility, medicine-price and denial result bodies still use plain text rows. Measured: Android Hermes bundle 2,538,477 B (was 2,506,280 B, +32 KB, budget 2,600,000 B);
icons+emblem about 65 KB of image assets. Mobile type check clean, 236/236 tests. Checked in the browser preview
(sign-in, both themes, language sheet). **Not yet checked visually:** Home and the module screens (need a signed-in
session). Not run on a device or emulator.

### Task (2026-12-06) — Parallel OCR box reading (O1, local commit, not pushed)
`kadi.ocr.ocr_parser._read_text` finds a page's text boxes with the capped PyTorch threads, then reads up to
`OCR_BOX_WORKERS` (default `min(8, processors)`) boxes at once, one thread each; output equals EasyOCR's `readtext`
(`tests/test_ocr_parallel_boxes.py`, includes a real-engine check). Result in the rebuilt server on eight invented
scans and photos: output identical to `readtext` on 8/8, but **no measurable speed-up over the 8-thread cap
alone** (56.1 s for all eight with `readtext`, 55.5 s parallel; uploads through the API 8.6-12.3 s). The cap is
what removed the minutes; finding the boxes (5-6 s) dominates. **Reverted 2026-12-08** (code and test removed; the thread cap stays).
Not checked: other hardware, CPU-limited containers, Devanagari models.

### Task (2026-12-06) — Thorough testing and test report (branch `test/thorough-testing`, local commit, not pushed)
- Evidence run (commit 2505cb3 + changes): 3,492 automated tests, 3,479 passed, 0 failed, 13 skipped (9 skips + 4 `xfail` privacy tests); Python coverage 92.1% (line+branch combined); browser walkthrough 54/54 in Chrome (Groq on, mail off). Report: `docs/testing/test-report.md` / `.pdf` / `test-inventory.csv`; rebuild with `scripts/test_evidence/collect.py` then `build_report.py --pdf` (see `docs/development/testing.md`).
- Defects fixed: HTTP 500 on non-JSON body (Schemathesis; `apps/api/app/main.py`, `test_validation_errors.py`); landing-page contrast; OCR thread cap `OCR_TORCH_THREADS`; guardrail false positive on git-ignored `.env`; cwd-dependent chaos test; root `conftest.py` makes runs hermetic. Compose now passes `OCR_LANGUAGES` and `OCR_TORCH_THREADS`.
- New layers: `tests/property` (Hypothesis), `tests/privacy` (xfail-strict for open defects), `tests/e2e/specs/walkthrough.spec.ts`, Schemathesis fuzzing (manual), mutmut on `dawacheck/price_basis.py` (395 mutants; 2026-12-10: 381 killed, 14 survived, all equivalent — `test_price_basis_exact.py`; was 155 survived). CI installs `hypothesis`.
- Open: bill/claim/admission numbers not redacted ; UHID and policy numbers are not redacted either, except when their digits look like an Aadhaar or mobile number (corrected 2026-12-08); text sent to Groq unmasked; OpenAPI contract mismatches; mutation survivors in price_basis; an unreproduced one-off "server cannot be reached" in the delete step.
- Run browser tests only with `MAIL_TRANSPORT=disabled` on the stack; account routes are rate-limited (10/min).

### Task (2026-12-05) — Audit and failure register (record only)

Open, unverified and fixed items: `docs/evaluation/failure-register-2026-12-05.md`. Nothing was fixed in this
pass. Largest open item: slow scan reading. Cause found (O1): PyTorch uses all 24 threads; 4-16 threads read the
same scan in 6-9 s against about 270 s. Proposed, not applied: read the text boxes in parallel, one thread
each (about 5 s), rather than only capping threads. O13: the progress stream stops at 120 s.

### Task (2026-12-04) — Table-layout bills, 127.0.0.1 sign-up, port block

All ports are now 47100-47110 (ADR-034): web 47100, API 47101. Table-layout bills are read (23/23 invented
lines from PDF, scan and photo). A page opened at `127.0.0.1` moves to `localhost`, which fixes "Could not
reach the server" on sign-up. Open: UHID, bill, claim and policy numbers are not redacted; no real documents
tested; native mobile not run.

### Task (2026-12-04) — Synthetic documents, end-to-end tests, readiness

Assessment: `docs/evaluation/readiness-2026-12-04.md`. Added `scripts/synthetic_docs.py`,
`scripts/evaluate_synthetic_docs.py`, `tests/e2e/` (Playwright, installed Chrome) and a `mobile` browser
preview service on `:8089`. Next: parse table-layout bills (Known Issues). Native emulator not set up.

### Task (2026-12-04) — Full local Docker stack and hub (uncommitted)

One Compose project `arogyarakshak` (10 containers) started with `.\scripts\stack.ps1 up`; hub at
`http://localhost:8088`; details in `docs/development/deployment.md`. Verified: HTTP 200 on every hub
application and report URL, four Grafana dashboards, API logs in Loki, traces in Tempo, `alembic check`
clean, policy checks and stack tests (173 passed, 2 skipped). Not verified: sign-in or a document upload
in this stack, `-Demo` start (config only), `down`. Open: `GROQ_API_KEY` is not set in `.env` (degraded
mode); the API image logs that the httpx tracing instrumentor found no `httpx`.

### Task (2026-12-09) — Exam speaker script PDF (uncommitted)

`docs/academic/presentations/ArogyaRakshak_Exam_Presentation_Script.pdf` (17 pages; source `exam-script-source/build_script.py`,
run with the project venv) is a slide-by-slide script for the 43-slide college-format deck, split by the team's WhatsApp
division: Arya 1-9 and 35-43, Viraj 10-13, 20-22 and the demo, Sanjali 14-16, Anurag 17-19, Raj 23-34. The split inside
"Algorithms" and "Data/results" is my reading of the chat; the deck's own speaker notes still name the older split. Not
rehearsed or timed (about 49 min at the written pace). A 15-minute cut (`..._Script_15min.pdf`, 7 pages, 25 slides
presented, 18 to hide, 2 min 50 s demo) is built by `exam-script-source/build_script_15min.py`. Deck slides 10 and 23 say Expo SDK 52; `apps/mobile` has ~58.

### Task (2026-12-08) — Exam deck redone in the college format (uncommitted)

`docs/academic/presentations/ArogyaRakshak_BE_Exam_Presentation_College_Format.pptx`/`.pdf` (43 slides, 4:3) follow
`docs/academic/PPT_Term_I.pdf`; sources in `docs/academic/presentations/college-format-source/`. The 25-slide original
and the backup deck are unchanged. **Team decision: like the report, this deck is pre-implementation** (proposed design,
planned tests, targets, mockups; no results, status or defects). A copy of the earlier results version is kept as
`..._College_Format_With_Results.pptx`/`.pdf`. Verified: pptx validator, PowerPoint PDF export, visual check, text and
notes scan for leftover implementation claims. Not done: rehearsal and timing. Open: the original deck, backup deck,
poster and abstract still describe the built system; the deck states identifier masking before model calls as a design
requirement, which the code does not yet do.

Later the same day (team feedback): data-set slides now give record counts, file types and sizes measured from the
files; DFDs removed (sections are now "Use Case Diagram" and "Class Diagram"); one outcome slide per module with its
mockup screen; conclusion in plain language. Found while measuring and fixed: `data/download_actual_data.py`
downloaded two PDFs with `verify=False`; certificate checking is back on (both hosts passed a header-only check).

### Task (2026-12-08) — Final Term I report: corrections (uncommitted)

`docs/academic/exam/ArogyaRakshak_C2_Project_Report_Final.docx`/`.pdf` (50 pages) supersede the 7 December report,
which is kept unchanged. Removed: 13 UI mockups, 3 data-flow diagrams, the "Roll No." label (digits stay). Added: section 4.5 module-wise
datasets and outcomes (it describes the working prototype, so the report is no longer purely pre-implementation).
Footer is a borderless two-column table on every page from the Acknowledgement on (none on cover and certificate);
Appendix B is numbered 1 to 8. Verified: text of the unedited sources matched the old PDF; scripted check of page,
heading, figure and table numbering against the lists; docx validator; pages inspected. Open: the IndicSBERT
weight size is printed as "to be confirmed"; the other open points of the 7 December entry.

### Task (2026-12-07) — Term I preliminary project report rebuilt (uncommitted)

`docs/academic/exam/ArogyaRakshak_C2_Project_Report.docx`/`.pdf` were rewritten from scratch (51 pages, Times New
Roman) to the department format in `docs/academic/Project_Report_Term_I.pdf`. It supersedes the report described in
the 4 December entry. **The team's decision for this submission: the report covers analysis and design only.** It
shows no implementation status, test or evaluation results, or defect lists, and UI screens are captioned as mockups.
Build sources and steps: `docs/academic/exam/report-source/README.md`. Verified: opens in Word, page count 51, pages
inspected from the exported PDF. Open: exam seat numbers (roll numbers are printed), Principal's name taken from the
2023-24 template, base paper to be confirmed with the guide, plagiarism report and signatures; the exam slides,
poster and abstract elsewhere still describe the built system. The code defects listed under Known Issues remain.

### Task (2026-12-04) — BE exam poster, work book and report audit (uncommitted)

**Update, same day:** the report was rewritten to `docs/academic/exam/ArogyaRakshak_C2_Project_Report.docx`/`.pdf`
(56 pages, black Times New Roman, sources in `docs/academic/exam/report-source/`); this supersedes the "not edited"
note below. Open: LaTeX and the 25-40 page preference, plagiarism report, signatures, two exam numbers. All exam documents now carry the synopsis
title. Test and latency figures re-run once and aligned across the report and both decks: backend and package suite
2,686 passed, 9 skipped; latency (20 offline runs) median 0.032 s, p95 0.038 s, max 0.044 s.

Done: `docs/academic/exam/ArogyaRakshak_C2_Poster.pptx`/`.pdf` (A3, college template; needs guide approval) and
`docs/academic/exam/ArogyaRakshak_C2_Work_Book_2026-27.pdf` (names, title, guide, year only; marks, reviews and
signatures left blank). Open: the preliminary report still describes the 4 November build (sign-in, denial
outcomes, reference data, figures, screenshots), uses coloured text, and does not meet the work book's format rules
(LaTeX, preferably 25-40 pages, margins, spacing). Report not edited; the team has to ask the guide about format.

### Task (2026-12-04) — BE exam presentation (uncommitted)

Done: `docs/academic/presentations/ArogyaRakshak_BE_Exam_Presentation.pptx`, 25 slides for the 10 December 2026
term-work oral. Speaker notes name each presenter in one block of five: Raj 1-5, Viraj 6-10, Sanjali 11-15,
Anurag 16-20, Arya 21-25. The 78-slide version with the detailed flowcharts is kept beside it as
`ArogyaRakshak_BE_Exam_Backup_Slides.pptx` for examiner questions (its notes mark that presenter split as superseded). Both decks use Times New Roman only.
Code analysis run the same day, reports in `docs/architecture/code-analysis/2026-12-04/`. Demo: without a Groq key
do not open appeal or grievance drafting; enter the state as "Maharashtra". Open: confirm the base paper record,
missing roll numbers and the presenter split; rehearse for time.
Update 2026-12-05: roll numbers and PRNs added to the report, main exam deck and backup deck.
The repository is public, so decide before committing PRNs.
Update 2026-12-06 (uncommitted): added `docs/architecture/technology-stack.md`, a full technology and version reference
(declared vs locked vs dev-venv versions, version gaps in its section 17) and linked it from `docs/README.md`.

Found while tracing code for the flowcharts, verified, **not fixed**:
- BillNyay: the offline or failed-call Groq fallback returns canned denial facts (`DEN-999`) that parse as a real
  denial, so they reach the grievance text and agent prompts; only `denial_facts_extracted=False` records it. UI
  warning not checked.
- SchemeSetu: `check_eligibility` normalises the state but `reasoning_agent._is_maharashtra` and
  `triggers.applicable_schemes` use the raw value ("Mumbai": MJPJAY eligible, trace says not a resident).
- With `GROQ_API_KEY` set, entity extraction sends document text to Groq without PII masking
  (`kadi/extraction.py`; masking covers stored excerpts).

### Task (2026-11-25) — Denial outcomes, issue 185 (branch `phase/stabilization`, uncommitted)

Done: three outcomes, two grounds, cited provisions, drafts that allege nothing without a ground, API, migration
`0005_denial_outcome`, web, mobile, evaluation sets and baseline, ADR-033. Open: practitioner review, the
deadline tracker's unverified day counts, and rules for the other denial types. Issue 185 stays open.

### Task (2026-11-25) — Stabilization phase (branch `phase/stabilization`, uncommitted)

Done in the working tree: cleanup, document corrections, disclosures for stale reference data, strategy
document, verification. Waiting on the maintainer: commit and pull request; pull request 181 (dependencies,
contained in this branch) is open and unmerged by instruction; the decision on replacing the CGHS and NPPA
values. Not verified: signed-in screens in a browser, a device, a real Groq or Gmail run.

### Task (2026-11-25) — Product evolution: sign-in, demo, tracking, localisation, accessibility (merged, PR #180)
- [x] Mandatory sign-in on the API, web and mobile (ADR-029); Gmail transport (ADR-030); demo account; action tracking (ADR-031); outcome-led result pages.
- [x] Web localisation with completeness tests (`docs/localization.md`); automated accessibility audit and fixes (`docs/accessibility/audit-2026-11-25.md`); `docs/BUSINESS_MODEL.md` (proposal only, no payments).
- [ ] Human work: native Hindi and Marathi review; NVDA + Chrome pass; Gmail credentials and first real send; visual sign-off.
- [x] Mobile localisation: remaining screens, cards and service messages translated, with a scan test; checked in the web export, not on a device.
- [ ] Open code work: mobile tracker; web tracker fields for evidence, next step and disputed amount; localised API text.

### Task (2026-11-24) — Kadi package cycles fixed (`llm` ↔ root, `kadi` ↔ `ocr`); analysis reports filed in `docs/` (branch `wave3/integration`, uncommitted)
- [x] Archify Code Analysis of `packages/kadi` run (first run) and filed under `docs/architecture/code-analysis/kadi/` with an index and re-run instructions.
- [x] Cycle `kadi` → `kadi/llm` → `kadi` removed: `redaction.py` moved to the dependency-free `kadi/privacy/redaction.py` (alias kept at `kadi/redaction.py`), `kadi/llm/cache.py` imports it from there (ADR-027). Guards: `.importlinter` contract `kadi-llm-and-privacy-below-root` and `packages/kadi/tests/test_package_layering.py` (both mutation-checked: reverting the import breaks both).
- [x] `kadi` ↔ `kadi/ocr` cycle (it was part of the same 3-module loop): `kadi/__init__.py` now re-exports `parse_document` lazily (PEP 562), so `import kadi` no longer loads `kadi.ocr`; `kadi.parse_document` and `from kadi import parse_document` behave as before. The report now lists it as a **warning** (deferred/type-only edge), 0 errors. Pinned by 3 more tests in `test_package_layering.py` (reverting to the eager import fails one).
- [x] Committed on `wave3/integration` (2026-11-24, `a3cdcc4`). Archify is optional local tooling installed globally (not a project dependency; see `docs/architecture/code-analysis/README.md`).

### Active Task (2026-11-21) — Phase 4 expansion (see `docs/planning/phase4-expansion-plan.md`)
- [x] Plan written; five issue comments posted; Devanagari OCR model and six real public documents downloaded (verified TLS).
- [ ] Workstream A1 next: baseline OCR on the six documents (`["en"]` vs `["hi","mr","en"]`), after the human transcriptions in workstream B exist. Start recruiting two native annotators and two reviewers now (the critical path is people, not code).
- [ ] Needs a human: bilingual IRDAI Protection of Policyholders' Interests Regulations, NHA Adhikar Patra and the Maharashtra GR set (fetch in a browser); the project guide's view on donor documents; a Groq key for live runs.

### Earlier task (2026-11-21) — multilingual QA (#94 #37 #35 #96) (branch `wave1/integration`, uncommitted)
- [x] #94 Devanagari-aware injection hygiene built and tested; #37 mechanical terminology audit built and run; #35 ground-truth corpus added; #96 assessed as not buildable (no retrieval/translation exists).
- [ ] Needs a native Hindi and a native Marathi reviewer: settle `docs/evaluation/terminology-audit.md`, correct `data/terminology/glossary.json`, review the Hindi/Marathi injection phrase lists in `kadi/injection.py`, and translate the audit-grounds/statute text that appears in English inside the localised appeal letters.
- [ ] Needs the user: approve downloading EasyOCR Hindi/Marathi model weights and changing `Reader(["en"])` (then render real test images and measure WER/CER); decide how self-donated real documents would be collected and retained; decide whether to close or re-scope #96 and whether to comment on #96/#105/#110/#111.
- [ ] Commit; run the new tests on GitHub CI (the audit script itself is not in CI because it needs Node).

### Earlier task (2026-11-21) — Phase 4.5 evaluation issues (committed b2d27d3)
- [x] #107 appeal completeness and #115 hallucination/grounding harnesses built, tested (mutation-checked), gated and documented (see section 2).
- [ ] Decide #112 (needs a definition of "context request" for CRR/DPR) and whether to comment on #105/#110/#111 explaining why they do not fit the rule-based design (public comment, needs the user's go-ahead).
- [ ] Commit, and run the new `eval-regression-gate` baseline on GitHub CI for the first time.
- [ ] Still to come in the agreed order: the multilingual/Devanagari QA issues #94, #96, #35, #37; the containerised API log-path check needs approval to pull/build Docker base images.

### Earlier task (2026-11-20) — Wave 1 integration (branch `wave1/integration`, not merged to `main`)
Plan `docs/superpowers/plans/2026-11-18-wave1.md`; handoffs `docs/superpowers/handoff/wave1-{ws1-observability,ws2-llm-reliability,ws4-web-shell,ws5-mobile-shell}.md`; ADR-023 (self-hosted telemetry), ADR-024 (LLM reliability).
- [x] WS2, WS1, WS4-shell and WS5-shell merged into the integration branch; WS1 <-> WS2 glue registered in `app/main.py` (`register_llm_observer(record_llm_event)`), commit `04acb3b`.
- [x] Re-measured on the merged branch (2026-11-20): packages 709 passed / 6 skipped; apps/api 611 passed / 3 skipped (after the wiring-test fix; 631 passed after the 2026-11-21 harness work); web 233; mobile 194; import-linter 5/5; guardrails and generated-freshness pass. Details in section 2.
- [x] Fix the order-dependent `test_llm_metrics_wiring.py` failure (fixed 2026-11-20, uncommitted; cause: `clear_llm_observers()` in `test_billnyay_llm_client.py` wipes the import-time registration).
- [ ] Re-run what was not re-run: web `tsc` and build, `check:web-budget`, Lighthouse, mobile export and `check:mobile-budget`, root `npm test`, Ruff gate, `docker compose config`.
- [ ] Whole-wave review, `CHANGELOG.md` entry, open one PR to `main` and read the first real CI run (new `eval-regression-gate` job, `foundation-checks`, bundle budgets, Lighthouse).
- [ ] Needs the user: device/emulator run of the mobile shell, hi/mr copy review, decision on the Next.js upgrade notice (see section 9), decision to start Wave 2.

### Earlier task (2026-11-15) — WS0 Foundation (branch `ws0/foundation`; merged to `main` as PR #161)
Spec `docs/superpowers/specs/2026-11-06-foundation-design.md`, plan `docs/superpowers/plans/2026-11-06-foundation.md`, ADR-022.
- [x] Perf baseline (`docs/development/performance-baseline.md`), root tooling and vendoring (`scripts/`, `npm run generate` / `check:generated`).
- [x] `packages/design-tokens` consumed by web (`app/generated/tokens.css`) and mobile (`src/generated/tokens.ts`).
- [x] Self-hosted fonts (Google Fonts removed), `packages/api-client` (mobile transport + web `fetchDemoStatus`), `packages/i18n` (`common` namespace, 25 keys).
- [x] Web motion system + dev-only `/motion-lab`; mobile motion system (`src/motion`).
- [x] CI: `foundation-checks` job (root tooling tests + generated/vendored freshness check, Node 20); `web-ci` gains the web bundle budget ratchet and Lighthouse LCP/CLS (Node 22 setup step); `mobile-ci` gains the mobile bundle budget.
- [ ] Not done / needs the user: run CI on GitHub via a PR or `workflow_dispatch` (workflow and the Lighthouse step were never executed; first run may be red on CLS); run the mobile motion and fonts on a device; merge decision. Open items are in section 9 and the 2026-11-15 handoff in section 18.

### Active Task (2026-10-19) — engineering foundation pass (branch `arch/engineering-foundation`)
- [x] `apps/api/app/services/` + `.importlinter` (5 contracts) + `test_architecture.py` (ADR-018).
- [x] Alembic (`apps/api/alembic.ini`, `migrations/`, `app/schema.py`, `SCHEMA_MANAGEMENT`), `test_migrations.py` (ADR-020).
- [x] `kadi_document_jobs` + start-up reconciliation + SSE interrupted state (ADR-019).
- [x] Production profile refusal, hardening headers, request ids, JSON logs, `/health/live` + `/health/ready`, log redaction (route templates, no validation input, no file names, uvicorn access log off).
- [x] Dependency upgrades (FastAPI/Starlette/python-multipart/Next.js) with full re-test; OpenAPI snapshot contract.
- [x] Multi-stage images, `infrastructure/kubernetes/` + `tests/infrastructure/`, CI gates + `security.yml` (ADR-021).
- [x] Latency harness fixed (it had been passing with 0 samples).
- [ ] Not done / needs the user: run CI on GitHub (first run of `security.yml`, Alembic on PostgreSQL, image builds); build/run the images once Docker works locally; backup-restore drill; decide on committing/PR.

### Active Task (2026-10-19) — "Why am I seeing this?" explanation trail (ADR-017)
- [x] `kadi.explanation.Explanation` + builders in `dawacheck/explain.py`, `billnyay/explain.py`, `daavisetu/readiness.py` (`explain_item`), `bimanyay/tracker.py`; additive `explanation` on the four finding types (no new endpoint — same ADR-009 authorization); web `ExplainTrail` + mobile `ExplainToggle`; ADR-017, API docs, CHANGELOG.
- [x] Verified: backend pytest, CI Ruff gate, web lint/tsc/tests, mobile type-check/tests, and in the running demo (Scenario C DawaCheck — held-back and compared rows; Scenario A BillNyay and DaaviSetu readiness) on SQLite.
- [ ] Not done / needs the user: native-speaker QA of the hi/mr explain labels; server-supplied explanation text is English only; BimaNyay UI and mobile were not browser/device-run (API + type-check only); no SchemeSetu explanation (it already has a reasoning trace).

### Active Task (2026-10-19) — read-aloud and simple language (web, PR branch `claude/read-aloud-plain-language-491609`)
- [x] On-device `speechSynthesis` Listen/Stop on four summaries (BimaNyay deadlines + appeal, DaaviSetu document check, DawaCheck result) in en/hi/mr; Simple-language switch; ADR-016; 23 new tests.
- [x] Verified: lint 0, `tsc` clean, web tests pass; browser (Edge-based pane, local en-US voices only): DawaCheck, BimaNyay appeal and deadline summaries render in en/hi/mr; hi/mr show the honest no-on-device-voice message with no buttons; en Listen starts (`speechSynthesis.speaking` true) and Stop cancels; console clean. The DaaviSetu document-check summary is unit-tested but was not exercised in the browser.
- [ ] NOT verified: real audio (the embedded browser has zero voices). [ ] Native-speaker QA of `lib/listenCopy.ts` hi/mr. [ ] Mobile has no equivalent.

### Active Task (2026-10-19) — Claim Pack (branch `claude/claim-pack-0f7726`, PR to `main`)
- [x] `GET /api/v1/kadi/cases/{id}/claim-pack` (ADR-015): cross-module in-memory ZIP + manifest; 9 pytest tests (apps/api 433 + packages 589 passed, 6 skipped; web 105; lint/tsc/ruff/guardrails clean; browser-verified on SQLite: plain `.zip` and `.zip.arenc` downloads, smoke 58/58). [x] Web `ClaimPackPanel` + `lib/claimPack.ts` (opt-in ADR-014 encryption), 4 web tests. [ ] Not done: mobile control; institution playbook in the checklist; Postgres run.

### Active Task (2026-10-19) — Phase-4 evaluation harnesses (#102–#115 area)
- [x] BMA, PEA, billing-anomaly P/R/F1, CRMA (25 scenarios), OCR WER/CER utility, DawaCheck price-mapping accuracy. Code `apps/api/app/evaluation/`, SYNTHETIC datasets `data/evaluation/*.jsonl` (loader refuses non-synthetic files), runner `scripts/evaluate_phase4.py`, tests `apps/api/tests/test_evaluation_harness.py` (24, hand-computed expectations), report `docs/evaluation/phase4-harnesses.md` (measured results incl. bad ones).
- [x] Small refactor in `billnyay` endpoint, behaviour unchanged: `_match_cghs_key` (used by `_match_cghs_rate`) and pure `audit_billing_lines` (used by `build_case_audit`).
- [ ] Not done: CFMA, real-scan OCR WER/CER (the OCR fixture hypotheses are simulated), LLM-path extraction accuracy. Defects the harness found are listed in the report's follow-ups and NOT fixed (BillNyay substring matcher, Kadi hyphen-separator lines, BimaNyay ignoring reason text, DawaCheck combination products).

### Active Task (2026-10-15) — independent-task pass
- [x] Scenario E added to the demo smoke script (58/58, SQLite). [x] #40 decided: local demo via Docker Compose (ADR-013, `docker-compose.demo.yml`, `docs/development/deployment.md`) — validated with `docker compose config` only; the Docker daemon was not running. [x] #101: client-side encryption for DaaviSetu downloads (ADR-014), browser-verified. [x] Appeal PDF provenance footer. [x] Mobile SLA reminder planner (no push delivery).
- [x] #90 needed no new code: `billnyay/outcome/` + `POST /billnyay/outcome-estimate` already refuse a probability without a cited, non-synthetic dataset. It is blocked on the data, not on code.
- [ ] Not done / needs the user: Android device run, real-Groq Scenario A run (no key), Postgres SAVEPOINT path, native-speaker QA, clinical-lead review.

### Earlier task (2026-09-30) — Scenario E: diabetes admission readiness (Health-a-thon theme: Diabetes Care → Patient/Caregiver → Financial & Administrative Support)
Smallest real end-to-end workflow for the theme, reusing existing machinery (no new module). Status:
- [x] Synthetic note, diabetes demo playbook (4 items), scenario registration, route `Literal`, web tab mapping and playbook ID display, pinned test (mutation-checked), docs.
- [x] Live check: API in demo mode + web dev server; Scenario E loaded from the UI, readiness run with the playbook — HbA1c/glucose found (weak evidence), renal function missing, two clinical facts need a doctor, console clean.
- [ ] Clinical-lead review of the checklist wording (unsourced, illustrative).
- [x] `scripts/demo_runtime_smoke.py` now covers Scenario E (58/58 on SQLite, 2026-10-15).

### Earlier task (2026-09-27) — release-candidate pass (committed b0cd0eb..576abd1, merged to `main` via PR #149)
Take the demo-hardened build to a judge-ready release candidate without weakening any
safety gate. Status:
- [x] Phase 1 — DawaCheck price basis end-to-end (package, Kadi grounding, API, web, mobile, Scenario C); the same defect found and fixed in BillNyay's CGHS audit (per-day/visit/bottle rates).
- [x] Phases 2–4 — DEMO MODE banner + "What is simulated?" (server-driven), demo reset / Load Scenario A–D (serialised, idempotent, refused under `APP_ENV=production`), case timeline from persisted records.
- [x] Phases 5/6/10 — raw enums/IDs removed from remaining UI paths; invented example figures removed; misleading PROD / DPDP / "nothing stored" / "mandated cap" / Supreme Court claims corrected.
- [x] Phase 8/13 — review-transition tests (duplicate accept/finalize, reviewer swap, one person as both readers, duplicate ingest); **Postgres-only FK bug fixed**; FK enforcement in the test engine.
- [x] Phase 9 — tracked-file sweep (no secrets/DBs; prescription images are a synthetic public dataset, now documented); `*.db` ignored; demo status discloses nothing outside demo mode.
- [x] Phase 11 — README rewritten for judges; `docs/JUDGE_DEMO.md`; ADR-012; env, API, clinical-review, troubleshooting, testing, demo docs, CHANGELOG.
- [x] Phase 15 — Postgres + full compose stack validated (49/49); browser pass on the containerised web.
- [ ] Android device/emulator run (no emulator on this machine — checklist in `apps/mobile/README.md` §3.5).
- [ ] One real Groq run (no key available).

### Earlier task (2026-09-27) — demo-hardening implementation pass
Make the OCR → human resolution → DawaCheck trust pipeline, the BillNyay clinical-review golden
path, appeal/PDF lifecycle, plausibility, safety governance and mobile processing reliable enough
for a judge demo, with a deterministic demo kit. Committed on `viraj-dev` in seven commits (plausibility, safety, OCR trust, web, mobile, demo kit, docs) and opened as a PR to `main`.

### Status
- [x] OCR trust: `plan_ocr_uncertainty` + `medicine_trust.decide_medicine_trust` (zero-match, ambiguous, over-cap, LLM-normalised, marker-only, whole-line, NOT_APPLIED precedence). `clinical-review.md` §10.
- [x] Entity resolution no longer merges "Pan-D" into "Pan 40" (medicine one-sided variant = conflict; evaluation unchanged).
- [x] Plausibility: conflicting interventions → CLINICAL_REVIEW_RECOMMENDED (`conflicting_items`), more admin exclusions, safety-unavailable handling.
- [x] Safety: four-eyes retirement; `status: UNAVAILABLE` on evaluation failure (web + mobile "Safety check unavailable").
- [x] Appeal/PDF lifecycle covered (supersede, withdraw, cancel, failed re-render rollback, wrong token) — the code was already correct; tests added.
- [x] Web: DawaCheck case-medicine trust panel, honest NOT_APPLIED task state, readable labels/timestamps, distinct provenance/verification badges, reviewer workspace context/COI/finalization checklist, module views gated on processing completion, stream "Refresh status". Browser-verified (Scenario A end to end; Scenario C trust panel and blind reader view); no console errors.
- [x] Mobile: processing state machine + 90 s timeout + Refresh status, shared active case (DaaviSetu/DawaCheck reachable after one scan), stale-response guards, case-medicine card. Unit-tested and type-checked; **not run on a device**.
- [x] Demo kit `demo/` (Scenarios A–D, synthetic documents, demo-mode OCR replay for Scenario C), each scenario an automated test.

### Earlier task (historical)
Product Phase 1 Final Audit Fixes — resolved adversarial audit findings across Kadi background session DB persistence, CameraScan navigation, web file uploader validation, CGHS rates JSON path resolution, mobile offline action queueing, and EasyOCR runtime compatibility.

### Relevant Areas
- `apps/api/app/api/v1/endpoints/kadi.py` & `apps/api/app/database.py`
- `apps/mobile/src/screens/CameraScanScreen.tsx` & `apps/mobile/src/navigation/types.ts`
- `apps/web/app/page.tsx` & `apps/web/app/components/DocumentUploader.tsx`
- `apps/api/app/api/v1/endpoints/billnyay.py` & `packages/billnyay/billnyay/data/cghs_rates.json`
- `apps/mobile/src/screens/` (`DawaCheckScreen`, `SchemeSetuScreen`, `DaaviSetuScreen`, `BimaNyayScreen`)
- `packages/kadi/kadi/ocr/ocr_parser.py` & `packages/kadi/pyproject.toml`

### Current Progress
- [x] P0: `kadi.py` background session resolved via `get_background_session()` with FastAPI dependency override and eager relationship loading (`selectinload`), guaranteeing end-to-end entity persistence in test, local, and Docker environments.
- [x] P0: `CameraScanScreen.tsx` routing updated so `documentType === "general"` routes to `BillNyay` with `caseId` preserved.
- [x] P1: Web `page.tsx` dummy document fallback completely removed; real file selection strictly required.
- [x] P2: CGHS rate schedule resolution made robust with `billnyay.__file__` package path lookup, verified by automated test (`len(CGHS_RATES) > 20`).
- [x] P2: `useOfflineQueue` wired into all statutory mobile screen actions (`BENCHMARK_MEDICINE`, `CHECK_SCHEME`, `SUBMIT_PREAUTH`, `ANALYZE_DENIAL`).
- [x] OCR: EasyOCR / Torch / OpenCV compatibility resolved on supported development environment (`torchvision==0.18.1+cpu`, `numpy<2.0.0`), verified with real image OCR extraction and persistence.
- [x] CI Dependency Fix: Added `reportlab>=4.0.0` to `packages/daavisetu/pyproject.toml`, `apps/api/requirements.txt`, and `.github/workflows/ci.yml` resolving CI runner `ModuleNotFoundError: No module named 'reportlab'`.
- [x] Web CI Test Runner Fix: Updated `test` script in `apps/web/package.json` to `tsx --test` (matching `apps/mobile`), resolving POSIX `/bin/sh` unexpanded glob failure (`Could not find '.../apps/web/tests/**/*.test.ts'`) in Ubuntu CI runner.
- [x] Full regression validation suite executed: 139 backend tests, 27 mobile tests, 25 web tests, web/mobile builds, and CI guardrails all passing (0 failures).

### Current Blockers
None. Ready for Product Phase 2 when directed by user.

---

## 9. Next Tasks

### Accepted 2026-12-28 (proposed 2026-12-16): depth in every module
`docs/planning/module-depth-plan.md` sets a twelve-point bar for BimaNyay, BillNyay, DawaCheck, SchemeSetu, DaaviSetu and Kadi, with work items and months. **Accepted in full on 2026-12-28; 20 of 55 items are built.** It replaces the roadmap's claim-rejection-only rule; the roadmap's other decisions stand.

### From 2026-12-13 (roadmap: `docs/planning/roadmap-2026-12.md`)
**This week (14 to 20 December):** follow `docs/planning/week-2026-12-14.md`. Goal: upload an insurer's rejection letter, confirm the facts read from it, get a correct appeal, be reminded of deadlines. Found while planning, not yet fixed: the web form sends the policy number as the claim number and counts deadlines from today (`BimaNyayView.tsx`); no code reads denial letters; the app is on Expo SDK 58.1, so "SDK 52" elsewhere in this file and issue 193 are out of date.
**Decision 2026-12-13:** no IP registration, company formation, grant or government approach, and no health-mission sandbox work until after July 2027 (the maintainer cannot manage everything at once). Until then: keep building and testing.
1. Finish the audit batch (`fix/audit-batch-4`), then the remaining audit items (RT-04 and the regulatory claims need a practitioner).
2. Lead the landing page, README and demo with the claim-rejection flow.
3. A working phone app: design the hosted deployment, then build with `MOBILE_API_URL` set; plan the Expo SDK upgrade.
4. Build deeper on the claim-rejection flow (insurer-reason analysis, verified insurer form templates, wider CGHS and NPPA coverage, Hindi and Marathi API text).
5. Interviews, the pilot gate (including the legal advice on privacy and consent) and the 30-case concierge test.
6. Parked until after July 2027: the name and trademark check, incorporation, DPIIT, grants, government sales, ABDM, the partner pilot.

### After the 2026-11-25 stabilization phase (tracked as GitHub issues)

1. P0: practitioner review of the denial rules (ADR-033 done in the working tree). Verify the Policyholders'
   Interests Master Circular (grievance timelines used by the tracker, and whether letters may demand 15 days).
2. Done in the working tree (ADR-032): dated, cited CGHS and NPPA values. Still needed: an independent check of
   the values and relabelled sets, a yearly update owner (NPPA revises 1 April), and wider coverage (#13).
3. P0: measure extraction on real, consented rejection letters.
4. Interviews and a 30-case concierge test before new features (strategy, section 12).

### After the 2026-11-25 product evolution
- [x] Pushed and merged to `main` by PR #180 (15 checks passing).
- [ ] Plan the Expo SDK upgrade that clears the 17 remaining mobile advisories.
- [ ] Native-speaker review of Hindi and Marathi (web and mobile).
- [ ] NVDA pass using the script in the accessibility audit; run the mobile app on a device.
- [ ] Configure Gmail (`docs/configuration/email-gmail.md`) and add the `GMAIL_*` variables to the Kubernetes manifests.
- [ ] Localise API-supplied text (errors, timeline events, rule explanations, safety disclaimers).

### Kadi structure follow-ups (2026-11-24, from the Archify report in `docs/architecture/code-analysis/kadi/README.md`)
- [ ] Optional: remove the last static warning (`kadi` ↔ `kadi/ocr`, lazy import) entirely by moving `line_items` and `pdf_text_quality` into a leaf package both `ocr` and the root can import (ADR-027 "Alternatives"). Not needed for correctness.
- [ ] Optional: review the five warning-level complex functions the report lists (`assess_text_layer` 54, `parse_fhir_bundle` 51, `build_case_timeline` 35, `resolve_mention` 30, `calibrate_thresholds` 26). They are maintenance signals, not defects.
- [ ] Optional: run the same report for the other packages (`billnyay`, `daavisetu`, `bimanyay`, `schemesetu`, `dawacheck`) and file each under `docs/architecture/code-analysis/<package>/`.

### Wave 1 outcome and what remains (2026-11-20)
- **Done on `wave1/integration`, with the caveats in section 2**: WS1 observability (ADR-023), WS2 LLM reliability + CI evaluation gate (ADR-024), WS4-shell (bundle ceilings lowered, CLS fixed), WS5-shell (mobile shell, real fonts, browser preview; the deferred WS0 mobile font/`Pressable`/`Reveal` items are fixed). The unticked items below that carry a "Wave 1" note were advanced by it, not closed.
- [x] **Next.js upgrade notice (WS4 finding)**: the M2 investigation found that 16.4.2 was really affected (seven moderate advisories, `next <=16.4.4`). Next's agent-upgrade reminder stopped every other agent build. The maintainer approved the upgrade, and on 2026-11-24 `next` and `eslint-config-next` were pinned at 16.4.6: `npm audit --omit=dev` reports 0, two builds in a row passed, lint and 256 web tests passed, and the bundle budget passed (`/app` 182.74 KB). Details are in `docs/development/troubleshooting.md`.
- [ ] **Follow-ups recorded by the streams**: WS1 — first live run of the full stack and collector log-transform tuning, digest pinning, `amtool` check, optional auth for `/metrics`; WS2 — Kadi extraction is not covered by the token budget (the budget is per BillNyay pipeline run), wire `runtime.shadow.snapshot()` into metrics if shadow runs are ever enabled, `kadi.extraction` logs matched prompt-injection fragments at WARNING (revisit under the PHI-in-logs rule); WS4 — lazy hi/mr dictionaries (next bundle lever), persist the language, remove the old header CSS still used by `global-error`, PNG/apple-touch icons for installability; WS5 — language state is per component so the header switch does not re-render the tabs or screens (needs a shared store touching every screen), CameraScan opens below the header, emoji tab icons, no bundled Devanagari display face, `useOfflineStorage` raw `console.warn`.
- [x] **Wave 2** merged to `main` (PR #164, 2026-11-23); WS6 anomaly detection and the WS3 job queue were not part of it.
- [ ] **Wave 3** (page-by-page UI loops with user sign-off per page): expanded by the maintainer's "Master UI/UX transformation" brief into a nine-milestone plan (`docs/superpowers/plans/2026-11-23-wave3.md`). Milestone 1 (audit, information architecture, screen inventory, backend gap report) is in `docs/design/wave3-ux-architecture.md`. It records where the brief conflicts with ADR-003 (no document vault), ADR-008/009 (no accounts, so no login, family or longitudinal dashboard) and the no-fabrication rule (no claim statuses, testimonials or impact metrics). The maintainer decided on 2026-11-23: **add real accounts** (needs ADR-026 and a backend milestone MA; the guest token flow stays; zero document retention is unchanged), `sessionStorage` for guest cases, the bundle metric excludes `noModule` chunks, and mobile gets a biometric lock and local reminders. Still open: D1a (whether derived figures may outlive the 90-day purge) and the email channel for verification and reset.
  - **2026-11-24: M2 and MA are merged into `wave3/integration`.**
    - **M2 web:** navy/teal tokens with AA contrast tests; eight evidence-state tokens; `lucide-react`; web primitives and the Ctrl/Cmd+K palette; a dev-only `/primitives` gallery; the workspace moved to `/app` and the reviewer page to `/review` (with a redirect); the bundle metric excludes `noModule` chunks.
    - **Next.js:** upgraded to 16.4.6.
    - **M2 mobile:** contrast fix; native primitives; icons kept as glyphs, because SVG icons would push the app over its size limit.
    - **MA:** ADR-026 accounts and case ownership; independent security review fixes applied.
    - **ADR-027:** Kadi privacy leaf package.
    - Handoffs are in `docs/superpowers/handoff/wave3-*.md`.
  - **Checks on the merged tree:** 2,369 passed / 9 skipped / 0 failed in one pytest run; 6/6 import contracts; ruff clean; web lint, 256 web tests, build and bundle budget pass (`/app` 182.74 KB); mobile type-check and 215 tests pass; root 75 tests; `check:generated` passes.
  - PR #176 (M1, M2, MA) was merged to `main` on 2026-11-24.
  - **2026-11-24: M3 and M4 are merged on `wave3/m3m4-integration`; the maintainer signed off on both.**
    - **M3 (public site):** a new landing page, `/platform`, six `/platform/<module>` pages, `/how-it-works`, `/security`, `/about` and `/help`. The copy is checked against the code and ADRs, with no testimonials or metrics. Hindi and Marathi are UNREVIEWED stubs, and the page says so.
    - **M4 (workspace):**
      - Sign-in pages: `/login`, `/register`, `/forgot-password`, `/reset-password`, `/verify`. They say honestly that no email is sent.
      - Session cookie on every request and on the SSE stream.
      - A lazily loaded account menu.
      - The `/app` case desk: the server-side list for accounts, and `sessionStorage` per tab for guests (D2), with "Keep in my account" to claim a case.
      - `/app/case` (overview, timeline, evidence graph, documents kept) and `/app/case/<module>`.
      - `/app/case/reports`, with downloads that send the cookie and never put a token in the URL.
      - `/app/settings`, including account deletion.
      - The `docker-compose.yml` API service now gets the CORS, cookie and trusted-origin variables.
    - Every web route is under 170 KB (`/app` 166.27), so `KNOWN_VIOLATIONS` is empty.
  - **Next:** M5 (module workspaces), M6 (side panels; the assistant only after an ADR), M7 (mobile, including bearer sign-in and header-based downloads for owned cases), M8 (polish), M9 (QA). The decisions D1a and the email channel are still open.

### WS0 follow-ups and the next workstreams (2026-11-15)
- [ ] **Web bundle (WS4)**: *(Wave 1: ceilings lowered to `/` 223, `/clinical-review` 191, `/_not-found` 180, `/_global-error` 172 gzip KB and `/motion-lab` removed, as recorded by WS4; still above the 170 KB budget, so this stays open.)* every route's initial JS is above the 170 KB spec budget (gzip KB ceilings recorded in `KNOWN_VIOLATIONS`, `scripts/build-checks/web-bundle-budget.mjs`: `/` 255, `/clinical-review` 203, `/motion-lab` 231, `/_not-found` 184, `/_global-error` 175). WS4 must reduce them and delete the entries (the ratchet fails when a fixed route stays in the map).
- [~] **CLS 0.096 vs the 0.1 limit on `/`** *(Wave 1: WS4 fixed this with metric-matched fallbacks plus a latin-ext face and recorded CLS 0 on Windows with lhci; the Linux CI value has not been measured, so confirm on the first CI run)* (baseline was 0): self-hosted fonts swap and shift `ul.lp-assurances`. Proper fix: metric-matched fallback fonts (`size-adjust`) generated through the token pipeline, or the WS4 landing rewrite. The Lighthouse CI step may be red on its first CI runs. Reviewer analysis: 0.0964 was measured on Windows (Segoe UI fallback); `ubuntu-latest` falls back to DejaVu Sans (wider than Inter), so CI may measure higher. Plan: run via PR/`workflow_dispatch` and read the real value; if red, fix rather than loosen: load Fraunces and Plus Jakarta Sans via `next/font/local` from the woff2 files already in `node_modules/@fontsource-variable/*` (no network) for preload and `adjustFontFallback`, feeding the token font stack; only if that slips, downgrade the CLS assertion to `warn` with a dated exception in `performance-budgets.md` naming the CI value, owner WS4.
- [ ] **Validate CI on GitHub** (a plain push will NOT trigger CI: the push filter does not match `ws0/foundation`; open a PR to `main` or `develop`, or run the workflow manually via `workflow_dispatch` on the branch: Actions tab -> "Run workflow"): `.github/workflows/ci.yml` changes (the `foundation-checks` job, the web bundle budget and Node 22 Lighthouse steps in `web-ci`, the mobile bundle budget in `mobile-ci`, `ci-gate`) were never run on GitHub and `actionlint` was not run; the first CI run is the real validation. Same for Node 20 compatibility of `packages/design-tokens` scripts and tests (only Node 24.19 was available locally): `foundation-checks` on Node 20 is the proof.
- [ ] **Mobile on a device (WS5)**: motion, haptics and fonts were never run on a device or simulator. Fonts are loaded but not applied by any component (the `fonts` tokens are CSS stacks; React Native needs family names such as `Inter_400Regular`). `react-native-gesture-handler` is installed but intentionally not imported (importing it in `App.tsx` added about 934 KB to the bundle); the first gesture-using screen must add `import 'react-native-gesture-handler'` and `GestureHandlerRootView`. Re-measure the mobile bundle (budget 2,900,000 B, now 2,361,153 B) when WS5 imports `src/motion` (Reanimated) and tighten the budget.
- [ ] **Hindi/Marathi review**: the `common` namespace has no stubs, but near-duplicate keys whose web and mobile wording differ stay local and need a human reviewer to reconcile: `tagline`, `byodBadge`, `byodDescription`, `tabs.*`, `modules.<module>.{title,desc}`, `billnyay.{notBenchmarked,unmatchedNotice}`, `bimanyay.{insurerName,claimedAmount,deniedAmount,denialReason,diagnosis,reversalScore,groTab,ombudsmanTab,copyDraft,timelineTitle}`, `daavisetu.{diagnosis,policyId,hospital,treatment,generateBtn,downloadPackage}`, `schemesetu.{state,medicalNeed,checkBtn,notEligible,howToClaim}`, `dawacheck.translateBtn` (plus `modules.daavisetu.patientName` and `modules.dawacheck.dataSourceNotice`: same English, different hi/mr). Mobile variants use emoji and colons; web variants are more hedged, a content decision.
- [x] **WS1 Observability** (merged on `wave1/integration` 2026-11-19; ADR-023; live verification limits in section 2). Pulling the self-hosted Docker images needs explicit user approval under the AGENTS.md Network Boundaries rule.
- [x] **WS2 LLM reliability and CI eval harness** (merged on `wave1/integration` 2026-11-19; ADR-024; not verified against live Groq or on GitHub CI).
- [ ] **WS3 Platform**: job queue with SSE progress, k6, chaos tests, SBOM/cosign, OPA/Kyverno. A queue needs an ADR superseding the "without a broker" decision in ADR-019 (not written; one API process remains the rule until then).
- [~] **WS4 Web redesign**: the shell is done on `wave1/integration` (WS4-shell); the page-by-page redesign (Wave 3) is not started, and the bundle is still above 170 KB on every route. Note the 2026-10-21 per-page design pass (commit `b2ba9a3`, on `main`) predates the shell; WS4-shell was built on top of it, and its page-level changes were not re-reviewed against the new shell in this status update.
- [~] **WS5 Mobile screens**: the shell is done on `wave1/integration` (WS5-shell); screen-by-screen adoption of the shared client, tokens and fonts is not started (Wave 3). Screens still use system fonts.
- [ ] **WS6 Bill anomaly detection**: needs labelled data; no accuracy claims without it.
- [ ] Pre-existing: `expo-doctor` reports 17/18 (react-native 0.76.7 installed, 0.76.9 expected).

#### WS0 deferred minors (parked from reviews; none blocks WS0)
- **Tokens**: `extract-baseline` only reads depth-1 `:root` / `[data-theme="light"]` rules and its paren copier ignores quotes; `min-touch-target` is duplicated in `space` and `webOnly.root` (FOLLOW-UP: two sources of truth, keep one); the CLI-spawn test does not realpath `argv[1]` (macOS symlinked tmp only); the semantic compare has an alpha-rounding blind spot.
- **Vendoring/tooling**: `discover.mjs` / `generate.mjs` do not guard a missing default export; `measure-baseline` web numbers are gzip but the mobile `.hbc` is not gzipped (not comparable).
- **Triage**: items tagged FOLLOW-UP were triaged by the final reviewer (not "leave") and carry a "do before" trigger.
- **Fonts**: mobile `fonts` tokens are CSS stacks (FOLLOW-UP, do before any RN component uses `fonts.*`); `useAppFonts` has no timeout for a never-settling `useFonts` (FOLLOW-UP, do before WS5 device testing) and logs with a raw `console.warn`; unused cyrillic/greek/vietnamese woff2 files are emitted into `.next/static/media`; the mobile error-path test regex is weak.
- **API client**: no test for a caller-supplied abort signal (FOLLOW-UP, cheap); the shared client drops/truncates raw `text/html` error bodies, so a proxy 502 page currently becomes `detail` (FOLLOW-UP, soon); the mobile client is built per request.
- **i18n**: `findUnusedKeys` is a leaf-name heuristic; the parity test leaves a tmp dir; helpers live in `packages/i18n/tools/` and are not vendored.
- **Web motion**: `CountUp` paints the final value then blinks to 0 and starts regardless of visibility (no IntersectionObserver); `Magnetic` reads the rect of the transformed element on every pointermove (CountUp blink, missing IntersectionObserver and this: FOLLOW-UP, do before first use in WS4); `useReducedMotion` calls `matchMedia` per snapshot; `motion.css` has no `@media print` guard (FOLLOW-UP, do before Reveal is used on printable pages); Lenis no longer loads on every route (removed from the root layout in the final review; pages opt in); `viewTransition` does not await async navigation; the Lenis, 404 and ESLint tests are source-regex scans.
- **Mobile motion**: the `Pressable` scale transform overrides a caller-supplied transform and a late prime can replay a mounted `Reveal` (both FOLLOW-UP, do before WS5 uses them); the `App.tsx` prime timer is not cleared on success; `CountUp` blink (as on web); the component and haptics tests are regex scans.
- **Build checks**: `/motion-lab` (dev-only, 404 in production) occupies a `KNOWN_VIOLATIONS` entry (FOLLOW-UP: consider excluding `(dev)` routes from the measurement). The browser state of `fetchDemoStatus` with the API down was not verified (the caller `DemoBanner.tsx` swallows errors with `.catch(() => {})`, so no user-visible failure is expected).
- **CI**: root `npm ci` is not cached in the Node 22 Lighthouse step; the `ci-gate` bash condition is not covered by a persisted test; `/tmp` paths in the docs are Unix-only; actionlint, Chrome on `ubuntu-latest`, `$RUNNER_TEMP` and `startServerCommand` on Linux are unvalidated.

### P0 — Critical (Immediate Sprints)
- [x] **Scaffold BimaNyay Package**: Created `packages/bimanyay` with Pydantic schemas for denial reasons, policy clauses, and appeal outputs.
- [x] **Migrate `bimanyay_*` Tables**: Added `bimanyay_cases`, `bimanyay_grievances`, and `bimanyay_timeline_events` to `apps/api/app/models.py`.
- [x] **Implement IRDAI 3-Tier Drafter**: Built appeal letter templates for Insurer GRO, IRDAI Bima Bharosa complaint narrative, and Ombudsman Form VI.
- [x] **Implement Grievance SLA Tracker**: Built timeline engine calculating 15-day GRO, 15-day Bima Bharosa, and 1-year Ombudsman statutory deadlines.
- [x] **Overhaul Web Frontend (`apps/web`)**: Built mobile-first (320px–1280px+), WCAG 2.1 AA trilingual dashboard with BYOD camera intake and live SSE stream.
- [x] **Scaffold Mobile App (`apps/mobile`)**: Expo React Native TypeScript project with in-app camera document capture (issue #134, closed).

### P1 — High (Core Integration)
- [ ] **Clinical review follow-ups (ADR-011)**: native-speaker Hindi/Marathi copy for clinical UI (and the new hi/mr "passed automated quality check" strings in `apps/mobile/src/translations/strings.ts`); run mobile clinical flows on a device; a real `RegistryVerificationAdapter` only if an authorised registry API becomes available; reviewer notifications.
- [ ] **Scenario E follow-ups**: clinical-lead review of the diabetes playbook wording; real diabetes-drug coverage in DawaCheck depends on PR #150 (NPPA Schedule-I 2025 data) going green — the curated list holds only metformin.
- [ ] **Validation debt**: Android emulator/device run of scan → processing → modules (checklist: `apps/mobile/README.md` §3.5); one real-Groq run of Scenario A (extraction + appeal letter). *Postgres and the compose stack were validated on 2026-09-27 (49/49); the SAVEPOINT "safety unavailable" path was not forced on Postgres.*
- [x] **DawaCheck unit basis** (ADR-012, 2026-09-27) — also applied to BillNyay CGHS rates.
- [ ] **Native-speaker QA** of the hi/mr strings marked `NEEDS NATIVE-SPEAKER QA` in `apps/web/app/translations.ts` and `apps/mobile/src/translations/strings.ts`.
- [ ] **Devanagari OCR Hardening**: Validate Tesseract / vision OCR pipeline on handwritten Marathi/Hindi prescriptions and faded dot-matrix hospital bills.
- [x] **Kadi Entity Resolution (Phase 3)**: string similarity + rule-based cross-script phonetics + optional IndicSBERT, merge/ask/new branching and feedback-calibrated thresholds (ADR-006). IndicXlit remains blocked on fairseq / Python 3.11 (#29).
- [ ] **Mobile Push SLA Alerts**: planner + sync logic done and tested (`slaReminders.ts`); the `expo-notifications` adapter, permission flow and device run are NOT done and are unblocked: the SDK decision is made (stay on 52, Known Issues §3); add `expo-notifications` at the SDK-52 version (`npx expo install expo-notifications`) and run on a device.

### P2 — Medium (Evaluation & QA)
- [ ] **Implement Benchmark Mapping Accuracy (BMA) Harness**: Build automated evaluation test comparing hospital bills against CGHS codes.
- [ ] **Implement Claim Rejection Mapping Accuracy (CRMA) Harness**: Evaluate BimaNyay against 25 synthetic insurance repudiation scenarios.
- [ ] **Trilingual Copy Polish**: Native speaker review of generated Hindi and Marathi appeal templates.

### P3 — Low (Polish & Presentation)
- [~] **PDF integrity & provenance**: SHA-256 + HMAC verification already existed (#66); a provenance footer was added 2026-10-15. A licensed DSC remains out of scope (no certificate).
- [ ] **Jan Aushadhi Store Geolocation API**: Embed interactive map of registered PMBJP stores in web and mobile clients.

---

## 10. Prioritized Roadmap

```text
Phase 1: Foundations (COMPLETED)
├── Monorepo scaffolding, Docker Compose, CI pipeline
├── Kadi shared extraction, OCR parser (FAISS vector store: planned, unwired scaffold — see ADR-002/components.md, never built)
├── BillNyay 5-agent chain, DaaviSetu pre-auth generator
├── SchemeSetu rule-based eligibility checker, DawaCheck NPPA price checker
└── Repository-wide documentation & test infrastructure overhaul

Phase 2: Module Builds & BimaNyay (COMPLETED — all assigned issues closed 2026-09-13)
├── Scaffold packages/bimanyay and 5-agent dispute pipeline
├── Build self-reported Grievance SLA escalation tracker
├── Mount /api/v1/bimanyay endpoints in FastAPI
└── Scaffold apps/mobile (Expo React Native) with camera capture (plain expo-camera, no edge detection — README corrected)

Phase 3: Entity Resolution & Cross-Module Intelligence (COMPLETED — all assigned issues closed 2026-09-13)
├── IndicSBERT cross-lingual semantic signal integrated, optional/off by default (ADR-006). IndicXlit transliteration was NOT achieved — blocked on fairseq/Python 3.11 wheels, #29 remains open.
├── Confidence-scored merge/ask-user branching in Kadi implemented and evaluated (docs/evaluation/entity-resolution.md)
├── Auto-triggering: one document upload surfaces insights across all modules
└── Mobile app multi-module screen assembly (BillNyay, BimaNyay, DaaviSetu, SchemeSetu, DawaCheck)

Phase 4: Multilingual & Evaluation (ACTIVE — 2026-09-15)
├── DawaCheck prescription-shorthand translator (#97), SchemeSetu regional state-name normalization (#95), Hindi/Marathi BillNyay appeal letters (#39)
├── E2E latency monitoring harness measured and documented (#116, docs/evaluation/latency.md)
└── Remaining: PEA/BMA/CFMA/CRMA/WER evaluation harnesses (#102–#115, not yet built)

Phase 5: Submission & Demo Polish (FUTURE)
├── Final deployment (college server / staging host)
├── Live end-to-end demo hardening (1 bill upload -> 5 module insights)
└── SPPU academic final project blackbook & documentation sign-off
```

---

## 11. Known Issues

### 5. Some personal details survive masking (much reduced 2026-12-28, K5)
- **Problem:** `kadi/privacy` masks by labels, shapes, common names and place on the page. Uncommon names, single first names and short numbers without a label still pass, to the stored excerpt and to Groq.
- **Measured:** 29.2% missed on 36 unseen invented documents (limit 5%); rules improved since, not scored again (`docs/evaluation/masking.md`).
- **Next:** K5b, a name-finding model on our own server; then consented real documents.

### 4. Mobile build tooling carries 17 unfixable advisories (open, 2026-11-25)
- **Problem:** `tar`, `image-size`, `glob`, `minimatch` and `uuid` inside Expo SDK 52 have fixes only in incompatible major versions.
- **Impact:** Developer machines and CI, including the Expo development server; nothing of it is in the shipped app.
- **Workaround:** Bundle and unpack only trusted files; run `expo start` on a trusted network. Fix: Expo SDK upgrade.
- **Details:** `docs/operations/dependency-triage-2026-11-25.md`.

### 1. Global Python 3.14 Path Priority on Windows Host
- **Problem:** Running `python` without activating the virtual environment invokes Python 3.14, which lacks `pytest` and `fastapi`.
- **Impact:** Command fails with `No module named pytest`.
- **Workaround:** Always activate `.venv\Scripts\Activate.ps1` or run directly with `C:\Users\VIRAJ\AppData\Local\Programs\Python\Python311\python.exe`.
- **Status:** Documented in `docs/development/troubleshooting.md`.

### 3. Expo SDK mismatch in `apps/mobile` (RESOLVED 2026-10-15)
- **Problem:** dependabot commit fe4b773 ("bump postcss", an indirect dependency) rewrote `expo` to `~57.0.25` in `package.json`/lockfile while every other Expo package, the README and CI target SDK 52; dependabot PR #148 failed mobile CI for the same reason.
- **Resolution:** restored `expo ~52.0.37` and the SDK-52 lockfile; kept the postcss fix via `"overrides": {"postcss": "^8.5.28"}` (resolves 8.5.30). `npm ci`, `tsc` and 123 mobile tests pass; `npm ls` is clean.
- **Decision:** stay on SDK 52. A future SDK upgrade must move every `expo-*` package together. Group-update PRs that touch `expo` itself should be reviewed, not auto-merged.

### 2. Pytest Asyncio Default Fixture Loop Scope Warning (RESOLVED)
- **Problem:** Deprecation warning during pytest run: `asyncio_default_fixture_loop_scope is unset`.
- **Resolution:** Configured `asyncio_default_fixture_loop_scope = "function"` in root `pytest.ini`.
- **Status:** Closed / Resolved.

---

## 12. Technical Debt

1. **`apps/api/tests/conftest.py` Module Resolution (RESOLVED)**:
   - *Issue*: `from app.main import app` requires pytest to be invoked from inside `apps/api/` or with `PYTHONPATH=apps/api`.
   - *Resolution*: Configured `pythonpath = apps/api` and `testpaths = packages apps/api/tests` in root `pytest.ini`. Root `pytest` command now runs the whole backend suite seamlessly.
   - *Status*: Closed / Resolved.
3. **Business logic in route modules (documented, deferred 2026-09-27)**: `app/clinical/context.py`
   (evidence/plausibility assembly), the supplementary-evidence builder and `refresh_appeal_annex`
   in the BillNyay endpoint, and DawaCheck's per-medicine loop in `endpoints/dawacheck.py` still
   orchestrate package calls inside `apps/api`. Pure decisions were moved to packages
   (`dawacheck.price_basis`, `billnyay.rate_basis`, `kadi.timeline`, `medicine_trust`); the
   remaining orchestration reads the DB and was left in place to avoid a risky rewrite before the
   demo. Candidate: a `app/services/` layer.
4. **Processing status is in memory per API process** (lost on restart; case data are not).
2. **Mock Groq API in Unit Tests**:
   - *Issue*: Some package tests use static mocked responses rather than a unified VCR.py or httpx mock fixture.
   - *Resolution*: Consolidate mock LLM fixtures into a shared test utility in `packages/kadi`.

---

## 13. Important Decisions (ADR Summary)

- **ADR-052 (one visual public site):** Home shows, Help explains; word limits and honest statements are tested; no autoplay; the old addresses redirect; published limits are compared word for word by a test.
- **ADR-053 (item codes on bills, 2026-12-26):** the table, not the name, decides what is a code; the line is read with it and the code is taken off afterwards; the heading decides the order of quantity and rate.
- **ADR-051 (reading harder bills, 2026-12-26):** scanned PDF pages, two-column bills and photos are read; a picture is prepared in memory first; an OCR figure is only corrected when its digits already fit; a date in front of a name is ignored for the rate and kept in the name.
- **ADR-037 (AGPL relicensing):** versions after 1.0.0-rc.3 are AGPL-3.0-only; earlier releases stay MIT; NOTICE holds the history.
- **ADR-038 (denial letter facts, proposed 2026-12-13):** each fact read from a rejection letter is `found` (value + quote), `not_found` or `unclear` (2+ candidates); the person confirms before use; nothing is stored. Schema in `packages/kadi/kadi/denial_letter/models.py`.
- **ADR-039 (synthetic corpus and stress database, accepted 2026-12-15):** invented users and documents in MongoDB, accounts and cases copied to the separate Postgres database `arogya_stress`, served by a second API container with raised limits; test fixtures only, never real documents. `scripts/synthetic_corpus/README.md`.
- **ADR-029 (Mandatory sign-in):** every `/api/v1` route needs a session except public account routes and staff-credential routes; cases open only for their owner. Supersedes the guest flow of ADR-008/009/026.
- **ADR-030 (Gmail account email):** optional `MAIL_TRANSPORT=gmail_api`; a new outbound boundary to Google; no healthcare data in mail.
- **ADR-031 (Action records):** the person records actions and outcomes; no "submitted" state; nothing is sent for them.
- **ADR-032 (Reference prices):** every CGHS and NPPA row is dated and cited; exact names and listed strengths only; NPPA flags above ceiling plus 5% GST; no inferred or fallback figures.
- **ADR-033 (Denial outcomes):** grounds found, more information needed, or no ground found; no score or "wrongful" flag; only provisions read at the source are cited.
- **ADR-001 (Monorepo Architecture):** Unified monorepo with editable packages (`pip install -e`) chosen over 7+ fragmented micro-repos for atomic PRs and zero publishing overhead.
- **ADR-002 (Kadi as Shared Infrastructure):** Kadi is the central data extraction and entity resolution foundation, not an isolated 4th module. Document parsing is de-duplicated.
- **ADR-003 (Bring-Your-Own-Document Privacy):** Zero persistent storage of patient health documents. Raw files exist only in transient memory during extraction.
- **ADR-004 (Groq Model Selection):** Hardcoded deprecation ban on `llama3-70b`. All calls dynamically load from `GROQ_MODEL` (default: `openai/gpt-oss-120b`).
- **ADR-005 (DaaviSetu vs BimaNyay Division):** Clean lifecycle separation: DaaviSetu owns pre-claim application filing; BimaNyay owns post-denial repudiation disputes and IRDAI appeals.
- **ADR-018 (Application service layer & import contracts):** shared use cases live in `apps/api/app/services`; route modules are thin and never imported by anything below the HTTP layer; domain packages framework-free and mutually independent — all enforced by `lint-imports` in CI.
- **ADR-019 (Processing reliability without a broker):** BYOD forbids storing documents, so no durable queue; instead `kadi_document_jobs` records state, start-up marks in-flight jobs `interrupted`, the client is told to re-upload. The API must run as exactly one process/replica.
- **ADR-020 (Alembic):** migrations are the schema source of truth; `SCHEMA_MANAGEMENT=migrate|none|create_all`; legacy `create_all` databases are stamped at `0001_baseline`, never recreated.
- **ADR-021 (Modular monolith & deployment topology):** no service extraction (OCR worker blocked by ADR-003); single-replica kustomize path, no HPA/PDB/Helm; nothing deployed.
- **ADR-022 (Shared TypeScript code is vendored):** shared web/mobile code lives in `packages/<name>/src` and is copied into each app by `scripts/sync-shared.mjs`; copies are committed, never hand-edited, and `npm run check:generated` fails CI when stale. No npm workspaces; the web Docker context stays `apps/web`.
- **ADR-027 (Kadi privacy leaf package):** `redact_pii` lives in the dependency-free `kadi/privacy/redaction.py` so `kadi.llm` can use it without a package-level import cycle; `kadi.redaction` stays as an alias. `kadi.llm` and `kadi.privacy` must never import Kadi root modules (contract + test). (026 is reserved by the Wave 3 plan for accounts.)
- **ADR-017 (Explanation trail):** every finding carries a deterministic `Explanation` (evidence + provenance class, exact rule/row, trust, undetermined, derived `not_recorded`), built by the owning package from the decision's own values, delivered additively on existing authorised responses; never an LLM, never an invented reason.
- **ADR-015 (Claim Pack):** read-only, in-memory cross-module ZIP under `/api/v1/kadi/cases/{id}/claim-pack`; no LLM/network/DB writes, no original files, missing sections say "Not available for this case", provenance classes in the manifest; opt-in browser-side encryption (ADR-014).

- **ADR-011 (Clinical Review & Safety Governance):** Kadi-owned shared layer. Reviewers/institutions hold header-only bearer credentials (no accounts); case holders delegate single reviews with per-request consent; mandatory COI before evidence; immutable, versioned, human-confirmed statements appended verbatim (never via LLM); verification never overstated (no registry integration → at most SELF_DECLARED; DEMO_VERIFIED only in demo mode); plausibility not necessity; readiness not approval; safety rules adopted from named protocols with independent approval; OCR transcription by pharmacists/transcriptionists with two blind readings for medication fields; provenance classes survive downstream.

---

## 14. Constraints & Non-Negotiables

1. **Zero Retention Rule**: Never persist uploaded patient bills, prescription images, or claim denial PDFs to disk or permanent database tables beyond the active extraction session.
2. **Model Grounding**: Never call `llama3-70b` or `llama-3.3-70b-versatile`. Always read from `GROQ_MODEL`.
3. **Fixed Naming Conventions**:
   - Python package names: strictly lowercase (`billnyay`, `daavisetu`, `bimanyay`, `schemesetu`, `dawacheck`, `kadi`).
   - Database tables: prefix with module namespace (`kadi_*`, `billnyay_*`, `daavisetu_*`, `bimanyay_*`, `schemesetu_*`, `dawacheck_*`).
   - API endpoints: `/api/v1/<module>/...`.
4. **Network Boundaries**: Do not introduce dependencies that communicate with network endpoints outside Groq Cloud, the local Postgres container, and official package registries (PyPI, npm). One accepted exception: `oauth2.googleapis.com` and `gmail.googleapis.com` for account email, only when an operator enables it (ADR-030).
5. **Multi-Agent Pipeline Separation**: Multi-agent chains must keep each agent's logic and prompt in a separate function/file. Inter-agent communication must use typed Pydantic models.
6. **No Manufactured Clinical Authority (ADR-011)**: AI never writes, finalizes, signs or implies a clinician's statement; human statements reach packages only verbatim via `kadi.clinical_review.annex`; clients show only the server's `verification_label` (never "Verified Doctor"); no output claims medical necessity, approval probability or comprehensive safety coverage.

---

## 15. Testing Status

- **After the denial outcomes (2026-11-25, ADR-033, uncommitted):** backend **2,687 passed, 8 skipped** (PostgreSQL 16);
  migration upgrade, drift check, downgrade; web **346/346**; mobile **236/236**; infrastructure **237**; root **79/79**;
  Ruff, `lint-imports` 6/6, guardrails, evaluation gate (new baseline), web build and budget, Android export
  (2,506,270 B), runtime smoke **60/60**. Not tested: the signed-in denial result in a browser, a device.
- **After the reference price update (2026-11-25, ADR-032, uncommitted):** backend **2,689 passed, 8 skipped**; web
  **352/352**; mobile **236/236**; infrastructure **237**; root **79/79**; runtime smoke **60/60**; budgets PASS.
- **Current totals (2026-11-25, stabilization phase, `phase/stabilization`, uncommitted):** one backend `pytest` on
  PostgreSQL 16 **2,548 passed, 8 skipped**; web `tsc`, lint, tests **352/352**, build and budget PASS; mobile
  type check, tests **235/235**, Android export within budget; root **79/79**; infrastructure **237**; evaluation
  gate, Ruff, `lint-imports` 6/6, guardrails PASS; runtime smoke **60/60**. Not tested: signed-in screens in a
  browser, a device, model or Gmail calls. Full table: `docs/operations/cleanup-and-stabilization-2026-11-25.md`.
- **Previous totals (2026-11-25, product evolution):** one combined backend `pytest` (`PYTHONPATH=apps/api`, PostgreSQL migration tests on) **2,546 passed, 8 skipped, 0 failed**; web `tsc` and lint clean, tests **343/343**, build and bundle budget PASS; mobile type-check clean, **226/226**, Android export 2.50 MB (budget 2.6 MB); root **79/79**, `check:generated` 3/3; Ruff gate, `lint-imports` 6/6, `ci_guardrails`, evaluation regression PASS; demo smoke on PostgreSQL 60/60. GitHub CI, Docker image builds and k6 load tests were not run.
- **Current totals (2026-11-21, `wave1/integration`, multilingual QA uncommitted):** `pytest apps/api` with `PYTHONPATH=apps/api` **648 passed, 3 skipped**; `pytest packages` **755 passed, 6 skipped**; Ruff gate, `lint-imports` 5/5, `ci_guardrails` and `check_eval_regression.py` pass. Web, mobile and root `npm test` were not re-run (untouched). New suites: `packages/kadi/tests/test_injection_multilingual.py` (42), `packages/billnyay/tests/test_prompt_safety_multilingual.py` (4), `apps/api/tests/test_evaluation_terminology.py` (17).
- **Previous totals (2026-11-21, `wave1/integration`, with the #107/#115 harnesses uncommitted):** `pytest apps/api` with `PYTHONPATH=apps/api` **631 passed, 3 skipped**; `pytest packages` unchanged at 709 passed, 6 skipped (not re-run after the harness work, which does not touch `packages/`); web `tsc` 0, lint 0, `next build` OK, `check:web-budget` PASS; mobile Android export 2,397,694 B vs the 2,600,000 B budget PASS; root `npm test` 61/61; Ruff gate, `lint-imports` 5/5, `ci_guardrails` and `check_eval_regression.py` pass. New suite: `apps/api/tests/test_evaluation_appeal_grounding.py`.
- **Previous totals (2026-11-20, `wave1/integration` @ `04acb3b`, measured today):** `pytest packages` **709 passed, 6 skipped**; `pytest apps/api` with `PYTHONPATH=apps/api` **611 passed, 3 skipped** (the order-dependent `test_llm_metrics_wiring.py` failure was fixed; see section 2); web `npm test` **233**, lint 0; mobile `npm test` **194**, `tsc` 0; `lint-imports` 5/5; `ci_guardrails` pass; `check:generated` 3/3. Not re-run: web `tsc`/build/budget/Lighthouse, mobile export/budget, root `npm test`, Ruff gate. Local note: `pip install -r apps/api/requirements.txt` is required after WS1 (adds `prometheus-client` and OpenTelemetry), otherwise `apps/api` fails at collection. New suites: `apps/api/tests/test_telemetry_metrics.py`, `test_telemetry_tracing.py`, `test_observability_stack_config.py`, `test_llm_metrics_wiring.py`, `test_no_live_network.py`, `test_eval_regression.py`, `packages/kadi/tests/test_llm_*.py` (including `test_llm_review_fixes.py`), `apps/web/tests/shell.test.ts`, `apps/mobile/tests/shell.test.ts`.
- **Previous totals (2026-10-19, engineering foundation pass):** backend `pytest` **1119 passed, 7 skipped** (`pytest.ini` now also collects `tests/`; the 7th skip is the PostgreSQL variant of `test_migrations.py`, run in CI via `MIGRATION_TEST_DATABASE_URL`); `lint-imports` 5/5; web 133, lint 0, tsc 0, build OK; mobile 126, tsc 0; guardrails 8/8; CI Ruff gate OK. New suites: `apps/api/tests/test_architecture.py`, `test_migrations.py`, `test_document_jobs.py`, `test_platform_foundation.py`, `test_openapi_contract.py`, `tests/infrastructure/test_kubernetes_manifests.py`.
- **Previous totals (2026-09-30, Scenario E):** backend `pytest` **1012 passed, 6 skipped** (`apps/api` 424 + `packages` 588); web `npm test` **93**, lint 0, `tsc --noEmit` 0; `scripts/ci_guardrails.py` 8/8. Mobile was not touched and not re-run (115 at the previous pass). Run with the Python 3.11 interpreter (see §11, item 1).
- **Previous totals (2026-09-27, release-candidate pass):** backend `pytest` **1011 passed, 6 skipped** (SQLite with foreign keys enforced); web `npm test` **93**, lint 0, build OK; mobile `npm test` **115**, type-check 0; CI Ruff gate OK; guardrails 8/8; `scripts/demo_runtime_smoke.py` **49/49** on PostgreSQL 16 and on the docker-compose stack. New suites: `packages/dawacheck/tests/test_price_basis.py`, `packages/billnyay/tests/test_rate_basis.py`, `packages/kadi/tests/test_case_timeline.py`, `apps/api/tests/test_dawacheck_price_basis_pipeline.py`, `test_demo_control.py`, `test_case_timeline_api.py`, `test_review_transitions.py`, `apps/web/tests/dawacheck_price_basis.test.ts`, `apps/mobile/tests/price_check.test.ts`.
- **Earlier totals (2026-09-27, demo-hardening pass):** backend `pytest` **922 passed, 6 skipped**; web `npm test` **88**, lint 0, build OK; mobile `npm test` **109**, type-check 0; CI Ruff gate OK; `scripts/ci_guardrails.py` 8/8. New suites: `packages/kadi/tests/test_ocr_trust_gate.py`, `apps/api/tests/test_ocr_trust_pipeline.py`, `test_appeal_pdf_lifecycle.py`, `test_safety_unavailable.py`, `test_demo_documents.py`, `test_demo_scenario_c.py`, `apps/web/tests/demo_hardening.test.ts`, `apps/mobile/tests/case_processing.test.ts`. Not run: Postgres, device/emulator, real Groq.
- **Earlier totals (2026-09-23, after ADR-011):** backend `pytest` **835 passed, 6 skipped** (was 686); web `npm test` **74** (was 58), `npm run lint` 0 errors, `npm run build` OK; mobile `npm test` **87** (was 77), `npm run type-check` 0 errors; `scripts/ci_guardrails.py` 8/8.
  - New backend suites: `packages/kadi/tests/test_clinical_review_domain.py`, `test_clinical_annex.py`; `packages/billnyay/tests/test_plausibility.py`; `packages/bimanyay/tests/test_clinical_triggers.py`; `packages/daavisetu/tests/test_readiness.py`; `apps/api/tests/test_clinical_review.py`, `test_clinical_security.py` (adversarial), `test_clinical_safety.py`, `test_clinical_transcription.py`, `test_daavisetu_readiness.py`, `test_clinical_demo_scenarios.py`.
  - New client suites: `apps/web/tests/clinical_review.test.ts`, `apps/mobile/tests/clinical_review.test.ts`.
- *Historical section below (Phase 1).*
- **Unified Pytest Test Runner (`pytest.ini`)**: **139 passed (100% pass rate)**.
  - **Package Unit Suites (`packages/*/tests/`)**: 23 passed.
    - `packages/billnyay`: 4 tests passed (`test_agents.py`)
    - `packages/daavisetu`: 1 test passed (`test_daavisetu.py`)
    - `packages/dawacheck`: 3 tests passed (`test_dawacheck.py`)
    - `packages/kadi`: 6 tests passed (`test_ocr.py` - hardened assertions for line items, amounts, rupee symbols, multi-page PDFs, noise filtering, and summary line exclusions)
    - `packages/schemesetu`: 2 tests passed (`test_schemesetu.py`)
    - `packages/bimanyay`: 7 tests passed (`test_bimanyay.py` - clause auditor, drafter, timeline tracker, and Hindi/Marathi statutory appeal copy validation)
  - **API Integration Suite (`apps/api/tests/test_api.py`)**: 13 passed in 3.65s.
    - `test_health_endpoint`
    - `test_create_and_get_case` (covers case creation, upload, background session, entity persistence, retrieval)
    - `test_dawacheck_benchmark`
    - `test_schemesetu_eligibility`
    - `test_bimanyay_analyze`
    - `test_bimanyay_analyze_multilingual`
    - `test_bimanyay_timeline`
    - `test_daavisetu_claim`
    - `test_billnyay_audit`
    - `test_daavisetu_pdf_download`
    - `test_dawacheck_mobile_samples`
    - `test_cghs_rates_loaded_from_json` (proves full CGHS dataset loaded from JSON, > 20 items)
    - `test_real_image_ocr_upload_and_persistence` (proves real image EasyOCR pipeline executes and persists entities to DB)
- **Frontend Test Suite (`apps/web`)**: `npm test` passed with **10/10 tests passed** (contracts, versioning, routing boundaries, mandatory file upload invariant, trilingual dictionaries).
- **Frontend Linter & Build (`apps/web`)**: `npm run lint` passed with 0 errors, 0 warnings; `npm run build` compiled cleanly in 924ms (Next.js 16.2.10 / Turbopack; 100% static routes).
- **Mobile Client Test Suite (`apps/mobile`)**: `npm test` (`tsx --test`) passed with **17/17 passed in 185ms** (BYOD invariant guard, Kadi upload routing, createCase consent opt-in, multilingual BimaNyay API mapping, scanner payload validation, trilingual dictionary keys, documentType "general" routing with caseId preserved, all 4 statutory offline queue action types).
- **Mobile Client Type-Check (`apps/mobile`)**: `npm run type-check` (`tsc --noEmit`) passed with **0 errors** across all navigation, screens, API types, hooks, and design system components.
- **CI Guardrails (`scripts/ci_guardrails.py`)**: **5/5 checks passed** (BYOD zero-retention invariants, deprecated model ban, package directory lowercase, DB table prefixes, secret leak detection).


---

## 16. Documentation Map

| Area | Primary Document |
|---|---|
| **Demo, localisation, business model** | [`docs/DEMO_GUIDE.md`](docs/DEMO_GUIDE.md), [`docs/localization.md`](docs/localization.md), [`docs/BUSINESS_MODEL.md`](docs/BUSINESS_MODEL.md) |
| **Action and resolution tracking** | [`docs/features/action-and-resolution.md`](docs/features/action-and-resolution.md) |
| **Accessibility audit** | [`docs/accessibility/audit-2026-11-25.md`](docs/accessibility/audit-2026-11-25.md) |
| **Account email** | [`docs/configuration/email-gmail.md`](docs/configuration/email-gmail.md) |
| **Portal Sitemap** | [`docs/README.md`](docs/README.md) |
| **System Architecture** | [`docs/architecture/overview.md`](docs/architecture/overview.md) |
| **Component Specifications** | [`docs/architecture/components.md`](docs/architecture/components.md) |
| **Data Flow & Streaming** | [`docs/architecture/data-flow.md`](docs/architecture/data-flow.md) |
| **Architectural Decisions** | [`docs/architecture/decisions/`](docs/architecture/decisions/) |
| **Developer Setup** | [`docs/development/setup.md`](docs/development/setup.md) |
| **Git & Commit Workflow** | [`docs/development/workflow.md`](docs/development/workflow.md) |
| **Testing Strategy** | [`docs/development/testing.md`](docs/development/testing.md) |
| **Troubleshooting Guide** | [`docs/development/troubleshooting.md`](docs/development/troubleshooting.md) |
| **Environment Variables** | [`docs/configuration/environment-variables.md`](docs/configuration/environment-variables.md) |
| **API Endpoints** | [`docs/api/overview.md`](docs/api/overview.md) |
| **BimaNyay & Mobile Blueprint** | [`docs/architecture/bimanyay-and-mobile.md`](docs/architecture/bimanyay-and-mobile.md) |
| **Clinical Review & Safety Governance** | [`docs/architecture/clinical-review.md`](docs/architecture/clinical-review.md) |
| **Agile Planning & Sprints** | [`docs/planning/weekly-sprint-playbook.md`](docs/planning/weekly-sprint-playbook.md) |
| **Academic & Research Portfolio** | [`docs/academic/README.md`](docs/academic/README.md) |
| **Phase-4 Evaluation Harnesses (synthetic)** | [`docs/evaluation/phase4-harnesses.md`](docs/evaluation/phase4-harnesses.md) |
| **Bill reading, lines read per kind of file (synthetic)** | [`docs/evaluation/bill-reading.md`](docs/evaluation/bill-reading.md) |
| **Task Backlog** | [`docs/ArogyaRakshak_Task_Backlog.md`](docs/ArogyaRakshak_Task_Backlog.md) |
| **Engineering foundation report (2026-10)** | [`docs/architecture/engineering-foundation-2026-10.md`](docs/architecture/engineering-foundation-2026-10.md) |
| **Module boundaries / where code goes** | [`docs/architecture/module-boundaries.md`](docs/architecture/module-boundaries.md) |
| **Service catalog** | [`docs/architecture/service-catalog.md`](docs/architecture/service-catalog.md) |
| **Code Analysis reports (Archify; how to re-run)** | [`docs/architecture/code-analysis/README.md`](docs/architecture/code-analysis/README.md), [`kadi/README.md`](docs/architecture/code-analysis/kadi/README.md) |
| **ADR-027 Kadi privacy leaf package** | [`docs/architecture/decisions/ADR-027-kadi-privacy-leaf-package.md`](docs/architecture/decisions/ADR-027-kadi-privacy-leaf-package.md) |
| **Database migrations** | [`docs/operations/database-migrations.md`](docs/operations/database-migrations.md) |
| **Operational runbook (incl. backup/restore draft)** | [`docs/operations/runbook.md`](docs/operations/runbook.md) |
| **Kubernetes path** | [`docs/operations/kubernetes.md`](docs/operations/kubernetes.md) |
| **Supply-chain security policy** | [`docs/security/supply-chain.md`](docs/security/supply-chain.md) |
| **WS0 performance baseline and budgets** | [`docs/development/performance-baseline.md`](docs/development/performance-baseline.md), [`docs/development/performance-budgets.md`](docs/development/performance-budgets.md) |
| **WS0 foundation spec and plan** | [`docs/superpowers/specs/2026-11-06-foundation-design.md`](docs/superpowers/specs/2026-11-06-foundation-design.md), [`docs/superpowers/plans/2026-11-06-foundation.md`](docs/superpowers/plans/2026-11-06-foundation.md) |
| **API contract & compatibility** | [`docs/api/compatibility.md`](docs/api/compatibility.md), [`docs/api/openapi.json`](docs/api/openapi.json) |

---

## 17. Recent Changes

### 2026-12-20 — Data-QA issues #76, #91, #93, #82 (branch `sanjali/data-qa-76-91-93-82`)
- **#76** `dawacheck/variance.py`: per-unit price spread for one formulation (mean, median, sample SD, CV, quartiles, Tukey outliers, deviation from the NPPA ceiling, share above ceiling + GST) and `RunningPriceStats` (Welford, mergeable) for streaming use. Inputs must already be per unit; invalid prices raise.
- **#91** `dawacheck/awareness_stats.py`: in-memory, PII-free counters of whether a lookup showed a generic alternative (`generic_shown` / `no_generic_recorded` / `not_matched`, per reference ingredient). `benchmark_medicine` is now a thin wrapper that records the outcome (logic unchanged, moved to `_benchmark_medicine_unrecorded`). No DB table, nothing persisted; resets on restart. Not exposed by an endpoint yet.
- **#93** `kadi/privacy/differential_privacy.py` (stdlib only, ADR-027): two-sided geometric (discrete Laplace) mechanism, `privatize_counts`, `PrivacyBudget`. Used by `AwarenessStats.export_private`. The guarantee depends on the caller's `sensitivity` (max events one case adds to a count); default 1 is only right if each case is counted once.
- **#82** `daavisetu/fill_validation.py`: reads the filled PDF back and checks each field (missing field, value mismatch, /MaxLen truncation = errors; overflow at font size, non-Latin-1 characters = warnings). Not OCR: the file is digitally generated, so a parse is the meaningful read-back. `POST .../claim/fill-template` now returns an `X-Fill-Check` header (field names only, no values); the PDF is still returned.
- **Tests**: `test_variance.py`, `test_awareness_stats.py`, `test_differential_privacy.py`, `test_fill_validation.py`. `pytest packages/dawacheck packages/daavisetu packages/kadi` 1315 passed, 13 skipped; `pytest apps/api` 1074 passed, 6 skipped (3 telemetry/event-loop files fail to collect here on `main` too: missing optional deps).

### 2026-12-17 — Letter reader: more ways to write numbers and amounts (branch `fix/field-recall`)
- **Changed** `kadi/denial_letter/fields.py`; **added** `kadi/denial_letter/number_words.py`. The reader now knows the Hindi and Marathi abbreviations "नं.", "सं.", "न०", a bare "पॉलिसी:" and "विमा पत्र क्रमांक"; more amount labels ("दावे की रकम", "दावा केलेली रक्कम", "कटौती", "वजावट", "स्वीकृत भुगतान", "खाते में भेजी गई राशि", "Amount approved and paid", "Amount claimed as per form", "amount payable ... is Nil"); amounts inside a sentence ("₹23,180 का आपका दावा", "Rs. 31,500 देता येणार नाहीत"); and amounts written in Hindi or Marathi words ("एक लाख बीस हज़ार रुपये", "अठ्ठावन्न हजार पाचशे रुपये फक्त"). Words are read only when every word is in the table (0 to 99 plus सौ/शे, हजार, लाख, करोड़/कोटी) and in a valid order; one unknown or misspelt word and the amount is `not_found`, never a smaller number. This reverses the earlier "amounts in words are not read" behaviour (the old test was replaced).
- **How it was made**: tests first (`test_denial_letter_recall_forms.py`, 50 cases, every line invented), written from the shape of what the reader held back on when sets 4 to 6 were scored. That means the spent sets were read for diagnosis, as before; their figures are not re-scored (the scorer refuses it) and set 7 is not on this branch yet.
- **Measured**: dev went from 145 to 148 correct of 180 facts, wrong 5 (unchanged, all stated reason), missed 7 to 4. On sets 4 to 6 the five fields went from 35 held-back facts to 3, but those are the sets that were read to write the rules, so that drop is not evidence. On sets 1 to 6 (checked with the classifier, not the scorer) no new wrong or spurious value appeared; the one set-3 spurious (`mr-17`) was already in its recorded result. The earlier spurious claimed amount on `hi-28` is now correctly `unclear`; `en-25` is still spurious. **The held-out effect is unknown**: write an eighth set before the next score.
- **Tests**: 207 `test_denial_letter_*` in `packages/kadi/tests` pass; 47 passed, 2 skipped in `apps/api` (denial and scorer); `lint-imports` 6 kept, 0 broken. Not run: the full suite on PostgreSQL, the terminology audit, Playwright. After merging PR #246, rerun the set-7 check.

### 2026-12-17 — SchemeSetu PM-JAY questions; BimaNyay "not covered" result
See section 8.

### 2026-12-15 — Synthetic corpus, stress harness, claim-flow telemetry, deductions, mobile follow-up
See section 8. New: `scripts/synthetic_corpus/` (README inside), ADR-039, `docker-compose.testdata.yml` (mirrored to `_infra`), `app/telemetry/claim_flow_metrics.py`, `bimanyay/deductions.py`, `kadi/denial_letter/insurer.py`, dashboards `claim-flow.json` and `load.json`, `docs/evaluation/stress-*.md`. Changed: claim reference length, claim upsert, status-log appends, photo-quality gate. API additive: `POST /api/v1/bimanyay/deductions/match`.

### 2026-12-14 — Friday items 5.2, 5.4 and 5.7 (brought forward)
- **5.4** `bimanyay/timeline_i18n.py`: the timeline's titles, instructions, headline, "what is assumed" lines and trust line come back in Hindi or Marathi when `POST /api/v1/bimanyay/timeline` gets `language` (`en`/`hi`/`mr`, default `en`; additive). Citations, rule names and evidence labels stay in English as recorded. The stored record is always the English one. Hindi/Marathi is machine-written and **unreviewed**. Web and mobile now send their language. Rest of issue 189 (the other panels) is not done.
- **5.2** Web "Add deadlines to my calendar" (`bimanyay/calendar.ts` + button in `SlaTimeline.tsx`): `.ics` built in the browser, nothing sent; generic titles only (no insurer, claim, diagnosis or amount); alarms three days before and on the day; completed and past dates left out. **Not yet opened in a real calendar app or checked in a browser.**
- **5.7** `tracker.py` now uses India's date (`india_today()`, fixed +05:30) instead of the server's, and takes an optional `today` for tests. Edge tests: leap day, month and year end, deadline day still active, next day overdue, reply before start, unreadable dates. Finding: the one-year limit is 365 days, so across a leap day it falls a day earlier than the calendar anniversary (2027-03-01 gives 2028-02-29); kept as is and added to the practitioner sheet question.
- **5.1** (added after the first commit, user said yes): `expo-notifications ~58.1.11` added (npm, MIT, in the Docker volume); `services/notificationScheduler.ts` + a "Remind me before each deadline" button on the mobile timeline; local only, permission asked on tap, generic text, private Android channel, reminders cleared when a case is deleted. 7 tests with a fake module. **Not checked on a phone** (docs/development/mobile-sla-reminders.md).
- **5.6** Web "What to do today" card (`bimanyay/NextStep.tsx`, logic in `nextStepLogic.ts`, 7 tests): one next step and its date, worked out from the deadlines' dates so it stays right weeks later (appeal to the insurer, then Bima Bharosa, then the Ombudsman, then "the one-year limit has passed, check your records"). Checked in a browser at all four stages and in Hindi; 375 px width showed no horizontal overflow, but the card itself was not seen at that width (the screenshot came back blank), and dark mode was not checked. Not on mobile yet.
- **5.5** `bimanyay/follow_up.py` + `POST /api/v1/bimanyay/follow-up` (stateless, additive): the reply to the insurer's answer, from the facts of the first appeal and of the newest letter. Says what changed from the facts only; grounds are re-audited from the newest facts, and any provision the first appeal used that they no longer support is listed as "not relying on it now", never repeated; no missed deadline or interest is alleged. en/hi/mr (hi/mr unreviewed). 11 tests + 1 API test (nothing stored). **Web screen** (`bimanyay/FollowUpLetter.tsx`, `followUp.ts`, 4 tests): "The insurer replied? Write a follow-up" under the appeal drafts; starts from exactly what the first analysis was sent with, the person changes only what the newest letter says differently; shows what changed, the points dropped, and the letter with copy. Checked in a browser (fraud now alleged: the moratorium point is dropped and not repeated). Known cosmetic flaw: a reason ending in a full stop reads `"...".` in the changes line. Not on mobile; not checked at 375 px, in dark mode or with a screen reader.
- **5.3** (issue 190) Mobile "Your progress": `screens/tracking/ActionTracker.tsx` + `services/actions.ts`, on the BimaNyay screen when a case is open. Lists the case's tracked steps, adds your own step, records what happened (same statuses, wording, date and amount rules as the web, with the wording compared to the web's `actionLabels.ts` in a test), shows the timeline, removes a step with a confirmation. The person's own record: nothing is sent to any institution. 6 tests (rules and wording), mobile 282/282, type check clean. **Never rendered or run on a device, emulator or web preview**; Hindi/Marathi reuse the web's machine translations (5 new ones written here), unreviewed. Only the BimaNyay screen shows it; the other module screens and creating a planned step from a result (the web's ActionPlan) are not on mobile.
- **Saturday 6.1 and 6.3 (brought forward):** the landing hero now leads with "Was your health claim rejected?" and its main button goes to the letter upload (`/app/case/bimanyay#bm-letter-file`); no number is claimed; the hero picture is still the made-up bill, not changed. README opens with a "Start here: a rejected claim" section and `docs/DEMO_GUIDE.md` has a five-minute claim walk (what the reader does and does not find in the synthetic letter was run, not assumed). Hindi/Marathi hero text unreviewed. Checked in a browser at desktop width only. **Not done: 6.2 (public service links: cannot be checked from here), 6.4 (done after the user allowed web research: `docs/operations/hosting-options.md`, three single-server options from the providers' own pages, one recommendation: DigitalOcean Bangalore 4 GiB with daily backups; Vultr and Oracle pages refused the fetch and were not compared; nothing bought; figures read by a helper and need checking on the live page), 6.5 (timing: no OCR engine in the test image), 6.6 (paper).**
- **Sunday 7.x (brought forward):** `CHANGELOG.md` has a `1.2.0-rc.1` candidate entry; `docs/planning/week-2026-12-14-review.md` holds the gate table, the not-verified list and a draft plan for 21 to 27 December. My own read of the upload path found no stored or logged letter text. A real bug was found and fixed: the `.ics` text escape did not escape semicolons (`"\;"` is `";"` in JavaScript) and its test had the same slip. The automated review agents refused to run on this checkout (AGENTS.md and ci.yml differ from `origin/main`); not bypassed. Nothing pushed, no PR opened, no tag made.
- **Not done:** 5.8 (the phone check); 5.6 and 5.5 on mobile; the tracker on the other mobile modules.
- **Checks:** bimanyay + timeline API tests 198 pass, OpenAPI contract passes (additive: one field), web 414/414, mobile 269/269, tsc and eslint clean.

### 2026-12-14 — Thursday rules (4.2, 4.3, 4.5, 4.7), brought forward; 4.1, 4.4, 4.6 notes
- **No new legal ground added.** The day's rule is "no ground without a quoted, dated official source"; the agent has no route to irdai.gov.in (network boundary), so the source pack **4.1 is NOT done** and the new types ask questions instead of claiming grounds.
- **4.2** `NOT_MEDICALLY_NECESSARY` is a category (suggested from the reason by `categorise.py`, offered on the web and mobile forms): outcome `NEEDS_MORE_INFORMATION`, asks for the clinical basis and records, no opinion written, routed to named-clinician review. **4.3** `EXCLUSION_CLAUSE` has its own path: asks for the clause number, exact wording and how it applies; **never says "no ground"** (cannot read the wording); a letter naming no clause is still the paragraph 17(b) ground. This changes the old behaviour where an exclusion with a cited clause returned "no ground found". **4.5** `bimanyay/evidence.py`: per-type evidence checklist (what, and who can supply: hospital / insurer / treating doctor / you), in en/hi/mr, returned as `evidence_checklist` (new `AppealEvidenceItem`; additive API change, OpenAPI and client types regenerated) and shown on web and mobile. **4.7** `docs/validation/denial-rules-review.md` for a practitioner (nobody has reviewed it).
- **4.6** CRMA re-run (25 synthetic scenarios): unchanged, 0.520 (13 of 25), the same 12 misses; no label was changed. The three "not medically necessary" dev letters (`en-05`, `hi-03`, `mr-06`) are now expected as `NOT_MEDICALLY_NECESSARY`: the authors' case-mix table already called them that. **4.4** (deductions matched to bill lines) not started. 4.8 is partly done (category options and checklist on web and mobile; not checked at 375 px, in dark mode or on a device).
- **Checks:** bimanyay tests 139+ pass, 592 related API/kadi/bimanyay tests pass, web 408/408, mobile 269/269, tsc, eslint, ruff clean; the web result was verified in a browser. Hindi/Marathi strings are machine-written and unreviewed. Not run: `lint-imports` (not installed in the test image), `terminology_audit.py` (needs node and python together), the full API suite.

### 2026-12-14 — Task 3.7: accessibility check of the letter screens
- **Done:** axe-core run in a browser on the web upload panel and check screen (found/not-found/unclear rows, "None of these" open): no violations. Keyboard path checked (Tab to "Read my letter", Enter, focus lands on the heading). **Fixed a real gap:** "None of these" now moves focus into the text box it reveals (as the design promised); mobile now announces the check screen when it opens. Tests added (web 408/408, mobile 269/269, `tsc` and eslint clean). `tests/e2e/specs/denial-letter.spec.ts` gained an axe + keyboard test (written, **not run**).
- **Not tested:** any screen reader, mobile on a device, 200% zoom, Hindi/Marathi layouts, focus-ring contrast of text inputs. Details in `docs/design/denial-letter-confirm.md` 7.1.

### 2026-12-14 — Task 3.4: mobile rejection-letter reader and check screen
- **Done:** `BimaNyayScreen` now opens with a `LetterReader` card (`screens/bimanyay/LetterReader.tsx`): "Photograph the letter" opens the camera in a new `captureOnly` mode (`CameraScan` params `captureOnly`/`onCaptured`; no case is created, nothing is uploaded from the camera screen, and with no camera it shows an error instead of sending a stand-in image), the photo goes to `POST /api/v1/bimanyay/denial-letter/read` (`services/denialLetter.ts`), and is deleted from the device cache as soon as the upload ends (kept only while a retryable error offers "Try again"). The check screen uses the same rules as web: `services/confirmFacts.ts` is a copy of `apps/web/app/lib/confirmFacts.ts` and a test fails if the two differ. Only `applyLetterValues` in the screen sets the form, and only from confirmed rows. The analyze request now sends `claim_number` and `insurer_letter_date` (the drafts print them).
- **Tests:** `apps/mobile/tests/denial_letter_confirm.test.ts` (the web rules tests run against the mobile copy, a drift guard, error mapping, and structure checks); mobile suite 268/268, `tsc` clean, root Node 101/101. 64 new hi/mr strings (58 reused from web, 6 written here), machine-translated and unreviewed.
- **Not done / not verified:** no PICK from gallery or files (needs `expo-image-picker` or `expo-document-picker`, a new dependency not installed without a go-ahead), so PDFs cannot be read from mobile; **never run on a device or emulator**, so the camera hand-off, the file upload (`{uri,name,type}` FormData) and the layout are untested end to end; no screen-reader or keyboard check (3.7).

### 2026-12-13 — The reader abstains on a guessed reason (follow-up to 3.6)
- **Changed** `kadi/denial_letter/reason.py`: when every best sentence only cites a clause, points at a list or recites a rule, `stated_reason` is `unclear` (two or more such sentences) or `not_found` (one) instead of asserted; a sentence giving a cause ("because", "इसलिए", "म्हणून"…) is exempt. Chosen by measuring two variants on dev only: asserting a lone recital changed nothing; abstaining took wrong reasons from 8 to 5 with no correct reason lost (12 of 20), dev wrong-value rate 4.4% to 2.8%.
- **Cost:** category suggestions come from the asserted reason, so en-03, en-04, en-06 now get "none" (not a wrong category). Tests updated accordingly; new tests fail on the previous picker; `test_dev_split_regression_floor` now caps dev wrong reasons at 5 and the wrong-value rate at 3%.
- **Not scored on any held-out set** (both spent), so the effect on new letters is unknown; recorded in `docs/evaluation/denial-letters.md`. 193 targeted tests pass (PostgreSQL variants skipped locally). Ruff clean. Not rerun: the full API suite, the web suite (no web code changed).

### 2026-12-13 — Second held-out set, one reason-rule change, scored once (follow-up to 3.6)
- **Done:** 12 new synthetic held-out letters (`denial_letters_heldout2_synthetic.jsonl`, split `heldout2`, refused by the scorer unless `allow_heldout=True`) written without opening the spent set and committed before any rule change (`233b2fe`). Reader change (`3237e79`): `reason.py` ranks sentences that only point at a list/annexure or only recite a rule one step lower (together with the existing clause demotion). Neutral on dev (12 of 20 reasons, 4.4%); 2 new tests fail on the old picker.
- **Result, scored once (synthetic):** wrong-value rate **4.6%** (5 of 108), recall **60.6%**, precision 91.9%, 0 spurious. All wrong values are `stated_reason` (5 correct, 5 wrong, 2 missed of 12). Not evidence the change helped (6.7% on the first set; different letters, noise). Written up in `docs/evaluation/denial-letters.md`; output in `denial-letters-heldout2-result.json`.
- **Finding:** the reader asserts the only sentence that matches its word list even when it is a clause recital or a table line, and misses when the real cause uses unlisted wording. Next reader work: report such cases as unclear, widen the list from real wording, and write a third held-out set (ideally by someone else).
- **Both held-out sets are spent.** Hindi and Marathi letters remain machine-written and unreviewed.

### 2026-12-13 — Held-out letters scored once (week plan task 3.6)
- **Result (synthetic, 10 letters, rules only):** wrong-value rate **6.7%** (6 of 90), recall **64.7%**, precision 90.2%, 0 spurious. All 6 wrong values are `stated_reason` (4 of 10 correct); the reader picked a supporting sentence, not an invented fact. Every other field made no false assertion; `insurer_name` is read 0 of 10. Dev was 4.4% and about 80%. Written up in `docs/evaluation/denial-letters.md` with the full output in `denial-letters-heldout-result.json`.
- **The held-out set is now spent.** Nothing was tuned on it. The reason rules need work, with new held-out letters written first. This closes the Sunday gate line "wrong-value rate on held-out letters is measured and written down", not the goal of making it low.
- **Not done:** the model pass is unscored; no real or scanned letters were scored.

### 2026-12-13 — Demo letter D, upload to finished drafts, on PostgreSQL (week plan task 3.8)
- **Added** `apps/api/tests/test_denial_letter_end_to_end.py` (read, confirm, analyze, three drafts, saved record; plus "an unconfirmed claim number never reaches the drafts"), `tests/e2e/specs/denial-letter.spec.ts` (the same journey in the browser) and a CI database `e2e_test` with `E2E_POSTGRES_URL`. Documented in `docs/development/testing.md`.
- **Finding:** for letter D the reader says the category is **unclear** (non-disclosure vs exclusion clause), amounts, date and insurer are `not_found`, and the person picks the type and types the rest. The test pins this: the reader does not choose for the person.
- **Checked:** 4 tests pass (SQLite and PostgreSQL 16, in Docker); the PostgreSQL run fails against a dead host, and both variants fail when the drafter ignores the claim number. The same journey run by hand in the in-app browser on the full stack over PostgreSQL: form empty before applying, only confirmed values applied, drafts show `Claim No: DEMO-D-7788`, and the appeal row is in PostgreSQL.
- **Not verified:** the Playwright spec was loaded by Playwright (`--list`) but **never run** (it needs the host Chrome and a host `npm ci` in `tests/e2e`, which this setup avoids); its steps were walked by hand instead. The CI change was not run on GitHub. The PostgreSQL schema here comes from `create_all`, not Alembic (migrations are tested separately).

### 2026-12-13 — The claim number and letter date reach all three drafts (week plan task 3.5)
- **Changed** `ClaimDenialInput` gets optional `claim_number` and `insurer_letter_date` (blank = not given; the date must be real and not in the future). `drafter.py` prints them exactly as given in the GRO letter, the Bima Bharosa text and the Ombudsman statement (English, Hindi, Marathi). Missing claim number: the GRO letter and Ombudsman statement show a `[CLAIM NUMBER]` placeholder; the portal text, which is pasted into a web form, never carries a placeholder. The policy number is never used as a claim number. The web analyze request now sends both (before, only the timeline request did). `docs/api/openapi.json` and the three vendored client types regenerated (additive).
- **Checked:** 8 new tests in `packages/bimanyay/tests/test_drafts_reference.py` (failed before the change); 364 passed across the BimaNyay, OpenAPI-contract, evaluation, architecture and denial-letter tests; 407 web tests, root Node tests (101), mobile `tsc`. **In the browser** (Docker): upload, confirm, analyze; the request carried the confirmed claim number and date and the on-screen GRO letter showed both.
- **Not verified:** Hindi and Marathi draft wording for the two new lines (machine translated, unreviewed); the mobile app does not send the two fields yet (task 3.4); the "completeness check" the plan mentions does not exist in the code, so "gap closed" here means the drafts carry the values or ask for them, not a new check. The full API suite was not rerun.

### 2026-12-13 — Web: "check what we read" screen (week plan task 3.3)
- **Added** `apps/web/app/lib/confirmFacts.ts` (the rules, as plain tested functions), `bimanyay/ConfirmFacts.tsx` (the screen) and wiring in `BimaNyayView.tsx`. After a read, each fact is shown with the exact words it came from; the person ticks it, edits it, or (for an unclear fact) picks a candidate. Opening the screen confirms nothing and there is no "confirm all". `collectPatch` returns only confirmed rows; `applyLetterValues` in the view is the one place that sets form fields, and a test checks neither the upload nor the screen can call a setter.
- **Rules:** a future or impossible date cannot be confirmed (the date row also carries a "sets your deadlines" warning and a warning over a year old); amounts must be plain numbers; refused-greater-than-claimed and paid-plus-refused-greater-than-claimed are warnings, not blocks; a found clause answers "yes", a missing one never answers "no"; the paid amount is shown for comparison and goes nowhere; a suggested category is applied only if the person agrees, and only if the form offers it (an exclusion-type suggestion is explained, not applied); facts filled by the optional model pass carry an "AI model" badge.
- **Strings:** 49 new sentences with Hindi and Marathi (machine translated, unreviewed).
- **Checked:** 406 of 406 web tests (17 new in `tests/confirm_facts.test.ts`, mutation-checked: letting `collectPatch` ignore confirmation fails 6), `tsc` and eslint clean. **In the browser** (Docker, SQLite, synthetic letter): the early "Use these" press did nothing; a future date showed "Cannot be used as it is"; after ticking 6 of 6 and typing the refused amount, 8 values went into the form and the insurer stayed empty; the category was set only after "I agree"; no horizontal overflow at 375px.
- **Not verified:** the unclear-fact radio group and the AI-model badge in a browser (unit-tested only: no letter I tried produced them); Hindi/Marathi rendering of this screen; a screen reader and keyboard-only walk-through (task 3.7); mobile app (3.4). The date row warns but the carry of claim number and date into the drafts is task 3.5.

### 2026-12-13 — Web: upload a rejection letter from the BimaNyay tab (week plan task 3.2)
- **Added** `apps/web/app/lib/denialLetter.ts` (file checks, the upload call, a `LetterReadError` that maps 400/401/413/415/429/503/offline/other to plain sentences and never shows server text), `bimanyay/LetterUpload.tsx` (optional section above "The policy": choose file, "Read my letter", a spinner status while reading, a success line "We read N of 9 facts", or a clear failure with a retry only when a retry can help), and wiring in `BimaNyayView.tsx`. The result is kept in state and **never copied into the form**: confirming each value is task 3.3. Typing by hand is unchanged.
- **Strings:** 21 new sentences with Hindi and Marathi in `app/i18n/locales/{hi,mr}.ts`: machine translated, not reviewed by a native speaker.
- **Checked:** 389 of 389 web tests (14 new in `tests/denial_letter_upload.test.ts`), `tsc` and eslint clean, root `check:generated` and 101 root tests pass. **In the browser** (Next dev + the API in Docker, SQLite, a generated test account, a synthetic letter): a `.docx` is refused before upload with a clear message; a synthetic text letter returned 200 and "We read 7 of 9 facts"; the form stayed empty; nothing about the letter was in local or session storage; the Hindi text shows after a language switch. The throwaway containers were removed.
- **Not verified:** a photo or scanned PDF (no OCR engine in the test environment), the busy/offline/signed-out messages in a browser (unit-tested only), a screen reader, narrow phone widths beyond the pane, and the progress is a spinner, not a percentage (fetch gives no upload progress). Until 3.3 lands, a successful read shows only the count and "Checking each one comes next", which is not useful on its own: do not ship between 3.2 and 3.3.

### 2026-12-13 — Shared API client regenerated (week plan task 3.1)
- **Regenerated** `packages/api-client/src/generated/schema.d.ts` and its two vendored copies (web, mobile) with `npm run generate` in the node-dev container, from the committed `docs/api/openapi.json`: adds the `/api/v1/bimanyay/denial-letter/read` operation and the `LetterFact.source` field. Additions only (149 lines per copy); nothing removed.
- **Checked:** `check:generated` 3 of 3, root Node tests 101 of 101, `tsc --noEmit` clean for web and mobile. There is no hand-written client wrapper for the upload yet; the web upload (3.2) adds it.

### 2026-12-13 — Optional model pass for the rejection-letter reader (week plan task 2.3)
- **Added** `kadi/denial_letter/model_pass.py` (`fill_gaps`), `LetterFact.source` (`rules`/`model`), setting `DENIAL_LETTER_LLM_ENABLED` (default off; needs `GROQ_API_KEY`; documented in `docs/configuration/environment-variables.md` and `.env.example`), and the `kadi.denial_letter` entry in the `kadi-llm-and-privacy-below-root` import contract. ADR-038 amended.
- **Guards:** fills only `not_found` fields among `insurer_name`, `stated_reason`, `clause_cited`; the model returns a quote, never a value; the quote must appear in the original letter and have the right shape; the letter is masked with `redact_pii` first (so most names and policy/claim numbers are not sent; see K5 for what is missed); any failure returns the rules' reading. Works with no key (the default).
- **Tests:** 10 in `packages/kadi/tests/test_denial_letter_model_pass.py` plus 3 endpoint tests, all with a fake model, no network. Removing the quote check makes the invented-value tests fail. 304 related tests pass in Docker; lint clean; OpenAPI snapshot additive (the `source` field).
- **Not verified:** the prompt has never been run against a real model, and the pass is not scored on the dev letters. `lint-imports` itself was not run (only the architecture tests). Treat the pass as unproven until both are done.

### 2026-12-13 — Better choice of the "reason" sentence (follow-up to task 2.7)
- **Changed** `kadi/denial_letter/reason.py` `stated_reason`: a sentence that cites a clause ranks one step lower (it quotes the policy; the clause has its own field), and among equally ranked sentences the one addressed to the policyholder is preferred unless it recites an amount of money. The "addressed to you" preference is a tiebreaker only: a first version that added it to the score lifted the incidental "If you disagree..." sentence level with the real reason and turned en-01 into `unclear`, so it was changed before commit.
- **Result on the 20 DEV letters (synthetic, rules tuned on them):** `stated_reason` 12 of 20 match the labelled sentence (was 11), 0 spurious; overall wrong-value rate 0.044 (was 0.050), recall 0.80. A small gain, not a fix. The remaining 8 are mostly letters where several sentences state a reason and the author labelled a different one (for example a generic "falls under the exclusion list" over a specific "cosmetic dental treatment"), so more rules would be fitting one author's choice. Counting distinct wordings instead of repeats was tried and changed nothing, so it was not kept.
- **Next lever, if wanted:** the optional model pass (task 2.3), or showing the person the top two sentences when they tie in kind. The person confirms or edits this field anyway (docs/design/denial-letter-confirm.md). Held-out not scored.

### 2026-12-13 — "Check what we read" design sketch (week plan task 2.8)
- **Added** `docs/design/denial-letter-confirm.md`: the four states (found, unclear, missing, unreadable) drawn for desktop and phone, field-to-form mapping, confirm rules (nothing proposed reaches an appeal until ticked or edited; the letter date gets the strongest check), category-suggestion rows, first-draft English wording, accessibility notes. A developer sketch only: not reviewed by a designer or practitioner, no Hindi/Marathi wording yet, nothing built. Built in 3.2 to 3.4.

### 2026-12-13 — Retention test and per-field scorer (week plan tasks 2.6, 2.7)
- **2.6** `apps/api/tests/test_denial_letter_retention.py`: plants markers in a synthetic letter and file name, reads it through the endpoint (and a failing read), then searches every database table, the temp and working directories and the captured logs. Mutation-checked in a throwaway copy: writing the letter to a temp file and logging the policy number each fail it. It exercises the text-file path only (no OCR engine installed in the test environment).
- **2.7** `apps/api/app/evaluation/denial_extraction.py` (`evaluate_denial_extraction`, `load_letters`): per-field outcomes correct / wrong / spurious / missed / abstained, with precision, recall and `wrong_value_rate`. `stated_reason` matches by containment (the label is one author's sentence); every other field exactly. The held-out split is refused unless `allow_heldout=True`; it has NOT been scored (task 3.6).
- **First dev numbers (synthetic, rules tuned on dev, not an accuracy figure):** 20 letters x 9 fields; correct 125, wrong 9, spurious 0, missed 23; overall precision 0.93, recall 0.80, wrong-value rate 0.05. All 9 wrong values are `stated_reason` (11 of 20 match the labelled sentence; the other 9 are a different sentence). `insurer_name` is not read yet (0 of 20). Every other field: 0 wrong, 0 spurious. Next lever: pick the reason sentence better, and read the insurer name.

### 2026-12-13 — Read a rejection letter over the API (week plan task 2.5)
- **Added** `POST /api/v1/bimanyay/denial-letter/read` (`apps/api/app/services/denial_letter.py`, route in `endpoints/bimanyay.py`): signed-in only; extension allow-list (415), empty (400), `MAX_UPLOAD_BYTES` (413), OCR busy (503 + Retry-After); text via `kadi.ocr.parse_document`, then `read_letter` and `suggest_category`. Response always `requires_confirmation: true`, `Cache-Control: no-store`. No DB row, no file; the log line carries counts only. `docs/api/overview.md` and `docs/api/openapi.json` updated (additive only).
- **Tests**: 9 in `apps/api/tests/test_denial_letter_read.py` (sign-in, quotes, caching, 415/400/413, unreadable, busy, nothing logged). Run in Docker with a venv volume `arogya_py_venv` (API requirements + pypdf, PyMuPDF, numpy<2; easyocr/torch not installed, so image OCR paths were not exercised). Task 2.6 adds the stronger retention test.

### 2026-12-13 — Suggest a denial category from the reason (week plan task 2.4)
- **Added** `bimanyay/categorise.py` (`suggest_category`) and `kadi.denial_letter.reason.reason_kinds` (the shared wording lexicon stays in Kadi; the mapping to categories is BimaNyay's). One supported category gives `suggested`; two or more give `unclear` with candidates; none gives `none`. "Not medically necessary" and deducted non-payable items are named in `unsupported_kind` but never offered as a category until task 4.2 adds them with their own rules.
- **Checked on the 20 DEV letters** against the reason type the letter author recorded before any reader existed: all 20 agree (3 unsupported types correctly give no category). Tuned lexicon, so this is a check, not accuracy. Hindi and Marathi wording is unreviewed.
- **Tests**: 6 new in `packages/bimanyay/tests/test_categorise.py`; a deliberate mutation of the room-rent mapping fails 4 of them; whole bimanyay suite 99 passed in Docker; CI ruff rules clean. The API does not call this yet (task 2.5).

### 2026-12-13 — Letter reader: stated reason and cited clause (week plan task 2.2)
- **Added** `kadi/denial_letter/reason.py` and `reader.py` (`read_letter` = identifiers, date, amounts, reason, clause; the insurer name is still `not_found`). The reason is the letter's own sentence, chosen by a reason-wording lexicon (English, Hindi, Marathi; the Hindi and Marathi lists are unreviewed); different kinds of reason with equal strength give `unclear`; none gives `not_found`. The clause is the reference as written; nothing is inferred from the reason.
- **Measured on the 20 DEV letters only** (tuned on them): clause 20 of 20 exact (7 letters cite none and return `not_found`). Reason: every letter returns a sentence that is in the letter; 11 contain the labelled span, 4 are the next or previous sentence, 5 are a different sentence that still states the reason (the labels are one author's pick of several valid sentences, so this is a loose check, not accuracy).
- **Tests**: 13 new in `test_denial_letter_reason.py`; 34 denial_letter tests pass in Docker; CI ruff rules clean. Held-out letters still unscored; `lint-imports` still not re-run.

### 2026-12-13 — Letter reader: field rules (week plan task 2.1)
- **Added** `kadi/denial_letter/fields.py` (`read_fields`): policy number, claim number, letter date, claimed / paid / denied amounts, by label and amount-context rules. Handles Devanagari digits, Indian grouping, OCR `O`/`l` inside numbers, English number words, "Nil". Never derives a value; two different readings give `unclear`.
- **Measured on the 20 DEV letters only** (rules were tuned on them, so this is not an accuracy figure): 117 of 120 facts right, 0 wrong values. The 3 misses are amounts written only in Hindi or Marathi words; they come back `not_found` (no Hindi/Marathi number-word parser yet). The 10 held-out letters have not been scored.
- **Tests**: 15 new in `packages/kadi/tests/test_denial_letter_fields.py` plus the 6 model tests, 21 pass in Docker; CI ruff rules clean. `lint-imports` could not be run in the container (it could not find package `app`), so the architecture contracts are not re-verified for this change.

### 2026-12-13 — Monday tasks 1.3, 1.7, 1.8 (week plan)
- **1.7**: 30 synthetic denial letters (12 en, 9 hi, 9 mr; 10 held out) in `data/evaluation/denial_letters_*`, labels per ADR-038; validated (242 found quotes appear in their letters). Hindi and Marathi are machine-written and unreviewed. The held-out split is to be scored once.
- **1.8**: `docs/evaluation/denial-rule-misses.md`: 12 misses of 25 (7 missing fact, 3 missing rule, 2 label in doubt); all are false negatives; `audit_claim_denial` never reads the reason text. Re-run gives 0.52, as the baseline. `phase4-harnesses.md` still says 0.480 (stale).
- **1.3**: issues 183/184 close if the gaps are accepted (package-rate rule untested; NPPA figures not checked against the gazette); 185 stays open (no practitioner review); 52 closes only if narrowed to the link (mobile tracking is 190). Nothing was posted to GitHub.

### 2026-12-13 — Mobile `npm audit` re-run for issue 193 (week plan task 1.4)
- **Result** (run in `devinfra/node-dev:24` container, no host install): 3 advisories, all moderate; 0 low, 0 high, 0 critical (580 dependencies). They are one package chain: `minimatch` 10.2.6 (GHSA-g3hv-75wg-m249 DoS via globparts, GHSA-c859-jr93-m5j4 `escape()` mismatch) pulled in by `@expo/fingerprint` 0.22.0, which `expo` 58.1.1 depends on. This is Expo CLI/build tooling, not code shipped in the app bundle. The only "fix" npm offers is `expo@52.0.49`, a downgrade (breaking), so none was applied; wait for an upstream `minimatch` bump in Expo. `package.json` and lockfiles untouched.
- **Corrected**: the architecture tree line said "Expo SDK 52"; `apps/mobile/package.json` has `expo ~58.1.1`, `react-native ^0.88.1`, `react ^19.3.0`. Older sections that say SDK 52 are dated history and were left as is.

### 2026-12-13 — ADR-038 and the denial-letter schema (week plan task 1.6)
- **Added**: `docs/architecture/decisions/ADR-038-denial-letter-facts.md` and `kadi/denial_letter/` (`LetterFact`, `DenialLetterFacts`, `quote_appears_in`) with 6 passing tests (run in the python-dev container). No extractor, endpoint or UI yet; Tuesday builds on this.

### 2026-12-13 — BimaNyay: claim number and deadline start date are asked, not substituted (week plan task 1.5)
- **Changed**: web `BimaNyayView.tsx` and mobile `BimaNyayScreen.tsx` no longer send the policy number as `claim_number` or today as `date_initiated`. There are two new fields: claim number (optional) and the date the first complaint was or will be sent. With no start date the timeline is not requested.
- **Verified** in Docker: web BimaNyay/i18n tests 40 pass, web `tsc` and eslint clean, mobile `tsc` clean, mobile tests 245 pass. The new web test fails on the old view.
- **Not verified**: not checked in a browser; Hindi and Marathi strings for the new fields are machine translated and unreviewed. Branch `week/2026-12-14`, nothing committed.

### 2026-12-05 — Local .env checked; AI-on scoring
- **Checked**: both Groq models answer; Gmail token exchange succeeds (no message sent yet).
- **Measured** with AI on (`docs/evaluation/synthetic-e2e-ai.md`, mail paused): 23/23 lines and 15/15 flags in all
  four variants, as rules-only. Browser tests 43 passed, 3 failed: landing-page contrast (2) and a scan that was
  still being read after 90 s.
- **Open**: reading one scan took about 95 s on the container's CPU (17-39 s the day before); one AI call fell back
  after a connection error.

### 2026-12-05 — Groq calls were refused; local credentials folder
- **Fixed**: Groq refused urllib's default client name (HTTP 403 / 1010), so LLM extraction and drafting fell
  back silently. The transport now names its client. Earlier synthetic-document scores are rule-based only.
- **Added**: `.secrets/` and `client_secret*.json` are ignored by git and Docker.
- **Open**: with `MAIL_TRANSPORT=gmail_api`, the registration-based test scripts would send real mail to
  invented addresses; run them with mail disabled.

### 2026-12-04 — Table bills, sign-up address, port block
- **Fixed**: table-layout bills (`kadi/layout.py` rebuilds rows; `kadi/line_items.py` reads quantity and rate
  columns and rejects postal codes, diagnosis grades and header fields); patient names in table cells are now
  redacted; a long run of spaces no longer stalls parsing (2,000 spaces took 11 s before).
- **Fixed**: sign-up from `http://127.0.0.1` failed (refused origin); the web app moves such pages to `localhost`.
- **Changed**: ports 47100-47110 (ADR-034). Update an existing `.env`, bookmarks and mobile API URL.

### 2026-12-04 — Synthetic documents and end-to-end tests
- **Added**: the files named in section 8, `apps/mobile/Dockerfile.web` and `.dockerignore`; dev dependencies
  `@playwright/test` and `@axe-core/playwright` in `tests/e2e/` only (the generator uses reportlab, PyMuPDF, Pillow).
- **Changed**: stack `CORS_ORIGINS` also allows `http://localhost:8089`.

### 2026-12-04 — Full local stack (uncommitted)
- **Added**: `docker-compose.stack.yml`, `scripts/stack.ps1`, `infrastructure/hub/index.html`, `POSTGRES_HOST_PORT`.
- **Fixed**: the web runtime image did not copy `public/` (logo and icons 404); in the full stack the host-run
  scrape target also reached the container API, counting every request twice.
- **Removed**: the stopped `arogya-obs` containers and network and the `arogya-api:wave2` image; the five `arogya-obs_*` volumes were deleted at the maintainer's request.

### 2026-11-25 — Stabilization phase (branch `phase/stabilization`, uncommitted)

Removed `CaseTimeline.tsx` (replaced by `TimelineExplorer`), `ModuleTabs.tsx`, `shell/Page.tsx`,
`motion/index.ts`, their styles and translations, three one-off issue scripts and `@shopify/flash-list`.
Added disclosures for stale price references, removed unsourced medicine prices, hedged denial wording, added
the Bima Bharosa link and Kubernetes Gmail secrets, corrected current documents, wrote the business strategy.

### 2026-11-25 — Product evolution (branch `wave3/transformation`)
- **Added**: `app/auth_gate.py`, `services/mail_gmail.py`, `services/case_actions.py`, `clinical/demo_account.py`, `scripts/demo_account.py`, `kadi/resolution_tracking.py`, migration `0004_case_actions`, web `app/i18n/`, `components/actions/`, mobile sign-in; ADR-029 to ADR-031.
- **Changed**: owner-only case access; `?access_token=` removed; default `CORS_ORIGINS` is `http://localhost:3000` (production refuses an unset or wildcard list); all web routes render per request (language cookie); new first-party mobile dependency `expo-sharing`.
- **Fixed**: nobody could sign in against a default local API (wildcard CORS); public sections named `evidence` were never translated; invented "Active Dossier" and unsupported claims removed from the mobile home screen; seven classes of automated accessibility violations and demo-banner focus covering.

### 2026-11-24 — Kadi package cycle fix and Code Analysis reports (branch `wave3/integration`, uncommitted)
- **Added**: `packages/kadi/kadi/privacy/` (`__init__.py`, `redaction.py` moved with `git mv`, byte-identical); `packages/kadi/tests/test_package_layering.py` (3 tests); `.importlinter` contract `kadi-llm-and-privacy-below-root`; `docs/architecture/decisions/ADR-027-kadi-privacy-leaf-package.md`; `docs/architecture/code-analysis/` (index, `kadi/README.md`, tracked `analysis*/` JSON evidence); `.gitignore` rules for `.archify/` and the machine-specific/large generated files.
- **Changed**: `kadi/redaction.py` is now a re-export alias of `kadi.privacy.redaction`; `kadi/llm/cache.py` imports from `kadi.privacy.redaction`; `kadi/__init__.py` re-exports `parse_document` lazily (PEP 562), so `import kadi` no longer loads `kadi.ocr` (the only observable change; `kadi.parse_document` works as before). No API, schema or environment-variable change. Docs updated: `docs/README.md`, `architecture/{components,data-flow,module-boundaries}.md`, `development/{testing,troubleshooting}.md`, `packages/kadi/{README,AGENTS}.md`.
- **Verified**: `pytest packages/kadi` 678 passed, 6 skipped (was 672 + 6; +6 layering tests, one mutation-checked per guard); `lint-imports` 6 kept (was 5); `scripts/ci_guardrails.py` 8/8; `pytest apps/api` (run from `apps/api`) 697 passed, 3 skipped after fix 1 (re-run after fix 2: see the line below if present). Re-analysis: baseline 1 error / 9 warnings / 22 info -> 0 / 8 / 24. The `kadi` ↔ `kadi/ocr` loop remains as a warning (a deferred import is still an import).

### 2026-11-21 — Multilingual QA (branch `wave1/integration`, uncommitted)
- **Added**: `packages/kadi/kadi/injection.py`; `apps/api/app/evaluation/terminology.py`; `scripts/terminology_audit.py` and `scripts/terminology/dump_ts_copy.mjs`; `data/terminology/glossary.json`; `data/evaluation/devanagari_ocr_corpus.jsonl`; `docs/evaluation/multilingual-qa.md` and the generated `docs/evaluation/terminology-audit.md`; a prompt-injection section in `packages/kadi/README.md`; three test files (63 tests).
- **Behaviour changes**: Kadi extraction now sends the document text with invisible/format characters removed (ZWJ/ZWNJ kept inside Devanagari), and its injection detector also matches Hindi/Marathi/romanised-Hindi phrases and sees through zero-width/full-width evasion, so some documents will now carry an `extraction_warnings` entry that did not before. BillNyay `wrap_untrusted` sanitises the same way and logs a count (never the text) on a hit. No API, schema or environment-variable change.

### 2026-11-21 — Phase 4.5 harnesses #107 and #115 (branch `wave1/integration`, uncommitted)
- **Added**: `apps/api/app/evaluation/appeal_completeness.py`, `grounding.py`; harnesses `appeal` and `grounding` in `runner.py` and `scripts/evaluate_phase4.py`; dataset `data/evaluation/letter_grounding_synthetic.jsonl` (18 labelled letters; `appeal` reuses the CRMA scenario inputs); 8 new headline metrics and 3 new counts in `regression.py` with a regenerated `phase4_baseline.json`; `apps/api/tests/test_evaluation_appeal_grounding.py`; sections 7 and 8 of `docs/evaluation/phase4-harnesses.md`.
- **Behaviour changes**: none to the product. The CI `eval-regression-gate` now also fails on a drop in appeal completeness, grounding score, detector precision/recall or a rise in hallucination rate. `test_eval_regression.py`'s fixture gained the two new harnesses.

### 2026-11-19 — Wave 1 (branch `wave1/integration`, a3fffaa..04acb3b; not merged to `main`)
- **Added**: `apps/api/app/telemetry/` (metrics, tracing, span scrubbing, LLM metrics) and `GET /metrics` (hidden from OpenAPI; `METRICS_ENABLED`); `docker-compose.observability.yml` and `infrastructure/observability/**`; `packages/kadi/kadi/llm/` resilient client, observer, prompt registry, shadow runner; `apps/api/app/evaluation/regression.py` with the committed baseline and `scripts/check_eval_regression.py`; CI job `eval-regression-gate`; web `app/shell/`, `fonts.ts`, `manifest.webmanifest`; mobile `src/shell/`, `src/theme/fontFamily.ts`, `Skeleton`, `EmptyState`, `react-native-web` preview; ADR-023, ADR-024, `docs/operations/observability.md`.
- **Env vars (all optional)**: `METRICS_ENABLED`, `OTEL_ENABLED`, `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_SERVICE_NAME`, `OTEL_TRACES_SAMPLER_RATIO`, `GRAFANA_ADMIN_PASSWORD`; `GROQ_FALLBACK_MODEL`, `LLM_TIMEOUT_SECONDS`, `LLM_TOTAL_DEADLINE_SECONDS`, `LLM_MAX_ATTEMPTS`, `LLM_BACKOFF_BASE_SECONDS`, `LLM_BACKOFF_MAX_SECONDS`, `LLM_RETRY_AFTER_MAX_SECONDS`, `LLM_BREAKER_FAILURE_THRESHOLD`, `LLM_BREAKER_RECOVERY_SECONDS`, `LLM_CASE_TOKEN_BUDGET`, `LLM_CACHE_*`, `LLM_SHADOW_*` (the LLM ones are read from the process environment, not the API `.env`). See `docs/configuration/environment-variables.md`. New backend dependencies: `prometheus-client`, `opentelemetry-sdk`, `opentelemetry-exporter-otlp-proto-http`, FastAPI/httpx/SQLAlchemy OTel instrumentations (all PyPI).
- **Behaviour changes**: Groq calls now retry (default 3 attempts, 20 s overall deadline; `LLM_MAX_ATTEMPTS=1` restores the single attempt) and go through a per-model circuit breaker, with the existing offline fallbacks unchanged; a case's erasure now also purges the (default-off) LLM cache; the backend CI job no longer sets `GROQ_API_KEY` and tests forbid live network calls; the web header/footer moved into the root layout (per-page `Header.tsx`/`Footer.tsx` deleted), the demo banner is a fixed bottom strip, the mobile bundle budget is 2,600,000 B (was 2,900,000), and the mobile motion system uses React Native `Animated` (Reanimated and gesture-handler removed). Foundation spec §5.4 "Mobile: Reanimated 3" is marked superseded.
- **Known**: the unverified items listed in section 2.

### 2026-11-15 — WS0 Foundation (branch `ws0/foundation`, 7717ac3..HEAD)
- **Added**: root tooling and vendoring (`package.json`, `scripts/`, ADR-022); `packages/design-tokens` (`tokens.json` -> `apps/web/app/generated/tokens.css`, `apps/mobile/src/generated/tokens.ts`); `packages/api-client` (types generated from `docs/api/openapi.json`); `packages/i18n` (`Language`, `common` namespace of 25 keys); vendored dirs `apps/web/app/{generated,shared}` and `apps/mobile/src/{generated,shared}` (never hand-edit; `npm run generate`, `npm run check:generated`); web `app/motion/` and `(dev)/motion-lab` (404 in production); mobile `src/motion/`; self-hosted fonts; CI: a `foundation-checks` job (tooling tests, freshness check) plus performance budgets in `web-ci` (bundle ratchet, Lighthouse) and `mobile-ci` (bundle size) (`docs/development/performance-budgets.md`).
- **Deviations from the spec** (recorded in the plan and ADR-022): shared code is vendored instead of installed as packages; ADR-022 is the only ADR (telemetry and job-queue ADRs belong to WS1/WS3); the shared client is adopted for mobile transport and web `fetchDemoStatus` only; fonts were not dropped (all four are used). Rulings made along the way: generated API types come from the existing `docs/api/openapi.json`; the web 170 KB budget is a ratchet with a `KNOWN_VIOLATIONS` map because every route was already over it; the Lighthouse step in `web-ci` runs on Node 22 while `foundation-checks` stays on Node 20.
- **Behaviour changes**: mobile light-theme `textMuted` `#8C948E` -> `#6F7771`; mobile request timeout now reports status 0 instead of 408 (no consumer depended on 408); web `fetchDemoStatus` now rejects with an `ApiError` object and has a 30 s default timeout; `radii.xl` (20) added on mobile; Google Fonts removed (Fontsource / expo-google-fonts npm packages, no Google requests) and web font stacks lead with the `'<Family> Variable'` names with Devanagari fallbacks; the `common` i18n namespace was moved verbatim, no wording changed.
- **Final-review fixes**: `ci_guardrails.py` exempts the vendored TS packages (`TS_SOURCE_PACKAGES`: `design-tokens`, `api-client`, `i18n`) from the pyproject/setup.py rule (ADR-022); `ci.yml` sets `EXPO_NO_TELEMETRY` and `NEXT_TELEMETRY_DISABLED` at workflow level (network rule); `<SmoothScroll/>` removed from the root layout (it broke wheel scrolling inside nested scroll containers) and now mounts only in `/motion-lab`, with `allowNestedScroll: true`; web `/` initial JS is 254.24 KB gzip after the change.
- **Mobile motion**: `react-native-reanimated`, `react-native-gesture-handler`, `@shopify/flash-list`, `expo-haptics` added (SDK 52 pins). Gesture handler is installed but not imported (it added about 934 KB to the bundle).
- **Not verified**: the browser state of `fetchDemoStatus` when the API is down (`DemoBanner.tsx` swallows errors with `.catch(() => {})`, so no user-visible failure is expected); the workflow and the Lighthouse step on GitHub; Node 20 locally; mobile animations, haptics and fonts on a device. No screens use the mobile patterns yet (WS5).

### 2026-11-04 — Preliminary Project Report (docs only, uncommitted)
- **Added**: `docs/academic/reports/preliminary-project-report/` — 67-page PPR (`.docx` with Word-updated Contents/LoF/LoT, `.pdf`), `Repository_Audit_Summary.md`, and `source/` (chapter markup, SVG figure scripts, screenshots, DOCX builder, Word export script).
- **Re-verified for the report**: backend 1119 passed / 7 skipped (`.venv`), lint-imports 5/5, guardrails 8/8, web 153/153 + eslint 0, mobile 126/126; Scenario A run in the browser on SQLite demo mode.
- **Found, not fixed**: ADR-010 still says there is no automatic purge, but `app/case_retention.py` enforces a 90-day TTL sweep — ADR-010 needs an amendment. The global Python 3.11 has stale Starlette; use `.venv`.
- **Team must supply**: two roll numbers, HoD name, college logo, plagiarism report; confirm the base-paper DOI [15] and the guide-name spelling.

### 2026-10-19 — Engineering foundation pass (ADR-018…021, branch `arch/engineering-foundation`)
- **Added**: `apps/api/app/services/` (billnyay_audit, dawacheck_benchmarks, schemesetu_eligibility, daavisetu_claims, case_ingestion, case_purge, document_jobs); `app/schema.py`, `app/observability.py`; `apps/api/alembic.ini`, `migrations/` (0001_baseline, 0002_document_jobs); `KadiDocumentJob` model; `/health/live`, `/health/ready`; `.importlinter`; `scripts/export_openapi.py`, `docs/api/openapi.json`; `infrastructure/kubernetes/`; `.github/workflows/security.yml`; `apps/web/.dockerignore`; ADR-018…021 and the docs listed in §16.
- **Changed**: route modules re-export moved names; `app.background` no longer imports `app.main`; start-up schema step replaces `create_all`; production profile refuses insecure defaults; error logs use route templates and omit validation input; uploaded file names no longer logged; uvicorn access log off; FastAPI 0.148.0 / Starlette 1.9.0 / python-multipart 0.0.32 / alembic 1.14.0 (`apps/api/requirements.txt`), Next.js 16.4.2; deprecated `HTTP_422_UNPROCESSABLE_ENTITY` / `HTTP_413_REQUEST_ENTITY_TOO_LARGE` constants renamed; both Dockerfiles multi-stage; compose web bound to 127.0.0.1 and uses the `build` target; CI permissions reduced to `contents: read`, plus lint-imports, Alembic on PostgreSQL, kustomize render.
- **Fixed**: `scripts/evaluate_latency.py` (401 on every upload, reported PASS with 0 samples); a test that leaked a probe route into the app under FastAPI ≥ 0.13x; web image copying host `node_modules`.

### 2026-10-19 — Explanation trail (ADR-017, branch `claude/explain-trail-c37690`)
- **Added**: `packages/kadi/kadi/explanation.py`; `dawacheck/explain.py`; `billnyay/explain.py`; `explain_item` in `daavisetu/readiness.py`; `_explain_deadline` in `bimanyay/tracker.py`; `name_provenance_class` in `medicine_trust.py`; web `components/ExplainTrail.tsx`, `lib/explanation.ts`, `lib/explainStrings.ts`; mobile `components/ExplainToggle.tsx`, `services/explanation.ts`; ADR-017; tests in each package, `apps/api/tests/test_explanations_api.py`, `apps/web/tests/explanation.test.ts`, `apps/mobile/tests/explanation.test.ts`.
- **Changed (additive)**: `explanation` on BillNyay audit items, DawaCheck responses, readiness items, BimaNyay timeline events; `daavisetu_playbooks.case_evidence` carries `source_file`.
- **Honest gaps the trail exposes (not fixed)**: no CGHS procedure code and no NPPA serial in the bundled tables; no per-line OCR confidence; keyword evidence has no document name; BimaNyay counts from the entered date, in calendar days, and falls back to today on an unreadable date.

### 2026-10-19 — Read-aloud and simple language (web)
- **Added**: `app/lib/{speech,listenCopy,listenSummaries}.ts`, `app/hooks/useListen.ts`, `app/components/{ListenSummary,SimpleLanguageToggle}.tsx`, `tests/listen.test.ts`, ADR-016, `docs/development/accessibility-read-aloud.md`. Additive edits to `page.tsx` (toggle), `BimaNyayView`, `DawaCheckView`, `DaaviSetuView` and `PreauthReadinessPanel` (new optional `lang` prop).
- **Privacy**: only voices with `localService === true`; no cloud fallback; no speech recognition; spoken text is built from structured fields + static strings, never server free text.

### 2026-10-19 — Claim Pack
- **Added**: `apps/api/app/claim_pack.py`, `endpoints/claim_pack.py` (registered under `/kadi`), `tests/test_claim_pack.py`; `apps/web/app/lib/claimPack.ts`, `components/ClaimPackPanel.tsx` (mounted in `page.tsx` after the case timeline), `tests/claim_pack.test.ts`; ADR-015; API overview row; CHANGELOG.

### 2026-10-19 — Phase-4 evaluation harnesses (branch `claude/evaluation-harnesses-5d0704`)
- **Added**: `apps/api/app/evaluation/` (metrics, bma, pea, anomaly, crma, ocr_wer, dawacheck_mapping, datasets, runner); `data/evaluation/*.jsonl` (6 synthetic datasets); `scripts/evaluate_phase4.py`; `apps/api/tests/test_evaluation_harness.py`; `docs/evaluation/phase4-harnesses.md`.
- **Changed (no behaviour change)**: `apps/api/app/api/v1/endpoints/billnyay.py` — extracted `_match_cghs_key` and `audit_billing_lines`.
- **Measured (synthetic)**: BMA 0.705 accuracy; PEA procedure F1 0.942; anomaly line F1 0.810 (all 6 FNs are abstentions); CRMA 0.560; DawaCheck mapping accuracy 0.865; OCR utility corpus WER 0.381 / CER 0.089 on simulated errors. Found: `ppe`⊂"appendectomy" and `icu`⊂"particular" substring mis-maps; BimaNyay decides from category only; DawaCheck maps combination products to a single drug.
- **Gold-label correction disclosed**: PEA-009 (`Dolo 650: 33` is a real medicine line) fixed after the first run; no other label changed.

### 2026-10-15 — Independent-task pass (uncommitted on `viraj-dev` at time of writing)
- **Added**: `apps/web/app/lib/packageCrypto.ts` + `tests/package_crypto.test.ts` (8) and the opt-in protect/unlock controls in `DaaviSetuView.tsx`; `apps/mobile/src/services/slaReminders.ts` + tests (8); `docker-compose.demo.yml`; ADR-013, ADR-014; `docs/development/deployment.md`, `mobile-sla-reminders.md`; PDF footer in `billnyay/tools/pdf_compiler.py` + test; Scenario E in the smoke script; `DOCUMENT_SIGNING_SECRET` documented.
- **Verified**: backend baseline 1012 passed / 6 skipped before the changes; web 101 tests, lint 0, `tsc` clean; mobile 123 tests, `tsc` clean; smoke 58/58; browser: protected download gave `.pdf.arenc` (no plaintext), unlock gave `%PDF-`.
- **Reviews posted** on PRs #150 and #145 (both red; no code changed there).

### 2026-09-30 — Demo Scenario E: diabetes admission readiness (committed on `viraj-dev`)
- **Added**: `demo/documents/E_diabetes_admission_note.txt` (synthetic, labelled); `DEMO_PLAYBOOK_DIABETES` seeded beside the cholecystectomy playbook (seed returns `diabetes_playbook_id`); `SCENARIOS["E"]`; `POST /clinical-demo/scenarios/{A-E}`; test `test_scenario_e_diabetes_admission_readiness_with_one_missing_document`; `demo/scenarios/E_diabetes_admission_readiness.md`.
- **Web**: `SCENARIO_TAB` maps E → DaaviSetu (`tsc` caught the missing key); `DemoScenario["id"]` and `DemoCredentials.diabetes_playbook_id`; Demo controls show the Scenario E playbook ID.
- **Docs**: CHANGELOG, JUDGE_DEMO §5a, demo README/fixtures, API overview, environment variables, clinical-review §13, testing, README.
- **Audit findings recorded here (2026-09-30, read-only audit before the change):** readiness is the only real document → evidence → rule → action engine; SchemeSetu is honest but shallow (PMJAY always "ambiguous", MJPJAY checks a typed state; `medical_need` decides nothing; the web view calls the body-only `/eligibility` route, not the case route); DawaCheck's curated list has 7 formulations, one diabetes drug; baseline readiness keywords are surgical-admission phrases, whole-word, over the first 1,000 characters only; rule-based extraction leaves a "Proposed procedure:" label prefix on procedure names (cosmetic).

### 2026-09-27 — Release-candidate pass (committed on `viraj-dev`: b0cd0eb pricing, 7c7a8ee demo kit, b3d90c9 FK fix, 8e68df3 UI honesty, 576abd1 docs)
- **Correctness (P0)**: DawaCheck compared strip/pack totals with per-tablet ceilings (+1,335% for "Dolo 650: 33"); BillNyay compared per-day/visit/bottle CGHS rates with whole line totals ("Room Rent 3 days" +200% in Scenario A). Both now convert only from stated counts or refuse with a reason (ADR-012). Kadi grounds each medicine to its source line so LLM-normalised names keep "Strip of 15".
- **Postgres (P0, found by runtime validation)**: DaaviSetu doctor-confirmation request → 500 (FK violation; fact rows flushed before their review). Fixed in `clinical/service.py`; `PRAGMA foreign_keys=ON` in the test engine + guard test.
- **Demo kit**: status/reset/scenario routes, DEMO MODE banner, "What is simulated?", Demo controls with one-time persona credentials; Scenario A now loads bill + discharge summary into one case; `APP_ENV=production` refuses demo mode; Dockerfile ships `demo/documents`.
- **Observability**: case timeline (`/kadi/cases/{id}/timeline`) from persisted records; web "Add another document to this case".
- **Honesty/UX**: removed invented example figures; PROD/v1.0/DPDP-compliant/"nothing stored"/"mandated cap"/Supreme Court claims corrected; remaining raw enums/IDs humanised; `.txt` accepted by the web picker; mobile samples declare their basis; dead mock flag removed.
- **Security/privacy**: `*.db` / `test_temp.db` git-ignored; prescription dataset provenance documented (synthetic, public); demo status discloses nothing outside demo mode.
- **Docs**: README (judge-facing), `docs/JUDGE_DEMO.md`, ADR-012, env/API/clinical-review/troubleshooting/testing/demo docs, CHANGELOG.

### 2026-09-27 — Demo-hardening implementation pass (committed on `viraj-dev`)
- **OCR trust (P0)**: readings linking to no medicine, to 2+ medicines, or beyond the cap were dropped and the medicine benchmarked as `AI_DERIVED`; LLM-normalised names lost the uncertainty. Now `plan_ocr_uncertainty` holds such medicines back (`meta.ocr_uncertainty`: `AMBIGUOUS`/`POSSIBLE_MATCH`/`OVER_CAP`/`UNGROUNDED`) and one gate (`kadi/clinical_review/medicine_trust.py`) decides benchmarkability for DawaCheck and evidence packets. Marker-only / no-drug readings refused ("Tab. 40"). Whole-line agreed readings that are exactly the entry are now placed. Escalations are overridden only by a later whole-entry reading.
- **Entity resolution (P1, found while testing)**: "Pan-D" auto-merged into "Pan 40"; medicines now conflict on a one-sided variant letter (evaluation: 0 false merges, identical recall).
- **Plausibility (P1)**: one matching + one conflicting intervention returned PLAUSIBLE → now CLINICAL_REVIEW_RECOMMENDED with `conflicting_items`; more admin lines excluded; unassessed diagnoses stated as not compatible.
- **Safety (P1)**: single-member retirement → four-eyes (request + independent confirm, via audit trail); evaluation failure → `status: UNAVAILABLE` (SAVEPOINT) and "Safety check unavailable" on web/mobile.
- **Mobile (P1)**: first-render race, post-202 audit, stale overwrites, no timeout, DaaviSetu unreachable for a scanned bill — fixed via `services/caseProcessing.ts`, `hooks/useCaseProcessing.ts`, `services/activeCase.ts`. Backend SSE sends `idle` when nothing is in flight.
- **Web (P2)**: module views gated on processing completion; stalled stream → Refresh status; DawaCheck case-medicine trust panel; NOT_APPLIED shown honestly; readable labels; distinct provenance/verification badges; reviewer workspace context + finalization checklist; "Judge-Approved" → "Passed automated quality check"; "Audit Completed" → "Extraction complete".
- **Demo kit**: `demo/` (README, Scenarios A–D, synthetic documents, fixtures list); Scenario C uses a demo-mode-only OCR replay (`app/clinical/demo_ocr.py`) keyed by the committed PNG's SHA-256. Demo prices are per unit (a pack price produced a false "+1356%" in browser verification).
- Docs: `clinical-review.md` §7/§9/§10/§12/§13, ADR-011 amendment, `docs/api/overview.md`, `docs/development/troubleshooting.md`, `apps/mobile/README.md`, CHANGELOG.

### 2026-09-27 — Second forensic audit of `f99945e` (committed in `f793b6a`)
- **OCR cap starvation (P1)**: the 10-task cap was applied before linking, so >10 uncertain letterhead segments hid every medicine line; now `select_uncertain_segments` is uncapped and `create_tasks_from_ocr` caps linked tasks.
- **Unapplied human reading (P1)**: a resolved reading that could not be placed left the entity untouched and the task RESOLVED, so DawaCheck benchmarked the uncertain OCR name as `AI_DERIVED`. Now recorded as `human_transcription.status = NOT_APPLIED`; DawaCheck does not benchmark it; evidence packets mark it unsettled; a later partial reading cannot clear it (only a whole-entry flag can). A leading "Tab."/"Cap." no longer blocks placement.
- **Whole-line readings (P1)**: an uncertain line such as "Tab Augmntn 625mg 1-0-1" did not link to entity "Augmntn" (strength stored separately) and was dropped; linking is now whole-token in both directions, still exactly-one.
- **Safety re-versioning (P1)**: full-text scan results are keyed by rule id; a new version (new id) silently dropped red flags found beyond the excerpt. They now carry forward to the ACTIVE version of the same `rule_key` for terms it still lists (`kadi.clinical_review.safety.carried_forward_terms`).
- **Plausibility coverage (P2)**: `FULL` was reported while a diagnosis was outside the reference; such diagnoses are now `not_assessed_items` (PARTIAL).
- **Reviewer case id (P2)**: reviewer-facing review responses no longer include `case_id` (`serializers.reviewer_review_summary`).
- Verified correct as claimed: PDF re-render/re-sign on finalize/withdraw/supersede/cancel (atomic with the status change; a failed render rolls back), patient-only notice, admin-line exclusion, directory/demo lockout, approval rounds, web failure banner.

### 2026-09-26 — ADR-011 audit fixes (top issues)
- **OCR tasks**: created only when an uncertain reading links (whole tokens) to exactly one extracted medicine; "Rx"/"Tab."/short tokens, prescriber/identity lines and non-clinical fields are skipped; context keeps only medication-looking neighbour lines; resolutions substitute only the uncertain token; partial-field flags refused; cap 10/document.
- **Stale signed PDF**: `app/clinical/events.py` listener — finalize/withdraw/supersede/cancel re-renders and re-signs the stored BillNyay appeal PDF annex (older downloads then fail verify).
- **Insurer-facing notice**: PDF annex only when a statement exists; `clinical_statement_notice` is patient-facing only (BillNyay and BimaNyay).
- **Plausibility**: administrative bill lines excluded; PLAUSIBLE lists `not_assessed_items` (`coverage: PARTIAL`).
- **Coverage**: upload-time full-text safety scan (`kadi_safety_scan_results`, rule id/version/terms only, purged with case); readiness discloses `evidence_scope_note`.
- **Directory**: only EXTERNALLY_VERIFIED (or demo in demo mode) reviewers listed; assign-by-ID in web/mobile; demo reviewers locked out when demo mode is off.
- **Safety rules**: approvals bound to a submission round; unchanged resubmission after rejection starts fresh.
- **UI**: explicit safety-check failure state (web/mobile). **Mobile**: DaaviSetu scans return to DaaviSetu (`returnTo`); DaaviSetu/DawaCheck/BimaNyay wait for processing (SSE) before reading the case.
- Tests after: backend 853 passed / 6 skipped; web 78 (lint 0); mobile 92 (type-check 0). Web changes browser-verified; mobile not run on a device.

### 2026-09-23 — Human clinical review & safety governance (ADR-011)
- **Shared layer**: `packages/kadi/kadi/clinical_review/` (types/provenance, statement lifecycle, evidence packets, verification adapter, safety rules, transcription consensus, verbatim annex); `apps/api/app/clinical/` (credentials, sanitized audit, services, purge, demo seed); endpoints `clinical_review.py`, `clinical_safety.py`, `clinical_transcription.py`, `clinical_demo.py` under `/api/v1/kadi`.
- **Tables** (new only): `kadi_clinical_reviewers`, `kadi_clinical_reviews`, `kadi_clinical_statements`, `kadi_clinical_fact_confirmations`, `kadi_clinical_audit_events`, `kadi_safety_rules`, `kadi_safety_rule_approvals`, `kadi_transcription_tasks`, `kadi_transcription_assignments`, `kadi_transcription_submissions`, `daavisetu_institutions`, `daavisetu_playbooks`.
- **Modules**: BillNyay `GET .../clinical-plausibility` and appeal annex (response + PDF); BimaNyay `clinical_review` trigger on `/analyze` and `GET .../clinical-statements`; DaaviSetu institutions, playbooks, `POST .../readiness`, clinical-fact confirmation, readiness in the claim ZIP; DawaCheck never benchmarks an unresolved reading, adds `name_provenance`.
- **Anti-fabrication fixes found during inspection**: Barrister prompt now forbids implying any clinician's opinion; offline appeal template (en/hi/mr) no longer states that "the treating physician's records evidence the necessity" — hi/mr rewording needs native-speaker QA.
- **Kadi OCR**: `parse_document` returns `ocr_segments` (EasyOCR confidence, images only); upload pipeline creates transcription tasks for low-confidence segments (redacted text + bbox only — no image).
- **Config**: `CLINICAL_GOVERNANCE_ADMIN_KEY` (empty = disabled), `CLINICAL_DEMO_MODE`, `OCR_LOW_CONFIDENCE_THRESHOLD`, `SAFETY_RULE_REQUIRED_APPROVALS` — in `config.py`, `.env.example`, `docker-compose.yml`, env docs; CORS allows the new headers.
- **Web**: `app/lib/clinical.ts`, `app/components/clinical/*`, `/clinical-review` workspace; module views integrated; home page safety banner. **Mobile**: `ClinicalReviewCard`, `ClinicalWorkflowCards` (safety, readiness, transcription); BimaNyay/DawaCheck screens now read the route `caseId`.
- Builds on the uncommitted BillNyay-appeal/DaaviSetu-package client wiring (#20) that was already in the working tree.

### 2026-09-13
- **SchemeSetu income criteria replaced with cited official criteria** (`packages/schemesetu/schemesetu/thresholds.py`):
  - The PMJAY ₹2,50,000 and MJPJAY ₹1,50,000 limits (`UNVERIFIED_PROJECT_HEURISTIC`) were removed. Official sources define no single income ceiling: AB PM-JAY uses SECC-2011 deprivation/occupational criteria, state-verified databases, ASHA/AWW/AWH families and all persons aged 70+ irrespective of income (PIB releases 2116209, 28 Mar 2025, and 2053883, 11 Sep 2024); MJPJAY covers all families in Maharashtra under the GR dated 28 July 2023, integrated scheme from 1 July 2024 (Government of Maharashtra district portals; the GR text and jeevandayee.gov.in could not be retrieved).
  - Income is now non-determinative everywhere (`agent.py`, `reasoning_agent.py`, `triggers.py` #92, `trend_estimator.py`, `transition_adviser.py`, `apps/api/app/auto_triggers.py`). PMJAY is always `ambiguous` with verification steps; MJPJAY follows state of residence; results carry `criteria_provenance` and `sources`; `confidence_score` removed.
  - The #92 trigger fires when a scheme newly applies (first profile or move into Maharashtra) and returns `NO_CHANGE` otherwise; income changes alone never fire.
  - Web `SchemeSetuView` and mobile `SchemeSetuScreen` render `ambiguous` as "Verification needed" (not "Not Eligible") and show sources. New hi/mr strings need native-speaker QA.

### 2026-09-09
- **Documentation Directory Restructuring & Modernization**:
  - Restructured `docs/` into distinct engineering, planning, and academic directories (`architecture/`, `api/`, `configuration/`, `development/`, `planning/`, `academic/`).
  - Pruned obsolete, duplicate, and unrelated assets (`IndiaAI_Student_User_Manual.docx.pdf`, empty `docs/final/`, legacy duplicate PDFs and outdated decks from `v1/` and `v2/`).
  - Relocated and consolidated academic deliverables, presentations, viva defense notes, and research papers under `docs/academic/` with a comprehensive index.
  - Organized sprint playbooks, team division strategy, and futuristic roadmap under `docs/planning/`.
  - Moved BimaNyay and Mobile architecture specification to `docs/architecture/bimanyay-and-mobile.md` and diagrams to `docs/architecture/diagrams/`.
  - Updated developer guides (`setup.md`, `testing.md`) to include `bimanyay` and `apps/mobile` testing (42 tests passing across backend and mobile).
- **Repository Documentation & Agent Readiness Overhaul**:
  - Authored comprehensive root `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `CHANGELOG.md`, `LICENSE`, and `.gitattributes`.
  - Created `.github` templates (Bug Report, Feature Request, PR Template, CODEOWNERS, `.github/AGENTS.md`).
  - Structured `/docs` hierarchy into `architecture/`, `development/`, `configuration/`, `api/`, and `decisions/` (ADR-001 through ADR-005).
  - Modernized READMEs across `apps/api`, `apps/web`, `packages/kadi`, `billnyay`, `daavisetu`, `schemesetu`, `dawacheck`, and `data`.
- **BimaNyay & Mobile Architecture Locked**:
  - Codified the IRDAI 3-tier escalation ladder (GRO 15d -> Bima Bharosa 15d -> Insurance Ombudsman Form VI up to ₹50L).
  - Formulated the Zero-Overlap Boundary Matrix separating DaaviSetu (pre-claim) and BimaNyay (post-denial).
  - Designed the fully functional 5-module mobile client architecture (`apps/mobile`).
  - Updated task backlog with discrete GitHub issues for BimaNyay and Mobile App.
- **BimaNyay Insurance Denial Engine Implemented**:
  - Built `packages/bimanyay` with `clause_auditor.py` (5-Year Moratorium, unapproved exclusions, room rent capping, delayed intimation audit).
  - Built `drafter.py` generating Level 1 GRO appeal, Level 2 Bima Bharosa (2,000-char compliant text), and Level 3 Ombudsman Form VI statement of facts.
  - Built `tracker.py` computing statutory SLA timeline milestones (15d GRO, 15d Bima Bharosa, 365d Ombudsman).
  - Wired ORM models (`bimanyay_cases`, `bimanyay_grievances`, `bimanyay_timeline_events`) into `apps/api/app/models.py`.
  - Registered `/api/v1/bimanyay` endpoints in `apps/api/app/api/v1/endpoints/bimanyay.py` and `api.py`.
- **Mobile-First Trilingual Web Dashboard Overhauled**:
  - Overhauled `apps/web` with responsive design tokens in `globals.css` (320px–1280px+, WCAG 2.1 AA contrast, touch targets >= 44px).
  - Implemented trilingual UI dictionary in `translations.ts` supporting English, Hindi (हिंदी), and Marathi (मराठी).
- **Verification Audit P1 Fixes, Touch-Target Hardening & OCR Rigor**:
  - Hardened mobile touch targets in `apps/web/app/globals.css`: added `min-width: var(--min-touch-target)` (44px x 44px) to `.lang-btn` and `.tab-btn`, `min-height: var(--min-touch-target)` to `.brand-logo`, and introduced `.consent-wrapper` for full 44px checkbox tap area meeting WCAG 2.1 SC 2.5.5 / WCAG 2.2 SC 2.5.8.
  - Eliminated all Pydantic deprecation warnings: converted `apps/api/app/config.py` to `SettingsConfigDict` and confirmed zero schema warnings.
  - Hardened OCR test suite in `packages/kadi/kadi/ocr/tests/test_ocr.py` with 6 exhaustive unit tests asserting exact item names, float prices, rupee symbol formatting, multi-page PDFs, noise filtering, and summary exclusions.
  - Fixed summary filtering bug in `packages/kadi/kadi/ocr/ocr_parser.py` (preventing `Total Bill` from parsing as a billable hospital line item while preserving clinical procedure names like `Total Knee Replacement`).
  - Added root `pytest.ini` resolving `apps/api` pythonpath (resolving Technical Debt #1) and setting `asyncio_default_fixture_loop_scope = "function"` (resolving Known Issue #2).
  - Clean unified test execution: `pytest` runs all 29 tests (21 package + 8 API) with 0 warnings in 2.45s.
- **Verification Audit P2 Improvements, Theme Switcher & Trilingual BimaNyay Polish**:
  - **Accessible Light/Dark Theme Switcher**:
    - Implemented WCAG 2.1 AA compliant `[data-theme="light"]` token overrides in `apps/web/app/globals.css` covering surface, borders, high-contrast text, brand accents, and elevated cards.
    - Added dedicated theme switcher button (`.theme-toggle-btn`) in `apps/web/app/components/Header.tsx` meeting the minimum 44px x 44px touch target (`--min-touch-target: 44px`) with accessible `aria-label` and `title`.
    - Wired state management in `apps/web/app/page.tsx` with lazy initialization checking `localStorage` and `prefers-color-scheme`, synchronizing cleanly to `document.documentElement` without hydration flicker or React 19 linter warnings.
  - **Vetted Hindi & Marathi Statutory Legal Drafter in BimaNyay**:
    - Enhanced `packages/bimanyay/bimanyay/drafter.py` to produce authentic Indian statutory copy across all 3 escalation tiers in English, Hindi (`hi`), and Marathi (`mr`):
      - *Level 1 (GRO Appeal)*: विधिक सांविधिक अपील / वैधानिक अपील citing IRDAI Master Circular (May 29, 2024) Clause 16 (5-Year Moratorium rule) and mandatory 3-member Claims Review Committee (CRC) approval.
      - *Level 2 (Bima Bharosa IGMS)*: Structured regulatory grievance narrative bounded strictly within the 2,000-character portal limit.
      - *Level 3 (Insurance Ombudsman Form VI)*: Formal Statement of Facts (हकीकतीचे निवेदन / तथ्यों का विवरण) under Rule 14(1)(b) of Insurance Ombudsman Rules, 2017.
    - Extended `analyze_insurance_denial(input_data, language: str = "en")` in `packages/bimanyay/bimanyay/__init__.py` and API endpoint `POST /api/v1/bimanyay/analyze` to support `language` query parameter.
    - Wired `apps/web/app/components/modules/BimaNyayView.tsx` to dynamically request and render vetted legal documents according to the active language (`currentLang`).
  - **Comprehensive Test Suite & CI Validation**:
    - Added unit tests `test_drafter_hindi_output` and `test_drafter_marathi_output` in `packages/bimanyay/tests/test_bimanyay.py` (7/7 tests passing).
    - Added integration test `test_bimanyay_analyze_multilingual` in `apps/api/tests/test_api.py` (9/9 tests passing).
    - Unified test execution: **32/32 tests passing with 0 warnings in 2.49s**.
    - Frontend verification: `npm run lint` (0 errors, 0 warnings) and `npm run build` (compiled in 865ms, 100% static routes).
  - **GitHub Issue Tracking**:
    - Updated issues #122, #123, #126, and #127 with verification test logs and implementation details.

- **Mobile App Foundation (`apps/mobile`) Scaffolded & Foundation Gaps Closed**:
  - Scaffolded cross-platform mobile client with **Expo SDK 52**, **React Native 0.76 (New Architecture enabled)**, and strict **TypeScript** (`tsconfig.json` with `@/*` aliases).
  - Built **Design System** in `src/theme/` mirroring web app tokens: dark base (`#0a0e17`), light base (`#f8fafc`), brand cyan (`#06b6d4`), fluid typography, and strictly enforced 44px touch targets (`--min-touch-target: 44px` / WCAG 2.1 SC 2.5.5).
  - Implemented **Trilingual Dictionary** in `src/translations/` supporting English, Hindi (`हिंदी`), and Marathi (`मराठी`).
  - Built **React Navigation Foundation** in `src/navigation/` with `BottomTabNavigator` (Home, BillNyay, DaaviSetu, BimaNyay, SchemeSetu, DawaCheck) and `RootNavigator` with modal camera presentation.
  - Implemented **Shared API Gateway Client** in `src/api/` with timeouts, normalized error payloads, and strongly typed routes mapped to all 5 domain endpoints and Kadi context layer.
  - Built **Real `expo-camera` Hardware Capture** in `src/screens/CameraScanScreen.tsx` with native `CameraView`, `useCameraPermissions()` reactive permission card, flash toggle, high-resolution `takePictureAsync({ quality: 0.85 })`, and graceful simulator/headless fallback.
  - Implemented **Kadi Case Creation & Multipart Ingestion Pipeline** in `src/services/scanner.ts` and `src/api/endpoints.ts`: `processScanAndUpload()` creates a case via `api.kadi.createCase({ consent_opt_in: true })` and posts multipart document data to `/api/v1/kadi/cases/{caseId}/upload`.
  - Enforced strict **BYOD Zero-Retention Invariant**: raw documents exist only in transient memory during extraction and are immediately expunged; persistent offline storage explicitly rejects raw medical records.
  - Implemented **Offline-First Architecture Hooks** in `src/hooks/`: `useNetworkStatus`, `useOfflineStorage` (with secure storage and BYOD guard), and `OfflineBanner`.
  - Scaffolded **Accessible UI Primitives** in `src/components/`: `Header` (with BYOD badge, language and theme toggles), `Button` (>= 44px), `Card`, `Badge`, and `OfflineBanner`.
  - Built **Foundational Screen Shells** in `src/screens/`: `HomeScreen`, `BillNyayScreen`, `DaaviSetuScreen`, `BimaNyayScreen`, `SchemeSetuScreen`, and `DawaCheckScreen`.
  - Authored **Automated Mobile Test Suite** in `tests/`: 10 tests across 4 suites covering BYOD invariant guard, Kadi upload routing contracts, consent opt-in, multilingual BimaNyay API mapping, scanner payload validation, and trilingual dictionary integrity (`npm test` via native `tsx --test`).
  - Authored comprehensive developer documentation in `apps/mobile/README.md`.
  - Created GitHub Issue [#134](https://github.com/Viraj281105/Arogyarakshak/issues/134) and documented verification results and gap closures in comment [#5599098873](https://github.com/Viraj281105/Arogyarakshak/issues/134#issuecomment-5599098873).
  - Validated with `npm run type-check` (`tsc --noEmit` passing with 0 errors) and `npm test` (10/10 passed).

- **Product Phase 1: Full-Stack Web & Mobile Module API Integration Complete**:
  - **Universal Web Module Wiring (`apps/web`)**:
    - Created unified `useApi` hook in `apps/web/app/hooks/useApi.ts` providing standardized async lifecycle handling (loading, error, data states, AbortController timeout).
    - Updated `page.tsx` to pass active `caseId` across all module views.
    - Replaced all static/client-side string templates in module views with live backend endpoints:
      - `BillNyayView.tsx`: Calls `POST /api/v1/billnyay/cases/{caseId}/audit`, rendering live CGHS benchmark deviations, room rent capping, unbundled charges, and audit item breakdown.
      - `DawaCheckView.tsx`: Calls `POST /api/v1/dawacheck/benchmark`, verifying brand MRP against NPPA Schedule-I ceiling rates and surfacing PMBJP Jan Aushadhi generic equivalents.
      - `SchemeSetuView.tsx`: Calls `POST /api/v1/schemesetu/eligibility`, sending income, state, category, and medical procedure to retrieve PMJAY/MJPJAY eligibility scores and step-by-step claim guides.
      - `BimaNyayView.tsx`: Calls `POST /api/v1/bimanyay/analyze` (with language parameter) and `POST /api/v1/bimanyay/timeline`, displaying regulatory violations, reversal probability, multi-tier appeal drafts (GRO, Bima Bharosa, Ombudsman), and statutory SLA tracking.
      - `DaaviSetuView.tsx`: Calls `POST /api/v1/daavisetu/cases/{caseId}/claim`, retrieving auto-populated cashless pre-authorization claim packages.
    - Verified `apps/web`: `npm run lint` (0 errors, 0 warnings) and `npm run build` (Next.js 16 production build succeeded).
  - **Universal Mobile Module Wiring (`apps/mobile`)**:
    - Aligned mobile API request/response types in `src/api/types.ts` and route bindings in `src/api/endpoints.ts` with FastAPI schemas.
    - Implemented full API integration across all 5 mobile module screens:
      - `BillNyayScreen.tsx`: Kadi case creation, document upload, and `api.billnyay.audit` execution with live charged vs CGHS benchmark stats.
      - `BimaNyayScreen.tsx`: Policy repudiation intake form, `api.bimanyay.analyze` with trilingual support, 3-tier appeal tabs, native `Share.share` draft export, and SLA timeline.
      - `DaaviSetuScreen.tsx`: Pre-auth form generation via `api.daavisetu.submitClaim` with live claim ID and field breakdown.
      - `SchemeSetuScreen.tsx`: Demographics & procedure intake form, `api.schemesetu.checkEligibility` evaluation, match confidence badges, and claim guide steps.
      - `DawaCheckScreen.tsx`: NPPA ceiling rate audit form via `api.dawacheck.benchmark`, quick sample pill selectors, generic substitute locator, and camera scan integration.
    - Replaced external clipboard dependency with native `Share.share` in `BimaNyayScreen.tsx` (zero additional native dependencies required).
    - Verified `apps/mobile`: `npm run type-check` (`tsc --noEmit` passed with 0 errors) and `npm test` (10/10 tests passed).

- **CI/CD Pipeline Production Hardening (`.github/workflows/ci.yml` & `scripts/ci_guardrails.py`)**:
  - Replaced basic 56-line test script with an enterprise multi-stage CI/CD pipeline featuring **6 parallel, specialized stages**:
    1. **Architectural Invariants & Security Guard** (`governance-and-invariants`): Standalone Python scanner (`scripts/ci_guardrails.py`) validating BYOD zero-retention (zero persistent document directories), model grounding (prohibiting deprecated Groq models `llama3-70b` and `llama-3.3-70b-versatile`), lowercase monorepo package hygiene, database table prefix conventions (`kadi_*`, `billnyay_*`, etc.), and accidental API key leak prevention.
    2. **Backend Integration & Domain Matrix** (`backend-ci`): PostgreSQL 16 + `pgvector` service container with health checks, pip caching, install of all 6 local packages (`kadi`, `billnyay`, `daavisetu`, `bimanyay`, `schemesetu`, `dawacheck`), Ruff static analysis, full pytest execution with term/XML coverage reporting, and coverage artifact upload.
    3. **Web Client Production Gate** (`web-ci`): Node.js 20 with npm caching, Next.js build cache restoration, ESLint check (`npm run lint`), and Next.js 16 production build verification (`npm run build`).
    4. **Mobile Client Production Gate** (`mobile-ci`): Node.js 20 with npm caching, TypeScript type-check (`npm run type-check`), and complete test suite execution (`npm test`).
    5. **Docker Infrastructure Verification** (`docker-verification`): Docker Compose configuration validation (`docker compose config --quiet`), Buildx layer caching via GitHub Actions cache (`type=gha`), and dry-run container builds for `apps/api/Dockerfile` (fixed missing `bimanyay` package) and `apps/web/Dockerfile`.
    6. **Unified Branch Protection Gate** (`ci-gate`): Aggregates all upstream job results into a rich markdown GitHub Step Summary table and outputs a single green checkmark for GitHub branch protection rule enforcement.
  - Configured concurrency cancellation (`cancel-in-progress: true`) to automatically kill obsolete runs on branch updates and prevent compute exhaustion.

---

- **Product Phase 1: Independent Audit Fixes Completed**:
  - **P0: Mobile Camera → Kadi → Module Flow & Real Entity Extraction**:
    - Fixed `CameraScanScreen.tsx` to automatically route back to destination modules (`BillNyay`, `BimaNyay`, `DawaCheck`) passing `{ caseId, scanCompleted: true }`.
    - Updated `BottomTabParamList` to accept route parameters.
    - Eliminated all dummy `data:text/plain;base64,` base64 uploads from `BillNyayScreen.tsx` and `DaaviSetuScreen.tsx`.
    - Connected Kadi background document ingestion (`apps/api/app/api/v1/endpoints/kadi.py`) to real `extract_entities_from_text` (Groq API or regex/heuristic fallback), persisting clinical entities (`hospital`, `patient`, `diagnosis`, `procedure`, `medicine`) in addition to billing line items.
    - Updated `packages/kadi/kadi/ocr/ocr_parser.py` with UTF-8/plain-text decoding fallback prior to PyMuPDF to gracefully handle text document uploads without crashes.
  - **P1: Configured Groq Inference & Trilingual Form Localization**:
    - Replaced hardcoded Groq fallback in `apps/api/app/api/v1/endpoints/billnyay.py` with real `GroqClient` instantiated using `settings.groq_model` and `settings.groq_api_key`.
    - Expanded `apps/mobile/src/translations/strings.ts` with comprehensive form labels, placeholders, buttons, statutory badges, and audit results across English, Hindi, and Marathi.
    - Localized all mobile screens (`BillNyayScreen`, `DaaviSetuScreen`, `BimaNyayScreen`, `SchemeSetuScreen`, `DawaCheckScreen`).
  - **P1: Mobile SSE Streaming & Real-Time Feedback**:
    - Created `useSSEStream` hook in `apps/mobile/src/hooks/useSSEStream.ts` supporting standard EventSource and fetch-based streaming from `/api/v1/kadi/cases/{caseId}/stream`.
    - Implemented `AgentStreamVisualizer` component in `apps/mobile/src/components/AgentStreamVisualizer.tsx` displaying live multi-agent stage indicators, progress percentage, and log messages.
  - **P1: Meaningful Web UI & Mobile User-Flow Tests**:
    - Created web test suite in `apps/web/tests/` (`translations.test.ts`, `useApi.test.ts`, `contracts.test.ts`) running via `npm test` with 9 passing tests.
    - Created mobile test suite in `apps/mobile/tests/screen_and_flow.test.ts` verifying camera scan routing contracts, screen params, trilingual dictionary parity, SSE stream parsing, and offline queue serialization with 15 passing tests.
  - **P2: DawaCheck 404s, CGHS 2024 Rates, DaaviSetu PDF & Offline Queue**:
    - Added NPPA Schedule-I ceiling rates for all 4 mobile sample medicines (`Dolo 650mg`, `Augmentin 625 Duo`, `Metformin 500mg SR`, `Meropenem 1g`) plus fuzzy alias matching in `packages/dawacheck/dawacheck/checker.py`.
    - Created comprehensive CGHS 2024 rate schedule in `packages/billnyay/billnyay/data/cghs_rates.json` and dynamically loaded in `billnyay.py`.
    - Implemented real IRDAI Standard Pre-Authorization Form (Annexure-B) PDF generation in `packages/daavisetu/daavisetu/generator.py` via ReportLab and exposed `GET /api/v1/daavisetu/cases/{case_id}/claim/pdf` with web and mobile download buttons.
    - Implemented `useOfflineQueue` hook in `apps/mobile/src/hooks/useOfflineQueue.ts` leveraging secure storage with automatic queue draining on network reconnect, strictly adhering to BYOD zero-retention.

---

## 18. Agent Handoff Notes

### Latest handoff (2026-12-04, table bills and ports)
- Ports: ADR-034. Rows are rebuilt in `kadi/layout.py`; its two-space column gap is what the redaction labels
  rely on. Run `scripts/evaluate_synthetic_docs.py` and `npm --prefix tests/e2e test` after parser changes; the
  Python suite's evaluation gate caught a regression the Kadi tests did not.
- `apps/api` telemetry import test fails when pytest runs from the repository root and passes from `apps/api`.

### Latest handoff (2026-12-04, full local stack)
- Use `scripts/stack.ps1`. It reuses the `arogyarakshak_pgdata` volume, which was created by the old
  `create_all` start-up and was stamped at `0001_baseline` and upgraded on first start (`alembic check` clean).

### Latest handoff (2026-11-25, denial outcomes, issue 185)
- **State**: uncommitted on `phase/stabilization`, on top of the stabilization and reference-price changes. Read ADR-033.
- **Rules for the next agent**: add a provision to `bimanyay/catalogue.py` only after reading it at the source, and
  record it in the ADR; unknown (`null`) never satisfies a ground; drafts allege nothing without a ground. The CRMA
  gold labels were deliberately left unchanged: do not edit them to raise the score.
- **Open**: practitioner review (needs a person), the tracker's unverified day counts, hi/mr review.

### Latest handoff (2026-11-25, product evolution)
- **State**: merged to `main` by PR #180. Follow-up dependency triage is on `security/dependency-triage`. Commit, push, pull request and merge each need an explicit request. Record: `docs/transformation/IMPLEMENTATION_STATUS.md` section 6.
- **Rules for the next agent**: every new API route is protected by default; add to `PUBLIC_API_PATHS` only for pre-session routes. New web strings go through `tr()` with `hi` and `mr` entries. Never describe Hindi or Marathi as reviewed, or the screen reader as tested. No status may claim something was submitted or received unless the person recorded it.
- **Release view**: usable for development and a supervised synthetic-data demo; a pull request needs the maintainer's go-ahead and CI; **not** production-ready.

### Latest handoff (2026-11-24, Kadi cycle fix and analysis reports)
- **State**: uncommitted on `wave3/integration`. Both error-level Kadi package cycles are fixed (ADR-027: `redaction` moved to `kadi/privacy`; `parse_document` re-exported lazily); `docs/architecture/code-analysis/` holds the Archify report with a baseline snapshot. Read `docs/architecture/code-analysis/kadi/README.md` first.
- **Rules for the next agent**: inside `kadi/llm` and `kadi/privacy` import only from those two packages; import redaction from `kadi.privacy.redaction`. Archify is optional tooling (installed globally under the user's home, not a dependency): set `ARCHIFY_UPDATE_CHECK_DISABLED=1`, write only into `docs/architecture/code-analysis/<package>/`, never use its PR mode or PR-attach. A report finding disappearing is not proof of a fix; re-run the tests. Stray `apps/api/test_temp*.db-journal` files come from test runs; delete, do not commit.
- **Next**: nothing required. Optional follow-ups are in section 9 (complexity hotspots, other packages' reports, a leaf package for `line_items`/`pdf_text_quality`). Do not import `kadi.ocr` at the top of `kadi/__init__.py`.

### Handoff (2026-11-22, Wave 2)
- **State**: all seven streams are merged on `wave2/integration` and verified (combined suite first combined run on the integrated branch: 2,237 passed, 1 failed, 9 skipped; the one failure was a test expectation changed by stream G's intended 500-handling fix, since updated (its file now passes, 5 passed); a full re-run was started and is not yet reported here); one PR to `main`. Read `docs/superpowers/plans/2026-11-21-wave2.md`, the `wave2-*` handoffs and `docs/evaluation/{devanagari-ocr,retrieval,context-reuse,localised-letters,matcher-fixes}.md`.
- **Rules for the next agent**: never trust an agent-reported test count or measured number; re-run it. Run all suites in ONE `pytest` invocation. Never disable TLS verification. Do not describe any Hindi/Marathi text, glossary entry, stop-word list or injection phrase as reviewed. Retrieval and the citation verifier must never decide eligibility or invent a citation. The OCR parser must never download models at request time. Keep every new regex linear-time and every new input bounded.
- **Open before merge/release**: GitHub CI has never run any of this; actions in `release.yml` are SHA-pinned (2026-12-10); configure the `release`, `pypi` and `npm` environments and protected-tag ruleset (listed in `docs/development/releasing.md`); decide ADR-025 (job queue); enable Devanagari OCR only after baking the weights (`OCR_BAKE_LANGUAGES=en,hi,mr`) and raising the memory limit.

### Earlier handoff (2026-11-21, CI fixes, downloads and the Phase 4 expansion plan)
- **State**: pushed (PR #162 head `1acf7d6` at the time of writing). Read `docs/planning/phase4-expansion-plan.md`, `data/raw/devanagari_public_docs/README.md` and `docs/evaluation/multilingual-qa.md`.
- **Rules for the next agent**: never disable TLS verification (a blocked action); run all suites in one `pytest` invocation before pushing; the documents' text layers are not ground truth; do not call Devanagari OCR enabled in Kadi until the benchmark exists (the reader is still `["en"]`); no WER/CER or accuracy is claimed anywhere.
- **Next**: workstream A1 and B (baseline plus human transcription), in parallel with recruiting reviewers.

### Earlier handoff (2026-11-21, multilingual QA #94 #37 #35 #96)
- **State**: implemented and tested but **not committed**; read `docs/evaluation/multilingual-qa.md` first. Nothing pushed or posted to GitHub.
- **Rules for the next agent**: do not describe any Hindi/Marathi string, glossary term or injection phrase as reviewed; do not call Devanagari OCR supported (the Kadi image reader is English-only); do not build a #96 retrieval-verification agent without a retrieval pipeline to verify; do not add model downloads without approval.
- **Next**: native-speaker review (see the Active Task in section 8); then, with approval, the EasyOCR Hindi/Marathi baseline.

### Earlier handoff (2026-11-21, Phase 4.5 harnesses #107 and #115)
- **State**: both harnesses are implemented, tested and documented but **not committed**; read `docs/evaluation/phase4-harnesses.md` sections 7 and 8 first. Nothing was pushed or posted to GitHub.
- **Rules for the next agent**: these figures describe offline template code on synthetic data, never LLM output; do not quote 0.888 as a quality score (its ceiling is 0.900 by design) or 0 hallucinations as a property of the product. Raise the baseline only in a reviewed commit (`check_eval_regression.py --write-baseline`).
- **Next**: commit; decide #112; ask before commenting on #105/#110/#111; then the multilingual QA issues #94, #96, #35, #37.

### Earlier handoff (2026-11-20, Wave 1 integration — branch `wave1/integration` @ `04acb3b`, not merged to `main`)
- **State**: WS1, WS2, WS4-shell and WS5-shell are merged on `wave1/integration` with the WS1 <-> WS2 glue in `app/main.py`. Read the plan `docs/superpowers/plans/2026-11-18-wave1.md`, the four handoffs in `docs/superpowers/handoff/`, ADR-023 and ADR-024 first. Totals re-measured on 2026-11-20 are in section 2 and section 15; nothing was committed in that status update except this file.
- **Rules for the next agent**: no PHI in telemetry (metric labels, span attributes, log fields, cache keys); the `model` metric label is honoured only for configured models; keep `KNOWN_VIOLATIONS` ceilings and the mobile budget ratchet-only (lower, never raise); do not re-add `react-native-reanimated` or `react-native-gesture-handler` without a concrete screen, a measurement and a budget ruling; the API stays one process (ADR-019); run `pytest apps/api` with `PYTHONPATH=apps/api` and after `pip install -r apps/api/requirements.txt`.
- **Honest open items**: GitHub CI has never run on any of this; nothing on a device; no live Groq run; the observability stack was verified live only in part (section 2); web is still above 170 KB on every route; hi/mr strings added by WS4 need native-speaker review; `CHANGELOG.md` was not updated for Wave 1.
- **Next**: re-run the checks not re-run in this pass (section 2), do the whole-wave review, add the CHANGELOG entry, open one PR to `main` and read the first CI run; then Wave 2 (WS3 platform, which needs an ADR superseding ADR-019's no-broker decision; WS6, which needs labelled data) and Wave 3 (page-by-page UI loops) when the user directs.

### Previous handoff (2026-11-15, WS0 Foundation — branch `ws0/foundation`, merged to `main` as PR #161)
- **State**: WS0 is implemented and committed on `ws0/foundation` (cut from `arch/engineering-foundation` at 2c717a9); nothing is deployed. Read `docs/superpowers/specs/2026-11-06-foundation-design.md`, ADR-022 and `docs/development/performance-budgets.md` first.
- **Rules for the next agent**: never hand-edit `apps/web/app/{generated,shared}` or `apps/mobile/src/{generated,shared}`; change `packages/<name>/src` (or `tokens.json`), run `npm run generate`, commit both; CI fails on stale copies. Do not raise a `KNOWN_VIOLATIONS` ceiling or loosen the CLS/LCP limits; lower or remove them when routes improve. Run Node tests through root `npm test` (on Windows `node --test` needs file paths).
- **Honest open items**: web initial JS is over 170 KB on all routes; CLS is 0.096 (limit 0.1) on `/` because of the font swap, so the Lighthouse step may fail on its first CI runs; the CI workflow, the Lighthouse step and Node 20 compatibility of `packages/design-tokens` were never run (no runner, only Node 24.19 locally); mobile motion and fonts were never run on a device and no mobile component applies the fonts yet. Full list in section 9.
- **Next**: open a PR to `main` (or `develop`) or run the workflow via `workflow_dispatch` on the branch (Actions -> Run workflow; a plain push does not trigger CI because the push filter does not match `ws0/foundation`) and read the first CI run; then WS1 (needs user approval before pulling any Docker image), WS2, WS3 (ADR-019 supersession), WS4, WS5, WS6 as listed in section 9. The telemetry and job-queue ADRs are not written.

### Latest handoff (2026-10-20, Sovereign UI/UX Transformation & Cinematic Scroll Storytelling)
- **Stitch MCP Creative Partnership**:
  - Project `projects/10088274222863233022` (*ArogyaRakshak — Sovereign Healthcare Rights & Intelligence*), Design System `assets/14841168233921936765` (*ArogyaRakshak Sovereign Health Glass*).
  - Generated and implemented Screen `906bc2f99ad24ea595765a574f7df11e` (*ArogyaRakshak — Sovereign Healthcare Intelligence Landing & Storytelling Experience*).
- **Cinematic Scroll Storytelling & Interactive Visuals (`ForensicStoryteller.tsx`)**:
  - **Editorial Hero**: Devanagari ambient watermark (`आरोग्यम् परमं भाग्यम्`), DPDP zero-retention enclave badge, and statutory stat micro-grid (`₹14.8 Cr+`, `0.00 Bytes`, `1,840+`).
  - **4-Phase Forensic Transformation Narrative**: Interactive stage cards (*Raw Chaos* → *Translucent Lens* → *Benchmark Sync* → *Statutory Remedy*) depicting how opaque hospital bills are transformed into enforceable legal petitions.
  - **Master Interactive Adjudication Console**: Multi-scenario switcher (Scenario A: Stent Overcharge, Scenario B: Cashless Deduction, Scenario C: Jan Aushadhi Swap) with live line-item discrepancy waterfalls, statutory citation boxes, and recoverable clawback total banners (`₹44,240`, `₹28,300`, `₹21,120/yr`).
  - **Statutory Foundations & Telemetry Bento Grid**: Bento layout presenting Section 45 Insurance Act (3-year incontestability rule), MCI & FRCS Clinical Governance Council (Dr. Arvind R. Sastry), IRDAI 2024 1-Hour Cashless Decision Rule, and DawaCheck 85% Jan Aushadhi generic arbitrage.
- **Physical Atmospheric Depth & Microinteractions**:
  - Added desktop mouse-move pointer tracking (`--pointer-x`, `--pointer-y`) feeding dynamic radial specular highlights to `.interactive-specular` and `.glass-specular` panels.
  - Added visual Forensic Discrepancy Waterfall & Benchmark Gauge in `AuditResults.tsx` showing fair benchmark vs disputed overcharge split bar.
  - Upgraded Mobile `HomeScreen.tsx` with 4-stage forensic lifecycle badges and statutory chips.
- **Verification Suite & Quality Gate**:
  - Web unit tests: `133/133 passed` (`npm test` in `apps/web`).
  - Web ESLint: `0 errors` (`npm run lint` in `apps/web`).
  - Next.js build: Turbopack production build compiled cleanly (`npm run build`).
  - Mobile TypeScript: `0 errors` (`npm run type-check` in `apps/mobile`).
  - Mobile unit tests: `126/126 passed` (`npm test` in `apps/mobile`).
  - CI Guardrails: `8/8 checks passed` (`python scripts/ci_guardrails.py`).
  - Browser subagent: Verified live across desktop (1440x900) and mobile (390x844) viewports. Captured 9 screenshots and full walkthrough video (`cinematic_storytelling_demo_1792519190773.webp`). Zero BYOD document retention regressions.

### Previous handoff (2026-10-20, engineering closeout & restructuring verification)
- Restructuring pass completed and baseline verified on branch `arch/engineering-foundation` (PR #158, HEAD commit `3e154d7`).
- All 11 GitHub Actions CI checks passed (API pip-audit, API image scan + SBOM, architectural invariants guard, backend suite with Postgres 16, CI quality gate, Docker container build verification, mobile client suite, mobile dependencies, secret scan with gitleaks, web client suite, web npm audit).
- Verification totals: Backend 1,119 passed, 7 skipped; Web 133 passed, lint 0, tsc 0, build OK; Mobile 126 passed, tsc 0; contracts 5/5 kept (`lint-imports`); guardrails 8/8 passed (`scripts/ci_guardrails.py`).
- Production source line counts: Backend 177 files (26,915 lines); Web 67 files (10,488 lines); Mobile 68 files (7,679 lines). All oversized route, model, and screen files split into cohesive sub-modules; only 7 files exceed 500 lines (static translation dictionaries, CSS tokens, and cohesive domain engines).
- Reviewer workspace (`/clinical-review`) browser-tested live: seeded credential login (`Dr. Demo Clinician A`), DEMO_VERIFIED badge, error handling on invalid credentials, 3 tabs (reviews, transcriptions, safety governance with ETAT and FAST rules), and new reviewer registration verified end-to-end.
- Blockers / Gaps: Local Docker engine is stopped, so local container image execution and live Postgres backup/restore drill could not be performed safely; recorded as blockers. The separate mobile Expo SDK 58 branch (`claude/serene-chatelet-e51ff9`, commit `86d71ac`) remains separate in its worktree.
- Repository baseline is established and ready for the UI overhaul.

### Earlier handoff (2026-10-19, engineering foundation pass)
- Where code goes: `docs/architecture/module-boundaries.md`. `lint-imports` + `test_architecture.py` will fail a new module that is not in `.importlinter` or that imports a route module.
- Model change ⇒ Alembic revision (`cd apps/api && alembic revision --autogenerate -m ...`, review it). `test_migrations.py` fails otherwise.
- Never run more than one API process (ADR-019): no `--workers`, replicas or HPA.
- Tests that patch the ingestion pipeline patch `app.services.case_ingestion`, not the kadi route module. A test that mounts a temporary router must restore `app.router.routes` and reset `app.openapi_schema` and `app.observability._templates`.
- Contract change ⇒ `PYTHONPATH=apps/api python scripts/export_openapi.py` and review the diff.
- Running two pytest processes at once in the repo root corrupts both (shared `test_temp.db`).
- First GitHub run of `security.yml`: gitleaks scans full history and may surface old findings to triage; `alembic check` on PostgreSQL may report dialect type differences SQLite hides.

### Latest handoff (2026-10-20, Sovereign Editorial & Light Mode System)
- Theme System & Initialization: The application theme is managed via the `data-theme="light" | "dark"` attribute on the `<html>` root element and persisted in `localStorage` as `arogyarakshak_theme`. An inline blocking `<script>` in `apps/web/app/layout.tsx` guarantees theme restoration before initial layout paint, preventing theme flash and ensuring synchronization across sub-routes (e.g. `/clinical-review`).
- Semantic Design Tokens: All components MUST reference CSS variables (`var(--bg-canvas)`, `var(--bg-surface)`, `var(--bg-surface-elevated)`, `var(--border-subtle)`, `var(--text-primary)`, `var(--text-secondary)`, `var(--brand-forest)`, `var(--brand-brass)`, `var(--status-danger)`). Never hardcode dark rgba strings (`rgba(3, 7, 18, ...)`, `rgba(15, 23, 42, ...)`) in inline styles or component classes. For nested sub-boxes (e.g., citation boxes, discrepancy cards), use the `.nested-surface-box` utility class which adapts with high contrast in both themes.
- Clinical Review Workspace: Wired to `useTheme()` from `apps/web/app/hooks/useTheme.ts` with a header theme toggle button. Any new workspace panel or modal in `apps/web/app/clinical-review/components/` must use semantic tokens to support light and dark modes natively.
- Mobile Theme: `apps/mobile/src/theme/colors.ts` defines `darkColors` and `lightColors` matching the Sovereign Editorial palette (`brandForest: #244C3A`, `brandBrass: #A58A57 / #C2AD7D`, `brandSage: #E9EEE7 / #A7BBA6`). New mobile screens must source colors via `useTheme()` from `themeContext`.

### Earlier handoff (2026-10-19, explanation trail)
- To add an explanation to a new finding: build `kadi.explanation.Explanation` in the owning package from the decision's own values, use `fact(label, value)` so a missing value stays `None`, and let `not_recorded` derive itself. Never fill a gap with a plausible string.
- `PR #150` rewrites `dawacheck/reference_data.py`/`checker.py` and `#145` the Kadi line-items parser; this work avoided both (`dawacheck/explain.py` only reads `MedicineBenchmark` fields). If #150 adds an NPPA serial/notification to the reference rows, surface it in `explain_medicine` (it is currently reported "not recorded").
- Importing `kadi.explanation` from a module package imports `kadi` (~0.4 s); module package tests need `pip install -e packages/kadi` (CI already does).

### Latest handoff (2026-10-19, read-aloud)
- Never relax `selectLocalVoice` to accept `localService:false` and never add `SpeechRecognition` or a TTS package (ADR-016, network boundary). `speakWithVoice` throws on a non-local voice by design.
- New summaries: add strings to `ListenCopy` for en/hi/mr (placeholder parity is tested), a builder in `listenSummaries.ts`, then `<ListenSummary>`; pass structured fields only.
- Marathi usually has no local voice on Windows/Chrome, so the buttons are hidden there by design. Audio output itself was never heard by an agent; test with a real voice.
- Gotcha when editing files via bash heredocs in this environment: backslash sequences in regex strings were mangled (`` lost); write such files with the editor tools.

### Latest handoff (2026-10-15, independent-task pass)

### Latest handoff (2026-10-19, Claim Pack)
- The pack is read-only: it recomputes the BillNyay audit and DawaCheck rows deterministically and rolls back DawaCheck's staged brand mappings; it never drafts an appeal. Add new sections in `claim_pack._sections` and keep the manifest honest (`included` + provenance). Checklist uses the generic baseline only. Mobile has no control yet.

### Latest handoff (2026-10-19, evaluation harnesses)
- Run `python scripts/evaluate_phase4.py` (offline, no Groq). Never quote its numbers as real-world accuracy: datasets are synthetic, hand-written, hard-case-heavy. Add new rows rather than editing labels after seeing results; if a label must change, disclose it in `docs/evaluation/phase4-harnesses.md`.
- Harness code deliberately lives in `apps/api/app/evaluation/` (not in the packages) so it can import billnyay/kadi/bimanyay/dawacheck together without new inter-package dependencies.
- The report lists four unfixed defects as follow-ups. The DawaCheck one touches `reference_data.py`/`checker.py`, which open PRs #145/#150 also edit — merge those first.

### Earlier handoff (2026-10-15, independent-task pass)
- Client encryption lives only in the web DaaviSetu view; BillNyay's signed appeal PDF is deliberately excluded (ADR-014). Mobile has no equivalent.
- The `/billnyay/.../appeal/verify` hash/HMAC feature already existed; do not rebuild it. A file's own hash cannot be printed inside it, so the PDF footer only describes it.
- The smoke script needs `--admin-key`; on SQLite use `DATABASE_URL=sqlite+aiosqlite:///./x.db` and delete the file afterwards.
- Mobile is on Expo SDK 58 (`expo ~58.1.1`; corrected 2026-12-13, this note said SDK 52); install new Expo packages with `npx expo install` so versions match the SDK.
- Open reviews: PRs #150 (NPPA data) and #145 (prescription OCR) need their authors' fixes; merge #150 first.

### Earlier handoff (2026-09-30, Scenario E)
- Scenario E is a second *playbook* on DaaviSetu's existing readiness engine, not new logic. The checklist lives in `DEMO_PLAYBOOK_DIABETES` (`apps/api/app/clinical/demo.py`); label text must describe documentation, never assert a fact about the claimant (the validator rejects assertions).
- Adding a scenario touches: `SCENARIOS` (`demo_control.py`), the route `Literal` (`clinical_demo.py`), `SCENARIO_TAB` (`apps/web/app/page.tsx`), `DemoScenario["id"]` (`apps/web/app/lib/demo.ts`), the pinned list in `test_demo_control.py`, and `scripts/demo_runtime_smoke.py` if it should be checked over HTTP.
- Keep it paperwork-only (Health-a-thon scope): never interpret an HbA1c/glucose value or assess control; no approval probability. The checklist wording is unsourced — say so and get clinical-lead review.
- Verification quirks: Reset demo uses `window.confirm` (auto-dismissed in the embedded browser — stub it for a test); type into fields, `form_input` did not trigger React state; the demo panel is a collapsed `<details>`.
- Not validated: Postgres, real Groq, mobile for this scenario.

### Earlier handoff (2026-09-27, release-candidate pass)
- Committed in five groups on `viraj-dev` (b0cd0eb, 7c7a8ee, b3d90c9, 8e68df3, 576abd1) and merged to `main` via PR #149 (merge commit c090135).
- Before touching prices read ADR-012: never compare an amount whose basis is unknown; `is_overcharged` / `deviation_percentage` are `null` when not compared and clients must not render a verdict.
- The test DB now enforces foreign keys. If a new flow inserts child rows by plain FK, `await db.flush()` after the parent.
- Demo: `docs/JUDGE_DEMO.md`. Validate any stack with `python scripts/demo_runtime_smoke.py --api <url> --admin-key <key>` (49 checks, resets afterwards).
- Remaining debt: Android run, real Groq run, hi/mr QA (`NEEDS NATIVE-SPEAKER QA` markers), route-level orchestration (§12.3), in-memory processing status.
- Windows gotcha: scripted edits must write with `newline=""` (CRLF broke a regex test once this pass).

### Earlier handoff (2026-09-27, demo-hardening pass)
- Committed on `viraj-dev` on top of `f793b6a` (2eabd17 plausibility, 9921bb7 safety, a808537 OCR trust, 67eca60 web, 732ecc0 mobile, ed50f5d demo kit, then docs) and opened as a PR to `main`. Backend 922 passed, 6 skipped; web 88 / lint 0 / build OK; mobile 109 / type-check 0; guardrails 8/8.
- Read `docs/architecture/clinical-review.md` §10 before touching OCR/transcription/DawaCheck: the trust invariant is enforced by `test_ocr_trust_gate.py`, `test_ocr_trust_pipeline.py`, `test_demo_scenario_c.py`. Do not add a benchmarking fallback to OCR/AI names for held-back entries.
- Demo: `demo/README.md`. Scenario C's replay only works with the committed PNG, byte-identical, in demo mode.
- Not validated in this pass: Postgres (Docker Desktop was launched but its engine never came up; the local PostgreSQL 18 service is stopped and needs elevation), Android device/emulator (SDK has adb only — no emulator package, system image or AVD), real Groq.
- Residual risks: DawaCheck per-unit vs pack prices; EasyOCR confidently misread words are not flagged; `UNGROUNDED` is token-based and conservative; processing status is in-memory single-process (`idle` after restart); hi/mr copy needs QA; web uploader creates one case per upload (Scenario A's discharge summary is test-only).

### Earlier handoff (2026-09-27, second ADR-011 audit)
- ADR-011 is committed (`3aae7af`, `f99945e`). The second-audit fixes are committed in `f793b6a`.
- Invariant now enforced by tests, for uncertain readings that LINK to exactly one medicine (and are within the 10-task cap): the entry is not benchmarked until readers agree, and an agreed reading that cannot be placed stays `NOT_APPLIED` (not benchmarked) until a whole-entry flag settles it — a later partial reading cannot clear it. Readings that link to no medicine, to 2+ medicines, or beyond the cap are NOT covered (see residual gaps).
- Known residual gaps (documented in `clinical-review.md` §10/§12, not fixed): readings that link to no medicine or to 2+ medicines, or linked readings beyond the 10-task cap, are dropped and the medicine is benchmarked as `AI_DERIVED` (e.g. LLM-rewritten names); task cards show a resolved `NOT_APPLIED` task as a green "Human-confirmed reading" without `resolution_reason` (the DawaCheck note explains it); one board member can retire an active safety rule alone; mobile screens can fetch once before the SSE stream starts and have no stream timeout.
- Mobile has still never been run on a device or emulator (no Android SDK on the dev machine used for the audit).

### Earlier handoff (2026-09-23, ADR-011)
- Read `docs/architecture/clinical-review.md` §1 (who does what), §3 (credentials), §12 (limitations) before touching this layer.
- Invariants tests enforce: no "Verified Doctor" wording; finalize needs the exact confirmation sentence; drafts never visible to case holders; audit details free of clinical text; case deletion leaves no case-scoped clinical rows; playbooks never cross institutions.
- Gotcha: pytest collects `packages/*/tests` and `apps/api/tests` without `__init__.py`, so test module basenames must be unique (hence `test_clinical_review_domain.py` in Kadi).
- Local demo: set `CLINICAL_DEMO_MODE=true` and `CLINICAL_GOVERNANCE_ADMIN_KEY`, `POST /api/v1/kadi/clinical-demo/seed`, then follow §13 of the doc.
- Next: native-speaker review of clinical copy (web/mobile are English-only for it), device test of mobile cards.

### Last Completed Work (historical)
Successfully fixed and verified all Product Phase 1 issues based on the independent audit across P0, P1, and P2 priority levels:
1. **Camera → Kadi → Module Flow**: Real flow established; dummy base64 strings removed; caseId routed cleanly.
2. **Kadi Entity Extraction**: Real entity extraction wired into background pipeline with clinical entity persistence.
3. **Inference Grounding**: Configured Groq inference used in `billnyay.py`.
4. **Mobile Localization**: All 5 mobile module forms localized in English, Hindi, and Marathi.
5. **Mobile SSE Streaming**: Live status stream connected with `AgentStreamVisualizer`.
6. **DaaviSetu PDF Generation**: Live IRDAI Annexure-B PDF generated and downloadable on Web and Mobile.
7. **DawaCheck Sample 404s**: Fully resolved with expanded NPPA Schedule-I rates and alias matching.
8. **BillNyay CGHS Dataset**: Benchmark dataset codified in `cghs_rates.json` and wired to audit endpoint.
9. **Mobile Offline Action Queue**: Enqueue and automatic replay implemented via `useOfflineQueue`.
10. **Web CI Test Runner Script**: Configured `test` in `apps/web/package.json` to `tsx --test` to match `apps/mobile`, preventing POSIX `sh` glob unexpansion in Linux CI runners.
11. **Validation Suite Results**:
    - Backend: `pytest` passed **139/139 tests** (100%).
    - Web: `npm test` passed **25/25 tests**; `npm run lint` passed **0 errors**; Next.js production build passing.
    - Mobile: `npm test` passed **27/27 tests**; `npm run type-check` passed **0 errors**.
    - CI Guardrails: `python scripts/ci_guardrails.py` passed **5/5 checks**.

### Current State (as of the entry above, historical)
Product Phase 1 audit fixes were 100% complete and verified at this point in the log. **This
entry is historical, not current** — Phases 2 and 3 have since been completed (all assigned
issues closed 2026-09-13) and Phase 4 is now in progress. See §2 "Current Project Status" at
the top of this document for the live status.

### Recommended Next Action
When authorized by the user, begin Product Phase 2:
1. Advance IndicXlit phonetic transliteration & IndicSBERT cross-lingual semantic matching in `packages/kadi`.
2. Expand entity graph and cross-module context sharing in Kadi.

---

## 19. Definition of Done & Pre-Commit Agent Checklist

Before any AI coding agent considers a task or session complete, it must execute the **Implementation → Documentation Gate**:

```markdown
- [ ] Implementation completed adhering to module boundaries
- [ ] Relevant unit & integration tests added or updated
- [ ] Backend tests executed: `python -m pytest apps/api` and `python -m pytest packages/`
- [ ] Frontend linter executed: `npm run lint` in `apps/web` (if frontend touched)
- [ ] BYOD zero-retention verified (no persistent document storage introduced)
- [ ] Model grounding verified (uses GROQ_MODEL, no deprecated llama models)
- [ ] Relevant documentation updated (READMEs, docs/architecture, docs/api, etc.)
- [ ] PROJECT_CONTEXT.md updated (Current Work, Recent Changes, Agent Handoff Notes)
- [ ] Git diff inspected to verify no unintended or temporary files remain
```


