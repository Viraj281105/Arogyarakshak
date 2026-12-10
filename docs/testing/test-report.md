# ArogyaRakshak — Test Report

Generated from the evidence in `test-results/` on 2026-12-06 16:03:41, commit `2505cb3` on branch `test/thorough-testing`. Every number below is read from a result file written by a test run; nothing is estimated.

## 1. Summary

| Layer | Runner | Tests | Passed | Failed | Skipped | Pass rate | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| Python: packages, API, chaos, infrastructure, property, privacy | pytest | 2,774 | 2,761 | 0 | 13 | 100.0% | 644 s |
| Web app (Next.js) | node:test | 349 | 349 | 0 | 0 | 100.0% | 3 s |
| Mobile app (Expo) | node:test | 236 | 236 | 0 | 0 | 100.0% | 3 s |
| Shared TypeScript packages and tooling | node:test | 79 | 79 | 0 | 0 | 100.0% | 1 s |
| Browser journeys (Playwright, Chrome) | Playwright | 54 | 54 | 0 | 0 | 100.0% | 130 s |
| **All automated tests** | | **3,492** | **3,479** | **0** | **13** | **100.0%** | **780 s** |

Pass rate is passed ÷ (tests − skipped). Time is the sum of each test's own duration, not wall-clock.

**Python code coverage:** 92.1% of statements and branches combined (19,792 of 21,104 statements; 3,316 of 3,992 branches) across `packages/` and `apps/api/app`.

## 2. Test cases by module (Python)

| Module | Tests | Passed | Failed | Skipped | Time |
|---|---:|---:|---:|---:|---:|
| `apps/api` | 991 | 988 | 0 | 3 | 553.8 s |
| `packages/billnyay` | 340 | 340 | 0 | 0 | 0.8 s |
| `packages/bimanyay` | 70 | 70 | 0 | 0 | 0.1 s |
| `packages/daavisetu` | 37 | 37 | 0 | 0 | 0.2 s |
| `packages/dawacheck` | 149 | 149 | 0 | 0 | 0.3 s |
| `packages/kadi` | 744 | 738 | 0 | 6 | 20.5 s |
| `packages/schemesetu` | 132 | 132 | 0 | 0 | 0.3 s |
| `tests (root)` | 2 | 2 | 0 | 0 | 0.3 s |
| `tests/chaos` | 47 | 47 | 0 | 0 | 56.3 s |
| `tests/infrastructure` | 237 | 237 | 0 | 0 | 3.8 s |
| `tests/privacy` | 10 | 6 | 0 | 4 | 0.0 s |
| `tests/property` | 15 | 15 | 0 | 0 | 7.2 s |

## 3. Code coverage

### 3.1 Python (line and branch)

| Area | Statements | Covered | Line coverage | Branches | Branch coverage |
|---|---:|---:|---:|---:|---:|
| `apps/api/app` | 7,400 | 6,403 | 86.5% | 1,446 | 68.8% |
| `packages/billnyay` | 2,125 | 2,042 | 96.1% | 332 | 84.3% |
| `packages/bimanyay` | 493 | 491 | 99.6% | 78 | 97.4% |
| `packages/daavisetu` | 597 | 586 | 98.2% | 102 | 93.1% |
| `packages/dawacheck` | 1,145 | 1,111 | 97.0% | 338 | 93.8% |
| `packages/kadi` | 8,194 | 8,016 | 97.8% | 1,542 | 91.2% |
| `packages/schemesetu` | 1,150 | 1,143 | 99.4% | 154 | 95.5% |
| **Total** | **21,104** | **19,792** | **93.8%** | **3,992** | **83.1%** |

### 3.2 Least-covered Python files (files with 20 or more statements)

| File | Statements | Coverage |
|---|---:|---:|
| `apps/api/app/clinical/facts.py` | 49 | 30.2% |
| `apps/api/app/clinical/statements.py` | 127 | 31.5% |
| `packages/kadi/tests/test_semantic_model.py` | 29 | 34.5% |
| `apps/api/app/api/v1/endpoints/clinical_review/registry.py` | 84 | 46.2% |
| `apps/api/app/api/v1/endpoints/kadi/abdm.py` | 65 | 46.9% |
| `apps/api/app/clinical/transcription_service.py` | 200 | 53.3% |
| `apps/api/app/case_timeline.py` | 35 | 53.7% |
| `apps/api/app/clinical/case_reviews.py` | 78 | 56.4% |
| `apps/api/app/database.py` | 21 | 56.5% |
| `apps/api/app/api/v1/endpoints/daavisetu/claims.py` | 119 | 58.6% |
| `packages/billnyay/billnyay/agents/clinician.py` | 83 | 59.1% |
| `apps/api/app/main.py` | 173 | 62.0% |

### 3.3 TypeScript (Node test runner, built-in coverage)

| Suite | Lines | Branches | Functions |
|---|---:|---:|---:|
| Web app (Next.js) | 90.4% | 87.1% | 80.3% |
| Mobile app (Expo) | 96.0% | 87.9% | 84.5% |
| Shared TypeScript packages and tooling | 92.8% | 87.1% | 89.7% |

TypeScript coverage counts only the source files that a test loads; a file no test imports is not in the denominator. React components are exercised through the browser journeys, which are not instrumented for coverage.

## 4. Browser walkthrough (Playwright)

| Spec | Project | Tests | Passed | Failed | Skipped |
|---|---|---:|---:|---:|---:|
| `hub.spec.ts` | desktop | 1 | 1 | 0 | 0 |
| `journeys.spec.ts` | desktop | 6 | 6 | 0 | 0 |
| `mobile-preview.spec.ts` | desktop | 1 | 1 | 0 | 0 |
| `public.spec.ts` | desktop | 19 | 19 | 0 | 0 |
| `public.spec.ts` | phone | 19 | 19 | 0 | 0 |
| `walkthrough.spec.ts` | desktop | 8 | 8 | 0 | 0 |

Tests that passed only on a retry: 0.

## 5. Static and policy checks

| Check | Result | Time |
|---|---|---:|
| ruff | pass | 0 s |
| import-linter | pass | 1 s |
| ci-guardrails | pass | 5 s |
| web-lint | pass | 26 s |
| web-types | pass | 4 s |
| mobile-types | pass | 5 s |
| generated-files-fresh | pass | 3 s |
| evaluation-regression-gate | pass | 2 s |

## 6. Deeper testing

### Schemathesis, signed-in routes

Operations tested: 115; generated requests: 1895; requests that exposed a problem: 152; **HTTP 500 responses: 0**.

| Check | Meaning | Count |
|---|---|---:|
| ST101 | Server error | 5 |
| ST108 | Response violates schema | 14 |
| ST202 | Schema-valid request rejected | 5 |
| ST201 | Schema-violating request accepted | 6 |
| ST105 | Undocumented Content-Type | 2 |
| ST103 | Undocumented status code | 136 |

### Schemathesis, account routes

Operations tested: 9; generated requests: 96; requests that exposed a problem: 10; **HTTP 500 responses: 0**.

| Check | Meaning | Count |
|---|---|---:|
| ST108 | Response violates schema | 1 |
| ST202 | Schema-valid request rejected | 3 |
| ST103 | Undocumented status code | 9 |

### Mutation testing

| Target | Mutants | Killed | Survived | Other |
|---|---:|---:|---:|---:|
| `dawacheck_price_basis` | 395 | 240 | 155 | 0 |

A mutant is a deliberate small bug. *Killed* means a test failed because of it; *survived* means no test noticed.

## 7. Skipped tests

| Test | Reason |
|---|---|
| `test_semantic_model::test_model_loads_and_returns_normalized_embeddings` | real IndicSBERT model test; set KADI_RUN_MODEL_TESTS=1 to run |
| `test_semantic_model::test_translation_scores_above_distractors[\u092c\u0941\u0916\u093e\u0930-fever-distractors0]` | real IndicSBERT model test; set KADI_RUN_MODEL_TESTS=1 to run |
| `test_semantic_model::test_translation_scores_above_distractors[\u092e\u0927\u0941\u092e\u0947\u0939-diabetes-distractors1]` | real IndicSBERT model test; set KADI_RUN_MODEL_TESTS=1 to run |
| `test_semantic_model::test_translation_scores_above_distractors[\u0916\u094b\u0915\u0932\u093e-cough-distractors2]` | real IndicSBERT model test; set KADI_RUN_MODEL_TESTS=1 to run |
| `test_semantic_model::test_real_semantic_signal_never_auto_merges_a_translation` | real IndicSBERT model test; set KADI_RUN_MODEL_TESTS=1 to run |
| `test_semantic_model::test_real_semantic_signal_adds_no_false_merges_on_the_synthetic_set` | real IndicSBERT model test; set KADI_RUN_MODEL_TESTS=1 to run |
| `test_migrations::test_upgrade_to_head_matches_models_exactly[postgres]` | MIGRATION_TEST_DATABASE_URL not set |
| `test_observability_stack_config::test_promtool_checks_rules_when_available` | promtool not installed |
| `test_observability_stack_config::test_promtool_runs_the_unit_tests_when_available` | promtool not installed; run: docker run --rm --entrypoint promtool -v <repo>/infrastructure/observability/prometheus:/p prom/prometheus:v3.5.0 test rules /p/tests/alerts.test.yml |
| `test_identifier_privacy::test_labelled_record_numbers_are_redacted[bill number-Bill No: BL-77120934]` | O3: bill, claim and admission numbers survive redaction (failure register) |
| `test_identifier_privacy::test_labelled_record_numbers_are_redacted[claim number-Claim No: CLM-2026-5589120]` | O3: bill, claim and admission numbers survive redaction (failure register) |
| `test_identifier_privacy::test_labelled_record_numbers_are_redacted[admission number-IP No: IP-2026-009981]` | O3: bill, claim and admission numbers survive redaction (failure register) |
| `test_identifier_privacy::test_direct_identifiers_do_not_reach_the_language_model` | Document text goes to Groq unmasked so the model can read the patient name (failure register) |

## 8. Failing tests

None in this run.

## What this testing found

### Defects found and fixed

| # | Found by | Defect | Fix | Guarded by |
|---|---|---|---|---|
| 1 | Schemathesis (API fuzzing) | A JSON body sent with `Content-Type: text/plain` made the validation-error handler crash, so four routes answered HTTP 500 instead of 422 (`/billnyay/outcome-estimate`, `/daavisetu/institutions`, `/dawacheck/translate-instructions`, `/kadi/clinical-reviewers`). | `apps/api/app/main.py` encodes the error list with `jsonable_encoder` and decodes bytes. | `apps/api/tests/test_validation_errors.py` (fails without the fix, passes with it); a repeat fuzz run returned zero HTTP 500s. |
| 2 | Browser accessibility test | Landing-page "overcharged" label had insufficient colour contrast (WCAG AA) on the light theme. | `apps/web/app/globals.css` uses the accessible `--status-danger` colour. | `tests/e2e/specs/public.spec.ts` (desktop and phone). |
| 3 | Browser journey test | Scanned-bill reading took over 100 s because PyTorch used every logical processor. | `OCR_TORCH_THREADS` caps threads (default: the smaller of 8 and the CPU count). | `packages/kadi/tests/test_ocr_threads.py` (13 tests) and the scan journey. |
| 4 | Full-suite run | The secrets guardrail flagged a developer's own git-ignored `.env`. | `scripts/ci_guardrails.py` skips git-ignored files. | `tests/test_ci_guardrails_secrets.py`. |
| 5 | Full-suite run | One chaos test passed only when started from `apps/api`. | The test now fixes its own working directory. | `tests/chaos/test_test_infrastructure.py`. |
| 6 | Full-suite run | Tests run from the repository root read the developer's `.env` (real mail transport, Groq key). | A root `conftest.py` pins mail off and the Groq key empty before the app loads. | Every Python test run. |

### Open findings (not fixed in this work)

| # | Finding | Evidence |
|---|---|---|
| A | *Fixed 2026-12-08 and extended 2026-12-10; the `xfail` markers were removed and the tests pass (failure register O3).* Originally: bill, claim and admission numbers are not redacted from stored excerpts (failure register O3). UHID and policy numbers are not redacted either: they are masked only when their digits happen to look like an Aadhaar or mobile number, which is why the two tests for them pass (corrected 2026-12-08). | `tests/privacy/test_identifier_privacy.py`: three `xfail(strict)` tests. |
| B | *Fixed 2026-12-08: text is masked before both Groq calls (failure register O3).* Originally: document text is sent to the language model without masking identifiers, so the model can read the patient name. | `tests/privacy/test_identifier_privacy.py`: one `xfail(strict)` test. |
| C | The OpenAPI document does not describe every real response: most 4xx and 5xx codes are undeclared, and validation errors are documented as a list while some routes return a string. Schemathesis counts these as contract mismatches, not crashes. | Section 6 (Schemathesis tables). |
| D | Five "server error" results in the fuzz run are the deliberate HTTP 503 returned when `CLINICAL_GOVERNANCE_ADMIN_KEY` is not configured; they are expected behaviour, not defects. | Schemathesis log. |
| E | One browser run of the delete-case step ended on "The server cannot be reached" and passed on the next three runs; it was not reproduced, so the cause is unknown. | Recorded here for honesty. |

## Limits of this evidence

- All documents are synthetic. The tests show the software behaves as designed on those documents, not how it performs on real hospital paperwork.
- Everything ran on one Windows machine with Chrome; Firefox, Safari and real phones were not tested, and the native mobile app was not run on a device or emulator.
- Mutation testing covered one module (`dawacheck/price_basis.py`), not the whole code base.
- Coverage percentages show which code ran, not whether the assertions were meaningful; the mutation result is the better signal of test strength.
- The AI model (Groq) was on during browser journeys, so those runs depend on an external service and can vary between runs.

## Test environment

| Item | Value |
|---|---|
| Python | 3.11.9 |
| Node | v24.19.0 |
| Npm | 11.17.0 |
| Os | Windows 10 (10.0.26300) |
| Machine | AMD64 |
| Logical processors | 24 |
| SQLAlchemy | 2.0.38 |
| coverage | 7.18.0 |
| easyocr | 1.7.2 |
| fastapi | 0.148.0 |
| hypothesis | 6.170.29 |
| import-linter | 2.1 |
| pydantic | 2.14.1 |
| pytest | 9.1.1 |
| pytest-asyncio | 1.4.0 |
| pytest-cov | 7.1.0 |
| ruff | 0.17.1 |
| torch | 2.14.1 |
