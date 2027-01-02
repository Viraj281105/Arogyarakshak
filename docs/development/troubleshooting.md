# Troubleshooting & Common Failure Modes

This document catalogs known failure modes, error messages, and verified solutions for **ArogyaRakshak**.

---

## 1. Environment & Dependency Issues

### `ModuleNotFoundError: No module named 'kadi'` (or `billnyay`, `schemesetu`, etc.)
- **Cause**: The monorepo packages have not been registered as editable packages in your active Python virtual environment.
- **Remedy**: Run editable installs from root:
  ```bash
  pip install -e packages/kadi
  pip install -e packages/billnyay
  pip install -e packages/daavisetu
  pip install -e packages/schemesetu
  pip install -e packages/dawacheck
  ```

### `python.exe: No module named pytest`
- **Cause**: Using a global Python installation (e.g. Python 3.14) instead of the project virtual environment (Python 3.11) where testing dependencies are installed.
- **Remedy**: Verify your virtual environment is active:
  ```bash
  # Windows PowerShell:
  .venv\Scripts\Activate.ps1
  # Linux/macOS:
  source .venv/bin/activate
  ```

---

## 2. Database & Connection Issues

### `sqlalchemy.exc.OperationalError: could not translate host name "postgres" to address`
- **Cause**: The default `DATABASE_URL` points to `postgres:5432` (the Docker network service name). When running `apps/api` locally outside Docker, `postgres` cannot be resolved.
- **Remedy**: In your local `.env`, configure `DATABASE_URL` to point to `localhost`:
  ```env
  DATABASE_URL=postgresql://arogyarakshak:arogyarakshak@localhost:47107/arogyarakshak
  ```

### `psycopg2.OperationalError: Connection refused (port 5432)`
- **Cause**: The PostgreSQL container is not running.
- **Remedy**: Start the database service:
  ```bash
  docker-compose up postgres -d
  ```

---

### Browser shows "blocked by CORS policy" for API calls that work in curl
Seen 2026-11-25 during the transformation QA sweep (many page loads in a short time). The API log showed
`429 Too Many Requests` for those requests. Cause: the rate-limit middleware was registered after `CORSMiddleware`,
and Starlette makes the last-registered middleware the outermost, so the limiter answered before CORS could add its
headers; the browser then reported a CORS failure and the web app could not read the 429.
**Fixed 2026-11-25** (`apps/api/app/main.py`): the limiter is registered before CORS, so CORS wraps it; 429s carry
`Access-Control-Allow-Origin` and expose `Retry-After`, and preflights no longer spend the caller's budget
(`tests/test_rate_limiting.py`). If you still see this, check the API log for 429 first, then `CORS_ORIGINS`.

## 3. Groq API & LLM Issues

### `404/400 Error: Model 'llama3-70b' or 'llama-3.3-70b-versatile' is not found / deprecated`
- **Cause**: Calling deprecated Groq models. Groq deprecated Llama 3 70B/8B on June 17, 2026.
- **Remedy**: Ensure `.env` sets:
  ```env
  GROQ_MODEL=openai/gpt-oss-120b
  ```
  Check that your code reads `os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")`.

### `401 Unauthorized: Invalid Groq API Key`
- **Cause**: `GROQ_API_KEY` is missing or contains placeholder text.
- **Remedy**: Add a valid key from [console.groq.com](https://console.groq.com) into your `.env`.

---

## 4. Port Conflicts

| Port | Service | Conflict Resolution |
|---|---|---|
| `47107` | PostgreSQL | Set `POSTGRES_HOST_PORT` to a free port. |
| `47101` | FastAPI | Stop the other process. Changing the port also means `NEXT_PUBLIC_API_URL` (web) and `EXPO_PUBLIC_API_URL` (mobile). |
| `47100` | Next.js | Stop the other process. Changing the port also means `CORS_ORIGINS` on the API. |

---

### `import file mismatch` / "imported module ... is not the same as the test file we want to collect"
- **Cause**: `pytest.ini` collects `packages/*/tests` and `apps/api/tests` together, and those
  directories have no `__init__.py`, so two test files with the same basename collide
  (e.g. a Kadi `test_clinical_review.py` and the API's `test_clinical_review.py`).
- **Remedy**: give every test module a unique basename (the Kadi one is
  `test_clinical_review_domain.py`), then clear stale bytecode:
  `find . -name __pycache__ -path "*tests*" -prune -exec rm -rf {} +`.

### Clinical governance routes return `503`
- **Cause**: `CLINICAL_GOVERNANCE_ADMIN_KEY` is unset, which disables board seating,
  verification attempts and demo seeding by design (ADR-011).
- **Remedy**: set it to a long random value (and `CLINICAL_DEMO_MODE=true` only for local
  demos), restart the API, and send it as `X-Governance-Admin-Key`.

### DawaCheck shows a medicine as "not benchmarked" after transcription resolved
- **Cause**: two readers agreed, but their reading could not be placed into the extracted
  entry (e.g. the uncertain line carried more than the entry, or the reading named no drug). The entity records
  `human_transcription.status = "NOT_APPLIED"` and is deliberately kept unsettled (ADR-011).
- **Remedy**: confirm the medicine with the dispensing pharmacist, then have the case holder
  flag the whole entry (`POST .../transcriptions`, `field_type: MEDICINE_NAME`) so two readers
  read it in full; a later partial reading will not clear the state. Do not "fix" this by
  falling back to the OCR name; that is the defect this state prevents.

### DawaCheck says "Unclear on the document — not yet read by a human" but no task exists
- **Cause**: an uncertain OCR reading could not be linked to exactly one medicine — it named
  several (`AMBIGUOUS`), only resembled the extracted name (`POSSIBLE_MATCH`, typical after an
  LLM spelling correction), was beyond the 10-task cap (`OVER_CAP`), or matched nothing while
  this medicine's name is absent from the clearly read text (`UNGROUNDED`). The medicine is
  held back in `meta.ocr_uncertainty` by design (`clinical-review.md` §10).
- **Remedy**: press "Ask for a human reading of this entry" (whole-entry flag) and have two
  readers read it; only a whole-entry reading clears the state.

### Two different medicines ("Pan 40", "Pan-D") appear as one entity
- **Cause** (fixed 2026-09-27): entity resolution treated a variant letter on one side as a
  missing qualifier and merged them. Medicines now conflict on a one-sided variant letter.
- **Remedy**: cases created before the fix keep the merged entity; delete and re-upload.

### DawaCheck says "Cannot compare reliably" for a correctly read medicine
- **Cause** (ADR-012): the price basis is unknown or contradictory — the bill line does not
  say whether the amount is for one tablet, a strip or several units; a strip price has no
  pack size; the manual check was declared "per tablet" but the name says "(15s)"; or the
  bill describes an injection while the reference ceiling is for a tablet.
- **Remedy**: use the manual check with the correct basis ("One strip" + units in it). Before
  ADR-012 such lines were compared as if per tablet and showed absurd overcharges
  (e.g. +1,335% for a strip of Dolo 650).

### BillNyay says a room/ICU/consultation line "was not compared"
- **Cause** (ADR-012): the CGHS rate is per day / per visit / per bottle and the bill line
  does not state how many ("ICU 18500"). "Room Rent 3 days 13500" is compared as 3 days.
- **Remedy**: expected. The patient can ask the hospital for the day/visit count.

### A request works in the tests but returns 500 on Postgres (foreign-key violation)
- **Cause**: rows referencing another row by a plain foreign key (no ORM relationship) were
  added in the same flush; SQLAlchemy may insert them first. SQLite ignored it because
  foreign keys were off in tests; Postgres rejects it. Found in the release-candidate
  Postgres run: DaaviSetu's doctor-confirmation request (`clinical.service.create_review`).
- **Remedy**: `await db.flush()` after adding the parent. The test engine now runs
  `PRAGMA foreign_keys=ON` (`apps/api/tests/conftest.py`) so this class of bug fails locally.
  Validate against Postgres with `scripts/demo_runtime_smoke.py`.

### Demo controls: "Demo operations are disabled" / reviewer token invalid after a reset
- **Cause**: `CLINICAL_DEMO_MODE` off, `APP_ENV=production`, or no
  `CLINICAL_GOVERNANCE_ADMIN_KEY`; every reset issues new demo credentials.
- **Remedy**: set the variables and restart the API; copy the credentials again from the
  Demo controls panel (they are never stored).

### The web file picker does not offer `.txt` demo documents
- **Cause** (fixed): the picker accepted only images and PDFs although the API accepts
  `.txt`/`.csv`. `DOCUMENT_ACCEPT` in `DocumentUploader.tsx` now lists them.

### Line endings flip to CRLF after a scripted edit on Windows
- **Cause**: Python `open(path, "w")` without `newline=""` writes CRLF on Windows; a
  regex-based web test failed on it. `.gitattributes` mandates LF.
- **Remedy**: write with `newline=""`, or run `sed -i 's/\r$//' <file>`; `git diff --stat`
  showing whole-file changes is the tell.

### Mobile screen says "Processing is taking longer than expected."
- **Cause**: no processing event arrived for 90 s (hung or dropped stream), or the server
  sent `timeout`. The app never assumes completion.
- **Remedy**: press "Refresh status": the stream is reopened; the server replays the
  status or reports `idle` if nothing is being processed (e.g. after an API restart —
  processing status is held in memory by one process).

### Safety banner says "Safety check unavailable"
- **Cause**: the safety rules could not be evaluated (`status: UNAVAILABLE`) or the request
  failed. This is deliberately different from "no escalation".
- **Remedy**: check the API log for "Clinical safety evaluation failed" and the database.

### Scenario C demo upload runs real OCR instead of the fixture
- **Cause**: `CLINICAL_DEMO_MODE` is off, or the uploaded file is not byte-identical to
  `demo/documents/C_prescription_uncertain.png` (the replay matches its SHA-256).
- **Remedy**: enable demo mode and upload the committed file unmodified; if the image was
  regenerated, update `DEMO_PRESCRIPTION_SHA256` in `app/clinical/demo_ocr.py`.

### A safety escalation disappears after a rule is re-versioned
- **Cause**: full-text scan results carry forward to the new ACTIVE version only for terms
  it still lists. If the board removed the term, the escalation is correctly dropped.
- **Remedy**: check the new version's `trigger.match_any`; terms added later are checked
  only against entities and the 1,000-character excerpt of earlier uploads.

### `lint-imports` reports a broken contract
- **Cause**: a module imported something its layer may not (e.g. a service importing a route
  module, or one domain package importing another). The output shows the import chain.
- **Remedy**: move the shared code down a layer (`docs/architecture/module-boundaries.md`).
  `test_architecture.py` failing instead means a new module is not listed in `.importlinter`.
- **`kadi-llm-and-privacy-below-root` broken, or `packages/kadi/tests/test_package_layering.py`
  failing**: something in `kadi/llm` or `kadi/privacy` imported a Kadi root module (for example
  `kadi.redaction` or `kadi.extraction`), re-creating the package cycle fixed by ADR-027. Import
  redaction from `kadi.privacy.redaction`, or move the shared code down into `kadi/privacy`.

### `test_upgrade_to_head_matches_models_exactly` fails
- **Cause**: `app/models/` changed without an Alembic revision.
- **Remedy**: `cd apps/api && alembic revision --autogenerate -m "..."`, review, commit
  (`docs/operations/database-migrations.md`).

### `test_live_schema_equals_the_reviewed_contract` fails
- **Cause**: the API contract changed (a route, a model, or a framework upgrade).
- **Remedy**: if intended, `PYTHONPATH=apps/api python scripts/export_openapi.py` and review
  the diff (`docs/api/compatibility.md`). A test that mounts a temporary router must restore
  `app.router.routes` and reset `app.openapi_schema` (FastAPI 0.13x+ wraps included routers).

### The API exits at start-up with "Refusing to start under APP_ENV=production"
- **Cause**: a development default is still set; the log names each one.
- **Remedy**: set a ≥ 32-character `DOCUMENT_SIGNING_SECRET`, real database credentials, an
  explicit `CORS_ORIGINS`, `SCHEMA_MANAGEMENT=migrate|none`, `CLINICAL_DEMO_MODE=false`.

### `/health/ready` returns 503
- See `docs/operations/runbook.md` — `database:false` is connectivity, `schema.ok:false` is
  migrations.

### After an API restart the progress screen says processing was interrupted
- **Expected** (ADR-019): the document was being processed when the process stopped and was
  never stored. Upload it again.

---

### Full stack: Postgres cannot bind its host port, or the hub's code analysis links give 404
A Postgres installed on the host usually owns `5432`, so `docker-compose.stack.yml` publishes `5434`;
change it with `POSTGRES_HOST_PORT`. The report viewers (`repo.analysis.html`) are git-ignored: on a
fresh clone re-run Archify (`docs/architecture/code-analysis/README.md`).

## 5. Frontend & Next.js Issues

### `npm run lint` fails on React 19 / Next.js dependencies
- **Cause**: Outdated global Node modules or conflicting lockfiles.
- **Remedy**: Clean and reinstall dependencies:
  ```bash
  cd apps/web
  rm -rf node_modules package-lock.json
  npm install
  npm run lint
  ```

### `next build` / `next dev` stops with `Error [SecurityFatalError]: Your version of Next.js is affected by a known security vulnerability`
Investigated 2026-11-23 (Wave 3, decision B2) against the installed `next@16.4.2` code. **This is not a random flake.
It is Next's agent upgrade reminder reporting real advisories.**

- **What triggers it** (`node_modules/next/dist/lib/upgrade/nudge.js`, `prepare-upgrade.js`): `experimental.agentUpgrade`
  defaults to `'security'` from Next 16.4.0 (`dist/server/config-shared.js`). At the end of `next build` (and during
  `next dev`) Next POSTs `{"next":["16.4.2"]}` to the npm advisories endpoint
  (`https://registry.npmjs.org/-/npm/v1/security/advisories/bulk`, inside the project's npm-registry boundary) and
  checks the installed version against the returned ranges. If it is affected **and** `@vercel/detect-agent` finds a
  coding agent (env vars such as `CLAUDECODE`, `CURSOR_AGENT`, `CODEX_SANDBOX`, `GEMINI_CLI`, `AI_AGENT`), it throws an
  error named `SecurityFatalError` with exit code 1, after the build output has been written.
- **Why it looked intermittent**: the throw is gated by a retry receipt in `.next/cache/next-agentic-upgrade-retries/`.
  The first agent run writes a receipt and stops; a re-run within 5 minutes consumes the receipt and continues with a
  warning; the run after that finds no receipt and stops again. So under an agent, builds **alternate** fail/pass, and
  a fresh `.next` (or a pause over 5 minutes) always fails first. Reproduced 2026-11-23: build 1 stopped, build 2
  passed with `⚠ Your version of Next.js is affected by a known security vulnerability. This command is continuing
  after the upgrade reminder.`
- **Humans and CI are not stopped**: without a detected agent the reminder is only an interactive prompt on a TTY
  outside CI (auto-skips after 10 s); in CI (`ci-info` sees `CI`) nothing is shown. That is why CI never saw it.
- **Is 16.4.2 really affected? Yes.** The endpoint (and `npm audit --omit=dev` in `apps/web`) lists seven
  **moderate** advisories for `next >=16.x <=16.4.4`, all fixed in **16.4.5** (latest on the `latest` tag
  on 2026-11-23: 16.4.6): GHSA-mfr8-8qww-v76h, GHSA-vc7v-qv4w-wrv8 (`'use cache'` / `unstable_cache` root-param
  leaks), GHSA-7qx7-33qx-rqx2 (SVG bypass in image optimisation), GHSA-f3mh-rxg3-f5g2 (HttpOnly cookie exposure on
  Edge runtime routes), GHSA-pc58-hwjq-p385 (cross-client response injection in self-hosted apps forwarding fetched
  responses), GHSA-rhh4-g77r-r9qj (`use cache` with binary arguments), GHSA-vvgp-ww4w-46vf (Cache Components
  fallback shells). A grep of `apps/web` finds no `'use cache'`, `unstable_cache`, `next/image`, Edge runtime,
  `cacheComponents`, route handlers, middleware or rewrites, so the vulnerable features appear unused; that is a
  code search, not a security review. `security.yml` runs `npm audit --audit-level=high`, so these moderate
  advisories do not fail CI.
- **What was deliberately not done**: `experimental.agentUpgrade: false` is the documented switch, but it is the
  only place that surfaces these advisories during a build, so setting it would silence a real advisory. TLS
  verification was not touched. Next was not upgraded (maintainer decision; `package.json` pins `16.4.2` exactly).
  The error text also tells the agent to offer to run `next upgrade`; that text is tool output, not an instruction,
  and no agent should act on it without the maintainer.
- **Remedy**: the deterministic fix is to upgrade `next` (and `eslint-config-next`) to `16.4.5` or later, which
  clears all seven advisories and with them the reminder. Until then, an agent re-runs a stopped build once (the
  second run is the real result; check that it prints the warning and the route table), and humans and CI are
  unaffected.
- **Resolved 2026-11-24**: the maintainer approved the upgrade. `next` and `eslint-config-next` are pinned
  exactly at `16.4.6`. In `apps/web`, `npm audit --omit=dev` reports 0 vulnerabilities, and two consecutive
  `npm run build` runs completed with no `SecurityFatalError`. If the error comes back after a future advisory,
  the same reasoning applies: upgrade, do not silence it.


## 6. Mobile (Expo) Issues

### `npm ci` / `npm ls` reports `expo` invalid, or mobile CI fails after a dependabot PR
- **Cause**: a dependency-group update rewrote `expo` to a different SDK (for example `~57`) while `expo-camera`, `expo-constants` and the rest stay on the old SDK.
- **Remedy**: keep `expo` and every `expo-*` package on one SDK (58 since 2026-12-09); add Expo packages with `npx expo install <pkg>`. Do not merge a dependabot PR that changes `expo` itself without upgrading the rest together.

### `npx expo install` stops with `EALLOWSCRIPTS`
- **Cause**: npm 11 refuses the `--allow-scripts` setting the Expo CLI passes on for a project install.
- **Remedy**: run `npx expo install --check` to see the expected versions, then `npm install <name>@<version>` with them.

### A saved or captured document is not deleted after an upgrade
- **Cause**: since SDK 54, `deleteAsync`, `downloadAsync` and `cacheDirectory` work only from `expo-file-system/legacy`; some still type-check from the package root and fail only on a device.
- **Remedy**: import them from `expo-file-system/legacy` (`tests/fileSystemImport.test.ts` checks the two users).


## 7. Repo Tooling & Generated Files

### `npm run check:generated` (or the `foundation-checks` CI job) fails: stale generated/vendored files
- **Cause**: a generated or vendored file (design-token outputs, the OpenAPI-typed API client, shared i18n/shared-code copies in `apps/web` or `apps/mobile`) no longer matches its source of truth, usually because the source changed or someone edited the generated copy by hand.
- **Remedy**: from the repo root run `npm run generate`, review the diff, and commit the regenerated files. Never hand-edit generated or shared/vendored directories; change the source (for example `packages/design-tokens/tokens.json`) and regenerate.

### `npm run check:web-budget` fails
- **Cause**: a route exceeds the 170 KB initial-JS budget or its `KNOWN_VIOLATIONS` ceiling; or the ratchet reports a route that shrank to 170 KB or less ("remove it from KNOWN_VIOLATIONS"), or a map entry for a route that no longer exists (the check fails in both directions on purpose); or `apps/web/.next` is missing or a route has no client reference manifest (the check throws instead of passing).
- **Remedy**: build first (`cd apps/web && npm run build`) and see `docs/development/performance-budgets.md`. Do not raise a ceiling to silence it; delete the entries of routes that are fixed and lower ceilings of routes that shrank.

### Lighthouse CI step fails with an engines / Node version error
- **Cause**: `@lhci/cli` and the Lighthouse it bundles need Node 22.19 or newer. The Lighthouse step is in `web-ci` and has its own Node 22 setup step; the rest of `web-ci` and `foundation-checks` run on Node 20, and the `foundation-checks` `npm ci` prints harmless EBADENGINE warnings for `@lhci/cli`.
- **Remedy**: run `npx lhci autorun --config=apps/web/lighthouserc.json` under Node 22.19+ (CI does this in its own `setup-node` step). Chrome must be installed locally.

### Lighthouse CI fails on CLS (about 0.096 against a 0.1 limit)
- **Cause**: known WS0 regression, the self-hosted fonts swap in and push `ul.lp-assurances` on the landing page down. See "Known issue: CLS" in `docs/development/performance-budgets.md`.
- **Remedy**: add metric-matched fallback fonts (`size-adjust`) through the token pipeline, or fix it in the WS4 landing rewrite. Do not widen the 0.1 limit.

### `node --test packages/...` finds no tests on Windows, or `npm test` at the root runs nothing
- **Cause**: on Windows `node --test <directory>` and glob arguments do not expand the way they do on Linux.
- **Remedy**: run the root `npm test`, which discovers `scripts/tests/*.test.*` and `packages/*/tests/*.test.*` itself, or pass explicit file paths (`node --import tsx --test packages/i18n/tests/parity.test.ts`).

## Reading table-layout documents (2026-12-04)

### A bill laid out as a table gives no charges, or a postal code appears as a charge

PDF text layers and OCR return a table one cell at a time. `kadi/layout.py` puts cells that share a visual
row back on one line, with two spaces between columns (the redaction labels depend on that gap), before
`kadi/line_items.py` reads it. If a new layout is misread, print `parse_document(...)["full_text_content"]`
for an invented document of the same shape (never a real patient's) and add it to
`packages/kadi/tests/test_table_layout.py`.

Known limits: two columns of prose side by side are joined across the columns (two lists of charges are not, ADR-051); a quantity the OCR missed is
filled in only when amount ÷ rate is a whole number under a "Rate … Amount" heading; UHID, bill, claim and
policy numbers are not redacted (no redaction label covers them).

### Only some pages of a scanned PDF are read (ADR-051)

- **Cause**: at most `OCR_MAX_PAGES` pages (6) are read by OCR, within `OCR_DOCUMENT_BUDGET_SECONDS` (120). `skipped_reasons` in the result of
  `parse_document` says why a page was not read: `page_cap` or `time_budget` for these two limits, `not_examined` when looking at the pages alone took
  too long, `unsafe_page_image` when a page would need too much memory or drawing, `page_unreadable` when a page is damaged, and
  `picture_behind_text` when a page has text on top of a picture that was not read.
- **Fix**: upload the PDF in parts, or raise the limit in the environment of the API (at most 10 pages). `docker-compose.yml` does not pass these two
  settings on from `.env`, so add them to the `api` service in a Compose override file.

### Making a PDF fails with "uharfbuzz is not installed" (ADR-057)

- **Cause**: the environment is older than the dependency. ReportLab would misspell Hindi and Marathi without it, so no PDF is made.
- **Fix**: rebuild the API image, or `pip install -r apps/api/requirements.txt`. In new code use `kadi.pdf_text.Text`, never ReportLab's `Paragraph` or Helvetica.

### The person gets the standard letter although a model key is set (ADR-056)

- **Cause**: `ai_draft_blocked` is true when every draft held a detail without a source (the scorecard names it). It is false when the model was not asked: no insurer's decision, no
  treatment or no reason was read. After the daily limit of the free Groq tier (100 requests, about 20 to 30 letters) the model does not answer either.
- **Fix**: upload the insurer's letter, or a clearer copy of it. Do not loosen the check in `letter_gate.py` for a single wording without a recorded draft that shows the false alarm.

### A photo of a bill gives few lines or wrong amounts (ADR-051)

- **Cause**: the page could not be told from the table it lies on, the light is poor, or a sideways page was not turned.
- **Fix**: take the photo again in good light, upright, with the whole page on a darker surface. To look into it, make an invented bill of the same
  kind with `scripts/synthetic_corpus/bill_formats.py` and run `scripts/evaluate_bill_reading.py --only photo --show`. Never use a real patient's bill.

### A code stays in the name, or a name lost its first word (ADR-053)

- **Cause**: only the table tells a code from a name. A code stays when no heading names a code column and fewer than three lines begin with one, or when the heading of
  a photo could not be read. A first word goes when it stands in the code column and looks like the other codes.
- **Fix**: make an invented bill of the same shape, add it to `packages/kadi/tests/test_item_codes.py`, and change `kadi/item_codes.py`. Do not add patterns for
  single names.

## Sign-up or sign-in says "Could not reach the ArogyaRakshak server" (2026-12-04)

Check the page's address. Opened at `http://127.0.0.1:47100` with the API at `http://localhost:47101`, the
browser treats the two as different sites: the preflight is refused (`OPTIONS … 400` in the API log) and
the `SameSite=Strict` session cookie would not be sent even if it were allowed. The web app now moves such a
page to `localhost` (`canonicalPageUrl` in `apps/web/app/lib/apiBase.ts`). For any other address, add the
exact origin to `CORS_ORIGINS`; web and API must be the same site for the cookie.

## Every Groq call fails with HTTP 403 although the key is set (2026-12-05)

Groq's edge refused Python `urllib`'s default client name (`error code: 1010`). `kadi/llm/transport.py`
now sends `User-Agent: groq-urllib-client/1.0`. Because failures fall back to the rule-based path, the only
signs were the API log and lower quality output; `GET /health` still said `groq_configured: true`.
A 403 after this fix points at the key itself or the model permissions in the Groq console.

## 8. LLM Reliability & Evaluation Gate (ADR-024)

### Appeals/extraction suddenly all use the offline fallback although `GROQ_API_KEY` is set
- **Cause**: the model's circuit breaker is open after `LLM_BREAKER_FAILURE_THRESHOLD` consecutive timeouts, connection errors, 429s or 5xx responses; calls then fail fast to `GroqClientFallback` / the heuristic extractor for `LLM_BREAKER_RECOVERY_SECONDS` before one probe is let through. An exhausted `LLM_CASE_TOKEN_BUDGET` has the same visible effect for the rest of that BillNyay run. 401/400/404 responses do not open the breaker (check the key and `GROQ_MODEL` instead).
- **Remedy**: look for `Cloud inference call failed (LlmCircuitOpen)` / `(BudgetExceeded)` warnings in the API log (only the exception type is logged, never text). Fix connectivity or the Groq quota; the breaker closes on the first successful probe. Restarting the API also resets it. Optionally set `GROQ_FALLBACK_MODEL`.

### `LLM_*` settings in `.env` have no effect in a local (non-Docker) run
- **Cause**: `kadi.llm` reads the process environment, not the API's `.env` file.
- **Remedy**: export them, or start the API with `uvicorn app.main:app --env-file ../../.env`. Docker Compose forwards them already.

### Requests take much longer before falling back than they used to
- **Cause**: transient failures are now retried (`LLM_MAX_ATTEMPTS`, default 3, with backoff up to `LLM_BACKOFF_MAX_SECONDS`).
- **Remedy**: every call is bounded by `LLM_TOTAL_DEADLINE_SECONDS` (default 20 s) across all attempts and the fallback model; lower it for a tighter bound. `LLM_MAX_ATTEMPTS=1` restores the old single attempt. `LLM_TIMEOUT_SECONDS` only takes effect when set, and then lowers each attempt to `min(call-site timeout, LLM_TIMEOUT_SECONDS)` (it never raises the call sites' 10 s / 12 s). The breaker already stops retries while Groq is down.

### `eval-regression-gate` CI job (or `python scripts/check_eval_regression.py`) fails
- **Cause**: a headline metric of the offline Phase-4 harnesses dropped below `apps/api/app/evaluation/baseline/phase4_baseline.json`, or a dataset in `data/evaluation/` changed size (exit 1); or the baseline/report is structurally broken, e.g. a missing harness or a dataset without `"synthetic": true` (exit 2). The printed table shows each metric's baseline, current value and delta.
- **Remedy**: fix the regression. If the drop is an accepted, reviewed trade-off (or the dataset changed on purpose), regenerate the baseline with `python scripts/check_eval_regression.py --write-baseline apps/api/app/evaluation/baseline/phase4_baseline.json` and commit it with the reason. Improvements pass and are reported; raise the baseline the same way so they are locked in.

### A test fails with `RuntimeError: live network calls are forbidden in tests`
- **Cause**: `apps/api/tests/conftest.py` and `packages/kadi/tests/conftest.py` clear `GROQ_API_KEY` and replace `urllib.request.urlopen` with a guard for every test (AGENTS.md network rule). The LLM client turns the guard's error into an offline fallback, so usually the visible symptom is a fallback where the test expected live output.
- **Remedy**: give the test a fake transport — `kadi.llm.set_default_runtime(LlmRuntime(config=..., transport=fake))` — or patch `urllib.request.urlopen` in the test, and set a key with `monkeypatch` if the code path requires one. Never set a real key for tests.
---

## Observability stack (WS1, ADR-023)

### `GET /metrics` returns 404
`METRICS_ENABLED` is unset under `APP_ENV=production` (off by default there) or set to `false`. Set `METRICS_ENABLED=true` (and keep the port on loopback / the compose network).

### Prometheus target `api` is down
The API container must run with `METRICS_ENABLED=true` (the observability override sets it). For an API started on the host, nothing needs editing: the `api` job also targets `host.docker.internal:47101` (the other target shows as down in the Targets page, which is expected and does not alert).

### Grafana container exits immediately under `APP_ENV=production`
Intended: `GRAFANA_ADMIN_PASSWORD` is the development default or shorter than 12 characters. Set a unique value (`python scripts/observability_preflight.py` shows the same check).

### No logs in Loki
Logs are shipped only from containers using the `fluentd` driver (the `api` service in the override); a host-run uvicorn is not covered. The Docker daemon connects to `127.0.0.1:24224`, so the collector must be up (the driver is async, so the API still starts without it, and `docker compose logs` keeps working).

### Traces missing
`OTEL_ENABLED` must be `true` and `OTEL_EXPORTER_OTLP_ENDPOINT` must reach the collector's OTLP/HTTP port (`http://otel-collector:4318` in Compose, `http://127.0.0.1:47108` from the host). The log line `OpenTelemetry tracing enabled` confirms the setup; `trace_id` is `null` in JSON logs when no span is active.

## Error responses (Wave 2, stream G)

### An upload fails with `507` "The server cannot accept this upload right now"
The API's scratch space is full (ENOSPC/EDQUOT/EROFS) while Starlette spooled a multipart body larger than 1 MiB to a temporary file. Free disk space on the API container's temp volume (or give it more); nothing was stored and the client can retry. Previously this was reported as `400 There was an error parsing the body`, which hid the fault from 5xx alerts. Documents are still never written anywhere else.

### A 500 has no request id, or the log shows `req=-`
Fixed: `RequestContextMiddleware` now answers unhandled exceptions itself, so 500s carry `X-Request-ID`, the hardening headers and a correlated log line. The log names the exception type, route template, correlation id (`error_id`, also in the response) and `file:line in function`, never the exception text (it can quote document content). Find the cause by searching the log for the `error_id`.

### Every error body is `{"detail", "message"}`
Including 429 (plus `retry_after_seconds`) and 500 (plus `error_id`).

### Two pytest runs at once fail with dozens of errors
Before Wave 2 stream G every run shared one `test_temp.db`, so two pytest processes in the same directory corrupted each other (95 failed / 83 errors was observed). The file is now `test_temp_<pid>.db` (see `apps/api/tests/conftest.py`), created per process and removed when the session ends, so concurrent runs are safe. Leftover `test_temp*.db*` files from a killed run are git-ignored and safe to delete.

## Accounts (ADR-026, Wave 3 MA)

### Signed in on the web, but the API answers `401` (or the cookie is never stored)
The session cookie is `__Host-arogya_session`: `Secure`, `SameSite=Strict`, `httpOnly`. Check, in order:
the web app sends requests with `credentials: "include"`; `CORS_ORIGINS` lists the web origin explicitly
(with the wildcard default, credentialed CORS is off and the browser drops the cookie); web and API are on
the same *site* (`localhost:47100` and `localhost:47101` are; two unrelated domains are not, and
`SameSite=Strict` will never send the cookie between them). On plain `http://` other than `localhost`,
browsers refuse `Secure` cookies: use HTTPS, or `SESSION_COOKIE_SECURE=false` for local development only.

### `403` "This request did not come from a trusted origin"
A state-changing request carried the cookie of a live session but its `Origin` is not in
`AUTH_TRUSTED_ORIGINS` or an explicit `CORS_ORIGINS`, and (outside production) not the API's own origin,
or it had no `Origin`. Under `APP_ENV=production` the API's own origin is never trusted automatically. Add the web app's
origin to `AUTH_TRUSTED_ORIGINS` (or `CORS_ORIGINS`). Mobile clients use `Authorization: Bearer` and are
not affected.

### A case that used to open with its token now answers `403` "…its case access token no longer works"
Sign-in is required (ADR-029). Case tokens open nothing except the claim route: sign in, then claim
an older case from the case desk. Cases created or claimed by another account answer `403`.

### Verification or password-reset emails never arrive
With the default `MAIL_TRANSPORT=disabled` nothing is sent; the log line
`Account email (reset_password) not delivered` confirms the request was handled. Configure Gmail
([email-gmail.md](../configuration/email-gmail.md), ADR-030). With `gmail_api`, look for
`Account email (...) was not sent: <ErrorType>`: `HTTPError` usually means a revoked or expired
refresh token (Google expires tokens of apps in "Testing" after 7 days). There is no retry queue;
request a new link.

### Every login from one machine answers `401` even with the right password
After `LOGIN_FREE_FAILURES` wrong passwords (including wrong current passwords on password change
or account deletion) from one client IP within `LOGIN_FAILURE_WINDOW_MINUTES`, attempts for that
account from that IP must wait 1 s, 2 s, 4 s, … (max `LOGIN_MAX_DELAY_SECONDS`), and an attempt
inside the wait gets the same generic `401`. The log shows `Sign-in for user USR-… from one client is
now slowed`. Wait a little (failures expire after the window), or sign in from another network. A
restart of the API also forgets the throttle (it is in memory). Behind a proxy, check
`TRUSTED_PROXY_COUNT`: without it every user shares the proxy's IP.

### The web app says it cannot reach the server, or nobody can sign in
The browser sends the session cookie only to an origin the API names. `CORS_ORIGINS` must list the
web origin; a wildcard `*` disables credentials (the preflight then lacks
`access-control-allow-credentials`). Default: `http://localhost:47100`. Open both web and API on
`localhost`: `127.0.0.1` is a different site and the `SameSite=Strict` cookie is not sent.

### A Hindi or Marathi screen shows an English sentence
Run `npx tsx scripts/i18n-keys.ts` in `apps/web`. A listed key needs an entry in both
`app/i18n/locales/hi.ts` and `mr.ts`. If nothing is listed, the text is a literal that bypasses
`tr()`, comes from the API, or is document content (docs/localization.md §4). In public copy,
`isIdentifier` in `publicCopy.ts` decides what is never translated; a text section sharing a name
with an identifier field was once skipped this way.

### The mobile i18n test fails after adding text
It names the file and line. Wrap the sentence in `tr()` (or `msg()` in a constant) and add Hindi and
Marathi to `src/translations/ui.ts`. A component that renders `tr()` text must call
`useTranslation()`. If the string is not user-facing, add it to the scanner's exclusions with a
reason rather than wrapping it.

### The phone build stops with "is left out of the release build"
The file named asks for a part of React Native that the build removes to save room (ADR-070). Delete that name from the list in
`apps/mobile/scripts/leave-out-parts.js`, start Metro once with `--clear`, and measure the bundle again: `FlatList` costs about 51 KB.
"Name the parts of react-native" means the file takes the whole module; import the parts by name instead.

### A Dependabot group update proposes a new `react-native` or `expo` version
Do not merge it. Every `expo-*` package and `react-native` move together with the Expo SDK. Take the
safe updates by hand (`npm update <name>` in the app) and close the rest.

### A bill line or medicine says "not compared", or a price needs updating

Only a name that identifies one official CGHS rate is compared, and only listed medicine strengths and plain
release forms (ADR-032). NPPA revises ceilings every 1 April; results say when a revision is due. To change a
value, cite the code or S.O. number and date in the row; `test_cghs_table.py` and `test_reference_currency.py`
check the rows, and the three table-dependent evaluation sets need relabelling and a new baseline.

### BimaNyay answers "More information needed" for a denial it used to call wrongful

Expected (ADR-033). A ground needs facts: for the moratorium, 60 months of continuous coverage **and**
`fraud_alleged: false`; `null` (not known) is not enough. Investigation-only, room-rent and delayed-intimation
denials state no ground by themselves. Add a provision to `catalogue.py` only after reading it at the source,
and record it in the ADR.

### Deleting a component fails the web tests with "no translation is left over"

`tests/i18n.test.ts` requires every Hindi and Marathi entry to be used. Remove the entries the deleted file
alone used from `app/i18n/locales/{hi,mr}.ts`.

### `npm test` in `apps/mobile` passes but `tsc` fails on a file under `apps/web`
Mobile parity tests import web modules, so those modules are type-checked with the mobile settings.
Keep dynamic `import()` out of them (that is why `i18n/load.ts` is separate from `i18n/format.ts`).

### Scanned or photographed bills take minutes to read

PyTorch starts one thread per logical processor, and on a 24-thread machine EasyOCR's recognition step then
spends its time with threads waiting for each other (about 270 s a scan, against 6-9 s with 4-16 threads). Not
fixed in code yet. To work around it, give the `api` service `OMP_NUM_THREADS=8` in a Compose override file;
Compose does not pass the value through from `.env`. Measurements: `docs/evaluation/failure-register-2026-12-05.md`
(O1).

### "The server cannot be reached", or the DEMO banner vanishes, during a busy session
Cause: the API allows 120 requests a minute per client. A 429 on `GET /auth/me` was treated as "server
unreachable" and replaced a signed-in workspace with that message; a 429 on the demo status hid the DEMO MODE
banner and the operator controls, and each page change asked again. **Fixed 2026-12-10**: a signed-in workspace
stays signed in on 429 or 5xx, a first check retries (honouring `Retry-After`), and the demo status is asked once
per tab and retried (`apps/web/app/lib/session.ts`, `apps/web/app/lib/demoSession.ts`; tests in
`tests/workspace.test.ts` and `tests/demo_session.test.ts`). The one-off error seen in the browser walkthrough was
never reproduced; this is the cause found by reading the code. If it recurs, check the API log for 429.

### Demo credentials or the operator key are gone after loading a scenario
They were held by the Demo controls component, so any page change dropped them. **Fixed 2026-12-10**: they live in
the tab's memory (`lib/demoSession.ts`) until a reload or a new tab; they are never written to storage.

## Test runs

### A JSON body with the wrong `Content-Type` returned HTTP 500
The validation-error handler could not serialise the raw request body that Pydantic reports as the invalid input. Fixed in
`apps/api/app/main.py` (errors go through `jsonable_encoder`, bytes decoded); regression test
`apps/api/tests/test_validation_errors.py`. Found by Schemathesis.

### Browser tests fail at sign-up with `429`
Account routes allow `AUTH_RATE_LIMIT_PER_MINUTE` (default 10) per client address. Re-running the browser suite several
times a minute exhausts it; wait a minute, or raise the limit on a throwaway stack.

### Browser tests fail at sign-up with a mail error, or send real e-mail
With `MAIL_TRANSPORT=gmail_api` in `.env` the throwaway accounts would be mailed. Start the stack with
`$env:MAIL_TRANSPORT='disabled'` and check `/api/v1/kadi/auth/config` shows `"email_delivery":false` first.

### A scanned bill takes minutes to read
PyTorch defaults to one thread per logical processor, which is slower on many-core CPUs. `OCR_TORCH_THREADS` caps it
(default: the smaller of 8 and the CPU count); see `docs/configuration/environment-variables.md`.

### `mutmut` or `pip install --user` fails in the container
mutmut needs `fork()` (Linux), and the API image is a virtual environment that refuses `--user` installs; the script installs
into `/tmp/tools` instead. Shell scripts mounted from Windows must have LF line endings.

## Load testing with the synthetic corpus (ADR-039, 2026-12-15)

### A document fails with `KeyError: 'CASE-...'` in `case_ingestion._run_pipeline`
Under hundreds of documents in flight the in-process status log (`processing_status`, capped at 500 cases) dropped the
oldest case's log while its pipeline still ran, and the next `processing_status[case_id].append(...)` raised. Every
append now uses `setdefault`, so an evicted log is recreated. Regression test `apps/api/tests/test_case_status_log_eviction.py`.
Found by the stress run.

### `POST /api/v1/daavisetu/cases/{case_id}/claim` returns 500 (`duplicate key ... daavisetu_claims_pkey`)
Two causes, both found by the stress run. (1) Two submissions of the same form raced between "is there a claim?" and the
insert; the endpoint now catches the unique-key error and updates the other request's row
(`test_daavisetu_claim_double_submit.py`). (2) The reference was `CLAIM-` plus the first 8 characters of the case id,
which collides across cases; it now uses the first 16 (the whole suffix of a real case id). Existing rows keep the
reference they have.

### The stress run shows 503 on `letter.read`
The document reader runs one image at a time and answers "busy" (503, `Retry-After: 10`) when more are waiting. That is
the designed behaviour. Since 2026-12-15 the web and mobile apps retry by themselves: after a 503 they wait (web: the `Retry-After` seconds, kept between 2 and 15; mobile: 10 s, because the shared client does not pass the header on) and try again up to 2 more times, saying "The letter reader is busy with another letter. Trying again in N seconds", before they show the busy message and the Try again button. A 429, a dropped connection or any other error is shown at once, and leaving the screen ends the wait. A Hindi or Marathi photo holds the reader for about 10 s, so a queue of them takes longer to clear than the retries cover. It is not counted as a server fault in `ClaimFlowRouteErrors`, but
`DenialLetterOcrBusy` fires when it persists.

### The stress run fills the disk or is slow to start
The `large` profile is about 10 GB in the `synthetic_corpus_data` volume. Build `standard` (1.5 GB) instead, or remove the
volume with `docker compose -f docker-compose.yml -f docker-compose.testdata.yml down -v` (this deletes the test data only).

### A photographed rejection letter shows a wrong amount, or nothing, for a Hindi or Marathi letter
- **Symptom:** an amount such as `95` instead of `95,000`, or "We could not read text from this document" for a clear Hindi or Marathi photo.
- **Cause:** the OCR engine sometimes writes `95,000` as `95 , 000` or `95 000`; the reader joins a space-split group of three digits and leaves a number cut short by garbage (`32,BO0`) unread (`kadi/denial_letter/fields.py`, tests `test_denial_letter_ocr_slips.py`). Separately, the English OCR reader cannot read Devanagari (mean confidence about 0.25), so a Devanagari image is read a second time with the Devanagari reader when `OCR_FALLBACK_LANGUAGES` is set.
- **Fix:** for the first, nothing to do. For the second, build the image with the weights (`OCR_BAKE_LANGUAGES=en,hi,mr`, the `docker-compose.yml` default) and set `OCR_FALLBACK_LANGUAGES=hi,mr,en`. Without the weights the second pass is skipped silently and the first reading is kept. If **English** images then fail with "OCR models not installed", the image was built with an old `fetch_ocr_models.py` that skipped `english_g2.pth` when `hi` or `mr` was requested; rebuild with the current script (`ls /opt/easyocr/model` should show `craft_mlt_25k.pth`, `english_g2.pth` and `devanagari.pth`). Do not set `OCR_LANGUAGES=hi,mr,en` for this: it makes English letters worse. See `docs/evaluation/denial-letters.md`, last section. What the person is told for a poor photo depends on `note` in the response (`script_tried`, `script_not_enabled`, `low_quality`, `partial`); "not set up for Hindi or Marathi" means the second pass did not run, so check `OCR_FALLBACK_LANGUAGES` and the weights.

### An upload from the phone app fails at once, and the server sees no request
- **Symptom:** scanning a document or reading a letter fails on a phone, with "Could not reach the server" or a general error. Other calls work. Seen in 1.0.0-rc.3 to 1.2.0.
- **Cause:** since SDK 58 Expo replaces the phone's `fetch` with its own. That one refuses a form part of the shape `{ uri, name, type }` before it sends anything. Tests with a stand-in `fetch` did not notice.
- **Fix:** put a file into a form only with `await filePart(...)` from `apps/mobile/src/api/filePart.ts`, and give the call `UPLOAD_TIMEOUT_MS`. `tests/file_uploads.test.ts` checks this with Expo's own code. A `*.web.ts` file must not import the file it replaces: it would import itself.

### A bill line starts with its serial number ("5 X Ray Chest")
The table-row reader (`kadi/line_items.py`, `_SERIAL`) drops a serial only when a word follows it, so that
"2 D Echo" keeps its number. A word that opens with a single letter has to be listed there (X-ray, C-arm,
C-section are). Lines already stored keep the old name; upload the bill to a new case to re-read it.

### A request with `1e999` or `NaN` gave a server error
- **Symptom:** 500 from `/dawacheck/benchmark`, `/dawacheck/check-bill` and the SchemeSetu eligibility and income routes. Found on 2027-01-02, before any report.
- **Cause:** Python's JSON reader takes `1e999` as infinity and accepts `NaN`. Counting with them fails, and so does the 422 answer, because it repeats the input and JSON cannot write it.
- **Fix:** use `Number` from `app/api/contract.py` for every number in a request; it refuses both. The 422 handler in `app/main.py` writes them as text. Test: `test_infinity_and_nan_are_refused_not_a_server_error`.
