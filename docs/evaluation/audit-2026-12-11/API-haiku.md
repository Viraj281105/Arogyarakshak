# API (input testing) — report

## Scope actually covered
- Read: `apps/api/tests/account_helpers.py`, `apps/api/tests/auth_test_client.py` (login/bearer pattern), `apps/api/app/api/v1/endpoints/kadi/cases.py` (create/upload/get/delete), `apps/api/app/case_auth.py` (`require_case_access`, `authorize_case`), `apps/api/app/main.py` (error handlers, lines 236-342), `apps/api/app/config.py` (settings names only), `apps/api/app/api/v1/endpoints/kadi/schemas.py` (`CaseCreate`).
- Grepped the v1 endpoints for `UploadFile` and route decorators (upload routes: `kadi/cases.py:90`, `daavisetu/claims.py:256,270,286`).
- Ran: `D:\FinalYearProject\Arogyarakshak\.venv\Scripts\python.exe -I probe.py` in-process (FastAPI `TestClient`, throwaway SQLite at scratch `probe.db`, `GROQ_API_KEY=""`, `MAIL_TRANSPORT=disabled`, `SESSION_COOKIE_SECURE=false`, cwd = scratch so no repo `.env` loaded). No network calls to localhost:47100-47110 (in-process only). Groq not called (log: "GROQ_API_KEY not configured... heuristic rule extraction").
- Skipped: daavisetu template upload, Bimanyay/Billnyay routes, cookie-authenticated (CSRF/Origin) paths, the rate limiter under load, concurrent-upload race for dedupe (P3 was sequential only).
- Script: (local scratch script, not kept); raw output: (not kept).

## Method
In-process black-box probing with two bearer-authenticated accounts (A, B) plus an anonymous client. Each probe records status and first 150 chars of body. Expected values are stated up front; pass/fail is mechanical.

## Summary
- 27 probe results: 24 pass, 3 fail (P2c, P2d-b, P2e-b).
- IDOR: B gets 403 on read, delete and upload to A's case; A's case survives B's delete. No cross-account access found (P1a-e).
- Unauthenticated, garbage cookie and garbage bearer all return 401 with `detail` + `message` (P4a-e).
- Size and empty limits enforced: 0 bytes -> 400, 11 MB -> 413 (10 MB default) (P2a, P2b).
- Same document twice in one case -> second call returns 200 `status: duplicate`, entity count unchanged (2 -> 2). Same bytes in a different case is accepted (P3a-d). This is intended per the code comment.
- Error shape: every collected 4xx/422 (13 responses, codes 400/401/403/404/413/422) has both `detail` and `message` (P5-all). Note: `message` is only populated for string details (main.py:333-336), and the 422 handler puts a fixed string in `message`; both pass the shape check.
- No leftovers: repo root `test_temp*` / `*.upload` set unchanged before and after (7 pre-existing `test_temp_*` files, none new). Scratch got only `probe.db`, `probe.py`, `results.json`.
- Input is not sanitized: fake `.pdf` accepted, raw client filename stored, raw `<script>` stored and returned in JSON.

## Probe table

| ID | Probe | Expected | Actual | Result |
|---|---|---|---|---|
| P1a | A uploads text bill to own case | 202 | 202 | PASS |
| P1b | B GET A's case | 403/404 | 403 "not available to the signed-in account" | PASS |
| P1c | B DELETE A's case | 403/404 | 403 | PASS |
| P1d | A re-reads case after B's delete | 200 | 200 | PASS |
| P1e | B uploads into A's case | 403/404 | 403 | PASS |
| P2a | 0-byte file | 400 | 400 "Empty document uploaded" | PASS |
| P2b | 11 MB file | 413 | 413 "exceeds the 10 MB upload limit" | PASS |
| P2c | fake `.pdf` (plain text bytes) | rejected (magic-byte check) | 202 accepted, queued for OCR | FAIL (API-01) |
| P2d | filename `../../evil.txt` | 202, name not used as path | 202; no file written (P6 clean) | PASS |
| P2d-b | traversal name in stored data | not stored raw | `evil.txt` present in GET case JSON; `filename` echoed in upload response | FAIL (API-02) |
| P2e | text with `<script>alert(1)</script>` | 202 | 202 | PASS |
| P2e-b | raw `<script>` in GET case JSON | escaped or absent | raw at `$.entities[0].name`, `$.entities[0].value`, `$.entities[1].value` | FAIL (API-03) |
| P2e-c | raw `<script>` in timeline JSON | absent | absent (timeline 200) | PASS |
| P3a-c | same bill twice, same case | 1st 202; 2nd duplicate; count unchanged | 202; 200 `duplicate`; 2 entities before and after | PASS |
| P3d | same bill in second case | 202 (no cross-case dedupe expected) | 202 | PASS (INFO) |
| P4a | no auth, GET case | 401 | 401 | PASS |
| P4b | no auth, POST case | 401 | 401 | PASS |
| P4c | no auth, upload | 401 | 401 | PASS |
| P4d | garbage `arogya_session` cookie | 401 | 401 | PASS |
| P4e | garbage bearer | 401 | 401 | PASS |
| P5a | unknown case id | 404 + detail + message | 404 `Case not found` (both keys) | PASS |
| P5b | `consent_opt_in: "yes"` | 422 + detail + message | 422 (both keys) | PASS |
| P5c | unknown route | 404 + detail + message | 404 (both keys) | PASS |
| P5-all | every collected 4xx has both keys | all ok | all 13 ok | PASS |
| P6 | leftovers in repo root / scratch | no new test_temp*/*.upload | none new | PASS |

## Findings

### API-01  Upload accepts any bytes under an allowed extension (no content sniffing)
- Severity / Class / Evidence level: P3 / Confirmed defect (validation gap) / A
- Component & location: `apps/api/app/api/v1/endpoints/kadi/cases.py:106-115` (extension allow-list only), `:90-100` upload route.
- Evidence: probe P2c, `fake.pdf` containing `this is plain text, not a PDF` with `application/pdf` returned `202 {"status":"processing",...,"filename":"fake.pd..."}`. The extension is the only check.
- Reproduction: `probe.py` section P2c.
- Expected vs actual: expected a 400/415/422 for bytes that are not a PDF; actual 202, queued for extraction.
- Root cause: validation uses the client-supplied filename extension and the client-supplied content type is ignored; no magic-byte check.
- Consequence: the text fallback runs on arbitrary bytes. Limited impact here (no execution path observed; BYOD transient handling still applies), but it weakens the documented "declared type" contract.
- Proposed fix: check magic bytes (`%PDF-`, PNG/JPEG/WebP/BMP signatures) and require UTF-8 decoding for `.txt`/`.csv`. Alternative: keep accepting, but return 422 from the parser path when it finds no text layer, so the user is told.
- Verification procedure: `probe.py` P2c should return 4xx; add a pytest in `apps/api/tests` for a `.pdf` with text bytes.

### API-02  Client filename stored and echoed verbatim
- Severity / Class / Evidence level: P3 / Confirmed defect (input not sanitized) / A
- Component & location: `apps/api/app/services/case_ingestion.py:166-171` (filename passed through), `:266` (`build_mentions(..., filename)`), `:294` (`extension` from filename); upload response includes `filename`.
- Evidence: probe P2d: upload with name `../../evil.txt` returned `202` with `"filename":"../../e...`; P2d-b: `evil.txt` present in `GET /api/v1/kadi/cases/{id}` JSON (stored in entity mentions).
- Reproduction: `probe.py` P2d / P2d-b.
- Expected vs actual: expected the name to be reduced to a basename and stripped of control characters before storage; actual raw value stored and returned.
- Root cause: no `os.path.basename` / sanitization on `UploadFile.filename`.
- Consequence: no path traversal observed. The file is never written to disk (P6: no new files in repo root or scratch). The risk is stored junk and a path-like string shown to the user. Not a confirmed vulnerability.
- Proposed fix: `PurePosixPath(filename.replace("\\", "/")).name`, cap length, drop control chars. Alternative: store only the extension and a hash, not the name.
- Verification procedure: `probe.py` P2d-b should not find `evil.txt` in case JSON.

### API-03  Markup from uploaded text is stored and returned raw in case JSON
- Severity / Class / Evidence level: P3 / Design concern (output encoding is left to clients) / A for the API response; E for the web rendering (not verified)
- Component & location: entities written by `apps/api/app/services/case_ingestion.py` and returned by `GET /api/v1/kadi/cases/{case_id}` (`cases.py:290-303`, `load_case_entities`).
- Evidence: probe P2e-b: uploaded `<script>alert(1)</script> Hospital bill total 500 INR` is returned raw at `$.entities[0].name`, `$.entities[0].value`, `$.entities[1].value`. The timeline endpoint does not echo it (P2e-c).
- Reproduction: `probe.py` P2e / P2e-b.
- Expected vs actual: a JSON API may return raw strings, but entity names built from document text should be treated as untrusted. Actual: raw markup is stored and returned.
- Root cause: entity extraction keeps the document text as the entity value without markup stripping or validation.
- Consequence: not exploitable on its own. `apps/web` uses `dangerouslySetInnerHTML` only in `app/layout.tsx` and `app/global-error.tsx` (grep), so the case view is probably safe under React escaping. Any other consumer (mobile, PDF/HTML export, email) that renders these values unescaped would be exposed. Not verified for those consumers.
- Proposed fix: normalise or reject markup in entity names/values at ingestion (strip `<`/`>` or HTML-escape before storage), and keep escaping at render time. Alternative: keep the raw text and add an explicit contract that clients must escape.
- Verification procedure: `probe.py` P2e-b should show no raw `<script>` in case JSON; grep web/mobile renderers for `dangerouslySetInnerHTML` / raw interpolation of entity fields.

### Not findings (passed, for the record)
- No IDOR on read, delete or upload between accounts (P1a-e).
- Duplicate detection per case works and leaves counts unchanged (P3). Duplicate responses return HTTP 200 while new uploads return 202; this is intended, not a defect.

## Things that are genuinely good (with evidence)
- Ownership check runs before any read or write, and the 403 message does not reveal the case (P1b, P1c, P1e).
- Size limit is read-bounded (`file.read(max+1)`), so an 11 MB upload is refused without buffering it all (`cases.py:118`; P2b 413).
- Uniform error envelope: every error path tested has both `detail` and `message` (`main.py:317-336`; P5-all).
- Auth failures are uniform 401 across missing, garbage cookie and garbage bearer (P4).

## Module verdicts (retain / improve / replace / remove)
- `kadi` upload route: retain the structure; improve validation (API-01, API-02).
- Error handling in `main.py`: retain.
- Case access (`case_auth.py`): retain.

## Open questions / not verified
- Web and mobile rendering of entity names/values (API-03) not checked beyond the `dangerouslySetInnerHTML` grep.
- Concurrent duplicate uploads (race between the duplicate check and the insert) not tested; probe was sequential.
- daavisetu template upload (`claims.py:256-290`) and other upload-like routes not probed.
- Cookie-based (CSRF/Origin) write paths not probed; all calls used bearer tokens.
- Rate limiter (`main.py:236`) not exercised; no 429 seen in ~40 requests.
