# Failure register, 2026-12-05

An audit of the local stack and the uncommitted work on `docs/college-templates`. **Record only: nothing
was fixed while writing this.** Evidence is from invented documents and one machine (Windows 11, 24
logical processors, Docker, CPU only). Severity is a judgement, not a measurement.

## Summary of the last full check (email and Groq switched off)

| Check | Result |
|---|---|
| Python tests (`apps/api`, `packages`, `tests`, `scripts`), run from `apps/api` | 2721 passed, 1 failed, 9 skipped, 41 warnings (7 min 14 s). The failure is T1 |
| That failing file, run from the repository root | 3 passed |
| Web: lint, type check, tests | clean, clean, 349/349 |
| Mobile: type check, tests | clean, 236/236 |
| Root: generated-copy check, Node tests | 3 checks passed, 79/79 |
| Architecture contracts, ruff | 6 kept 0 broken, clean |
| `scripts/ci_guardrails.py` | 1 violation, expected locally (T3) |

Not rerun in that check: the browser tests and the synthetic document scoring. Their results below are from
earlier on 2026-12-05, with Groq on and mail paused: browser tests **43 passed, 3 failed**.

## Open

| ID | Severity | Failure |
|---|---|---|
| O1 | High | Scanned and photographed bills take over a minute to read |
| O2 | High | No real email has been sent or received |
| O3 | High | UHID, bill, claim and policy numbers survive redaction |
| O4 | Medium | Gmail refresh token expires after 7 days |
| O5 | Medium | `/health` says Groq is fine when every call fails |
| O6 | Medium | Test and evaluation scripts can send real email |
| O7 | Medium | Landing page fails the colour contrast check |
| O8 | Medium | Compose does not pass three settings to the containers |
| O9 | Low | One wrong flag on the plain-text dialysis bill |
| O10 | Low | One AI extraction fell back to rules on a connection error |
| O11 | Low | Patient name is not extracted from table layouts |
| O12 | Low | Tracing of outgoing HTTP calls fails to start |
| O13 | Medium | The progress stream gives up on documents that take over 120 s |
| T1-T4 | Low | Test and tooling problems |

### O1. Slow reading of scans and photos
- **Seen:** 64-87 s per scan or photo in the scored run ([synthetic-e2e-ai.md](synthetic-e2e-ai.md)); 93-97 s
  in a direct timing; 17-39 s the day before. PDF and plain text take about 4 s (cataract about 20 s).
  The browser test `journeys.spec.ts` "a table-layout bill (scan) is read" (desktop) gave up after 90 s with
  the page still saying "The document is still being read".
- **Cause (investigated 2026-12-05):** too many PyTorch CPU threads. PyTorch 2.7.1 starts with one per
  logical processor (24) and no limit is set in the code or Compose files. AI extraction is not the cause
  (1.6-2.0 s).

  Same invented scan, called directly inside the API container, 62 text boxes found every time:

  | Threads | Total per scan | Of which recognition | CPU time used |
  |---|---|---|---|
  | 1 | 25.8-26.0 s | 1.9 s | 26 s |
  | 4 | 8.6-8.9 s | 0.9-1.0 s | 32 s |
  | 8 | 6.9-8.4 s | 0.9-1.3 s | 47-58 s |
  | 12 | 6.1 s | 1.4 s | 61 s |
  | 16 | 7.2-7.3 s | 2.6-2.8 s | 99-101 s |
  | 20 | 10.3-11.1 s | 4.2-6.0 s | 180-196 s |
  | 23 | 28.5-36.6 s | 23-30 s | 618-794 s |
  | 24 | 270.7-274.5 s | 266-269 s | 6355-6439 s |
  | 24, `OMP_WAIT_POLICY=PASSIVE` | 19.8-21.4 s | 15-17 s | 96-114 s |

- **Mechanism:** finding the text is fine; recognising the 62 small boxes collapses, while CPU time grows
  about 250 times over one thread. That points to threads busy-waiting for each other, and passive waiting
  removing most of the cost supports it. The processor mixes fast and slow cores (Core Ultra 9 275HX),
  which probably makes it worse; that part is not tested.
- **In the running server** (uploads through the API, email paused):

  | Document, in upload order | As configured (24) | With `OMP_NUM_THREADS=8` |
  |---|---|---|
  | appendix scan | 121.2 s | 13.4 s |
  | stroke scan | 103.6 s | 10.7 s |
  | appendix photo | not finished at 124.3 s | 11.9 s |
  | appendix scan again | 17.1 s | 10.4 s |

  Line counts were the same (9, 7, 9) wherever a run finished. At 24 threads the server is erratic (one run
  took 17 s); that spread is not explained. The limit was applied by a temporary override and removed.
- **Parallel alternatives (same scan, 2 repeats).** On CPU, EasyOCR reads the 62 boxes one at a time and
  ignores `batch_size`.

  | Finding the text | Reading the boxes | Total |
  |---|---|---|
  | 16 threads | one at a time, 4 threads | 5.3-6.1 s |
  | 16 threads | 8 at once, 1 thread each | 4.9-5.4 s |
  | 24 threads | 8 at once, 1 thread each | 6.7-7.8 s |
  | 24 threads | 16 at once, 1 thread each | 5.2-6.4 s |

  The recognised text had the same fingerprint in every run. Finding the text is one network pass, 4-5 s of
  the total, and stops gaining at about 12 threads.

  Several scans at once, in separate processes: 1 x 8 threads took about 6.2 s per scan, 2 x 8 about 10 s,
  3 x 8 about 15 s, 4 x 6 about 18 s, 6 x 4 about 26 s. Total throughput rises by at most about 40% while
  every user waits longer, and each process holds its own model (ADR-019 also keeps the API to one process).
- **Fixed (2026-12-06) by a cap on PyTorch threads** (`OCR_TORCH_THREADS`, default `min(8, processors)`).
- **Parallel box reading: tried, then removed (2026-12-08).** Reading the boxes several at once with one
  thread each was added on 2026-12-06 on top of the cap. In the rebuilt server, on 8 invented scans and
  photos, the boxes and text were identical to `readtext` on 8/8, but there was no measurable gain over the
  cap alone: 56.1 s for all eight with `readtext`, 55.5 s with parallel box reading (single scans 5.5-8.3 s
  either way). Uploads through the API with it in place took 8.6-12.3 s each (6 uploads, same line counts as
  before). The code was removed; the thread cap remains the fix. What is left is mostly finding the boxes
  (5-6 s), which more threads do not shorten. Earlier single-scan figures that suggested about 1 s saved were
  within the run-to-run noise. Not yet checked: other hardware, containers with a CPU limit, Devanagari
  models, the semantic matcher sharing PyTorch's thread setting.

### O13. Progress stream gives up after 120 s (fixed 2026-12-09)
- The server closed the stream 120 s after the client connected, while reading alone may take that long.
  `SSE_TIMEOUT_SECONDS` now defaults to 600. Both clients still show their "taking longer" notice after 90 s
  without an event, keep the connection, and update when the result arrives.
- Not checked with a real document slower than 120 s.

### O2. Email delivery unverified
- The Gmail token exchange succeeds and `GET /api/v1/kadi/auth/config` returns `email_delivery: true`.
  No message has been sent, so delivery, spam placement and the links inside the mail are untested.
- **Next:** with the owner's approval, sign up with an address they control and follow the link.

### O3. Identifiers not redacted (fixed 2026-12-08 on `phase1/privacy-redaction`)
- Labelled UHID, MRN, bill, invoice, claim, policy, admission, registration, member, IP and OP numbers are now
  masked, and document text is masked before either Groq call. The patient name is read locally.
- **Extended 2026-12-10 (`fix/redact-identifiers`):** patient, hospital, IPD/OPD and "Reg." numbers, CCN,
  pre-authorisation, TPA, health and ration card, PM-JAY beneficiary, URN, lab, sample, employee, voter ID,
  passport and driving-licence numbers are masked too. "Ref No" is left alone: denial letters use it for IRDAI
  circular references, which BimaNyay needs.
- **Still open:** a name or number with no recognised label (or labelled only "Ref No") is not masked; text sent to Groq is masked for
  direct identifiers only, not anonymised. Not checked with a live Groq call or real documents.

### O4. Gmail token lifetime
- The Google OAuth app is in Testing mode, where refresh tokens expire after 7 days. This one was created on
  2026-12-05, so expect mail to stop around 2026-12-12 (the exam was recorded as 2026-12-10).
- Publishing the app needs a home page and a privacy policy URL. The web app has no privacy policy page.

### O5. Health check does not show a dead AI service
- `/health` reports `groq_configured: true` when a key is present, whether or not calls work. Every call
  failed with HTTP 403 (F8) while health looked normal and the app quietly used the rules.

### O6. Scripts that would send real email
- With `MAIL_TRANSPORT=gmail_api` in `.env`, `scripts/evaluate_synthetic_docs.py` and the browser tests'
  global setup create accounts with invented addresses, which would be mailed.
- **Workaround:** start the API with `MAIL_TRANSPORT=disabled`, check `email_delivery` is `false`, restore after.

### O7. Landing page colour contrast
- `/` fails on desktop and phone: 3 elements, for example `.is-selected > .lp-status-overcharged.lp-status`
  (`tests/e2e/specs/public.spec.ts`). This is 2 of the 3 browser test failures.

### O8. Settings that never reach the containers
- No Compose file mentions `OCR_LANGUAGES`, `DOCUMENT_SIGNING_SECRET` or `DEMO_DOCUMENTS_DIR`, so values in
  `.env` have no effect on the stack. The API log therefore warns that the signing secret is the insecure
  development default.

### O9. Dialysis wrong flag
- Plain-text variant only: 1 wrong flag, with AI on and with rules only. PDF, scan and photo have none.

### O10. AI connection error
- One extraction in the scored run fell back with `LlmConnectionError`. Seen once; cause not investigated.

### O11. Names in table layouts
- Rule-based patient name extraction needs a colon or dash after the label, so it returns nothing for table
  layouts. Such names are still redacted.

### O12. Tracing start-up error
- API start-up logs `ERROR HTTPXClientInstrumentor only instruments "httpx >= 0.18.0", but no installed
  version was found`, so `httpx` calls are not traced. No 4xx or 5xx lines in the current API log.
- The same log warns about the default signing secret (O8), default database credentials and
  `CLINICAL_DEMO_MODE` being on. All three are acceptable locally and not for a deployment.

### Test and tooling problems
- **T1.** From `apps/api`, `tests/chaos/test_test_infrastructure.py::test_two_sessions_do_not_share_a_database_file_name`
  fails because `tests.conftest` resolves to `apps/api/tests`. It passes from the root. Not a product fault.
- **T2.** From the repository root, `test_importing_telemetry_does_not_import_opentelemetry_sdk` fails, and the
  root `.env` (live Gmail and Groq credentials) is loaded. So neither folder runs the whole suite cleanly, and
  a root run without `MAIL_TRANSPORT=disabled GROQ_API_KEY=` can reach live services.
- **T3.** `ci_guardrails.py` reports "Potential real Groq API key detected in .env". The key is meant to be
  there; `.env` is gitignored, untracked and in no commit. The script scans it anyway, so it cannot pass locally.
- **T4.** Deprecation warnings: `torch.ao.quantization` (removed in torch 2.10, used by EasyOCR) and `httpx`
  with Starlette's test client.

## Not verified (gaps, not known failures)

- The native mobile app has never run on a device or emulator.
- Discharge summaries, denial letters and prescriptions are not scored end to end.
- All document evidence is invented, clean and one page. No real documents have been tried.
- Government reference data is small. Hindi and Marathi text has had no human review.
- Nothing is deployed. See [readiness-2026-12-04.md](readiness-2026-12-04.md).
- All of this work is uncommitted (78 entries in `git status` before this file) and CI has not run on it.

## Fixed on 2026-12-04 and 2026-12-05 (in the working tree, uncommitted)

| ID | Failure | Fix |
|---|---|---|
| F1 | Table-layout bills read as 0 of 23 lines | `kadi/layout.py` and table rules: 23/23 lines, 15/15 problems on all variants |
| F2 | PIN code, diagnosis stage and header fields charged as bill lines | Line rules exclude them |
| F3 | Reading a line with 2,000 spaces took 11 s | Long whitespace is collapsed first |
| F4 | Patient names in table cells not redacted | Cells are joined so redaction labels match |
| F5 | Sign-up said "Could not reach the server" from `127.0.0.1` | The page moves to `localhost` |
| F6 | The new parser regressed an evaluation gate (PEA-027) | Table rule now needs a heading or a column gap |
| F7 | A port rewrite silently disabled the port exposure guard | Regexes repaired; a test caught it |
| F8 | Every Groq call returned HTTP 403 (error 1010) | A named `User-Agent` is sent |

More on most of these is in [troubleshooting.md](../development/troubleshooting.md) and PROJECT_CONTEXT Recent Changes.
