# Operational runbook

For the local Docker Compose deployment (ADR-013); the same signals exist on Kubernetes
(`docs/operations/kubernetes.md`).

## Signals

| Signal | Where | Meaning |
|---|---|---|
| `GET /health/live` | API | Process is serving. Never touches the database. |
| `GET /health/ready` | API | `200 {"status":"ready"}` when the database answers **and** the schema is at the code's Alembic head; `503` otherwise, with `database` / `schema.ok` booleans. |
| `GET /health` | API | Legacy probe; also shows `groq_configured` (false = offline fallbacks in use). |
| `X-Request-ID` | every response | Quote it when reporting a problem; grep the logs for it. |
| `error_id` | 500 responses, failed processing events | Correlates with the server log line holding the exception. |
| `/api/v1/kadi/metrics/latency` | API | End-to-end document processing latency (in-process, resets on restart). |

Logs: `docker compose logs -f api`. Set `LOG_FORMAT=json` for a collector. Logs carry the
route template (never a case id in the path), status, duration and request id — never
document contents, file names or tokens.

## Common incidents

**Readiness 503, `database: false`.** PostgreSQL is down or unreachable. `docker compose ps
postgres`, `docker compose logs postgres`. The API stays live and recovers by itself when the
database returns; it does not restart-loop.

**Readiness 503, `schema.ok: false`.** With `SCHEMA_MANAGEMENT=none`, run
`docker compose run --rm api alembic upgrade head`. With `migrate`, the start-up upgrade
failed — the log line `Database schema step (migrate) failed` has the cause.

**API refuses to start: "Refusing to start under APP_ENV=production".** Each preceding log
line names one setting (signing secret, DB credentials, CORS, schema mode, demo mode). Fix the
variable; the message never prints the secret.

**A user says processing never finished.** If the API restarted mid-processing, the job is
`interrupted` and the client is told to re-upload (ADR-019); the document was never stored, so
it cannot be re-run server-side. Look for `Marked N in-flight document job(s) as interrupted`
at start-up. For a `failed` job, grep the log for its `error_id`.

**429 responses.** Per-IP fixed window (`RATE_LIMIT_PER_MINUTE`). Behind a proxy, check
`TRUSTED_PROXY_COUNT`, otherwise every user shares the proxy's bucket.

## Single-server deployment (ADR-035)

Not yet run on a server.

**Rehearsal, 2026-12-09** (development laptop, `SITE_DOMAIN=localhost`, no language-model key):
the four services built and became healthy; 17 checks passed over verified TLS (redirect to HTTPS,
security headers, readiness, metrics and API docs not exposed, sign-up and sign-in with the
`__Host-` cookie, foreign origin refused, a synthetic bill uploaded with its progress stream,
12 MB upload refused, forged `X-Forwarded-For` still rate limited), and the web container could not
reach the database. Not covered: a public certificate, a browser session, scanned (OCR) documents,
load.

On the server, copy `.env.example` to `.env.production`, change
`POSTGRES_PASSWORD`, set `SITE_DOMAIN`, `DOCUMENT_SIGNING_SECRET` and `GROQ_API_KEY`, then:

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
curl -fsS https://<SITE_DOMAIN>/health/ready
```

The site is reachable only from the server itself until `PUBLIC_BIND_ADDRESS=0.0.0.0`.

## Backup and restore

The database holds case entities, redacted excerpts, generated PDFs, review records and audit
events. No original uploaded documents (ADR-003).

```bash
openssl rand -hex 32 > /root/arogya-backup.key   # once; keep a copy away from the server
BACKUP_PASSPHRASE_FILE=/root/arogya-backup.key scripts/backup_db.sh backup
BACKUP_PASSPHRASE_FILE=/root/arogya-backup.key scripts/backup_db.sh verify backups/<file>.dump.enc
```

Backups are encrypted and deleted after `BACKUP_KEEP_DAYS` (7), so an erased case can survive in
them for that long. Scheduling the backup and copying it off the server are not set up. Recovery
objectives are not set.

**Drill, 2026-12-09** (scratch database on the development laptop, 500 synthetic cases): backup
1.3 s, 102,704 bytes, no case ids readable in the file; restore check 5 s, schema
`0005_denial_outcome`, row counts equal in all 34 tables; a wrong passphrase failed; an API with
`APP_ENV=production` on the restored database answered `/health/ready` 200. The API image used was
the one built for the exam demo, which has the same schema.

To restore for real: stop the API, create an empty database, decrypt and `pg_restore` into it as
in `verify`, point the API at it, and check `/health/ready`. This step has not been rehearsed.
