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
| A | Bill, claim and admission numbers are not redacted from stored excerpts (failure register O3). UHID and policy numbers are not redacted either: they are masked only when their digits happen to look like an Aadhaar or mobile number, which is why the two tests for them pass (corrected 2026-12-08). | `tests/privacy/test_identifier_privacy.py`: three `xfail(strict)` tests. |
| B | Document text is sent to the language model without masking identifiers, so the model can read the patient name. | `tests/privacy/test_identifier_privacy.py`: one `xfail(strict)` test. |
| C | The OpenAPI document does not describe every real response: most 4xx and 5xx codes are undeclared, and validation errors are documented as a list while some routes return a string. Schemathesis counts these as contract mismatches, not crashes. | Section 6 (Schemathesis tables). |
| D | Five "server error" results in the fuzz run are the deliberate HTTP 503 returned when `CLINICAL_GOVERNANCE_ADMIN_KEY` is not configured; they are expected behaviour, not defects. | Schemathesis log. |
| E | One browser run of the delete-case step ended on "The server cannot be reached" and passed on the next three runs; it was not reproduced, so the cause is unknown. | Recorded here for honesty. |

## Limits of this evidence

- All documents are synthetic. The tests show the software behaves as designed on those documents, not how it performs on real hospital paperwork.
- Everything ran on one Windows machine with Chrome; Firefox, Safari and real phones were not tested, and the native mobile app was not run on a device or emulator.
- Mutation testing covered one module (`dawacheck/price_basis.py`), not the whole code base.
- Coverage percentages show which code ran, not whether the assertions were meaningful; the mutation result is the better signal of test strength.
- The AI model (Groq) was on during browser journeys, so those runs depend on an external service and can vary between runs.
