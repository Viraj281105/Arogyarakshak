# ADR-035: Deploy to one server with Docker Compose and a TLS proxy

- **Status:** Accepted; rehearsed on localhost, not yet run on a server
- **Date:** 2026-12-09

## Context
The API must run as exactly one process (ADR-019), there are no users yet, and the project has one
maintainer. The Kubernetes manifests (ADR-021) are validated but have never been deployed.
`docker-compose.yml` is a development stack and is unsafe to expose.

## Decision
- A standalone `docker-compose.prod.yml` (project name `arogyarakshak-prod`): Caddy, web, API,
  PostgreSQL. It is not an override, so no development setting can carry over.
- Caddy terminates TLS and serves web and API from one origin. `/metrics` is not routed.
- Only Caddy publishes ports, bound to loopback unless `PUBLIC_BIND_ADDRESS` is set.
- The database sits on a network with no outside route.
- Backups are encrypted, kept 7 days by default, and checked by restoring them
  (`scripts/backup_db.sh`).

## Consequences
- One server is a single point of failure; a restart interrupts documents in progress (ADR-019).
- A public host name makes Caddy contact a certificate authority, and the Caddy image comes from
  Docker Hub. Both are outside the network list in `AGENTS.md`.
- An erased case remains in backups until they expire. A privacy policy has to say so.
- Backups on the same server do not survive losing it; copying them elsewhere is not decided.
