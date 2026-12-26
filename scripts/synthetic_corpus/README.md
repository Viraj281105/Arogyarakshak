# Synthetic corpus and stress harness

Invented users and invented documents, at a scale that exercises every use case and the load the API can take.
Nothing here is real: names come from Faker (en_IN, hi_IN, mr_IN), insurers and hospitals are made up, accounts are
`synthetic.user<N>@example.test`, and every record is marked `synthetic: true`. See ADR-039.

## What it makes

| Profile | Users | Documents (about) | Mongo size | Build time |
|---|---:|---:|---:|---:|
| `smoke` | 120 | 1,400 | 40 MB | seconds |
| `standard` | 5,000 | 58,000 | 1.5 GB | 1 minute |
| `large` | 50,000 | 586,000 | 9.6 GB | 7 minutes |

Five journeys (rejected claim, pre-authorisation, bill audit, scheme eligibility, pharmacy), three languages
(English 40 %, Hindi 30 %, Marathi 30 % of users; most documents are English because the supporting documents are
written in English), 14 states, and eleven document kinds: rejection letter, hospital bill, discharge summary,
prescription, pre-authorisation request, policy schedule, lab report, insurer reply, pharmacy receipt, claim form,
income certificate. Each is rendered as plain text, a text-layer PDF, a scan (rotated, noisy, blurred JPEG as a
photographed page would be) or an image-only PDF, so the OCR path is exercised too.

Rejection letters cover ten reasons (non-disclosure of a pre-existing condition, room-rent capping, investigation
only, delayed intimation, dental and cosmetic exclusions, waiting period, not medically necessary, non-payable
items, alleged fraud), three layouts, full and part denial, competing amounts, and optional OCR-style noise. Each
letter stores the **truth** it was generated from, so the reader can be scored on it.

## Where it lives

- MongoDB 7, `docker-compose.testdata.yml` (service `mongo`, host port `47110`, named volume): database
  `arogya_corpus`, collections `users`, `cases`, `documents` (file bytes inline, so one query returns a file),
  `manifest`.
- Postgres, the **separate** database `arogya_stress` (never the development one): the same accounts and cases, so the
  API can sign them in. Every account shares the password `SyntheticPass!2026` (invented, for this corpus only).
- The load-test API, service `stress-api` in the same compose file (host port `47111`), pointed at `arogya_stress`,
  with request limits raised so one load generator is not throttled. Prometheus scrapes it as `workflow="stress"`.

## Commands (Docker, no host installs)

```powershell
# start MongoDB and the load-test API (the development stack keeps running as it is)
docker compose -f docker-compose.yml -f docker-compose.testdata.yml up -d mongo stress-api

# one time: the stress database
docker exec arogyarakshak-postgres-1 psql -U arogyarakshak -c "CREATE DATABASE arogya_stress"
docker compose -f docker-compose.yml -f docker-compose.testdata.yml run --rm -e DATABASE_URL=postgresql://arogyarakshak:arogyarakshak@postgres:5432/arogya_stress api alembic upgrade head
```

Build the corpus and run the harness from the API image (it has the OCR engine and the libraries; Faker, pymongo,
httpx and pytest are installed into a throwaway volume, not the image):

```
python -m scripts.synthetic_corpus.build --profile standard --mongo mongodb://mongo:27017 --workers 20 \
    --postgres postgresql+asyncpg://arogyarakshak:arogyarakshak@postgres:5432/arogya_stress
python -m scripts.synthetic_corpus.stress --base-url http://stress-api:47101 --mongo mongodb://mongo:27017 \
    --mode smoke --users 60 --report docs/evaluation/stress-smoke.md
python -m scripts.synthetic_corpus.stress --base-url http://stress-api:47101 --mode load \
    --users 400 --concurrency 24 --duration 150 --report docs/evaluation/stress-load-standard.md
```

`build` replaces the previous corpus unless `--keep` is given (generation is seeded, so the first N users are the
same in every profile). `stress --only preauth,read_letters` limits a load run to some scenarios.

## What the harness covers

Sign-in (a 400 ms scrypt hash each), session and case list, every document kind uploaded and processed, every
rejection letter read and scored against its truth (per reason, per file type and per language), the analysis,
timeline, four follow-up letters and outcome estimate, deduction matching (one match and no match), hospital bill
audit, ICD audit and appeal, pre-authorisation readiness, claim and PDF, scheme eligibility, medicine benchmark and
instruction translation, the claim pack, case delete, and the health endpoints.

## Bills in many formats (`bill_formats.py`)

Separate from the corpus above: it needs no database, and `build` does not use it. `make(kind, split, seed)` returns one invented hospital
bill as a file, with the lines that are really on it. The same arguments always give the same bill. There are twelve kinds: digital PDFs
(one page, several pages, two columns), scans (plain, small print, two columns, stamped, a scanned PDF of several pages) and photos (plain, dim
with a shadow, page not flat, sideways). Every page says that it is not real.

`scripts/evaluate_bill_reading.py` uses them to count how many lines Kadi reads (ADR-051):

```
python scripts/evaluate_bill_reading.py --bills 4
```

The `dev` and `heldout` bills are for improving the reader. The `heldout` and `unseen_2` bills were each used for one measurement, so both are spent: write a new
set before the next change is measured, and let someone write it who has not seen the reader.
Method, results and limits: `docs/evaluation/bill-reading.md`.

## Reading the numbers

- They come from one laptop, one API process (ADR-019 allows exactly one) and one run. They are a measurement of that
  setup, not a capacity promise.
- The letter-reader accuracy here is on invented letters shaped by this generator. The reader was tuned on a
  different set; the held-out scores in `docs/evaluation/denial-letters.md` stay the figures to quote.
- `503` on `letter.read` is the document reader saying it is busy (it runs one image at a time), which is the
  designed answer; it is counted separately from 5xx failures in the notes of each report.

## Safety

The harness refuses nothing by itself, so point it only at the load-test API. Never run it against a deployment that
holds real people's records.
