# Brief for an external security review (Phase 6)

**Status, 2026-12-09:** written for a reviewer who does not exist yet. Nobody outside the project
has tested it. Everything under "What has been checked" was checked by the maintainer and tools.

## 1. What to review

A web and mobile tool that reads a person's hospital bills, insurer letters and prescriptions and
explains them. Health information is the asset. Scope: the API (`apps/api`), the web app
(`apps/web`), the mobile app (`apps/mobile`), the single-server deployment
(`docker-compose.prod.yml`, `infrastructure/proxy/Caddyfile`) and the backup script
(`scripts/backup_db.sh`). Out of scope: Groq, Docker Hub, GitHub, and the college network.

## 2. Rules of engagement

Test only a staging copy the maintainer sets up, with synthetic documents (`demo/documents/`).
No real patient data, no denial-of-service, no social engineering of people. Report privately
(GitHub security advisory, see `SECURITY.md`).

## 3. How it is meant to work

- One API process; accounts with a session cookie (`__Host-`, Secure, HttpOnly, SameSite=Strict);
  writes need an allowed `Origin`; sign-in failures are delayed and rate limited; passwords use
  scrypt (ADR-026).
- Uploaded files are processed in memory and not stored. The database keeps extracted facts,
  redacted excerpts and generated PDFs until the case expires (90 days by default) or is deleted.
- Document text is masked for identifiers before it goes to an outside language model, using
  patterns that can miss things.
- Reviewers (clinicians) use their own header token; their registration is self-declared.
- A hospital desk has its own header token and sees only its own checklists.
- One proxy in front; the API trusts exactly one `X-Forwarded-For` hop.

## 4. What has been checked

| Check | Result |
|---|---|
| Secret scan, dependency audits, image scan | In CI (`docs/security/supply-chain.md`) |
| Fuzzing of the published API contract (Schemathesis) | Run on 2026-12-08 on signed-in routes; the failures found were fixed (PR 207). Account routes were not fuzzed |
| Policy tests on compose and Kubernetes files | In CI |
| Rehearsal of the server setup on localhost | 17 checks passed (`docs/operations/runbook.md`) |

## 5. Where to look hardest

1. Case ownership: can one account read, change or delete another's case, files or timeline?
2. Reviewer and desk tokens: scope, replay, enumeration, self-declared registration.
3. Prompt injection through a document that reaches a language model; the defence is partly
   pattern based (`docs/evaluation/multilingual-qa.md`).
4. The masking step: identifiers that survive it.
5. Generated PDFs and ZIP packages: path handling, content from user input.
6. The progress stream and uploads: resource exhaustion within the stated limits.
7. The proxy and Compose file: header trust, exposed ports, secrets handling, container rights.
8. Backups: encryption, passphrase handling, restore path.
9. The mobile app: token storage, deep links, what the camera and share sheet leave behind.

## 6. Known weaknesses already on record

Self-declared reviewer registration; heuristic injection defence; no SAST; GitHub Actions pinned
by tag, not commit; images not signed; backups not scheduled or copied off the server; one
server, no redundancy; accounts have no second factor; no external review of the privacy design.

## 7. What a useful report contains

Each finding: how to reproduce, what an attacker gains, severity in your own words, and a
suggested fix. Say what you did not test.
