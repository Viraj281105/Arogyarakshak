<div align="center">

<img src="docs/assets/readme/hero.svg" alt="ArogyaRakshak (आरोग्यरक्षक): a rejection letter is read and turned into an appeal draft you check and send" width="100%">

# ArogyaRakshak (आरोग्यरक्षक)

[![CI Pipeline](https://github.com/Viraj281105/Arogyarakshak/actions/workflows/ci.yml/badge.svg)](https://github.com/Viraj281105/Arogyarakshak/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000.svg?logo=next.js&logoColor=white)](https://nextjs.org)
[![License](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](LICENSE)
[![Expo](https://img.shields.io/badge/Expo-SDK%2058-000020.svg?logo=expo&logoColor=white)](https://expo.dev)
[![Release](https://img.shields.io/github/v/release/Viraj281105/Arogyarakshak)](https://github.com/Viraj281105/Arogyarakshak/releases)

**Evidence-first help for Indian patients after a rejected or part-paid health insurance claim.**<br>
Every machine output says what it is, and anything uncertain goes to a named human before anyone acts on it.

*B.E. Computer Engineering final-year project · PES Modern College of Engineering, Pune · SPPU 2019 pattern · Team lead: Viraj Jadhao*<br>
*An academic prototype: not a production medical, legal or financial service.*

[**See it run**](#see-it-run) · [How a claim moves](#how-a-rejected-claim-moves) · [Architecture](#architecture) · [Trust](#trust-and-privacy) · [Accuracy](#what-has-been-measured) · [Run it](#run-it)

</div>

---

## See it run

Screen recordings of the web app running locally. **All names, letters, bills and amounts are synthetic.**

### A rejection letter to an appeal draft

<img src="docs/assets/readme/claim.webp" alt="Recording: a rejection letter is chosen, the values read from it are ticked one by one, and the rule check lists questions for the insurer, documents to collect and next steps" width="100%">

The letter is read, each value is shown with the words it came from, and nothing reaches the form until you confirm it. Here the rules need more information, and the app says that instead of inventing a ground.

### Paid only part of your bill?

<div align="center"><img src="docs/assets/readme/deductions.webp" alt="Recording: bill lines are typed in and the app shows which lines add up to the amount not paid" width="760"></div>

Arithmetic on the lines you enter: which of them add up to what the insurer did not pay. It makes no finding about the insurer.

### The front page

<img src="docs/assets/readme/landing.webp" alt="Recording: the home page follows one rejection letter through four pictures (upload, read, check, act), then shows the pictures for a rejection letter, a hospital bill, a medicine receipt and no insurance, and ends at the last questions" width="100%">

One invented letter in four steps, then a picture for each paper you might have. The details are on one Help and privacy page.

### On a narrow screen, and in Marathi

<img src="docs/assets/readme/phone-width.webp" alt="Four screens of the web app at phone width: the home page, My cases with one invented case and 90 days left, the claim denial check, and the same check in Marathi" width="100%">

The web app at phone width (not the native app). Hindi and Marathi text is machine-written and unreviewed.

## How a rejected claim moves

<img src="docs/assets/readme/journey.svg" alt="Upload, check what was read, get the rule check, draft three letters, follow up before deadlines" width="100%">

It checks and drafts. It does not decide a claim, predict an outcome or send anything for you. Walk through it with the [demo guide](docs/DEMO_GUIDE.md).

```mermaid
sequenceDiagram
    actor P as Patient
    participant W as Web or mobile
    participant A as API (FastAPI)
    participant K as Kadi and BimaNyay
    P->>W: chooses the rejection letter
    W->>A: POST /bimanyay/denial-letter/read
    A->>K: read text in memory
    K-->>A: proposed values, each with its quote
    A-->>W: proposals only, the file is discarded
    P->>W: ticks or corrects each value
    W->>A: POST /bimanyay/analyze
    A->>K: rule check
    K-->>W: outcome, questions, documents, three drafts
    P->>P: checks a draft and sends it themselves
```

The three letters follow the escalation route, and the tracker counts the days at each step:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Insurer: claim rejected or part paid
    Insurer: Grievance officer (14 days)
    Bharosa: IRDAI Bima Bharosa (15 more days)
    Ombudsman: Insurance Ombudsman (within 365 days)
    Insurer --> Resolved: reply accepted
    Insurer --> Bharosa: no reply or not satisfied
    Bharosa --> Resolved: resolved
    Bharosa --> Ombudsman: still not satisfied
    Ombudsman --> Resolved
    Resolved --> [*]
```

## The problem

A family at a hospital billing desk or holding an insurance rejection letter usually has no way to check what they are told:

- **Hospital bills** carry line items far above government reference rates (CGHS), bundled items billed separately, and medicines above NPPA price ceilings.
- **Insurance denials** cite clauses the IRDAI Master Circular (29 May 2024) restricts — for example pre-existing-condition exclusions after the 5-year moratorium.
- **Pre-authorization** fails for missing paperwork nobody told the patient about.
- **Welfare schemes** (PM-JAY, MJPJAY) go unused because eligibility is opaque.

## Why typical "healthcare AI" fails here

- **It sounds certain when it is not.** An OCR misread ("Augmntn") or an LLM "correction" of a drug name silently becomes a fact, and a price check or appeal is built on it.
- **It compares incompatible things.** A strip price (₹33 for 15 tablets) against a per-tablet ceiling (₹2.30) produces an absurd "overcharged by 1,335%".
- **It manufactures authority.** Generated letters imply a doctor agreed; dashboards show green "verified" badges nobody verified.
- **It keeps what it should not.** Uploaded medical documents end up on disk "for convenience".

## What ArogyaRakshak does

A patient uploads a document (bill, prescription, discharge summary, denial letter). The shared **Kadi** layer extracts entities in memory and discards the file. Five modules then work on the case — but only on information that has been **settled**:

- uncertain readings are **held back** and sent to **two independent human readers** (blind to each other and to the software's guess);
- prices are compared **per unit or not at all**;
- clinical questions go to a **named, conflict-declared doctor** whose statement is attached **verbatim** — never rewritten by the software;
- every step is recorded in an **append-only audit trail** and shown to the patient as a plain-language **case timeline**.

## Architecture

```mermaid
flowchart LR
    U["Web (Next.js) / Mobile (Expo)"] -->|upload, SSE status| API["FastAPI gateway<br/>apps/api"]
    API --> K["Kadi (packages/kadi)<br/>OCR · extraction · entity resolution<br/>trust gate · clinical-review domain · timeline"]
    K --> BN["BillNyay<br/>bill audit vs CGHS"]
    K --> DC["DawaCheck<br/>NPPA ceiling, per-unit"]
    K --> DS["DaaviSetu<br/>pre-auth readiness"]
    K --> BM["BimaNyay<br/>denial audit, IRDAI appeals"]
    K --> SS["SchemeSetu<br/>PM-JAY / MJPJAY"]
    API --> DB[("PostgreSQL 16<br/>entities, reviews, audit —<br/>never the document")]
    API -. optional .-> G["Groq LLM<br/>(GROQ_MODEL)"]
```

Domain packages are pure Python and DB-agnostic; persistence lives in `apps/api`, with shared use cases in `apps/api/app/services` and thin route modules. These boundaries are enforced in CI by import-linter contracts ([module boundaries](docs/architecture/module-boundaries.md), ADR-018). One API process, one database, no service extraction yet ([ADR-021](docs/architecture/decisions/ADR-021-modular-monolith-and-deployment-topology.md), [service catalog](docs/architecture/service-catalog.md)). Schema changes are Alembic migrations ([ADR-020](docs/architecture/decisions/ADR-020-alembic-schema-migrations.md)). Details: [overview](docs/architecture/overview.md), [components](docs/architecture/components.md), [ADRs](docs/architecture/decisions/), [runbook](docs/operations/runbook.md).

### The modules

| Module | What it does | Reference data |
|---|---|---|
| **Kadi** (`packages/kadi`) | Transient OCR (EasyOCR/PyMuPDF), rule-based or Groq extraction, cross-script entity resolution, OCR-uncertainty plan, medicine trust gate, clinical-review domain, case timeline | — |
| **BillNyay** | Line-by-line bill audit, clinical plausibility (not necessity), 5-agent appeal letter, signed PDF | CGHS rate subset (curated JSON) |
| **DawaCheck** | Medicine price vs NPPA ceiling **per tablet/capsule/vial**, with an explicit price basis; generic suggestions | 913 ceilings from NPPA's orders of March to November 2026 (759 can be compared); brand names for 11 products |
| **DaaviSetu** | Pre-authorization documentation readiness (never approval odds), institution playbooks, information sheet for the hospital desk (not an official form) | Generic checklist + private playbooks |
| **BimaNyay** | Denial clause audit, 3-tier appeals (GRO → Bima Bharosa → Ombudsman), SLA tracker, part-payment line matching | IRDAI Master Circular 2024 (cited clauses) |
| **SchemeSetu** | Provisional PM-JAY / MJPJAY eligibility with sources (income is non-determinative) | Cited official criteria |

## Trust and privacy

<img src="docs/assets/readme/trust.svg" alt="An uncertain medicine reading is held back and read by two blind human readers" width="100%">

Every value carries its provenance and is shown with it:

| Provenance | Meaning | Shown as |
|---|---|---|
| `AI_DERIVED` | Read or generated by software | "Machine-derived" |
| `HUMAN_REVIEWED` | Two independent readers agreed on it | "Human-reviewed" |
| `HUMAN_AUTHORED` | Written by a named reviewer, verbatim | "Human-authored" |

Rules the code enforces (and tests pin):

- **Trust gate** (`kadi.clinical_review.medicine_trust`): a medicine whose reading is open, disputed, ambiguous, only-resembling, over the task cap or not applicable is **never price-checked**.
- **Price basis** (`dawacheck.price_basis`, ADR-012): a billed amount is converted to a per-unit price only from a stated strip/pack size or quantity; otherwise **"Cannot compare reliably"** — never a percentage.
- **Plausibility is not necessity**: conflicting procedures → "Clinical review recommended"; administrative lines excluded; "not assessed" is distinct from "compatible".
- **Safety floor**: board-approved keyword rules; a failed evaluation shows **"Safety check unavailable"**, never "no issue".
- **No manufactured authority**: verification labels come only from the server; no reviewer is checked against a real medical council (none is integrated), so the best a real reviewer shows is "Self-declared"; demo personas show "Demo verification only".

### Human in the loop

- **OCR readers** (pharmacist / transcriptionist): two blind readings; agreement settles the entry, disagreement escalates to "confirm with the pharmacist".
- **Clinical reviewers** (doctors): patient consent per review → assignment by ID → mandatory conflict-of-interest declaration before evidence opens → private draft → lock → finalize with an explicit confirmation sentence. Finalized statements are immutable and versioned; withdrawal or supersession re-signs the stored appeal PDF.
- **Safety governance**: rules need independent board approval to activate and two members to retire.

### Privacy and retention

<img src="docs/assets/readme/privacy.svg" alt="The uploaded file is read in memory; only facts, a digest and a redacted excerpt are kept" width="100%">

- The **uploaded file is never stored** — it is processed in memory. Only a SHA-256 digest (duplicate guard), extracted entities, and a **redacted** 1,000-character excerpt are kept.
- Names, phone numbers, Aadhaar/PAN and addresses are **masked** in the excerpt and in any text sent to the AI service. Masking works by patterns and can miss some; this is not formal anonymisation.
- With a Groq key and the person's consent, masked text goes to Groq, which stores data in the United States. Without consent, only local rules read the document.
- A case is deleted on request (`DELETE /api/v1/kadi/cases/{id}`) or automatically after `CASE_TTL_DAYS` (default 90). Deletion removes everything derived from the case, including clinical-review records and signed PDFs.
- **Sign-in is required** for every case and module (ADR-029); a case opens only for the account that owns it. Public pages, registration, sign-in, password reset and email verification are the exceptions. Account email is off unless Gmail is configured (ADR-030).
- Designed around DPDP Act 2023 data-minimisation principles; **no compliance certification is claimed**.

## What has been measured

<img src="docs/assets/readme/evaluation.svg" alt="Wrong-value rate of the letter reader on four held-out sets: 6.7, 4.6, 5.6 and 8.3 percent" width="100%">

| Held-out set | Wrong-value rate | Recall | Precision |
|---|---|---|---|
| 1 (10 letters) | 6.7% | 64.7% | 90.2% |
| 2 (12 letters) | 4.6% | 60.6% | 91.9% |
| 3 (12 letters) | 5.6% | 57.0% | 89.1% |
| 4 (12 letters, written blind) | 8.3% | 58.0% | 85.0% |

These letters are synthetic, and **accuracy on real insurer letters is unmeasured**. Sets 1 to 3 were written by someone who knew the reader's rules; set 4 was not. Up to 3 of set 4's 9 wrong values may be faults in its labels. Details: [letter reader results](docs/evaluation/denial-letters.md).

### Tests

| Suite | Result on 2026-12-16 |
|---|---|
| Python (API and packages) | 2,944 passed, 12 skipped |
| Web | 461 passed |
| Mobile | 315 passed |
| Browser (Playwright, against the running stack) | 68 passed |

```bash
python -m pytest apps/api packages        # backend
PYTHONPATH=apps/api lint-imports          # architecture contracts (ADR-018)
cd apps/web && npm test && npm run lint && npm run build
cd apps/mobile && npm test && npm run type-check
python scripts/ci_guardrails.py           # no stored uploads, model ban, table prefixes, secrets, port binding
```

## Run it

```bash
git clone https://github.com/Viraj281105/Arogyarakshak.git && cd Arogyarakshak
cp .env.example .env            # GROQ_API_KEY is optional: without it extraction is rule-based
docker compose up --build       # postgres + api (:47101) + web (:47100)
```

Full guide: [docs/development/setup.md](docs/development/setup.md). Releases: [latest and candidates](https://github.com/Viraj281105/Arogyarakshak/releases).

### Demo mode

`CLINICAL_DEMO_MODE=true` (never with `APP_ENV=production` — the API refuses to start) enables a deterministic demo kit:

- a striped **DEMO MODE** banner with a live **"What is simulated?"** panel (web and reviewer workspace);
- **Demo controls**: *Reset demo*, *Load Scenario A–E* (a fresh case whose synthetic documents run through the real upload pipeline) and one-time demo persona credentials;
- deterministic OCR replay for the committed Scenario C image only.

What is simulated: the documents, the reviewer personas and their "Demo verification only" status, the demo safety rules and playbooks, and Scenario C's OCR confidences. Everything else is the real code path. See [docs/JUDGE_DEMO.md](docs/JUDGE_DEMO.md).

### Demo scenarios

| | Scenario | Shows |
|---|---|---|
| A | Bill + discharge summary → plausibility conflict → named doctor's statement → signed appeal PDF | Human-authored vs machine-derived, immutable statement, PDF re-signing |
| B | Pre-auth request → readiness checklist → doctor confirms a clinical fact | "Needs a doctor's confirmation", no approval odds |
| C | Prescription with unclear handwriting → trust gate → two blind readers → per-tablet price check | Held-back medicines, consensus, price basis |
| D | Denial letter mentioning stroke signs → safety escalation → four-eyes retirement | Safety floor, governance |

Scripts: [demo/scenarios/](demo/scenarios/). Each is also an automated test.

## Limitations, said out loud

- Reference data are **curated subsets** (such as a 6-code plausibility table). DawaCheck has the 913 ceilings of NPPA's general orders, not those for one company's product. The CGHS list has 1,998 rows (October 2025) with rates for every city tier and hospital type; what the person does not say is assumed. Absence from any of them proves nothing, and many bill lines are still not compared.
- BimaNyay states a ground in only a few situations (the five-year moratorium, no policy term named, a waiting period that is over or does not apply, or papers the hospital keeps) and otherwise says what it still needs to know. **No insurance-law practitioner has reviewed the rules.**
- **Hindi and Marathi** text is machine-written and needs native-speaker review.
- A **confidently misread** OCR word cannot be detected; only low-confidence readings go to humans.
- Live processing progress is held in memory, so the API runs as **one process** (ADR-019).
- No real registry verification of reviewers. Keyword safety rules miss paraphrase and negation.
- The native mobile app is not published in any store and its phone behaviour is still being checked. Nothing is deployed publicly.
- Not safe for real users yet: see [the business strategy note](docs/business/BUSINESS_STRATEGY_2026-11-25.md).

## Implemented and planned

| Status | Items |
|---|---|
| **IMPLEMENTED** | Kadi pipeline, trust gate, human transcription consensus, DawaCheck price basis, BillNyay audit/plausibility/appeal/signed PDF, rejection-letter reader, part-payment line matching, accounts and sign-in, clinical review & safety governance, DaaviSetu readiness, BimaNyay appeals/SLA, SchemeSetu, case timeline, per-case tokens, retention sweep, demo kit |
| **DEMO-ONLY** | Synthetic documents, demo personas and "Demo verification only", demo safety rules/playbook, Scenario C OCR replay, demo reset / scenario loaders |
| **PLANNED (not implemented)** | Real registry verification, FAISS/pgvector search (no code; the unwired scaffold was removed), IndicXlit (blocked, #29), outcome probabilities (no dataset, #90), Jan Aushadhi store map |

---

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md) · [Agent manual](AGENTS.md) · AGPL-3.0 [License](LICENSE)
