# Does the API hold up under load, and what did the stress run break? {#stress}

The single-process API stayed correct under 64 concurrent workers but slowed sharply; the run **found two real bugs, both now fixed**.

- Throughput stayed near 19 to 26 requests per second, and median latency grew with workers.[](source:report)
- The only remaining 5xx is the letter reader answering "busy" (503), which is designed.
- A duplicate claim reference and a lost status log caused every other failure.

@answer scope="synthetic users · one laptop · one API process · no Groq key"
@meta locale=en
@source report title="Stress findings 2026-12-15"

## What was run? {#runs}

| Run | Workers | Requests |
| --- | --- | --- |
| Smoke, 60 users | 12 | 1,861 |
| Standard, 400 users | 24 | 3,475 |
| Heavy, 3,000 users | 64 | 6,786 |

## What failed, and why? {#defects}

@workflow id=defect-flow title="From load to fix"
| load | Many documents in flight | external |
| evict | Status log dropped | backend |
| keyerr | Pipeline raised KeyError | backend |
| race | Two claim submits race | backend |
| dup | Reference collides | backend |
| fix | Fixed with tests | backend |
| load > evict | | 
| evict > keyerr | document fails |
| load > race | |
| race > dup | 500 |
| keyerr > fix | setdefault | emphasis |
| dup > fix | upsert, 16 characters | emphasis |

@callout id=ceiling level=warning title="Latency has a ceiling"
| Latency rises because the API is one process by design (ADR-019). The measured health median was 0.35 s at 24 workers and 2.8 s at 64. This is a ceiling of this setup, not a target. |

## What should happen next? {#next}

- [ ] Retry on 503 from the letter reader in both apps.
- [ ] Re-run the standard load after any change to upload or claim code.
- [ ] Treat synthetic accuracy as a regression signal, not a claim about real letters.
