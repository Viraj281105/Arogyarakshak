# Stress and use-case findings, 2026-12-15

Synthetic users and documents only (ADR-039). One laptop, one API process (ADR-019), Docker, Python 3.11, no Groq key
(rule-based paths). Raw reports: `stress-smoke.md`, `stress-load-standard.md`, `stress-load-heavy.md` (+ `.json`).

## What ran
- Corpus: 50,000 users, 125,060 cases, 585,920 documents (9.6 GB in MongoDB); the accounts and cases are in the
  separate Postgres database `arogya_stress`.
- Smoke: every scenario for 60 users (1,861 requests). Standard load: 400 users, 24 workers, 182 s (3,475 requests,
  19 per second). Heavy load: 3,000 users, 64 workers, 258 s (6,786 requests, 26 per second).

## Defects found and fixed (each has a regression test)
1. **Lost status log under many documents in flight.** The capped in-process log (500 cases) dropped a running case's
   entry and the pipeline then raised `KeyError`, so the document failed. Appends now recreate the log
   (`test_case_status_log_eviction.py`).
2. **Duplicate claim form submissions returned 500.** A check-then-insert race on `daavisetu_claims.case_id`, and the
   reference `CLAIM-` plus only 8 characters of the case id, which collides across cases and is the primary key.
   Both fixed (`test_daavisetu_claim_double_submit.py`, `test_daavisetu.py`). Before: 3 of 21 and 163 of 339 claim
   submissions failed in the two runs that hit it; after: 0 of 276.
3. A case deleted while its document was still being processed logged an error; it is now a warning.

## What is still true under load (not fixed, by design or out of scope)
- **Only 5xx left is `503` from the letter reader** (23 of 246 reads at 24 workers, 10 of 285 at 64): the OCR engine
  reads one image at a time and answers "busy" with `Retry-After`. Clients retry; the alert `DenialLetterOcrBusy` exists
  for it. Median letter read is 0.6 s at 24 workers, but the slowest 5 percent wait about 33 s (the queue).
- **Latency grows with concurrency because there is one process** (ADR-019): the health endpoint's median was 0.35 s at 24
  workers and 2.8 s at 64. Throughput stayed about 19 to 26 requests per second; sign-in (scrypt) is about 1 s at 24
  workers. This is the measured ceiling of the single-process design on this laptop, not a target.
- Sign-in costs about 400 ms of CPU each when alone, so a burst of sign-ins slows everything else.

## Letter reader on the synthetic letters (regression signal only)
Standard run: 1,166 correct, 35 wrong and 5 spurious of 1,206 asserted values (wrong-value rate 3.3 percent), recall 86
percent; heavy run: 1,349 correct, 62 wrong, 7 spurious (4.9 percent), recall 83 percent. By file type the plain-text
letters are far better than photographs (see the per-group tables in the reports); photographed letters with the
generator's noise are the weakest case and the retake guidance exists for them. These letters are the generator's, so
the held-out figures in `docs/evaluation/denial-letters.md` remain the numbers to quote.
