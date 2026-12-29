# ArogyaRakshak: Technology Stack and Project Reference

Everything the project is built from, with versions, and what each piece does here.
Written on 2026-12-06 from the repository files, lock files and the developer's `.venv`.

## 0. How to read the versions

Three kinds of version appear, because they are not the same thing:

| Label | Meaning | Where it comes from |
|---|---|---|
| **Declared** | What a manifest asks for (`==`, `>=`, `~`, `^`) | `requirements.txt`, `pyproject.toml`, `package.json` |
| **Locked** | The exact version an install reproduces | `package-lock.json` (JavaScript only) |
| **Dev venv** | What is installed in the developer's `.venv` (Python 3.11.9) | `pip list`, measured 2026-12-06 |

**Python has no lock file.** `apps/api/requirements.txt` pins its direct dependencies, but several packages in `packages/*/pyproject.toml` use `>=` ranges, so a fresh Docker build can resolve different versions from the dev venv (section 17 lists the differences found). JavaScript is fully locked (`lockfileVersion 3`).

Counts such as tests, endpoints and tables are as measured on 2026-12-04 or 2026-12-06 and will drift.

---

## 1. At a glance

ArogyaRakshak is a **bring-your-own-document** decision-support platform for patients and families in India. A person uploads a hospital bill, prescription, insurance denial or scheme details. The platform checks them against public reference data and drafts the next step. It does **not** store uploaded documents beyond the case session (ADR-003).

| Layer | Technology | Version |
|---|---|---|
| Backend language | Python | 3.11 (dev venv 3.11.9, Docker `python:3.11-slim`) |
| Backend framework | FastAPI + Starlette + Uvicorn | 0.148.0 + 1.9.0 + 0.34.3 |
| Data models | Pydantic | 2.14.1 (dev venv) |
| Database | PostgreSQL (image `pgvector/pgvector:pg16`) | 16 |
| ORM / migrations | SQLAlchemy async + Alembic | 2.0.38 + 1.14.0 |
| LLM | Groq, model `openai/gpt-oss-120b` (from `GROQ_MODEL`) | hosted service |
| OCR | EasyOCR on CPU PyTorch | 1.7.2, torch 2.14.1+cpu in Docker |
| Web | Next.js (App Router) + React + TypeScript | 16.4.6 + 19.2.4 + 5.9.3 |
| Mobile | Expo SDK + React Native | 52 (52.0.49) + 0.76.7, React 18.3.1 |
| Containers | Docker Compose, Kubernetes manifests (Kustomize) | Docker 29.7.2 on the dev machine |
| Observability | Prometheus, Grafana, Loki, Tempo, OpenTelemetry Collector | section 12 |
| CI | GitHub Actions | section 13 |

The five user-facing modules and the shared layer:

| Package | Role | Extra third-party dependencies |
|---|---|---|
| `kadi` | Shared layer: OCR, extraction, redaction, line items, entity resolution, retrieval, clinical review, LLM client | easyocr, opencv-python-headless, PyMuPDF, numpy<2, Pillow, reportlab and uharfbuzz (PDF text, ADR-057); optional sentence-transformers |
| `billnyay` | Hospital bill audit against CGHS rates, appeal and grievance drafting | reportlab |
| `daavisetu` | Pre-authorization form filling, readiness checks, claim package | reportlab, pypdf |
| `bimanyay` | Insurance denial audit, IRDAI-style appeals, grievance deadline tracking | none beyond pydantic |
| `schemesetu` | PM-JAY / MJPJAY eligibility, rule-based with a reasoning trace | none beyond pydantic |
| `dawacheck` | NPPA Schedule-I medicine price checks and generic mapping | none beyond pydantic |

All six Python packages are version `0.1.0`, require Python `>=3.11`, build with `setuptools>=61`, and are installed editable (`pip install -e`).

---

## 2. System architecture

```text
 Browser (Next.js 16)        Phone (Expo / React Native)
        \                          /
         \--  HTTPS / JSON / SSE  -/
                    |
        FastAPI app  (apps/api/app, one process, ADR-019)
         |  api/v1 routes (thin)  ->  services (shared use cases)
         |        |                         |
         |   domain packages (no web, no ORM imports; enforced by import-linter)
         |        kadi  <-  billnyay | daavisetu | bimanyay | schemesetu | dawacheck
         |
         +--> PostgreSQL 16  (SQLAlchemy async / asyncpg; Alembic migrations)
         +--> Groq API       (stdlib urllib, only external call for generation)
         +--> Gmail API      (optional, account e-mail, stdlib urllib)
         +--> Hugging Face   (optional, one-time model download for IndicSBERT)
```

Key rules, each enforced by a contract in `.importlinter` (run as `lint-imports`):

1. Domain packages never import the API app, FastAPI, Starlette or SQLAlchemy.
2. Kadi never imports a domain module.
3. The five domain modules never import each other; cross-module work goes through Kadi or `app/services`.
4. Code below the HTTP layer never imports route modules.
5. Route modules never import each other.
6. `kadi.llm` and `kadi.privacy` sit below the other Kadi modules (ADR-027).

The API runs as **exactly one process** (ADR-019). Progress streaming and the rate limiter are in memory, so `--workers`, replicas and autoscaling are not allowed.

---

## 3. Backend

### 3.1 Runtime and web layer

| Package | Declared | Dev venv | Role |
|---|---|---|---|
| fastapi | 0.148.0 | 0.148.0 | REST framework; OpenAPI 3.1.0 |
| starlette | 1.9.0 | 1.9.0 | Pinned explicitly because FastAPI's range admits releases with form-parsing DoS advisories (PYSEC-2026-249, PYSEC-2026-1941) that affect the upload routes |
| uvicorn[standard] | 0.34.3 | 0.34.3 | ASGI server, `--no-access-log` (raw paths contain case ids) and 20 s graceful shutdown |
| pydantic | `>=2.0.0` in packages | 2.14.1 (core 2.50.1) | Structured models between agents |
| pydantic-settings | 2.9.1 | 2.9.1 | Settings from environment (`app/config.py`) |
| python-multipart | 0.0.32 | 0.0.32 | File upload parsing |
| anyio | not declared | 4.15.1 | Pulled in by Starlette; pinned in the dev venv |
| h11, Jinja2, httpx | not declared | 0.16.0, 3.1.6, 0.27.0 | Transitive or test-only (httpx is the test client) |

- **API surface:** `docs/api/openapi.json` lists 113 paths and 126 operations: Kadi 75, DaaviSetu 14, BillNyay 9, SchemeSetu 6, BimaNyay 3, DawaCheck 3, health 3. Routes are versioned under `/api/v1/<module>/...`.
- **Streaming:** progress is sent as Server-Sent Events through a Starlette `StreamingResponse` (`text/event-stream`) in `endpoints/kadi/cases.py`.
- **Health:** `/health`, `/health/live` (no database, used by the container health check) and `/health/ready`. Prometheus metrics are served at `/metrics`.
- **Errors:** every error returns `{"detail": ..., "message": ...}` (`app/main.py`).

### 3.2 Database access

| Package | Version | Role |
|---|---|---|
| SQLAlchemy | 2.0.38 | Async ORM and engine (`app/database.py`) |
| asyncpg | 0.30.0 | Async PostgreSQL driver used by the API |
| psycopg2-binary | 2.9.10 | Synchronous driver used **only** by Alembic (ADR-020) |
| aiosqlite | 0.20.0 | SQLite driver for tests and local demo mode |
| alembic | 1.14.0 | Schema migrations; eight revisions: `0001_baseline` to `0008_two_billnyay_letters` |

The schema has **33 tables** (counted from the SQLAlchemy metadata: Kadi 24, BimaNyay 3, DaaviSetu 3, BillNyay 1, DawaCheck 1, SchemeSetu 1), every one prefixed by its owner (AGENTS.md naming rule):

| Prefix | Tables |
|---|---|
| `kadi_` (24) | account_tokens, case_action_events, case_actions, case_documents, case_entities, cases, clinical_audit_events, clinical_fact_confirmations, clinical_reviewers, clinical_reviews, clinical_statements, document_jobs, entities, module_insights, resolution_decisions, safety_rule_approvals, safety_rules, safety_scan_results, sessions, threshold_calibrations, transcription_assignments, transcription_submissions, transcription_tasks, users |
| `billnyay_` | appeals |
| `bimanyay_` | cases, grievances, timeline_events |
| `daavisetu_` | claims, institutions, playbooks |
| `dawacheck_` | generic_mappings |
| `schemesetu_` | case_profiles |

By default the API upgrades the schema at start (`SCHEMA_MANAGEMENT=migrate`). `apps/api/tests/test_migrations.py` fails when models and migrations disagree.

The Compose image is `pgvector/pgvector:pg16`, but **no vector search exists in the code**. No FAISS or pgvector query is implemented; the image only keeps that option open.

### 3.3 Accounts and security

| Concern | Implementation |
|---|---|
| Password hashing | Standard-library `hashlib.scrypt`, stored as `scrypt$n$r$p$salt$key`; parameters from `PASSWORD_SCRYPT_N/R/P` (ADR-026) |
| Sessions | Server-side rows in `kadi_sessions`; cookie `__Host-arogya_session`, `Secure`, `SameSite=Strict`; lifetime and idle timeout from env |
| Sign-in | Mandatory (ADR-029), with login throttling and an auth rate limit |
| Origin checks | `CORS_ORIGINS` explicit list (never a wildcard) and `AUTH_TRUSTED_ORIGINS` for cookie-authenticated writes |
| Account e-mail | Gmail API over stdlib `urllib` with OAuth refresh token; disabled unless all `GMAIL_*` values are set (ADR-030) |
| Case access | Per-case authorization (ADR-009), case ownership (ADR-026), 90-day retention sweep and erasure (ADR-010) |
| Rate limiting | In-memory, trusted-proxy aware (`app/rate_limit.py`) |
| Upload limits | Image size caps (8000 px side, 40 megapixels), OCR page cap (default 3, hard ceiling 10), decompression-bomb guard before decode |
| Prompt-injection | `kadi/injection.py` scan, `billnyay/agents/prompt_safety.py`, red-team set in `data/evaluation` |

### 3.4 Documents, PDF and reports

| Package | Declared | Dev venv | Used for |
|---|---|---|---|
| reportlab | `>=4.4.0` | 5.0.1 | Appeal, grievance, pre-authorization and claim-package PDFs |
| uharfbuzz | `==0.57.0` | 0.57.0 | Shapes Devanagari in those PDFs (ADR-057) |
| pypdf | `>=4.0.0` (daavisetu) | 6.20.1 | Reading and filling PDF forms |
| PyMuPDF | `>=1.23.0` (kadi); CI pins 1.24.1 | 1.28.2 | PDF text layer, page rendering for OCR |
| Pillow | `>=10.0.0` | 12.3.0 | Image dimension check before decoding |

### 3.5 Observability inside the app

| Package | Version | Role |
|---|---|---|
| prometheus-client | 0.26.0 | `/metrics`-style counters, histograms, latency metrics |
| opentelemetry-sdk | 1.45.2 | Tracing, loaded **only** when `OTEL_ENABLED=true` |
| opentelemetry-exporter-otlp-proto-http | 1.45.2 | OTLP over HTTP (no grpcio wheel) |
| opentelemetry-instrumentation-fastapi / httpx / sqlalchemy | 0.66b2 | Automatic spans |

Logs are JSON or text (`LOG_FORMAT`). Route templates are logged instead of raw paths so case ids stay out of logs (ADR-023).

---

## 4. Kadi: the shared intelligence layer

Everything that touches OCR, extraction, redaction, entity matching or cross-module case context lives in `packages/kadi` and is never duplicated in a module.

| Sub-package or file | Purpose | Technique |
|---|---|---|
| `ocr/ocr_parser.py` | Read scanned bills and letters | EasyOCR 1.7.2 on CPU; languages `en`, `hi`, `mr` from `OCR_LANGUAGES` (default `en`); weights baked into the image at build time, runtime download disabled |
| `pdf_text_quality.py`, `layout.py` | Decide whether a PDF has a usable text layer | PyMuPDF text and layout checks |
| `extraction.py` | Pull entities and line items from text | Groq call with rule-based fallback; sends the first 6,000 characters (see section 18) |
| `line_items.py` | Parse bill rows | Regular expressions and tables |
| `redaction.py`, `privacy/` | Mask personal data | Rule-based masking; privacy leaf package (ADR-027) |
| `resolution/` | Same entity across scripts and spellings | Rule-based Devanagari romanization, Indic-aware phonetic keys, edit-distance similarity, calibrated thresholds, optional IndicSBERT |
| `retrieval/` | Search within a case | Linear-time chunker and **BM25** with a folded-token tokenizer; no embeddings |
| `llm/` | Resilient Groq client | `urllib` transport, retry with backoff, circuit breaker, per-case token budget, optional cache and shadow runs (ADR-024) |
| `clinical_review/` | Human review, safety rules, transcription tasks | Rule lifecycle and approvals (ADR-011) |
| `graph.py`, `timeline.py`, `explanation.py`, `triggers.py`, `fhir_import.py`, `injection.py`, `resolution_tracking.py` | Case graph from rows, timeline, explain trail, triggers, FHIR import, injection scan | Plain Python over Postgres rows |

### 4.1 Optional semantic matching

- **Model:** `l3cube-pune/indic-sentence-similarity-sbert` (L3Cube Pune, CC-BY-4.0), run through `sentence-transformers` (`>=4.1.0,<5.0.0`), about 950 MB.
- **Off by default.** It turns on with `KADI_SEMANTIC_MATCHING=true` and downloads from the Hugging Face Hub on first use into the `hf_cache` volume (model weights only, never documents).
- It catches translations that spelling and phonetic rules cannot.

### 4.2 Python and numerical libraries

| Package | Declared | Dev venv |
|---|---|---|
| easyocr | `>=1.7.1` | 1.7.2 |
| opencv-python-headless | `>=4.8.0.0` | 4.11.0.86 |
| numpy | `<2.0.0` | 1.26.4 |
| scikit-image | transitive (EasyOCR) | 0.26.0 |
| scipy | transitive | 1.17.1 |
| torch / torchvision | `2.14.1+cpu` / `0.29.1+cpu` in `constraints-cpu.txt` | 2.14.1 / 0.29.1 (same since 2026-12-11) |

`apps/api/constraints-cpu.txt` pins the CPU-only PyTorch build from `https://download.pytorch.org/whl/cpu`. Without it pip pulls CUDA wheels (about 2.8 GB) that exhausted CI disk (issue #141). The minimum torch 2.6 also fixes CVE-2025-32434.

---

## 5. AI and machine-learning inventory

| Capability | What is actually used | Status |
|---|---|---|
| Text generation (appeals, grievance letters, entity extraction) | Groq chat completions, `https://api.groq.com/openai/v1/chat/completions`, model from `GROQ_MODEL`, default `openai/gpt-oss-120b` | Implemented. Without `GROQ_API_KEY` the code falls back to templates and regex |
| OCR | EasyOCR (CRAFT detector plus recognizers), CPU only | Implemented; Devanagari weights add about 215 MB |
| Phonetic matching | Own rule-based romanization and phonetic keys | Implemented. **Not** IndicXlit (it needs fairseq, which has no Python 3.11 wheels; issue #29 open) |
| Cross-lingual semantic matching | IndicSBERT through sentence-transformers | Implemented, optional, off by default |
| Search in a case | BM25 | Implemented |
| Eligibility reasoning | Deterministic rules with a trace | Implemented, no model |
| Medicine and bill price comparison | Dated reference tables (CGHS, NPPA) | Implemented, no model |
| Vector search (FAISS / pgvector) | none | **Not implemented** |
| IndicXlit, ONNX runtime, graph database, ZKP, RLHF | none | **Not implemented** |

AGENTS.md forbids the deprecated models `llama3-70b` and `llama-3.3-70b-versatile`; `kadi/llm/config.py` also rejects them. A fallback model can be set with `GROQ_FALLBACK_MODEL`.

The Groq transport uses the standard library only, with a plain client name and no personal data in the User-Agent. Groq is the only generation endpoint the application contacts.

---

## 6. Reference data and datasets

| File | Content | Used by |
|---|---|---|
| `packages/billnyay/billnyay/data/cghs_rates.json` | 48 CGHS package rows | BillNyay audit |
| `packages/billnyay/billnyay/data/cghs_full_tier1.json` | The full CGHS Tier I list, 1,998 rows, written by `scripts/import_cghs_rates.py` | BillNyay audit, after the 48 |
| `packages/billnyay/billnyay/data/cghs_other_cities.json` | The same 1,998 rows with Tier II and Tier III rates, and the cities the document names; same script | BillNyay audit, once the person names the city |
| `packages/billnyay/billnyay/data/cghs_aliases.json` | Spellings and phrases for the full list; not clinically reviewed | BillNyay matching |
| `packages/billnyay/billnyay/data/law_library.json` | Legal references for letters | BillNyay, BimaNyay |
| `packages/billnyay/billnyay/data/matcher_synonyms.json` | Bill-line synonyms | BillNyay matching |
| `packages/dawacheck/...` | 913 NPPA ceilings (`data/nppa_ceilings.json`), brand names for 11 products | DawaCheck |
| `data/raw/cghs_rates.pdf` (6.4 MB), `data/raw/devanagari_public_docs/` | Source documents | ingestion and OCR baselines |
| `data/evaluation/*.jsonl` (14 files) | **Synthetic** evaluation sets: price extraction, bill mapping, cross-lingual matching, OCR error rate, retrieval (corpus, queries, held-out), injection red team, letter grounding, anomaly, context reuse, Devanagari OCR | Evaluation harnesses |
| `demo/documents/` | Synthetic demo documents, every one labelled SYNTHETIC | Demo scenarios A to E |

Evaluation data is synthetic, and some sets were relabelled by an AI assistant, so the scores are not like-for-like.

---

## 7. Web client (`apps/web`)

| Item | Declared | Locked |
|---|---|---|
| next | 16.4.6 | 16.4.6 |
| react / react-dom | 19.2.4 | 19.2.4 |
| typescript | `^5` | 5.9.3 |
| eslint / eslint-config-next | `^9` / 16.4.6 | 9.39.5 / 16.4.6 |
| motion | 14.14.0 | 14.14.0 |
| lenis (smooth scroll) | 1.3.27 | 1.3.27 |
| lucide-react (icons) | 1.71.0 | 1.71.0 |
| @fontsource-variable/inter, manrope, jetbrains-mono | `^5.3.0` | variable fonts |
| @types/node, @types/react, @types/react-dom | `^20`, `^19`, `^19` | 20.19.43, 19.3.0 |
| tsx (test runner) | `^4.19.3` | 4.23.13 |

- **Rendering:** Next.js App Router; dev server `next dev -p 47100`; `tsconfig` strict with `moduleResolution: bundler`, target ES2017. **No Tailwind**: styling is plain CSS with design tokens from `packages/design-tokens`.
- **Routes:** `/`, `/help`, `/login`, `/register`, `/verify`, `/forgot-password`, `/reset-password`, `/app` with `/app/case`, `/app/case/[module]`, `/app/case/reports`, `/app/settings`, and `/review` (clinical review). `/clinical-review` redirects permanently (308) to `/review`; the merged pages (`/platform`, `/how-it-works`, `/security`, `/about`) redirect temporarily (307) to `/` and `/help` (ADR-052).
- **Rules enforced by ESLint:** animation libraries (`motion`, `framer-motion`, `lenis`, `gsap`) may only be imported inside `app/motion`.
- **Performance:** Lighthouse CI (`@lhci/cli` 0.17.0) with a mobile profile, LCP error above 2000 ms and warn above 1500 ms, CLS error above 0.1; a bundle-size budget script runs in CI.
- **Languages:** English first; Hindi and Marathi strings are flagged for native-speaker review.
- **Docker:** `node:20-alpine`, build then runtime stage, non-root user 10001, port 47100.

---

## 8. Mobile client (`apps/mobile`)

| Item | Declared | Locked |
|---|---|---|
| expo | `~58.1.1` | 58.1.1 |
| react-native | 0.88.1 | 0.88.1 |
| react / react-dom | 19.3.0 | 19.3.0 |
| react-native-web | `~0.21.4` | 0.21.4 |
| @react-navigation/native, native-stack, bottom-tabs | `^7` | |
| expo-camera / secure-store / file-system / sharing / haptics / font / constants / splash-screen / status-bar | `~58.0.x` | |
| react-native-screens / safe-area-context | `~4.30.1` / `~5.11.1` | |
| @expo-google-fonts | Manrope, Inter, JetBrains Mono (as the web; Fraunces and Plus Jakarta Sans removed 2026-12-07) | |
| typescript | `^5.3.3` | 5.9.3 |

- The **New Architecture** is the SDK default; bundle ids `com.arogyarakshak.mobile`; permission: camera only, with a message that images are processed in memory under the zero-retention policy; `expo-secure-store` holds the session.
- Screens: Home, SignIn, CameraScan, BillNyay, DaaviSetu, BimaNyay, SchemeSetu, DawaCheck.
- It is **not published** to any store. A browser preview is built with `npx expo export --platform web` and served from a `python:3.13-slim` container on port 47102 (not the native app).
- The `overrides` block pins `postcss ^8.5.28` and `@xmldom/xmldom ^0.8.15` inside `@expo/plist` for security advisories, and `minimatch ^11.0.8` inside `@expo/fingerprint` (added 2026-12-16; remove it once `@expo/fingerprint` itself asks for `minimatch` 11 or later).
- Upgraded from SDK 52 to SDK 58 on 2026-12-09. Not yet run on a device or emulator. React 19.3.0 here, 19.2.4 on web.

---

## 9. Shared TypeScript packages and root tooling

| Package | Purpose |
|---|---|
| `packages/design-tokens` | `tokens.json` source with contrast checks, generated into CSS and TypeScript |
| `packages/api-client` | Typed API client generated from the OpenAPI document (`openapi-typescript` 7.13.0) |
| `packages/i18n` | Shared translations |

The three are **vendored (copied)** into `apps/web/app/{generated,shared}` and `apps/mobile/src/{generated,shared}` (ADR-022). Never edit the copies; run `npm run generate`, then `npm run check:generated` fails if any copy is stale.

Root `package.json` (`arogyarakshak-tooling`, private, not a workspace): `@lhci/cli` 0.17.0, `openapi-typescript` 7.13.0, `tsx` ^4.23.15 (locked 4.23.15), `typescript` 5.9.3 transitive. Scripts: `generate`, `check:generated`, `test`, `check:web-budget`, `check:mobile-budget`.

---

## 10. Dev machine and runtimes

| Tool | Version here |
|---|---|
| Python (repo `.venv`) | 3.11.9 |
| Node.js | 24.19.0 (Docker and CI use Node 20; the mobile jobs and preview image use Node 22) |
| npm | 11.17.0 |
| Docker | 29.7.2 |
| SQLite (Python build) | 3.45.1 |
| OS | Windows 11 (PowerShell and Git Bash) |

Node 24 locally versus Node 20 in Docker and CI is a deliberate gap to keep in mind: a feature available only in Node 24 would pass locally and fail in CI.

---

## 11. Containers and deployment

### 11.1 Images

| Image | Base | Notes |
|---|---|---|
| API | `python:3.11-slim`, two stages | Build stage has `gcc` and installs wheels into `/opt/venv`; runtime has no compiler; user `app` (uid 10001); `HEALTHCHECK` on `/health/live`; port 47101; EasyOCR weights baked in (`OCR_BAKE_LANGUAGES=en` default, `en,hi,mr` adds Devanagari) |
| Web | `node:20-alpine`, two stages | Non-root uid 10001; `NEXT_PUBLIC_API_URL` inlined at build; port 47100 |
| Mobile preview | `node:20-alpine` then `python:3.13-slim` | Static export served by `http.server`; user 65534; port 47102 |
| Postgres | `pgvector/pgvector:pg16` | Volume `pgdata` |

### 11.2 Compose files

| File | Purpose |
|---|---|
| `docker-compose.yml` | postgres + api + web for local development (hot reload) |
| `docker-compose.demo.yml` | Switches web to the production runtime stage |
| `docker-compose.stack.yml` | One-command local stack with the mobile preview and a hub page (port 47103) |
| `docker-compose.observability.yml` | Monitoring stack (section 12) |

All published ports bind to **127.0.0.1 only**, inside the project's own block **47100 to 47110** (ADR-034):

| Port | Service |
|---|---|
| 47100 | Web |
| 47101 | API |
| 47102 | Mobile browser preview |
| 47103 | Hub page and reports |
| 47104 | Grafana |
| 47105 | Prometheus |
| 47106 | Alertmanager |
| 47107 | PostgreSQL (host debugging only) |
| 47108 | OpenTelemetry Collector (OTLP HTTP, 4318 inside) |
| 47109 | OpenTelemetry Collector (fluentd forward, 24224 inside) |
| 47110 | Expo dev server |

Older documents still say 8000 and 3000. They predate ADR-034.

### 11.3 Kubernetes

`infrastructure/kubernetes/` holds a Kustomize `base` (namespace, service account, API and web Deployments with `replicas: 1`, Services, NetworkPolicy), a migration `Job`, and an example overlay with an Ingress (ADR-021). It is **validated, not deployed**, and the images are placeholders (`arogyarakshak-api:replace-me`).

### 11.4 Policy as code

`infrastructure/policy` checks the manifests two ways: Rego (**OPA 1.22.4**) and generated **Kyverno** policies. The rules cover: no `:latest` or untagged images, loopback-only published ports, no Docker or container-runtime socket mounts, run as non-root, read-only root filesystem, and resource limits. Each rule has `good` and `bad` fixtures; the Kyverno CLI version is whatever `kyverno/action-install-cli@v0.2.0` installs. These tests run report-only in CI.

---

## 12. Observability stack (`docker-compose.observability.yml`)

### 12.1 Why it exists

A platform that reads medical documents and calls an outside language model needs answers to four questions without looking inside anyone's case: is the API up, is it fast enough, is the language model failing, and where did a slow request spend its time. The stack answers them with **metrics, logs, traces and alerts**, and all of it is **self-hosted** (ADR-023). Nothing is sent to a third-party monitoring service.

It is **optional and off by default**. It is an override file, so it is started on top of the base Compose file:

```powershell
python scripts/observability_preflight.py
docker compose -f docker-compose.yml -f docker-compose.observability.yml up -d
```

The preflight script refuses to continue when `APP_ENV=production` and the Grafana admin password is still the development default or shorter than 12 characters. The Grafana container applies the same check, so skipping the script only makes the failure come later.

### 12.2 The components, what each is for, and where it runs

| Component | Image | What it is for in this project | Host port | Config |
|---|---|---|---|---|
| **Prometheus** | `prom/prometheus:v3.5.0` | Stores **metrics** (numbers over time) by scraping the API's `/metrics` every 15 s; evaluates the SLO and alert rules; keeps 15 days | 47105 | `infrastructure/observability/prometheus/` |
| **Alertmanager** | `prom/alertmanager:v0.28.1` | Receives fired alerts from Prometheus, groups them by alert name and SLO, and shows them. **No notification channel is configured on purpose**, so alerts are only visible on its page and in Grafana | 47106 | `alertmanager/alertmanager.yml` |
| **Loki** | `grafana/loki:3.5.0` | Stores **logs**: the API's JSON log lines, searchable by `trace_id`, `request_id` and `level`. Single binary, filesystem storage, 7 days retention | internal | `loki/loki.yml` |
| **Tempo** | `grafana/tempo:2.7.2` | Stores **traces**: one record per request showing time spent in FastAPI, outgoing HTTP calls to Groq and SQL queries. Local storage, 7 days retention | internal | `tempo/tempo.yml` |
| **OpenTelemetry Collector** | `otel/opentelemetry-collector-contrib:0.128.0` | The **single intake point**. Receives traces (OTLP over HTTP, port 4318) and Docker's `fluentd` log output (port 24224), removes sensitive fields, then forwards traces to Tempo and logs to Loki | 47108 (OTLP), 47109 (logs) | `otel-collector/config.yml` |
| **Grafana** | `grafana/grafana:12.0.2` | The **screen**: four provisioned dashboards and a single place to search metrics, logs and traces. No anonymous access | 47104 | `grafana/provisioning/`, `grafana/dashboards/` |

Every container is started with `cap_drop: ALL` and `no-new-privileges`, every published port binds to 127.0.0.1, images are pinned by tag, and **the Docker socket is never mounted** (logs reach the collector through Docker's built-in `fluentd` driver instead of a log scraper that would need the socket). `tests/test_observability_stack_config.py` enforces these rules.

### 12.3 How the data flows

```text
                         metrics (pull, every 15 s)
   FastAPI  ---- GET /metrics ----------------------------> Prometheus --> rules --> Alertmanager
   (apps/api)                                                    |                       |
      |                                                          +-----------+-----------+
      | traces: OTLP/HTTP :4318                                              |
      +---------------------------> OTel Collector --> Tempo  ---+           v
      |                              (scrubs spans)              +-----> Grafana (dashboards,
      | logs: JSON on stdout                                     |        Explore)
      +-- Docker fluentd driver --> OTel Collector --> Loki -----+
           (async, never blocks the API)
```

- **Metrics are pulled.** Prometheus scrapes one job named `api` with two targets, `api:47101` (API in Compose) and `host.docker.internal:47101` (API started with `uvicorn` on the host), so the same rules and dashboards work for both workflows. It also scrapes itself, Alertmanager, Loki, Tempo and the collector.
- **Traces are pushed** by the API using OpenTelemetry auto-instrumentation for FastAPI, httpx (the Groq calls) and SQLAlchemy. Tracing only loads when `OTEL_ENABLED=true`; sampling ratio is `OTEL_TRACES_SAMPLER_RATIO` (default 1.0). `/health*` and `/metrics` are never traced.
- **Logs are pushed** by Docker, not scraped. With `fluentd-async: "true"` a stopped collector can never block or fail the API.
- **Grafana joins them:** a trace opened in Tempo can jump to the matching log lines in Loki through `trace_id`.

### 12.4 Where it is wired into the code

| File | Role |
|---|---|
| `apps/api/app/telemetry/metrics.py` | Defines the `arogya_*` metrics (own registry, closed label vocabularies, recording never raises); `app/main.py` serves them at `/metrics`, enabled by `METRICS_ENABLED` |
| `apps/api/app/telemetry/llm_metrics.py` | Turns each language-model call into metrics; registered in `app/main.py` as the observer of `kadi.llm` |
| `apps/api/app/telemetry/context_metrics.py` | How often a module's read of stored case context found something (a hit rate, not proof of reuse) |
| `apps/api/app/telemetry/tracing.py`, `settings.py` | OpenTelemetry setup and the environment switches |
| `apps/api/app/telemetry/span_scrub.py` | First privacy layer for traces (below) |
| `apps/api/app/observability.py`, `latency_metrics.py` | JSON logging with route templates, and the older latency endpoints, which now also feed `arogya_case_processing_seconds` |
| `packages/kadi/kadi/llm/observer.py` | The hook that reports every Groq call (model, outcome, tokens, retries, circuit state) |
| `infrastructure/observability/grafana/build_dashboards.py` | Generates the four dashboard JSON files |

### 12.5 What is measured

| Metric | Meaning |
|---|---|
| `arogya_http_requests_total` | Requests by method, route template and status; scrapes of `/metrics` are not counted |
| `arogya_http_request_duration_seconds` | Request latency histogram per route |
| `arogya_upload_rejections_total` | Uploads refused: `too_large` (413), `unsupported_type` (415), `empty` (400) |
| `arogya_pipeline_stage_duration_seconds` | Time per stage: `ocr`, `extraction`, `entity_resolution`, `database_write`, `module_checks` |
| `arogya_case_processing_seconds` | Upload to final result; the 10 s bucket is the SLO boundary |
| `arogya_db_pool_size`, `_checked_out`, `_overflow` | Database connection pool, only for pools that expose counters (not SQLite) |
| `arogya_llm_calls_total`, `_call_duration_seconds`, `_tokens_total`, `_retries_total`, `_cache_hits_total`, `_circuit_state` | Language-model calls by model, kind and outcome; circuit breaker state |

The `route` label is always the template (`/api/v1/kadi/cases/{case_id}`), never the real path, so case ids never become metric labels.

### 12.6 Service-level objectives and alerts

The targets are **proposed for a demo deployment and are not measured results**.

| Objective | Target | Alerts (rules in `prometheus/rules/`) |
|---|---|---|
| Availability | 99.5 % of requests are not 5xx | `ApiErrorBudgetBurnFast` (page), `ApiErrorBudgetBurnSlow` (ticket) |
| Case latency | 95 % of documents finish within 10 s | `CaseLatencyBudgetBurnFast`, `CaseLatencyBudgetBurnSlow`, `CaseLatencyP95AboveTarget` (p95 above 10 s for 15 min) |
| Language-model success | 95 % of calls end `ok` or `fallback` | `LlmErrorBudgetBurnFast`, `LlmErrorBudgetBurnSlow`, `LlmCircuitOpen` |
| Health of the monitoring itself | targets up | `ApiTargetDown` (fires only for a target that was up in the last 7 days, so the unused workflow does not alarm), `ObservabilityComponentDown` |

"Burn rate" alerts use two windows at once (fast: 1 h and 5 min; slow: 6 h and 30 min) so a short blip does not page anyone but a steady drain of the error budget does. The recording rules in `slo.rules.yml` precompute the ratios for those windows. Prometheus rule tests are in `prometheus/tests/alerts.test.yml`.

### 12.7 Dashboards (Grafana)

| Dashboard | Panels |
|---|---|
| **API - RED** (rate, errors, duration) | Request rate by route, 5xx ratio, status codes, latency p50/p95/p99, p95 by route, upload rejections, database pool, API logs from Loki |
| **LLM calls** | Calls by outcome, error ratio, circuit state, latency p50/p95, tokens per second, retries, cache hits |
| **Case pipeline** | End-to-end p50/p95, cases per outcome, per-stage p95 duration, stage runs |
| **SLOs** | Availability, cases within 10 s, language-model success, firing alerts, and a burn-rate panel for each objective |

### 12.8 Privacy rules

This is a health-adjacent app, so telemetry is scrubbed twice:

1. **In the API** (`span_scrub.py`): drops the raw request target and URL, query string, SQL text and exception messages and stack traces; replaces `CASE-<id>` tokens with `CASE-<redacted>`, also in span names.
2. **In the collector** (`transform/scrub_spans`): the same deletions again as a second layer. The route template and `exception.type` are kept.

Logs are written with route templates instead of raw paths, and the API starts Uvicorn with `--no-access-log` because its raw paths contain case ids.

### 12.9 Limits to be aware of

- `/metrics` has **no authentication**. Its only protection is the loopback binding and the internal Compose network, so it must never be exposed publicly.
- Alerts are **not delivered anywhere**; nobody is notified. A receiver has to be added before this is useful outside a demo.
- Retention is short: Prometheus 15 days, Loki and Tempo 7 days.
- Grafana's development admin password is only acceptable on a development machine.
- Images are pinned by tag, not by digest.
- The stack has been validated for configuration and rules; it has not run under real traffic. The exact list of what was run live and what was not is in `docs/superpowers/handoff/wave1-ws1-observability.md`.

Run guide and operational notes: `docs/operations/observability.md`; decision record: ADR-023.

---

## 13. CI/CD and security automation (`.github/workflows`)

Pull requests run for base branches `main`, `master`, `develop` and `viraj-dev`.

| Workflow | Jobs | Tools |
|---|---|---|
| `ci.yml` "ArogyaRakshak Production CI/CD Pipeline" | Architectural Invariants & Security Guard; Foundation Checks; Backend Suite; Web Client; Mobile Client; Docker & Container Build Verification; **CI Quality Gate**; Evaluation Regression Gate; Terminology Audit (report only) | Python 3.11, Node 20, `pgvector/pgvector:pg16` service, Ruff (rules E9, F63, F7, F82 only), import-linter, Alembic check against PostgreSQL, pytest with coverage, ESLint, `next build`, Expo type-check, Docker Buildx |
| `security.yml` | gitleaks secret scan; API `pip-audit` 2.7.3; web `npm audit --omit=dev --audit-level=high`; mobile dependencies (report only); API image scan plus SBOM (report only) | gitleaks-action v3, pip-audit, npm audit, Trivy action `v0.36.0` (pinned by commit), anchore sbom-action |
| `release.yml` | Verify tag, CI and versions; API and web images (scan gate, SBOM, cosign, provenance); Python and npm packages; optional APK; optional PyPI/npm publish; GitHub Release (release tag on `main` only; `docs/development/releasing.md`) | Docker build-push, GHCR, Trivy, anchore sbom-action, Cosign, attest-build-provenance, PyPI trusted publishing, npm provenance, Expo prebuild + Gradle; every action SHA-pinned |
| `policy-test.yml` | `opa test` and `kyverno test` (report only) | OPA 1.22.4, Kyverno CLI |
| `load-test.yml` | Manual k6 run | `grafana/setup-k6-action@v1`, scripts in `tests/load` |

Actions in use include `actions/checkout@v7`, `setup-python@v7`, `setup-node@v7`, `upload-artifact@v7`, `docker/build-push-action@v7`, `docker/login-action@v4`. **Dependabot** watches GitHub Actions only (`.github/dependabot.yml`); npm alerts come from GitHub's own alerts (38 open on `main` at last count, 4 critical).

---

## 14. Testing and quality tools

| Area | Tools | Result when measured (2026-12-04) |
|---|---|---|
| Backend and packages | pytest 9.1.1, pytest-asyncio 1.4.0 (`asyncio_default_fixture_loop_scope = function`), pytest-cov, httpx, aiosqlite | 2,686 passed, 9 skipped, 0 failed |
| Architecture | import-linter 2.1 | 6 contracts (section 2) |
| Lint | Ruff 0.17.1 (dev venv), ESLint 9, TypeScript `--noEmit` | clean |
| Web | `tsx --test` | 346 passed |
| Mobile | `tsx --test` | 236 passed |
| Root tooling and packages | `node --test` via `scripts/run-tests.mjs` | 79 passed |
| End to end | Playwright `^1.65.2` and axe-core `^4.14.1` (`tests/e2e`: hub, journeys, mobile preview, public pages) | not run in the figures above |
| Load | k6 scripts: health, case create, upload, SSE stream | manual |
| Chaos | `tests/chaos` | |
| Infrastructure policy | `tests/infrastructure`, OPA and Kyverno fixtures | |
| Evaluation gate | `scripts/check_eval_regression.py` over offline synthetic harnesses | runs in CI |
| Latency | `scripts/evaluate_latency.py` | median 0.032 s, p95 0.038 s (local, offline) |

The CI run on GitHub saw 2,678 passed and 16 skipped, because some tests skip on that environment. The count differs by environment, not by code.

---

## 15. Configuration

Environment variables are read by `app/config.py` (pydantic-settings) and, for the LLM client, directly by `kadi.llm`. `.env.example` lists them; they fall into groups:

| Group | Variables |
|---|---|
| Model | `GROQ_API_KEY`, `GROQ_MODEL`, `GROQ_FALLBACK_MODEL` |
| Database | `DATABASE_URL`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `SCHEMA_MANAGEMENT` |
| App mode | `APP_ENV` (production refuses demo mode), `CLINICAL_DEMO_MODE`, `DEMO_DOCUMENTS_DIR`, `LOG_FORMAT`, `LOG_LEVEL` |
| OCR | `OCR_LANGUAGES`, `OCR_LOW_CONFIDENCE_THRESHOLD`, `OCR_MAX_PAGES`, `OCR_PDF_MAX_PIXELS` |
| Entity matching | `KADI_SEMANTIC_MATCHING` |
| Clinical review | `CLINICAL_GOVERNANCE_ADMIN_KEY`, `SAFETY_RULE_REQUIRED_APPROVALS` |
| Accounts | `SESSION_LIFETIME_HOURS`, `SESSION_IDLE_TIMEOUT_MINUTES`, `SESSION_COOKIE_SECURE`, `AUTH_TRUSTED_ORIGINS`, `CORS_ORIGINS`, `PASSWORD_SCRYPT_N/R/P`, `AUTH_RATE_LIMIT_PER_MINUTE`, `LOGIN_FREE_FAILURES`, `LOGIN_FAILURE_WINDOW_MINUTES`, `LOGIN_MAX_DELAY_SECONDS`, `ACCOUNT_VERIFICATION_TOKEN_TTL_HOURS`, `PASSWORD_RESET_TOKEN_TTL_MINUTES` |
| E-mail | `MAIL_TRANSPORT`, `GMAIL_SENDER`, `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN`, `WEB_APP_BASE_URL` |
| LLM reliability | `LLM_MAX_ATTEMPTS`, `LLM_TIMEOUT_SECONDS`, `LLM_TOTAL_DEADLINE_SECONDS`, `LLM_BACKOFF_*`, `LLM_BREAKER_FAILURE_THRESHOLD`, `LLM_BREAKER_RECOVERY_SECONDS`, `LLM_CASE_TOKEN_BUDGET`, `LLM_CACHE_*`, `LLM_SHADOW_*` |
| Telemetry | `OTEL_ENABLED`, `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_SERVICE_NAME`, `OTEL_TRACES_SAMPLER_RATIO` |

No secret is committed. Compose defaults for Postgres are the development values only.

---

## 16. Repository tooling

| Path | Purpose |
|---|---|
| `scripts/ci_guardrails.py` | Eight repository invariants checked in CI |
| `scripts/generate.mjs`, `sync-shared.mjs`, `run-checks.mjs`, `run-tests.mjs` | Vendoring and freshness checks for shared TypeScript |
| `scripts/export_openapi.py` | Writes `docs/api/openapi.json` |
| `scripts/evaluate_*.py`, `check_eval_regression.py` | Offline evaluation harnesses and regression gate |
| `scripts/fetch_ocr_models.py` | Downloads EasyOCR weights at image-build time |
| `scripts/terminology_audit.py`, `terminology/` | Report-only wording audit |
| `scripts/stack.ps1` | One-command local Docker stack |
| `scripts/demo_account.py`, `demo_runtime_smoke.py` | Demo helpers |
| `scripts/synthetic_docs.py`, `generators/` | Synthetic document generators |
| `data/download_*.py` | Fetch public reference data |
| `docs/` | Technical documentation, 34 architecture decision records (`docs/architecture/decisions/ADR-001` to `ADR-034`), API docs, security and operations notes, academic material |

---

## 17. Version gaps and cautions

These are measured differences, not guesses.

| Item | Detail | Why it matters |
|---|---|---|
| PyMuPDF | `>=1.23.0` in Kadi; CI test job pins 1.24.1; dev venv 1.28.2 | PDF text extraction can differ by version |
| Python lock | No lock file; `reportlab>=4.4.0` and the `>=` ranges in packages are open | A rebuild can pick up new releases |
| numpy | `<2.0.0` | Blocks NumPy 2 until EasyOCR and OpenCV are checked |
| Ruff in CI | Only rules `E9,F63,F7,F82` (syntax and undefined names) | Style problems are not gated |
| Node | 24.19.0 local, 20 in Docker and CI | See section 10 |
| React | Web 19.2.4, mobile 18.3.1 | Shared code must work on both |
| Dependabot | Covers GitHub Actions only | npm and pip updates need manual review |
| Packaging metadata | `bimanyay/pyproject.toml` author e-mail is a placeholder (`viraj.jadhao@example.com`) | Fix before publishing a package |
| Kyverno policies | Use the legacy `kyverno.io/v1 ClusterPolicy` type | Needs migration to the newer policy type |
| `pgvector` image | Used, but nothing queries vectors | Do not claim vector search |

---

## 18. Known defects and limits (verified in code, not fixed)

1. **Unmasked text to Groq.** With a Groq key, `packages/kadi/kadi/extraction.py` sends the first 6,000 characters of a document to Groq without masking personal data first.
2. **Canned denial facts.** BillNyay's offline or failed-appeal path uses fixed denial facts (a room-limit denial, code `DEN-999`).
3. **SchemeSetu state names.** "Mumbai" is not accepted where "Maharashtra" is.
4. **Scanned PDF pages** are read by OCR since ADR-051, at most 6 for each document by default (`OCR_MAX_PAGES`). Measured on invented bills only.
5. **Web footer** says "CGHS OM 2024". (The BimaNyay timeline was checked against its sources on 2026-12-27, ADR-058.)
6. **Base paper** (ETCC 2025, DOI 10.1109/ETCC65847.2025.11108371) is not confirmed on IEEE Xplore.
7. **Evaluation** uses synthetic data only; no clinical or real-patient validation exists.
8. **Single process.** The API cannot be scaled horizontally without redesign (ADR-019, ADR-025).

---

## 19. What is not in the project

No FAISS or pgvector search, no IndicXlit, no ONNX runtime, no graph database, no zero-knowledge proofs, no RLHF, no Tailwind, no message broker or job queue (a proposal exists, ADR-025), no published mobile app, no deployed Kubernetes cluster, and no third-party analytics.
