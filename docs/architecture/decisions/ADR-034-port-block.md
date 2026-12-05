# ADR-034: One sequential block of uncommon ports

- **Status:** Accepted (2026-12-04), at the project owner's request.
- **Context:** The app used the usual defaults (3000, 8000, 5432, 9090), which clash with other projects and a
  host Postgres on the same machine.
- **Decision:** Everything this project opens on the host uses 47100-47110.

  | Port | Service | Inside its container |
  |---|---|---|
  | 47100 | Web app | 47100 |
  | 47101 | API | 47101 |
  | 47102 | Mobile browser preview | 47102 |
  | 47103 | Hub page | 47103 |
  | 47104 | Grafana | 3000 |
  | 47105 | Prometheus | 9090 |
  | 47106 | Alertmanager | 9093 |
  | 47107 | PostgreSQL | 5432 |
  | 47108 | OTLP over HTTP | 4318 |
  | 47109 | Container log forwarding | 24224 |
  | 47110 | Expo Metro (`npm start` in `apps/mobile`) | not containerised |

  The project's own services use the same number inside and outside. Third-party images keep their own
  internal ports; only the published port changed. CI's Postgres service stays on 5432.
- **Consequences:** Bookmarks, an existing `.env` that names old ports, and a phone build pointing at `:8000`
  must be updated. The block is below Windows' dynamic range (49152 up), so the system does not hand these
  ports out to other connections. The Kubernetes Service ports changed with the containers.
