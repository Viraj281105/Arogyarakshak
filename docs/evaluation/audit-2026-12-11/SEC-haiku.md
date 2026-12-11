# SEC (Haiku 5.5 pass) — report

## Scope actually covered
- Read: audit-2026-12-11/BRIEF.md (hard rules, evidence levels, format).
- Read (targeted, no full dumps): apps/api/app/case_auth.py, auth_gate.py (header only), account_auth.py (cookie/principal), rate_limit.py, config.py (selected defaults and production validator), services/passwords.py, services/accounts.py (token, session, reset and claim paths), services/login_throttle.py (header), clinical/auth.py and clinical/reviewer_reviews.py (reviewer access), api/v1/endpoints/kadi/cases.py (upload), main.py (rate-limit middleware and production startup check), apps/web/app/layout.tsx and global-error.tsx (inline scripts).
- Scripted AST scans (read-only, scratch dir only): every route handler with a `{case_id}` path (48 handlers across 16 files) checked for an auth dependency in its signature; every route with no dependency at all.
- Commands run: git grep for injection sinks, `git grep -l` for key/secret identifiers, `git log --all -G 'gsk_[A-Za-z0-9]{20,}'`, `.venv/Scripts/pip-audit.exe -r apps/api/requirements.txt`, `npm audit --omit=dev` in apps/web.
- Not run: the test suite, any server, any HTTP request, Bandit/semgrep. No dynamic exploitation was attempted, so nothing is above evidence level C except the two audit tool results (D).
- Skipped: full read of services/accounts.py, login_throttle.py, rate_limit.py body, the claims/PDF signing code path, and the kadi ingestion parsers.

## Method
- Case authorisation: AST scan of decorators and signatures for `require_case_access` / `require_claimable_case`, then manual check of the three non-matching helper patterns (`_load_case_with_entities` in kadi/abdm, insights, resolution, which all also take the dependency).
- Secrets: identifier-only grep (values never printed; matches shown with `[REDACTED]`), plus a regex over full history for key-shaped literals.
- Injection: grep for `text(`, f-string/concatenated SQL, `subprocess`, `os.system`, `shell=True`, `eval(`/`exec(`, `dangerouslySetInnerHTML`, `innerHTML`.

## Summary
- Case authorisation: 0 of 48 case-scoped handlers lack the ownership dependency. All use `require_case_access` or `require_claimable_case` (claim route only) in their signature (SEC-01 is the only residual note).
- Passwords: scrypt N=2^15, r=8, p=3, 16-byte salt, 64-byte key, `hmac.compare_digest`, dummy verify on unknown user or throttle. Sound.
- Session and reset tokens: `secrets.token_urlsafe(32)` (256-bit), only SHA-256 stored, reset/verify tokens single-use via atomic UPDATE, expiry enforced, all sessions revoked on reset. Sound.
- Cookies: HttpOnly, SameSite=Strict, Secure default True (config.py:91).
- Rate limiter is in-memory, per-process, LRU-bounded at 5000 clients. X-Forwarded-For is ignored unless TRUSTED_PROXY_COUNT > 0 (default 0). Not spoofable at default.
- Uploads: 10 MB cap enforced (config.py:44, kadi/cases.py:114-122), extension allow-list only, no temp files written to disk in app code (grep: no NamedTemporaryFile, mkstemp, or 'wb' writes).
- Injection sinks: none found. The two `text(` calls use literal strings. `dangerouslySetInnerHTML` only carries static theme scripts.
- Secrets: no private-key or client_secret values found in tracked files (identifiers only). No key-shaped `gsk_` literal in any commit.
- Dependencies: pip-audit reported "No known vulnerabilities found". npm audit --omit=dev reported 0 vulnerabilities.
- Findings: 0 P0, 0 P1, 1 P2, 6 P3.

## Findings

### SEC-01  Case existence is distinguishable (404 vs 403)
- Severity: P3 / Class: Verified limitation / Evidence level: C
- Component & location: apps/api/app/case_auth.py:57 (`_load_case` raises 404 "Case not found"); `authorize_case()` raises 403 for a case owned by another account.
- Evidence: a signed-in user who guesses a case id gets 404 for a nonexistent id and 403 for an existing one owned by someone else. The docstring justifies this as "the case id is a 64-bit random value".
- Explanation: the oracle reveals existence only, not content. Brute force against 64-bit ids is not practical, and the global limiter (120/min/IP) also applies. Impact is low.
- Fix: return the same 403/404 for both cases, or accept and document the trade-off. Alternative: keep as is, and state the 64-bit assumption in ADR-029.

### SEC-02  Rate limiter is per-process and in-memory
- Severity: P3 / Class: Design concern / Evidence level: C
- Component & location: apps/api/app/rate_limit.py:41 (`_MAX_TRACKED_CLIENTS = 5000`), :109-113 (LRU eviction); main.py:236-241 (global middleware).
- Evidence: the module docstring says it is not shared across workers. Limits reset on restart.
- Explanation: consistent with ADR-019 (single process). It would stop being a limit if the API were ever run with multiple workers or replicas. LRU eviction also lets an attacker using many IPs (e.g. an IPv6 /64) push out other clients' counters.
- Fix: move the counter to PostgreSQL or Redis before any multi-replica deployment. Alternative: keep in-memory and add an assertion to the startup check that the worker count is 1.

### SEC-03  Behind a proxy, all clients share one auth-throttle bucket
- Severity: P3 / Class: Design concern / Evidence level: C (config) and E (deployment not checked)
- Component & location: apps/api/app/config.py:66 (`trusted_proxy_count: int = 0`), config.py:101 (`auth_rate_limit_per_minute = 10`), apps/api/app/api/v1/endpoints/accounts.py:75-79.
- Evidence: with the default of 0, `resolve_client_ip` returns the proxy's address for every request behind a single reverse proxy. The sign-in, registration and reset bucket then allows 10 attempts per minute for all users together.
- Explanation: this is a safe default (no spoofing) but an availability problem. Sign-in can be blocked for everyone by one attacker. Login throttling is keyed on (account, IP), so it is not affected the same way.
- Fix: document `TRUSTED_PROXY_COUNT` in the deployment docs and set it when behind a proxy. Alternative: key the auth bucket on account email plus IP.

### SEC-04  Document-signing secret default is accepted outside production
- Severity: P2 / Class: Unverified risk / Evidence level: C
- Component & location: apps/api/app/config.py:17 (`INSECURE_SIGNING_SECRET`), config.py:39 (default), config.py:166-167 (production check); apps/api/app/main.py:56-65 and :113 (startup refusal).
- Evidence: the default is a literal in source. `enforce_production_profile()` refuses to start only when `APP_ENV=production`. Any other value, including unset, starts with the public default.
- Explanation: anyone who reads the repository can compute the signature for the appeal PDF and claim pack. The check only protects deployments that set APP_ENV correctly. I did not run an exploit, so impact is unverified.
- Fix: refuse the default in every environment unless an explicit dev flag is set (e.g. `ALLOW_INSECURE_DEV_SIGNING=true`). Alternative: generate a random per-install secret into the local .env on first start.

### SEC-05  Upload type check is extension-only
- Severity: P3 / Class: Unverified risk / Evidence level: C
- Component & location: apps/api/app/api/v1/endpoints/kadi/cases.py:59-62 (allow-list), :102-107 (check), :114-122 (size cap).
- Evidence: the check uses `os.path.splitext(filename)`. The bytes are never sniffed, and the same bytes go to `parse_document` (apps/api/app/services/case_ingestion.py:195).
- Explanation: a file named `.pdf` with other content reaches the PDF parser. Size is capped, and no temp files are written to disk (good, BYOD rule holds). The parser-hardening risk is unverified.
- Fix: check magic bytes (`%PDF-`, PNG and JPEG signatures) against the extension before parsing. Alternative: run parsers in a subprocess with memory and time limits.

### SEC-06  Fourteen unauthenticated, non-case routes
- Severity: P3 / Class: Design concern / Evidence level: C
- Component & location: apps/api/app/api/v1/endpoints/billnyay.py:198, :212; dawacheck.py:78, :122; daavisetu/claims.py:249, :270; schemesetu.py:70, :246, :271, :295; kadi/cases.py:251, :264; clinical_demo.py:42; accounts.py:231 (public auth config).
- Evidence: these handlers take no principal and no case id. The consent module comments say they carry no case context. Several accept personal health or income fields in the body (schemesetu eligibility, daavisetu template inspect). Nothing in the handlers I read persists the body.
- Explanation: this matches the documented design. The risk is that a future change adds storage or case lookup here without an auth check. Global rate limit (120/min/IP) is the only control.
- Fix: keep a test that asserts the list of unauthenticated routes, so additions fail CI. Alternative: require a session for the schemesetu and daavisetu body endpoints.

### SEC-07  Reviewer credential lookup is a hash-equality query, not compare_digest
- Severity: P3 / Class: Improvement recommendation / Evidence level: C
- Component & location: apps/api/app/clinical/auth.py (the `require_reviewer` query on `credential_hash`, around lines 62-75).
- Evidence: `select(...).where(credential_hash == hash_credential(token))`. Elsewhere the code uses `hmac.compare_digest` (clinical/auth.py admin-key check).
- Explanation: an indexed lookup on a SHA-256 digest leaks no useful timing signal, so this is style consistency rather than a vulnerability. Reviewer assignment is enforced separately (clinical/reviewer_reviews.py:48).
- Fix: none required. Optionally add a comment saying the lookup is by digest on purpose.

## Things that are genuinely good (with evidence)
- Case authorisation is uniform: 48 of 48 case-scoped handlers take `require_case_access` or `require_claimable_case` in their signature (AST scan). Ownership uses `hmac.compare_digest` (case_auth.py, `authorize_case`).
- Password hashing: scrypt with OWASP-level parameters, salt and key sizes as above (services/passwords.py:21-24, :59-93; config.py:97-99), plus a rehash-on-upgrade path.
- Tokens: 256-bit `token_urlsafe(32)`, SHA-256 at rest, single-use reset and verify tokens via atomic UPDATE (services/accounts.py:233-245), session expiry and idle timeout (config.py:86-87), all sessions revoked on password reset (accounts.py:433-447).
- Login throttling keyed on (account, client IP) with a dummy verify so throttled attempts cost the same (accounts.py:252-273).
- Cookies: HttpOnly, SameSite=Strict, Secure by default (account_auth.py:43-52; config.py:91).
- No injection sinks found in apps/api/app or apps/web/app.
- No private keys or client secrets found in tracked files; no key-shaped `gsk_` literal in any commit.
- pip-audit and npm audit clean at the time of the run.

## Module verdicts (retain / improve / replace / remove)
- case_auth.py: retain. Improve SEC-01 error uniformity.
- rate_limit.py: retain for single-process; improve before any multi-worker deployment (SEC-02).
- passwords.py, accounts.py token paths: retain.
- config.py signing default: improve (SEC-04).
- kadi upload route: retain; improve with magic-byte check (SEC-05).

## Open questions / not verified
- Did not run the test suite or start the API. No behavioural test of any finding.
- Did not confirm the deployed APP_ENV, trusted proxy count, or whether a real DOCUMENT_SIGNING_SECRET is set in any environment. SEC-03 and SEC-04 depend on deployment config I did not inspect.
- pip-audit output was checked only at its summary line.
- Did not read the full claims PDF signing code, so SEC-04 impact on the signed PDF is inferred from config, not traced.
- Did not check `.gitignore` coverage of `.env`/`.secrets/` beyond confirming no such file is tracked.
- Test temp files (`test_temp_*.db`) were not observed in the repository root during this pass.
