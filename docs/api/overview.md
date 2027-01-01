# API Gateway Reference (`apps/api`)

The **ArogyaRakshak API** is an asynchronous REST API built with FastAPI, providing document
ingestion, hospital bill auditing, insurance denial analysis, claim pre-authorization,
scheme eligibility and medicine pricing endpoints.

> Routes below are enumerated from the running application. The authoritative machine-readable
> contract is `/openapi.json`; regenerate this page from it after any route change.

> **Authorization (ADR-029):** every route needs an account session (web cookie or mobile
> `Authorization: Bearer`) except the public account routes, probes, and routes that require a
> staff credential. A `/cases/{case_id}/...` route opens only for the account that owns the case:
> `401` signed out, `403` another account. The per-route tables below do not repeat this on each
> row. Details: [`accounts.md`](accounts.md).

---

## 1. Documentation & Interactive Testing

When running locally, FastAPI provides automatic interactive OpenAPI documentation:
- **Swagger UI**: [http://localhost:47101/docs](http://localhost:47101/docs)
- **ReDoc**: [http://localhost:47101/redoc](http://localhost:47101/redoc)
- **OpenAPI Schema (JSON)**: [http://localhost:47101/openapi.json](http://localhost:47101/openapi.json)

---

## 2. API Endpoints Directory

### System & Health

| Method | Route | Description | Response Code |
|---|---|---|---|
| `GET` | `/health` | Health check, version, and LLM availability | `200 OK` |

```json
{
  "status": "ok",
  "version": "1.0.0",
  "groq_configured": false,
  "groq_model": "openai/gpt-oss-120b"
}
```

`groq_configured` is `false` when `GROQ_API_KEY` is unset. In that state Kadi extraction
falls back to regex heuristics and BillNyay appeal letters are a statutory template rather
than an LLM draft. Treat it as a degraded-mode indicator, not decoration.

### Kadi (Shared Intelligence Layer)

| Method | Route | Description | Response Code |
|---|---|---|---|
| `POST` | `/api/v1/kadi/cases` | Creates a case session. Body: `{"consent_opt_in": bool}` | `201 Created` |
| `POST` | `/api/v1/kadi/cases/{case_id}/upload` | Multipart document upload; schedules transient OCR + extraction | `202 Accepted` |
| `GET` | `/api/v1/kadi/cases/{case_id}/stream` | Server-Sent Events processing progress | `200 OK (text/event-stream)` |
| `GET` | `/api/v1/kadi/cases/{case_id}` | Returns the case and its extracted entities | `200 OK` |
| `GET` | `/api/v1/kadi/cases/{case_id}/timeline` | Plain-language case history built only from persisted records (`events[]` with `at`, `label`, `detail`, `actor` = `MACHINE`/`HUMAN`/`PATIENT`), plus `in_progress` / `failure` from the live processing status and `now` (current medicine trust counts). A step is never listed before its record exists. | `200 OK` |

A case may hold several documents: upload again to the same case (the web's "Add another
document to this case"). A byte-identical re-upload is reported as a duplicate and adds nothing.

**Consent.** `consent_opt_in` defaults to `false` when omitted. It is stored on the case and
enforced by every module that reads Kadi context — see §5.

**Upload constraints.** Allowed extensions: `.pdf`, `.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`,
`.txt`, `.csv`. Maximum size is `MAX_UPLOAD_BYTES` (default 10 MB).

| Condition | Status |
|---|---|
| Unsupported extension | `415 Unsupported Media Type` |
| Body exceeds the size limit | `413 Request Entity Too Large` |
| Empty body | `400 Bad Request` |

### BillNyay (Hospital Bill Audit)

| Method | Route | Description | Response Code |
|---|---|---|---|
| `POST` | `/api/v1/billnyay/cases/{case_id}/audit` | Audits billing line items against CGHS rates. The rates follow the case facts `hospital_city`, `hospital_accreditation` and `ward_type` (saved with `PUT /api/v1/kadi/cases/{case_id}/facts`; ADR-044). `hospital` in the response says which were used; `null` means assumed | `200 OK` `bill_checks` holds questions that need no rate (a repeated line, the total, the days, a package) and which checks could not be made (ADR-047). `by_kind` adds up each kind of charge, and each line has its `kind`; `unsorted` when it cannot be told (ADR-048). `read_as` is the English reading of a Hindi or Marathi line, `null` otherwise or when a word is unknown (ADR-049). `packages` has one entry for each document with an operation: the lines in groups, what the operation and the `included` lines come to (`billed`), and the package rate (`reference`), or `no_comparison` with the reason (ADR-050). |
| `PUT` | `/api/v1/billnyay/cases/{case_id}/lines/{line_id}/cghs-row` | Saves which CGHS row a bill line means: `{"code": "RI089"}`, `"NONE"` when no offered row fits, or `null` to remove the answer. Returns the new `AuditResponse`. `404` for a line of another case, `422` for a row that was not offered | `200 OK` |
| `PUT` | `/api/v1/billnyay/cases/{case_id}/lines/{line_id}/count` | Saves how many visits, days or other units a line covers when the bill does not say: `{"count": 3}`, or `null` to remove it. Returns the new `AuditResponse`. `404` for a line of another case, `422` when the line needs no number or the number cannot be right | `200 OK` |
| `POST` | `/api/v1/billnyay/cases/{case_id}/appeal` | Runs the agent chain and returns an IRDAI appeal letter. `letter_kind` says which letter it is: `insurer_denial_appeal`, or `hospital_bill_query` (built from the bill audit without a language model: for a bill that no insurer decided on, and when no model is available). `502` when a letter could not be written, or when a figure of the letter to the hospital differs from the audit (ADR-056). An optional body `{"include": ["<id>", ...]}` (1 to 500 ids from `questions` in the audit response) writes the letter to the hospital with only those points and no language model; `409` when a point is no longer in the audit (ADR-054) | `200 OK` |
| `GET` | `/api/v1/billnyay/cases/{case_id}/appeal/pdf` and `.../appeal/verify` | The stored, signed PDF of a letter, and the check that it is unchanged. A case keeps one letter of each kind (ADR-055): `?letter_kind=insurer_denial_appeal` or `hospital_bill_query`; without it, the letter written last. `409` when that letter was not written | `200 OK` |
| `POST` | `/api/v1/billnyay/cases/{case_id}/grievance` | Drafts a Bima Bharosa complaint package + portal deep link | `200 OK` |

**`AuditResponse`** distinguishes three outcomes per line. An item with no CGHS counterpart is
reported as `not_benchmarked` with a `null` benchmark — it is **not** "fair", and clients must
not render it as such.

```jsonc
{
  "case_id": "CASE-a1b2c3d4",
  "total_charged": 20183.0,          // every audited line
  "total_benchmark": 6000.0,         // benchmarked lines only
  "benchmarked_charged": 20150.0,    // charged total for benchmarked lines only
  "potential_savings": 14150.0,      // benchmarked_charged - total_benchmark, floored at 0
  "deviations_count": 3,
  "benchmarked_count": 3,
  "unmatched_count": 1,
  "unmatched_amount": 33.0,
  "audit_items": [
    {
      "item_name": "ICU (1 day)",
      "charged": 18500.0,
      "cghs_benchmark": 5400.0,      // null when not benchmarked
      "deviation_percentage": 242.59,
      "is_deviation": true,
      "benchmarked": true,
      "status": "overcharged",       // overcharged | within_benchmark | bundled | not_benchmarked
      "benchmark_basis": "₹5,400 per day × 1 day",
      "not_benchmarked_reason": null,
      "line_id": "ENT-1",
      "cghs_row": {"code": "CC001", "name": "…", "rate": 5400.0, "unit": "per day"},  // null when none
      "candidates": [],              // rows to choose from (same shape as cghs_row)
      "choice": null,                // the saved answer: a code, "NONE" or null
      "count": null                  // {"unit": "visit", "most": 999, "answer": 3 | null} when the person must say how many
    }
  ]
}
```

**Rate basis (ADR-012).** Each CGHS entry has a `billing_unit` (`per_day`, `per_visit`,
`per_session`, `per_shift`, `per_bottle`, `per_service`). A recurring rate is applied only
to a count the line states ("3 days", "2 visits", "x 2", "Qty 2"); "ICU 18500" with no day
count is `not_benchmarked` with `not_benchmarked_reason` ("The reference rate is per day,
and this bill line does not say how many days…"). Per-service lines (a scan, a package) are
compared as one service unless a count is stated. CGHS rates are reference rates for CGHS
beneficiaries, not a legal cap on private hospitals; clients say so.

**`AppealResponse`** carries `llm_backed`, which is `false` when the letter is the offline
statutory template rather than an LLM draft grounded in the case.

```json
{
  "case_id": "CASE-a1b2c3d4",
  "appeal_letter": "SUBJECT: Formal Notice of Representation ...",
  "scorecard": { "overall_score": 88, "status": "approve", "sub_scores": {}, "issues": [] },
  "status": "approve",
  "llm_backed": false
}
```

### DaaviSetu (Claim Pre-Authorization)

| Method | Route | Description | Response Code |
|---|---|---|---|
| `POST` | `/api/v1/daavisetu/cases/{case_id}/claim` | Submits and persists the pre-auth form | `200 OK` |
| `GET` | `/api/v1/daavisetu/cases/{case_id}/claim/pdf` | Downloads the Annexure-B PDF rendered from the submitted claim | `200 OK (application/pdf)` |
| `POST` | `/api/v1/daavisetu/coverage/check` | Compares confirmed values of a policy schedule with a planned stay; each finding quotes the policy (ADR-083). Needs sign-in, stores nothing | `200 OK` |
| `GET` | `/api/v1/daavisetu/cases/{case_id}/claim/standard-form` | The 92 fields of the standard cashless form, who fills each one, and what waits for a yes (ADR-074) | `200 OK` |
| `POST` | `/api/v1/daavisetu/cases/{case_id}/claim/standard-form` | That form as a PDF on our own paper. Answers are not stored; `409` without a confirmed sheet, `422` names refused fields | `200 OK (application/pdf)` |

The POST persists the submitted form to `daavisetu_claims` (one row per case; re-submitting
updates it). The PDF renders **only** from that persisted claim — no field is re-derived or
invented at download time. Requesting the PDF before submitting a claim returns **`409
Conflict`** rather than a form containing a fabricated policy number.

### BimaNyay (Claim Denial Dispute & IRDAI Appeals)

| Method | Route | Description | Response Code |
|---|---|---|---|
| `POST` | `/api/v1/bimanyay/analyze` | Checks a claim denial and drafts 3-tier appeals. Optional `?language=en\|hi\|mr`. Optional body fields `fraud_alleged`, `policy_clause_cited` (`true`, `false`, or `null` for not known). Returns `outcome` (`GROUNDS_FOUND`, `NEEDS_MORE_INFORMATION`, `NO_GROUNDS_FOUND`, which means no rule covers this `denial_category`, not that the decision was checked and found sound), `primary_dispute_grounds`, `regulatory_violations` (only with grounds), `information_needed`, `questions_for_insurer` and three drafts. **Breaking (ADR-033):** `is_wrongful_denial`, `reversal_probability_score` and `probability_basis` were removed. Refused with `422`: tenure outside 0–100 years, claimed amount ≤ 0, negative denied amount, denied more than claimed, NaN/infinity | `200 OK` |
| `POST` | `/api/v1/bimanyay/denial-letter/read` | Reads an uploaded insurer rejection letter (multipart `file`: pdf, png, jpg, jpeg, webp, bmp or txt; size limit `MAX_UPLOAD_BYTES`) and proposes the form facts (ADR-038): `facts` has nine fields (`insurer_name`, `policy_number`, `claim_number`, `letter_date`, `claimed_amount`, `paid_amount`, `denied_amount`, `stated_reason`, `clause_cited`), each `found` (with `value` and the exact `quote` from the letter), `unclear` (candidates, no value) or `not_found`. `category_suggestion` is `suggested`, `unclear` or `none`. `status` is `read`, `partly_read` or `unreadable`. `note` (added 2026-12-15) says why a reading is poor: `partial` (some pages not read), `low_quality` (hard to read), `script_tried` (the Hindi and Marathi second pass ran and it is still poor), `script_not_enabled` (garbage, and that pass did not run or its weights are missing), or null. The apps word it in the person's language; `message` is the same sentence in English. Each fact also has `source` (`rules`, or `model` when the optional `DENIAL_LETTER_LLM_ENABLED` pass filled a gap with an exact quote from the letter). Always `requires_confirmation: true`: the person must confirm every value. Nothing is stored or logged; response is `Cache-Control: no-store`. Refused with `401` (signed out), `400` (empty), `413` (too large), `415` (type), `503` + `Retry-After` (OCR busy) | `200 OK` |
| `POST` | `/api/v1/bimanyay/policy-clause/find` | Finds the clause an insurer cites in the person's own policy (ADR-066). Multipart: `clause_reference` (up to 300 characters) and either `file` (same types and size limit as the letter) or `policy_text` (up to 200,000 characters). Returns `status` (`read`, `partly_read`, `unreadable`), `note`, `pages_total`, `pages_read` and `result`: `status` (`found`, `several`, `mismatch`, `not_found`), `clauses` (each with `heading`, `under` and `passages`, exact quotes with their `page`), `reason` for `not_found` and `mentioned_on`. Needs a signed-in person. Nothing is stored; `Cache-Control: no-store`. | `200` (`400` empty file, or not exactly one of file and text, `401`, `413`, `415`, `422`, `503` reader busy) |
| `POST` | `/api/v1/bimanyay/timeline` | Computes statutory GRO / Bima Bharosa / Ombudsman SLA deadlines. Optional `language` (`en`, `hi`, `mr`) for titles, instructions and explanations (task 5.4; the stored record stays English; hi/mr unreviewed). Optional `insurer_reply_date` (YYYY-MM-DD): the Ombudsman's one-year limit counts from it; without it the start date is used and the response warns the real deadline may be earlier. Refused with `422`: a date that is not a real `YYYY-MM-DD` date, a reply date in the future, an unknown `current_tier` | `200 OK` |

`POST /api/v1/bimanyay/dispute` (plan item I6, ADR-076) plans the dispute after the first complaint. It takes `earlier` and `now` as `follow-up` does, `complaint_sent_on`, `answer` (`NOTHING_YET`, `REFUSED`, `PART_PAID`, `PAID`, `ASKED_FOR_PAPERS`), `answer_on`, `new_reason`, `papers_asked_for`, `papers_wanted_by`, `papers_held`, `court_case`, `state` and `?language=en|hi|mr`. What is not known stays `null` and comes back in `questions`. It returns `step` (one next step, with its date), `letters` (the step's own first; the Ombudsman statement as soon as the conditions are met), `papers`, `changes`, `no_longer_relied_on`, `new_reason` (kept beside the first reason), `ombudsman` (each condition with its rule), `office` (one office, or every office of a split state: none is chosen) and `hearing` (one page of notes). It never says how a case will end. Dates that do not fit together are refused with `422`. Nothing is stored, and the response is `no-store`.

`POST /api/v1/bimanyay/follow-up` (task 5.5) takes `earlier` and `now` (two `analyze` payloads for the same policy and insurer: the facts the first appeal used, and the facts in the newest letter), `reply_kind` (`REJECTED_AGAIN`, `NEW_REASON`, `PART_PAID`, `NO_REPLY`, `ASKED_FOR_PAPERS`), optional `first_appeal_date` and `reply_date` (real past dates), for `ASKED_FOR_PAPERS` optional `papers_enclosed` and `papers_to_follow`, and `?language=en|hi|mr`. It returns `outcome`, `changes` (from the facts only), `grounds_now`, `no_longer_relied_on` (provisions the first appeal used that the newest facts no longer support), `information_needed`, `questions_for_insurer` and `letter`. Grounds are worked out again from the newest facts, so no unsupported claim is repeated, and no missed deadline is alleged. Nothing is stored and the response is `no-store`; facts about a different policy or insurer are refused with `422`.

For some types of `denial_category`, `analyze` also uses these optional fields (ADR-045, ADR-046; `null` means not known, and an answer for another type is ignored). `WAITING_PERIOD`: `waiting_period_kind` (`INITIAL`, `SPECIFIC_DISEASE`, `PRE_EXISTING`), `treatment_after_accident` and `condition_declared` (`true` or `false`). `MISSING_DOCUMENTS`: `missing_papers_from_hospital` (`true` or `false`). `SUB_LIMIT_OR_COPAY`: `policy_limit_kind` (`SUB_LIMIT` in rupees, `CO_PAYMENT` in percent), `policy_limit_value` (0 or more) and `limit_is_only_reason` (`true` or `false`). `CASHLESS_REFUSED`: `repayment_claim_sent` (`true` or `false`); its drafts and questions do not call the request a refused claim. `NON_PAYABLE_ITEMS` and `REASONABLE_CHARGES` need none.

`POST /api/v1/bimanyay/analyze` also accepts two optional fields (task 3.5): `claim_number` (up to 60 characters, as written on the insurer's letter) and `insurer_letter_date` (`YYYY-MM-DD`, a real date, not in the future; `422` otherwise). Blank counts as not given. When given they are printed exactly in the GRO letter, the Bima Bharosa text and the Ombudsman statement; when the claim number is missing the GRO letter and the Ombudsman statement carry a `[CLAIM NUMBER]` placeholder to fill in, the portal text carries none, and the policy number is never used in its place.

It also accepts what the letter says besides the reason (ADR-059): `paid_amount` (0 or more, not more than the claimed amount; `422` otherwise) and `policy_clause_text` (up to 300 characters, printed in the letter to the insurer). Leave out or send `null` for not known. Send only values the person confirmed.

`POST /api/v1/bimanyay/denial-letter/read` also returns `answers`: `waiting_period_kind`, `policy_limit_kind`, `policy_limit_value`, `missing_papers_from_hospital` and `fraud_alleged`, each `found` with a `value` and a `quote`, or `not_found`. They are proposals; the server does not use them.

`POST /api/v1/bimanyay/analyze` returns `open_questions` (ADR-060): what to ask the person next, first one first. Each has `key`, the request field the answer fills, and `types`, used only for `denial_category` (the type chosen, then the types the insurer's reason reads like). Only facts whose answer can change the result are listed; the list is empty when none can. A check without `case_id` replaces the account's earlier record without a case for the same policy number.

`POST /api/v1/bimanyay/deductions/match` compares a cut with the person's own bill and stores nothing. With `policy` (`room_limit_per_day` with `room_days`, `co_payment_percent`, `deductible`, `claim_limit`; only what the person read in the policy) it also returns `calculations` (ADR-061, ADR-062), best fit first. Each has `room_method` (which charges the room limit lowers, null when none), `steps` in the order used (`rule`, `base`, `amount`, and the other figures of that sum: `line_index`, `days`, `whole_stay`, `room_cut`, `room_charge`), `total`, `difference` (cut minus total) and `fit`: `exact` (within one rupee), `less` or `more`. `item_sets` are lines that must also be uncovered for it to fit; `item_set_count` above 5 means they are only counted. A line may carry `kind` (BillNyay's) and `group` (the person's choice: `room`, `related`, `medicines`, `other`), which wins; `groups` says what was used. It may also carry `limit` (the most the policy pays for that item, not used on a room line) and `days` (for a room line; if empty, read from its words); `line_days` says what was used. `room_days_found` is set when those days do not add up to `room_days`: the rooms are then taken together. `room_check` says whether the limit applied. `whole_percent` and `round_sum` are questions to ask, not findings.

These take all input from the request body and read no Kadi case context, so they are not
subject to the consent gate.

### SchemeSetu (Scheme Eligibility)

| Method | Route | Description | Response Code |
|---|---|---|---|
| `POST` | `/api/v1/schemesetu/eligibility` | Provisional PMJAY & MJPJAY eligibility with cited official sources | `200 OK` |
| `POST` | `/api/v1/schemesetu/household-check` | One answer per scheme with its reason or the one step that can decide it, the questions still open, what to carry, and what to do when refused (ADR-068). Each source says in plain words what it states, when we last looked, and whether its page changed since (ADR-085) | `200 OK` |
| `POST` | `/api/v1/schemesetu/treatment-search` | Closest entries of the Maharashtra list of treatments (order of 4 November 2025) for a text in English, Hindi or Marathi, as printed, with their page. A search, never a statement that a treatment is covered. The text is sent in the body and is neither stored nor logged (ADR-073) | `200 OK` |

A deterministic rule set with no income threshold. Neither scheme defines an annual income ceiling
in the cited official sources, so `income` is listed under `non_determinative_factors` and never
decides a verdict. PMJAY is `eligible` when `has_member_aged_70_or_above` or
`is_asha_or_anganwadi_family` is `true` (both optional booleans, also accepted by the reasoning,
transition and case eligibility routes, and not stored in the income profile), and otherwise
`ambiguous`, because the SECC-2011 or state beneficiary list is not checked.
MJPJAY is `eligible` for a stated Maharashtra resident. Two more optional answers (`yes`, `no`, `not_sure`)
sharpen this: `on_pmjay_list`, what the official check said, and `maharashtra_ration_card`. Only with
`on_pmjay_list: "no"` and a no to the other two can PMJAY be `ineligible`; with `maharashtra_ration_card`
MJPJAY needs both the state and the card. Each
result carries `criteria_provenance` and `sources` (URL, document, publisher, date). The former
`confidence_score` field was removed. `category` and `medical_need` are accepted but do not
influence the result.

`PUT /api/v1/schemesetu/cases/{case_id}/income-profile` (#92, consent-gated) returns a `trigger`
with `status` `FIRE` | `NO_CHANGE` | `INSUFFICIENT_EVIDENCE`, `schemes_applicable`,
`newly_applicable` and `income_role: "NON_DETERMINATIVE"`. It fires when a scheme newly applies
(first saved profile, or a move into Maharashtra); an income change alone never fires.

### DawaCheck (Medicine Pricing)

| Method | Route | Description | Response Code |
|---|---|---|---|
| `POST` | `/api/v1/dawacheck/benchmark` | Checks a billed medicine price against NPPA ceiling prices | `200 OK` / `404 Not Found` / `422` |
| `POST` | `/api/v1/dawacheck/check-bill` | Checks up to 100 medicine lines: each above (by how much), at or under, or not compared (why), and the total above. `salt_in_name` is set when a salt in the name was read past (ADR-079). Stores nothing (ADR-067) | `200 OK` / `422` |
| `POST` | `/api/v1/dawacheck/medicines/read` | Reads a photo of one strip, box or bottle (`kind=pack`) or a printed prescription (`kind=prescription`) into bill lines to correct, each value with its words. Multipart: `kind`, `file`. Needs a signed-in person. `unread` lists what was not read for certain; if one ingredient is there, no name is given. Compares and stores nothing (ADR-078) | `200 OK` / `401` / `413` / `415` / `422` / `503` |
| `GET` | `/api/v1/kadi/cases/{case_id}/claim-pack` | Claim Pack ZIP (ADR-015). Needs a signed-in owner of the case (ADR-029) and consent (403 otherwise; errors are `{detail, message}`). Read-only and in-memory: no LLM or network call, no row written, no original uploaded file. Files: `README.txt`, `01_documentation_checklist.txt`, `02_deadline_timeline.txt`, `03_bill_audit.txt`, `04_appeal_draft.txt`, `05_medicine_price_check.txt`, `06_insurer_dispute_letters.txt`, `07_letter_to_hospital.txt`, `preauth_form.pdf` (only if claim details were submitted), `manifest.txt`, `manifest.json`. A section with no data states "Not available for this case" and `included: false` in the manifest |
| `GET` | `/api/v1/dawacheck/cases/{case_id}/benchmark` | The case's medicines: trust decision per medicine, then a per-unit price check (consent required) | `200 OK` |

Backed by the 913 ceilings of NPPA's general orders of March to November 2026 (ADR-072), not the orders for one company's product. A name that is
unknown, fits several rows, or lacks its form returns `404` with the reason and the rows that exist. Brand names are known for 11 products. A salt is read past only in a known pair
("metformin hydrochloride", ADR-079). Every answer with a ceiling has `prices_from` and `latest_order` (the dates of the list; `latest_order` is null when there is none) and
`reference_outdated`, true from the next 1 April until the new prices are loaded (ADR-080).

**Price basis (ADR-012).** NPPA ceilings are per tablet/capsule/vial. `/benchmark` accepts
`price_basis` (`PER_UNIT` | `PER_STRIP` | `PER_PACK` | `LINE_TOTAL` | `UNKNOWN`),
`units_per_pack` and `quantity`; without `price_basis` the legacy contract (per unit) applies
unless the name states a pack ("(15s)"). Case medicines use what the document stated (bill
line or a "Rate per tablet" heading) and never the legacy default. Responses carry
`comparison_status` (`COMPARED` | `CANNOT_COMPARE`), `price_basis`, `price_basis_label`
("per strip of 15"), `basis_source` (`DECLARED` | `DOCUMENT_LINE` | `DOCUMENT_HEADER` |
`API_DEFAULT` | `NONE`), `basis_evidence`, `mrp` (amount as billed), `billed_unit_price`,
`nppa_ceiling_price` (per `unit_label`), `comparison_reason_code`, `comparison_note`.
When not compared, `is_overcharged`, `deviation_percentage` and `billed_unit_price` are
`null` — clients must not render a verdict.

---

### Clinical Review, Safety Governance & Human OCR Resolution (ADR-011)

Design, credential model and threat model: [`docs/architecture/clinical-review.md`](../architecture/clinical-review.md).
Headers: patient routes need the account session; reviewer `X-Reviewer-Token`; hospital desk
`X-Institution-Token`; operator `X-Governance-Admin-Key` (routes return `503` when
`CLINICAL_GOVERNANCE_ADMIN_KEY` is unset). Reviewer and institution credentials are
header-only and shown once at registration.

**Reviewers** (`/api/v1/kadi`)

| Method | Route | Auth | Description |
|---|---|---|---|
| `POST` | `/clinical-reviewers` | none | Self-register; returns the credential once. Status is at most `SELF_DECLARED` |
| `GET` | `/clinical-reviewers?category=&specialty=` | none | Directory of **independently verified** reviewers only (plus demo fixtures in demo mode). Self-declared reviewers are never listed |
| `GET` | `/clinical-reviewers/{id}` · `/clinical-reviewers/me` | none · reviewer | Profile by the ID a reviewer shares with their patient; `404` for inactive, or for demo reviewers outside demo mode |
| `POST` | `/clinical-reviewers/me/deactivate` | reviewer | Deactivate own credential |
| `POST` | `/clinical-reviewers/{id}/safety-board` | governance | Seat/unseat a doctor on the safety board |
| `POST` | `/clinical-reviewers/{id}/verification` | governance | `external` → `EXTERNAL_VERIFICATION_UNAVAILABLE` (no registry integration); `demo` only in demo mode |

**Case holder** (`/api/v1/kadi/cases/{case_id}/...`, case token)

| Method | Route | Description |
|---|---|---|
| `POST` | `/clinical-reviews` | Request a statement. Needs case consent **and** `share_with_reviewer_consent: true`; freezes the evidence packet |
| `GET` | `/clinical-reviews[?source_module=]` · `/clinical-reviews/{review_id}` | Status, evidence shared, published statements only |
| `POST` | `/clinical-reviews/{review_id}/assign` | Assign a doctor (`reviewer_id`) |
| `POST` | `/clinical-reviews/{review_id}/cancel` | Revoke sharing; reviewer access ends immediately |
| `GET` | `/clinical-reviews/{review_id}/audit` | Audit trail (no clinical text) |
| `GET` | `/clinical-context` | All human-review outputs + safety signals, each with provenance |
| `GET` | `/safety-escalations` | Escalations from ACTIVE rules (not consent-gated), including upload-time full-text matches; `scope_note` states what text was checked. `status` is `EVALUATED`, or `UNAVAILABLE` (`active_rule_count: null`) when the rules could not be evaluated — render as "Safety check unavailable", never as "no escalation" |
| `GET`/`POST` | `/transcriptions` | List tasks / flag a whole extracted medicine entry as possibly misread (`field_type` must be `MEDICINE_NAME`). A RESOLVED task has `outcome`: `APPLIED`, or `NOT_APPLIED` when the agreed reading could not be placed (the entry stays unsettled) |
| `POST` | `/transcriptions/{task_id}/assign` · `/cancel` | Assign a reader (`share_with_reviewer_consent` required) / cancel |

**Reviewer** (`/api/v1/kadi`, reviewer credential; only assigned work is visible, otherwise `404`)

| Method | Route | Description |
|---|---|---|
| `GET` | `/clinical-reviews/assigned` · `/clinical-reviews/{review_id}` | Queue; detail with COI context, own statements, confirmation sentences |
| `POST` | `/clinical-reviews/{review_id}/accept` · `/decline` | Accept with mandatory `coi_category` (+ `coi_disclosure`) / decline |
| `GET` | `/clinical-reviews/{review_id}/evidence` | Frozen evidence packet (`409` until COI declared) |
| `POST`/`PUT` | `/clinical-reviews/{review_id}/statements[/{statement_id}]` | Create / edit own DRAFT |
| `POST` | `.../statements/{statement_id}/submit` · `/return-to-draft` | Lock / unlock |
| `POST` | `.../statements/{statement_id}/finalize` | `{"confirmation": true, "confirmation_text": "<exact sentence>"}` — `422` otherwise |
| `POST` | `.../statements/{statement_id}/revise` · `/withdraw` | New version / retract (`reason`) |
| `POST` | `/clinical-reviews/{review_id}/facts/{fact_id}/decision` | `CONFIRMED` / `REJECTED` / `CANNOT_DETERMINE` + confirmation; immutable |
| `GET` | `/transcriptions/assigned` · `/transcriptions/{task_id}` | Blind task view (HIGH-risk hides the OCR guess) |
| `POST` | `/transcriptions/{task_id}/readings` | One independent reading per reader |

**Safety governance** (`/api/v1/kadi`)

| Method | Route | Auth | Description |
|---|---|---|---|
| `GET` | `/safety-rules[?status=ACTIVE\|SUPERSEDED\|RETIRED\|ALL_PUBLIC]` · `/{rule_id}` · `/{rule_id}/versions` · `/{rule_id}/audit` | none | Published rules, history, audit |
| `GET` | `/safety-rules/workspace` | board | All rules incl. drafts |
| `POST`/`PUT` | `/safety-rules` · `/{rule_id}` | board | Propose / edit own DRAFT (source, version, section, limitations, review date required) |
| `POST` | `/{rule_id}/submit` · `/decisions` · `/activate` · `/retire` · `/new-version` | board | Lifecycle; proposer cannot approve own rule; approvals bound to content hash. `/retire` is four-eyes: the first call records a request (rule stays ACTIVE, `retirement_requested_by` set), a different board member's call retires it |
| `GET` | `/clinical-demo/status` | none | `demo_mode`, banner text, the live "what is simulated" list and scenario scripts. Discloses nothing when demo mode is off |
| `POST` | `/clinical-demo/seed` | governance + demo mode | Demo reviewers, institution, playbooks (`playbook_id` for Scenario B, `diabetes_playbook_id` for Scenario E), rules (rotates credentials) |
| `POST` | `/clinical-demo/reset` | governance + demo mode | Body `{"confirm": "RESET DEMO"}`. Deletes cases holding a committed synthetic demo document (others are kept), removes demo safety rules and re-seeds them ACTIVE, rotates credentials; returns them. Idempotent, serialised |
| `POST` | `/clinical-demo/scenarios/{A-E}` | governance + demo mode | Fresh consented case with the scenario's synthetic documents run through the real upload pipeline; returns `case_id`, `access_token`, per-document processing outcome |

Demo routes return `403` unless `CLINICAL_DEMO_MODE=true` **and** `APP_ENV` is not
`production` (the API also refuses to start with both).

**Module additions**

| Method | Route | Description |
|---|---|---|
| `GET` | `/api/v1/billnyay/cases/{case_id}/clinical-plausibility` | Bounded plausibility check; `CLINICAL_REVIEW_REQUIRED` when indicated. Never a necessity determination. `assessment.conflicting_items` lists interventions the reference expects for an undocumented diagnosis; `safety_check.status` / `assessment.safety_check_status` report `UNAVAILABLE` when the safety evaluation failed |
| `POST` | `/api/v1/billnyay/cases/{case_id}/appeal` | Now also returns `human_clinical_statement_attached`, `clinical_statements`, `clinical_annex` (verbatim, empty when none) and `clinical_statement_notice` (patient-facing only). The PDF carries the annex only when a statement exists, and is re-rendered and re-signed whenever a BillNyay statement is finalized, withdrawn or its review cancelled |
| `POST` | `/api/v1/bimanyay/analyze` | Result now includes `clinical_review` (does the denial turn on clinical judgment?) |
| `GET` | `/api/v1/bimanyay/cases/{case_id}/clinical-statements` | Finalized statements + verbatim `annex_text` for the appeal tiers |
| `POST` | `/api/v1/daavisetu/institutions` | Register a hospital desk; credential shown once |
| `GET`/`POST`/`PUT` | `/api/v1/daavisetu/playbooks[/{id}]` | Institution-private playbooks |
| `POST` | `/api/v1/daavisetu/playbooks/{id}/activate` · `/new-version` · `/retire` | Playbook lifecycle (immutable once ACTIVE) |
| `POST` | `/api/v1/daavisetu/cases/{case_id}/readiness` | Documentation checklist; optional `playbook_id` + institution credential |
| `POST` | `/api/v1/daavisetu/cases/{case_id}/readiness/clinical-confirmations` | Route clinical-fact items to a doctor |
| `GET` | `/api/v1/daavisetu/cases/{case_id}/claim/package` | ZIP now includes `preauth_readiness.txt` |
| `GET` | `/api/v1/dawacheck/cases/{case_id}/benchmark` | Benchmarks only medicines the trust gate allows (`clinical-review.md` §10.4). Each row carries `trust = {state, label, benchmarkable, reasons}`: `MACHINE_EXTRACTED` / `HUMAN_RESOLVED` are benchmarked; `AWAITING_HUMAN_READING`, `READERS_DISAGREED`, `READING_NOT_APPLIED` and `OCR_UNCERTAIN` (reasons `AMBIGUOUS`, `POSSIBLE_MATCH`, `OVER_CAP`, `UNGROUNDED`) are not, and `note` says why. Also `name_provenance`, `transcription_status` (`OPEN`, …, `NOT_APPLIED`, `OCR_UNCERTAIN`). Prices are compared per unit |

### "Why am I seeing this?" explanations (ADR-017)

Every finding carries an additive `explanation` object (no new route, so the finding's own
authorization and consent rules apply unchanged; `null`/absent on clients that predate it):

| Where | Finding |
|---|---|
| `POST /billnyay/cases/{case_id}/audit` → `audit_items[].explanation` | one audited bill line |
| `GET /dawacheck/cases/{case_id}/benchmark` → `[].explanation`; `POST /dawacheck/benchmark` → `explanation` | one medicine comparison (or why it was held back) |
| `POST /daavisetu/cases/{case_id}/readiness` → `items[].explanation` | one readiness item |
| `POST /bimanyay/timeline` → `timeline_events[].explanation` | one statutory deadline |

```jsonc
{
  "finding_type": "BILLNYAY_LINE",       // | DAWACHECK_MEDICINE | DAAVISETU_ITEM | BIMANYAY_DEADLINE
  "headline": "“Consultation (1 visit)” was charged ₹500; the CGHS reference for this line is ₹350 (42.86% above).",
  "evidence": [{ "label": "Bill line", "value": "…", "provenance": "OCR_EXTRACTED", "document": "bill.pdf", "source_text": null }],
  "rules": [{ "kind": "REFERENCE_TABLE_ROW", "name": "…", "source": "CGHS rate schedule CGHS-2025-10-13-NABH-TIER1",
              "facts": [{ "label": "Reference rate", "value": "₹350" }, { "label": "CGHS procedure code", "value": null }] }],
  "trust": { "code": "MACHINE_READ_LINE", "label": "Machine-read bill line", "detail": "…" },
  "undetermined": [{ "code": "REFERENCE_IS_BENCHMARK", "reason": "…" }],
  "not_recorded": ["CGHS reference rate: …: CGHS procedure code"],  // derived from the null values
  "generated_by": "deterministic rules over stored data; no AI model was used to write this explanation",
  "disclaimer": "…"
}
```

`provenance` ∈ `OCR_EXTRACTED`, `LLM_NORMALISED`, `HUMAN_REVIEWED`, `USER_ENTERED`,
`REFERENCE_DATA`, `RULE_COMPUTED`, `NOT_RECORDED`. A `null` `value` or `document` means the
system did not record it — clients must show "not recorded", never a blank or a guess.
`rules[].kind` ∈ `REFERENCE_TABLE_ROW`, `PRICE_BASIS`, `KEYWORD_RULE`, `ENTITY_PRESENCE_RULE`,
`CASE_TOTAL_RULE`, `REVIEWER_DECISION`, `STATUTORY_PERIOD`, `COMPUTATION`.

---

## 3. Server-Sent Events (SSE) Streaming

Clients listen to `GET /api/v1/kadi/cases/{case_id}/stream` during document processing.

### Event Payload Schema

```json
{ "status": "extraction_start", "progress": 60, "log": "Extracting clinical & billing entities..." }
```

### Pipeline Stages

| `status` | `progress` | Meaning |
|---|---|---|
| `idle` | 100 | Sent at once when nothing has been queued for this case in this API process (e.g. a module screen opened later). Not a claim that anything was processed |
| `upload_received` | 10 | Multipart body accepted and queued |
| `ocr_start` | 30 | OCR / text extraction running |
| `demo_fixture` | 35 | `CLINICAL_DEMO_MODE` only: the committed Scenario C document's OCR/extraction was replayed from a fixture |
| `extraction_start` | 60 | Kadi entity extraction running |
| `database_write` | 80 | Persisting extracted entities |
| `entity_resolution` · `transcription_flags` · `module_checks` | 85–90 | Resolution summary; unclear readings sent to human readers / medicines held back; auto-triggered module checks |
| `completed` | 100 | Processing finished |
| `failed` | 100 | Processing failed; `log` carries the reason |
| `timeout` | 100 | Stream exceeded `SSE_TIMEOUT_SECONDS` and was closed |

The stream terminates on `idle`, `completed`, `failed` or `timeout`. Processing status is held
in memory by one API process: with several workers or after a restart a client can receive
`idle` for a document that was processed elsewhere — clients then read the case normally. No domain-module analysis runs
during this stream — audit, appeal and claim generation are separate client-initiated calls.

---

## 4. Standard Error Payloads

Validation errors (`422`):

```json
{ "detail": [{ "loc": ["body", "policy_number"], "msg": "field required" }],
  "message": "Request validation failed" }
```

Unhandled server errors (`500`) return a correlation id and **never** the exception text:

```json
{ "detail": "An unexpected server error occurred.", "error_id": "9f2c1a7b4e08" }
```

Search the API logs for the `error_id` to find the corresponding stack trace.

---

## 5. Consent Enforcement

Modules that read Kadi case context require the case to have been created with
`consent_opt_in: true`:

- `POST /api/v1/billnyay/cases/{case_id}/audit`
- `POST /api/v1/billnyay/cases/{case_id}/appeal`
- `POST /api/v1/billnyay/cases/{case_id}/grievance`
- `POST /api/v1/daavisetu/cases/{case_id}/claim`
- `GET /api/v1/daavisetu/cases/{case_id}/claim/pdf`
- ADR-011: `POST /api/v1/kadi/cases/{case_id}/clinical-reviews` (plus `share_with_reviewer_consent: true`),
  `POST .../transcriptions/{task_id}/assign` (same flag), `GET /api/v1/billnyay/cases/{case_id}/clinical-plausibility`,
  `GET /api/v1/bimanyay/cases/{case_id}/clinical-statements`, `POST /api/v1/daavisetu/cases/{case_id}/readiness`
  and `.../readiness/clinical-confirmations`. Reviewer access to evidence is re-checked against the stored consent
  on every request. `GET /api/v1/kadi/cases/{case_id}/safety-escalations` is deliberately **not** consent-gated.

Without it these return **`403 Forbidden`**. Enforcement reads the persisted case row, so a
client cannot grant itself access by sending `consent_opt_in` in the module request body. An
unknown case still returns `404`, not `403`.
