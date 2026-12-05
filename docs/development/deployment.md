# Deployment (local demo)

Supported target: one machine, Docker Compose, localhost only (ADR-013).

## Full local stack (app, monitoring and hub)

One Compose project, `arogyarakshak`, from three files (`docker-compose.yml`,
`docker-compose.observability.yml`, `docker-compose.stack.yml`). From the repository root:

```powershell
.\scripts\stack.ps1 up
```

All ports are in one block (ADR-034). `down`, `status` and `logs` are the other actions; `down` keeps the data volumes. Add `-Demo` for
demo mode (needs `CLINICAL_GOVERNANCE_ADMIN_KEY`). Start at the hub, `http://localhost:47103`, which
links every UI: web `:47100`, API `:47101/docs`, Grafana `:47104` (dashboards, Loki logs, Tempo traces),
Prometheus `:47105`, Alertmanager `:47106`, and the Archify code analysis reports. Postgres is on host
port `47107`. The reports are static snapshots, not a live scan. The hub page lists the
2026-12-04 snapshot by path; edit `infrastructure/hub/index.html` after a newer run.

## 1. Start

```powershell
$env:CLINICAL_GOVERNANCE_ADMIN_KEY = "choose-a-long-random-demo-key"   # required by the override
docker compose -f docker-compose.yml -f docker-compose.demo.yml up -d --build
```

- Web: http://localhost:47100 — API: http://localhost:47101/health
- `docker-compose.demo.yml` removes `--reload`, turns demo mode on, runs the web production
  build, adds an API healthcheck, and makes the web service wait for a healthy API.
- Leave `GROQ_API_KEY` unset for the deterministic demo; set it to exercise real extraction.

## 2. Verify

```powershell
python scripts/demo_runtime_smoke.py --api http://127.0.0.1:47101 --admin-key $env:CLINICAL_GOVERNANCE_ADMIN_KEY
```

Expect every check to pass (Scenarios A–E over HTTP, then a reset).

## 3. Stop and clean up

```powershell
docker compose -f docker-compose.yml -f docker-compose.demo.yml down        # keep data volumes
docker compose -f docker-compose.yml -f docker-compose.demo.yml down -v     # also drop pgdata/hf_cache
```

Uploaded documents are never stored (ADR-003); `down -v` removes the case database too.

## 4. Before any non-local hosting (not supported today)

- Accounts exist and are required (ADR-029). Configure email delivery (ADR-030) so people can
  verify addresses and recover passwords, and set `CORS_ORIGINS` and `WEB_APP_BASE_URL`.
- Terminate TLS in front of the API and set `TRUSTED_PROXY_COUNT` to the real proxy hops.
- `APP_ENV=production`, `CLINICAL_DEMO_MODE=false`, unique Postgres credentials, a real
  `DOCUMENT_SIGNING_SECRET`, and no host port mapping for Postgres.
- Review data-protection obligations for health data.
