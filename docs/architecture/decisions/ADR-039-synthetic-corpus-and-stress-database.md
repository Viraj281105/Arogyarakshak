# ADR-039: A synthetic corpus in MongoDB and a separate stress database

- **Status:** Accepted (2026-12-15, maintainer request)
- **Date:** 2026-12-15

## Context
Until now the API was tested with a few hundred hand-written documents and a handful of k6 scripts. The rejected-claim
work needs many more letters (every reason, language and photo quality), and a stress test needs thousands of
accounts with realistic cases. Real documents cannot be used (zero document retention), and the development database
must not be filled with test accounts.

## Decision
- **Generate, never collect.** `scripts/synthetic_corpus/` builds invented users and eleven kinds of invented
  documents with Faker and PyMuPDF. Each rejection letter stores the facts it was generated from, so the corpus is
  also an accuracy test set.
- **MongoDB for the files.** Documents are stored with their bytes inline in MongoDB 7 (`docker-compose.testdata.yml`,
  a named volume, loopback port 47110). It is a test fixture store only: the product keeps using Postgres and keeps
  no uploaded files (BYOD). The image comes from Docker Hub at the maintainer's request for MongoDB.
- **A separate Postgres database.** Accounts and cases are copied into `arogya_stress`, served by a second API
  container (`stress-api`) with raised request limits. The development database and the development API are not
  touched.
- **Closed-vocabulary telemetry.** The claim flow reports through `app/telemetry/claim_flow_metrics.py`; labels come
  from fixed sets and no value, quote, name or amount is ever a label or a span attribute.

## Consequences
- A stress run finds real defects (two were fixed on the first run: a lost status log under many concurrent documents,
  and a duplicate claim reference). The harness is a regression tool, not a benchmark claim.
- `docker-compose.testdata.yml` is a Docker file and is mirrored to `D:\Code\_infra\project-docker` by the sync script.
- Roughly 10 GB of disk for the large profile. Remove it with `docker compose ... down -v` on the testdata file.
- Synthetic accuracy numbers are not quoted as accuracy on real letters.
