# Component Specifications

This document outlines the detailed responsibilities, internal architecture, and boundaries of each component in **ArogyaRakshak**.

---

## 1. Kadi — Shared Intelligence & Context Layer (`packages/kadi`)

Kadi (कड़ी — "link in a chain") is the connective infrastructure that enables multi-module interoperability without requiring duplicate patient uploads.

### Core Responsibilities
- **Document Normalization**: Parses unstructured bills, prescriptions, policy wordings, and denial letters into a standard JSON schema:
  - Patient demographics (name, age, gender).
  - Hospital metadata (facility name, admission/discharge dates).
  - Diagnoses & procedure codes (ICD-10 mapping).
  - Medications (brand, active ingredient, dosage, quantity).
  - Billing line items (room rent, ICU, procedures, consultations, consumables).
- **Page Reading** (`kadi/ocr/`, `kadi/layout.py`, ADR-051): reads the text of a digital PDF, and scanned PDF pages, scans and photos by OCR. A picture is first cut to the page, evenly lit, turned and levelled in memory (`ocr/page_image.py`), and its figures are put back into their printed form (`ocr/figures.py`). A PDF is examined before it is drawn, so that a small file cannot use up the memory (`ocr/pdf_pictures.py`). Two lists of charges side by side are read one after the other. Measured on invented bills only (`docs/evaluation/bill-reading.md`).
- **Entity Resolution** (`kadi/resolution/`, ADR-006):
  - Catches spelling and qualifier variations via edit distance and fuzzy token overlap, with deterministic conflict guards for strength, dosage form, laterality, variant letters and opposite prefixes (#28).
  - Matches names across Latin and Devanagari scripts with rule-based romanization and Indic phonetic keys (#89). **IndicXlit** (AI4Bharat) is *not used*: its fairseq dependency has no Python 3.11 wheels (#29, open).
  - Optionally matches cross-lingual translated concepts (e.g. *Fever* ↔ *बुखार*) with **IndicSBERT** (L3Cube). Off by default (`KADI_SEMANTIC_MATCHING`, #30); semantic similarity can lead to an ask, never to a merge.
  - Merge / ask-user / new-entity branching (#31); thresholds are recalibrated from user answers with a bounded deterministic procedure — not RLHF (#88). Evaluated on a hand-curated synthetic pair set (`docs/evaluation/entity-resolution.md`).
- **Case Knowledge Graph** (`kadi/graph.py`, #86): on-request node-link projection of a case's entities with evidence on every edge. There is no graph database, and no clinical relationships are inferred.
- **ABDM Record Import** (`kadi/fhir_import.py`, #54): parses a client-supplied FHIR R4 bundle into case context through entity resolution. There is no live ABDM gateway pull (sandbox registration is pending) and no NRCeS profile validation.
- **Auto-Triggering** (`kadi/triggers.py`, `apps/api/app/auto_triggers.py`, #32): consent-bounded, read-only module checks run when a case has enough context; DaaviSetu claims are never auto-run.
- **Consent Boundary**: Enforces patient opt-in (`consent_opt_in`) before sharing extracted context across modules. Federated / zero-knowledge consent verification across nodes is a design only (ADR-007).
- **In-Memory Vector Search** *(planned)*: no code exists. The unwired `kadi/vector_store.py` scaffold (no FAISS inside, imported by nothing) was removed 2026-10-19 as dead code.
- **Direct-Identifier Redaction**: `kadi/privacy/redaction.py` (importable as `kadi.redaction`, an alias kept for existing callers) strips names, contact details and government IDs from any text retained after extraction (ADR-003). It lives in the dependency-free `kadi.privacy` package so `kadi.llm` can use it without a package-level import cycle (ADR-027).

---

## 2. BillNyay — Hospital Bill Auditing (`packages/billnyay`)

BillNyay compares itemized hospital bills with a small curated set of government rates and drafts a representation letter.

### Core Responsibilities
- **CGHS Rate Benchmarking**: Compares line items with Central Government Health Scheme (CGHS) rates effective 13 October 2025, NABH, Tier I (48 hand-picked names in `billnyay/data/cghs_rates.json`, ADR-032, then all 1,998 rows in `cghs_full_tier1.json`, ADR-043). Only a line that fits one row is compared; when several may fit, the person chooses. The rate follows the hospital's city, accreditation and ward when the person gives them (`billnyay/hospital.py`, ADR-044).
- **Bill Checks Without a Rate**: Asks about repeated lines, a total that does not add up, more days than the stay, and care billed beside a package (`billnyay/bill_checks.py`, ADR-047).
- **Package View**: Puts an operation next to the lines the CGHS document counts in its price, and compares the sum with the package rate (`billnyay/package_view.py`, ADR-050).
- **Kinds of Charge**: Sorts bill lines into room, doctor visits, treatment, tests, medicines, supplies, implants and fees, and adds up each (`billnyay/line_kinds.py`, `kadi/line_categories.py`, ADR-048).
- **Hindi and Marathi Bills**: Reads each line in English bill wording and applies the same rules; a line with an unknown word is not compared (`kadi/bill_words.py`, ADR-049).
- **Dated Lines**: Leaves out a date or serial number in front of a name when it looks up the rate; the stored name keeps it (`without_leading_date` in `kadi/line_items.py`, ADR-051).
- **Item Codes**: Takes the code a hospital prints beside a name out of it, when the table shows that it is one (`kadi/item_codes.py`, ADR-053).
- **Comparison Basis and Plausibility** (`rate_basis.py`, `plausibility.py`): compares per unit only when the line's units are known, and holds back lines whose figures do not add up.
- **PDF Text**: One bundled font, shaping for Hindi and Marathi, and the real words behind the shaped letters (`kadi/pdf_text.py`, ADR-057).
- **5-Agent Multi-Agent Chain**:
  1. `DocumentAuditor`: Categorizes and benchmarks bill charges against CGHS codes.
  2. `ClinicalReviewer`: Drafts medical-justification points with a language model. It has no literature lookup, and no clinician has verified its output.
  3. `RegulatoryAdvisor`: Retrieves provisions from a curated law library whose entries carry a verification status.
  4. `AppealDrafter / Barrister`: Formats an evidence-backed overcharge representation letter addressed to hospital billing management.
  5. `QAJudge`: Checks the draft against the other agents' structured output and sends issues back for revision. A draft with a number, attachment, study, law or opinion that has no source is not handed over. It compares the letter to the hospital with the audit line by line (`billnyay/letter_points.py`, ADR-056). It reduces unsupported statements and cannot guarantee their absence.

---

## 3. DaaviSetu — Claim Application Form Automation (`packages/daavisetu`)

DaaviSetu governs the **pre-claim submission lifecycle** for private commercial health insurance.

### Core Responsibilities
- **Cashless Pre-Authorization Pre-Filling**: Ingests patient details, treating doctor diagnosis, and estimated hospitalization costs from Kadi and auto-populates standardized cashless pre-auth request templates.
- **Claim Package** (`package_assembler.py`): Assembles the generated form and a checklist of the documents to attach. No insurer's own template or schema ships with the project; `form_filler.py` can fill a PDF template the caller supplies.
- **Coverage check** (`coverage.py`, ADR-083): compares what the person ticked on their policy schedule with the planned stay. It returns keys, figures and the policy's words; it never promises payment.
- **Boundary**: DaaviSetu only generates initial claim application packages. If an insurer subsequently rejects or reduces the claim, the case is handed off to **BimaNyay**.

---

## 4. BimaNyay — Claim Denial Appeals & Grievance Tracking (`packages/bimanyay`)

BimaNyay governs the **post-denial dispute and grievance escalation lifecycle**.

### Core Responsibilities
- **Repudiation Letter OCR & Clause Matching**: Ingests insurance rejection letters and policy schedules, extracting cited exclusion codes.
- **IRDAI Regulatory Violation Audit**: Audits repudiations against the **IRDAI Master Circular (May 29, 2024)**:
  - **Moratorium (60 months)**: bars contesting non-disclosure after 60 months of continuous coverage, except for established fraud.
  - **Claims Review Committee approval**: asked of the insurer in writing; not treated as a finding.
  - **Rules applied today** (`clause_auditor.py`, ADR-033): three outcomes (grounds found, more information needed, no ground found). A ground is stated only for the 60-month moratorium with no fraud alleged, or for a letter that names no policy term. Investigation-only, room-rent and delayed-intimation denials, and pre-existing disease under 60 months, return the facts to find out. Cashless turnaround times are not checked. No practitioner review yet.
- **3-Tier Statutory Appeal Drafter**:
  - **Tier 1**: Formal appeal to Insurer Grievance Redressal Officer (GRO).
  - **Tier 2**: Pre-formatted 2,000-character complaint for IRDAI Bima Bharosa portal.
  - **Tier 3**: Standardized Insurance Ombudsman Form VI (Rule 14(1)(b)) petition package.
- **Grievance SLA Tracking Engine**: Self-reported progress tracker with automated countdowns for the 14-day GRO window, 14 days for the insurer to answer on Bima Bharosa, and 1-year Ombudsman limitation deadline.

---

## 5. SchemeSetu — Healthcare Welfare Scheme Advisor (`packages/schemesetu`)

SchemeSetu connects underprivileged citizens with public healthcare coverage.

### Core Responsibilities
- **Eligibility Rules Engine** (`schemesetu/agent.py`, criteria in `schemesetu/thresholds.py`): deterministic rules backed by cited official sources, not RAG. Every result is provisional and carries its `sources`.
  - **PMJAY** (Ayushman Bharat, up to ₹5 Lakh/family/year): eligibility rests on SECC-2011 deprivation/occupational listing (or a state-verified database), ASHA/AWW/AWH families, age 70+ irrespective of income or, in Maharashtra, an Antyodaya ration card (ADR-082). The person is asked about each; the official list itself is never looked up, so without an answer about it the family result stays open (ADR-068).
  - **MJPJAY** (Mahatma Jyotirao Phule Jan Arogya Yojana, Maharashtra): all families in the state (GR dated 28 July 2023; integrated scheme from 1 July 2024), so stated residence decides; the household check also asks about a Maharashtra ration card, because the two cited restatements differ (ADR-068). Documentary requirements are not verified.
  - **Income is non-determinative**: neither scheme defines an annual income ceiling in the cited sources, so income is recorded and reported but never decides a verdict. Social category and the kind of ration card are not evaluated.
- **No embedding layer**: SchemeSetu computes no embeddings and runs no retrieval — eligibility is deterministic rule matching (`agent.py`, `thresholds.py`). The former `schemesetu/embeddings.py` scaffold (unwired, no ONNX runtime) was removed; cross-lingual embeddings belong only to Kadi's optional IndicSBERT signal (`kadi/resolution/semantic.py`, ADR-006).
- **Empanelled Hospital Directory** *(planned — not implemented)*: no hospital dataset or locator exists in `packages/schemesetu`.

---

## 6. DawaCheck — Medicine Pricing & Generic Alternatives (`packages/dawacheck`)

DawaCheck empowers patients to reduce recurring pharmaceutical expenses.

### Core Responsibilities
- **NPPA Schedule-I Price Verification**: Compares retail drug MRP against ceiling prices fixed by the National Pharmaceutical Pricing Authority (NPPA) under the Drugs (Prices Control) Order (DPCO).
- **Active Ingredient Normalization**: Maps branded formulations to their active chemical salt and dosage strength.
- **Jan Aushadhi pointer** (ADR-081): for every medicine, says where to look for a generic (official app, helpline). No price, stock, shop or bioequivalence data is held.

---

## 7. Apps & User Interfaces

### `apps/api` (FastAPI Backend)
- Exposes versioned `/api/v1` REST endpoints for all modules.
- Provides real-time Server-Sent Events (SSE) progress streams via `/api/v1/kadi/cases/{case_id}/stream`.
- Manages asynchronous PostgreSQL sessions; the schema is managed by Alembic migrations (ADR-020).

### `apps/web` (Next.js 16 Client)
- Responsive web portal built with Next.js App Router and React 19.
- Subscribes to live SSE status events to render multi-agent reasoning progress in real time.
- English, Hindi and Marathi interface; Hindi and Marathi are machine translated and unreviewed.

### `apps/mobile` (React Native / Expo Client)
- Expo client for patients, with sign-in, the five checks and a camera capture screen with framing guides.
- No edge detection or perspective correction on the phone (the server straightens a photo after upload, ADR-051), and no notifications: the reminder planner (`services/slaReminders.ts`) is not connected to a notification service.
- Not published to an app store; device testing is outstanding.

---

## 8. Zero-Overlap Boundary Matrix

| Module | Primary Scope (What It OWNS) | Out of Scope (What It DOES NOT DO) |
|---|---|---|
| **Kadi** | Shared entity extraction, entity resolution (incl. rule-based cross-script), case graph projection, ABDM bundle import, auto-triggers, consent. (Vector store: unwired scaffold.) | No legal rules, no pricing benchmarks. |
| **BillNyay** | Hospital bill line items vs CGHS rates; hospital overcharge appeals. | Does not audit insurance denials or check drug MRPs. |
| **DaaviSetu** | Pre-claim cashless pre-auth & reimbursement application forms. | Does not handle denials, appeals, or hospital rates. |
| **BimaNyay** | Post-denial insurance repudiation audit, IRDAI appeals, SLA tracking. | Does not audit hospital bills vs CGHS (leaves to BillNyay). |
| **SchemeSetu** | PMJAY & MJPJAY government welfare eligibility and hospital directory. | Does not handle commercial health insurance. |
| **DawaCheck** | Medicine MRP vs NPPA ceiling prices; where to look for a generic. | Does not audit hospital procedures or claim forms. |
