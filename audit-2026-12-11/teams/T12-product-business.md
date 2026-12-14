# T12 Product, Business Strategy & Competitive Benchmarking — report

## Scope actually covered

- Read in full: `audit-2026-12-11/BRIEF.md`, `docs/planning/roadmap-2026-12.md` (owner's uncommitted file, read only), `docs/BUSINESS_MODEL.md`, `docs/business/BUSINESS_STRATEGY_2026-11-25.md`, `docs/validation/pilot-plan.md`, `docs/validation/human-validation-plan.md`, `docs/legal/privacy-notice-draft.md`.
- Skimmed: `README.md` (sections 1-5), `docs/JUDGE_DEMO.md` (sections 0-1), `docs/planning/{futuristic-scope,phase4-expansion-plan,team-division-strategy}.md` (headers), `docs/academic/exam/report-source/content/02_lit.txt`, `docs/academic/presentations/college-format-source/build.js` (competitor slide), `apps/web/app/components/public/copy/en.ts` (FAQ), `docs/validation/translation-review-sheet.csv` (review columns only).
- Branch `docs/user-interviews` (read with `git show` / `git diff --stat`, nothing checked out): `interview-guide.md`, `notes-template.md`, `docs/operations/aws-cost-estimate-2026-12.md`. I did not read `consent-script.md`.
- Code read to support product claims: `packages/bimanyay/bimanyay/{clause_auditor.py,tracker.py,models.py}`, `packages/kadi/kadi/extraction.py`, `packages/kadi/kadi/llm/{budget.py,config.py}`, `packages/billnyay/billnyay/agents/*` (call counts only), `apps/api/app/{case_retention.py,config.py,services/case_ingestion.py,services/case_purge.py,services/billnyay_appeal.py,models/bimanyay.py}`.
- Commands: `git grep` for evidence of demand claims (interviews, surveys, partners, testimonials), competitors, trademark notes; one scratch Python script that measured prompt sizes and counted LLM call sites, and a Wilson-interval and cost calculation (scratch dir only). No tests run, no servers started, no LLM called.
- Web: 12 generic searches and one page fetch (billokay.com). No owner or project name was used in any query.
- Not covered: academic PDFs and DOCX files (not opened), `docs/academic/paper/`, the mobile app, all `legal-private/` content (I did not open it), and whether the Hindi and Marathi text is correct.

## Method

I separated **evidence** (things that happened and were recorded) from **assumption** (desk reasoning). I checked the repo's own business documents against the code paths they describe, and checked competitor claims against public pages dated 2026-12-11. I tested the owner's roadmap for internal consistency and against the strategy's own gates. I estimated unit economics from prompt sizes and `max_tokens` caps in the code. Web facts are labelled with their source. Where only a third-party summary was available, I say so.

## Summary

- **No primary demand evidence exists.** No interviews have been held (the guide is "ready to use, not started"). There is no pricing test, no pilot partner, no practitioner, clinician or lawyer engaged, and no translation row signed off (all 2,743 review cells are empty). Everything about demand is secondary statistics plus hypothesis. (T12-01)
- **The lead module rarely says anything definite.** BimaNyay states a ground in only two situations: the moratorium after 5 years with no fraud alleged, and the insurer not naming a clause. Common part-payment causes, such as non-payables, proportionate deductions and "not medically necessary", get "needs more information". The concierge pass mark ("expert agrees ≥80%") can be met while the tool adds little. (T12-02)
- **The retention design breaks the lead journey.** Cases are purged 90 days after **creation**, while the BimaNyay tracker runs a 365-day Ombudsman window, and an Ombudsman award can take 3 months after filing. Standalone grievances (case_id NULL) are not swept at all. The draft privacy notice says "after last used". (T12-03)
- **The roadmap is broadly the right order but has four internal conflicts.** Grants are "now" but the name must be settled "before applying for grants". Three documents describe three incompatible ways of handling documents in the concierge test. Interviews wait behind the release for no reason. Helper interviews (3-5) are undersized for the best commercial hypothesis. (T12-04)
- **Competitive picture: the strongest substitutes are free.** These are the insurer GRO, Bima Bharosa, the Insurance Ombudsman (free, no lawyer, binding award), broker and aggregator claim desks (Ditto, Policybazaar's Claim Samadhan Diwas), large free how-to guides, and general AI assistants. The paid market is success-fee recovery firms (Insurance Samadhan, reportedly ₹500 registration plus about 15% + GST; third-party sources). The academic competitor table leaves out all of these. (T12-05)
- **BillOkay has moved since the strategy was written.** Its page now says first bill check free during launch, ₹499 re-check, WhatsApp only, no sign-up, "no human review during launch", and it reviews insurer settlement letters and deduction sheets against IRDAI non-payables. So it already overlaps the part-paid-claim segment. (T12-05)
- **Distribution friction is high.** The product needs mandatory sign-in, is web only (no store build), and has no WhatsApp channel. Search results are dominated by free guides from large brokers. IRDAI's fake-portal warnings make people wary of unknown sites. (T12-06)
- **LLM cost is negligible.** It is about ₹0.14-0.26 per denial case and ≤₹1.3 per full BillNyay appeal run at current Groq list prices. Fixed hosting (₹17k a month on the branch estimate) and expert review time are the real costs, and expert review is not priced anywhere. (T12-08)
- **Legal and regulatory questions are well listed but two are missing:** IRDAI's position on non-registered entities assisting with claims, and Advocates Act / BCI scope if a helper or partner is an advocate. Excluding success fees is correct. (T12-07)
- **Name risk** ("LIC's Arogya Rakshak", a LIC health plan since 2021) is recorded but unresolved. The name is already public through the public repo and exam materials. (T12-10)

## Findings

### T12-01  No primary evidence of demand, willingness to pay or partner interest
- Severity / Class / Evidence level: P1 / Verified limitation / C (repo state) + E
- Component & location: `docs/business/BUSINESS_STRATEGY_2026-11-25.md:16-20`; `docs/BUSINESS_MODEL.md:6`; branch `docs/user-interviews:docs/validation/user-interviews/interview-guide.md:3-4`; `docs/validation/human-validation-plan.md:3-5`; `docs/validation/pilot-plan.md:9-21`; `docs/validation/translation-review-sheet.csv`
- Evidence: `BUSINESS_STRATEGY` says "desk research only: no user interview, survey, usage data, pricing test or legal opinion". The interview guide status reads "ready to use, not started". All 9 pilot-gate rows are "No", "Draft only" or "Not asked". `git grep` for respondent, surveyed, "we interviewed", MoU, letter of intent, testimonial, waitlist and beta users finds only *prohibitions* of such claims (`apps/web/tests/public_site.test.ts:84-85` blocks testimonial, user-count and partner wording). Every hindi_ok and marathi_ok cell in the review CSV is empty. The academic "market survey" (`docs/academic/exam/report-source/content/02_lit.txt:7`) is desk research of portals, not a user survey.
- Evidence vs assumption table:

| Claim | Status |
|---|---|
| Claim friction is large (2,57,790 Bima Bharosa grievances in 2024-25; 31,490 health Ombudsman complaints in 2023-24) | Secondary evidence [E], read from search summaries per the strategy itself; not re-verified here |
| Individual policyholders lack grounds, deadline and document knowledge | Hypothesis; the interview guide is designed to test it |
| People would use a tool instead of the free routes, a broker or a chatbot | Hypothesis; untested |
| Willingness to pay (individual or helper) | No data at all |
| Helpers (consultants, NGOs) want a preparation aid | Hypothesis; 0 of 3-5 planned helper interviews done |
| Tool output is correct on real letters | Unmeasured; all accuracy figures are on synthetic team-written data (`human-validation-plan.md:4-5`) |

- Reproduction: `git ls-tree -r --name-only docs/user-interviews | grep user-interviews`, then read the guide's status line. Open the CSV and check the review columns.
- Expected vs actual: For a product that claims a market need, at least stage-0 interviews should exist. Actual: zero. The repo is honest about this, which is a strength.
- Root cause: The engineering-first sequence. Business validation started on 2026-11-25, after 400+ commits.
- Consequence: Any grant, incubator or fellowship application written now can cite only secondary statistics. The roadmap's continue/stop decision cannot be made yet.
- Proposed fix: Run the interviews now, in parallel with closing the release (see T12-04). Add a **behavioural commitment** signal to the tracker, because stated interest is weak evidence. Examples: did the person agree to a concierge session if a new rejection occurs; did they give a referral; for helpers, would they bring 2 real (consented) cases within 4 weeks. Alternative: run 5 helper interviews first. Helpers see dozens of cases, so they give faster signal on which denial reasons dominate.
- Verification procedure: Tracker counts in the private folder; a counts-only summary committed under `docs/validation/`.

### T12-02  The lead module states a ground in only two situations; the concierge pass mark can pass without the tool adding value
- Severity / Class / Evidence level: P1 / Design concern / C
- Component & location: `packages/bimanyay/bimanyay/clause_auditor.py:42-76`; strategy section 12 stage 1 (`BUSINESS_STRATEGY_2026-11-25.md:204`)
- Evidence (excerpt):
```python
if "PED" in category or "PRE_EXISTING" in category or "NON_DISCLOSURE" in category:
    ... elif input_data.fraud_alleged is False:
            grounds.append(catalogue.grounds("moratorium", ...))   # >= 5 years only
    else: needed.append("fraud")
elif "INVESTIGATION" in category: needed.append("investigation")
elif "ROOM_RENT" in category:     needed.append("room_rent")
elif "DELAY" in category:         needed.append("delay")
if input_data.policy_clause_cited is False:
    grounds.append(catalogue.grounds("unnamed_terms", language))
```
- Expected vs actual: The positioning promises "what published rules may apply" for rejected **or reduced** claims. Actual: a definite ground appears only for (a) a pre-existing-condition or non-disclosure denial at 5+ years of cover with no fraud alleged, and (b) an insurer letter that names no clause. Room rent, investigation and delay all yield "needs more information". Non-payables and consumables, sub-limits, "hospitalisation not required", waiting periods under 5 years, OPD or day-care, and missing documents have no rule. Policybazaar's own materials say undisclosed pre-existing diseases drive many rejections, and those are a fact dispute the moratorium rule does not settle below 5 years.
- Root cause: ADR-033 deliberately removed over-claiming ("contestable" verdicts) and nothing replaced it, because no practitioner was available.
- Consequence: (1) For many letters the tool's substantive output will be a checklist, a template and deadlines. A free guide or a general AI assistant gives similar output. (2) The stage-1 metric "expert agrees with the grounds in ≥80%" is easy to meet when most outputs are "needs more information". Also, 24 of 30 agreeing gives a 95% Wilson interval of 0.63-0.91, so 30 cases cannot tell 65% from 90%.
- Proposed fix: Define concierge success by **value added over the free baseline**. Per case, record whether the tool surfaced a ground, document or deadline the person did not already have, minutes of expert time saved compared with drafting from scratch, and whether a letter was sent. Report agreement separately for GROUNDS_FOUND and the other outcomes. Before the concierge test, have the practitioner rank the 5 most common rejection and deduction reasons, and extend rules only for those. Alternative: position BimaNyay explicitly as a **deadline, document and escalation organiser** (which it does well) rather than a ground finder, and test that narrower promise.
- Verification procedure: Concierge protocol document with the metric defined before recruitment; the practitioner's ranked list committed (counts only).

### T12-03  Case retention (90 days from creation) is shorter than the dispute it tracks (365-day Ombudsman window); retention is also inconsistent
- Severity / Class / Evidence level: P2 / Design concern / C (not executed)
- Component & location: `apps/api/app/services/case_ingestion.py:413`; `apps/api/app/config.py:78`; `packages/bimanyay/bimanyay/tracker.py:32-34,153-155`; `apps/api/app/services/case_purge.py:90-98`; `apps/api/app/models/bimanyay.py:29,58`; `docs/legal/privacy-notice-draft.md` ("deleted [90] days after it was last used")
- Evidence: `expires_at=datetime.utcnow() + timedelta(days=settings.case_ttl_days)` with `case_ttl_days: int = 90`, set at creation and never extended (no extend or renew code found). The tracker computes `ombudsman_deadline = init_date + timedelta(days=365)`. Purge deletes `BimaNyayGrievance` / `BimaNyayCase` only `where ... case_id == case_id`. Their `case_id` is `nullable=True`, so standalone grievances are removed only on account deletion (`services/accounts.py:567-568`). Insurance Ombudsman Rules 2017 r.17(4): award within 3 months of receiving all requirements (per indiankanoon and IRDAI FAQ summaries).
- Reproduction (not run): create a case with a denial on day 0 → GRO deadline day 15 → Bima Bharosa window day 30 → Ombudsman filing any time to day 365 → the case, timeline and letters are erased on about day 90.
- Expected vs actual: The strategy calls the action tracker "the one reason to come back within a case" (`BUSINESS_STRATEGY:81`) and describes the dispute as "one case followed for weeks". Actual: the record disappears during the dispute. Meanwhile some grievance rows never expire, and the draft notice describes a third rule.
- Root cause: SEC-03 TTL was designed for privacy without a product requirement from the claim journey.
- Consequence: The lead journey loses its history mid-dispute. Users will see the product as unreliable, and the "zero retention" promise is applied unevenly.
- Proposed fix: Make the TTL **sliding from last activity** with a hard cap tied to the tracked deadline (for example Ombudsman deadline + 30 days), shown to the user, plus explicit consent to keep it longer. Give standalone grievances the same TTL. Align the privacy notice. This is "supports the pilot" work, so it is allowed under the roadmap rule. Alternative: keep 90 days but offer an export of the case and letters before expiry with a reminder, and document that the user must keep their own copy.
- Verification procedure: A unit test that a case with an open Ombudsman stage is not purged before its deadline; a test that a standalone grievance is swept.

### T12-04  Roadmap sequencing: right overall order, four internal conflicts
- Severity / Class / Evidence level: P2 / Design concern / E (documents)
- Component & location: `docs/planning/roadmap-2026-12.md:25-79,85-88`; `BUSINESS_STRATEGY:204`; `docs/validation/pilot-plan.md:25`; interview guide section 5
- Evidence and conflicts:
  1. **Grants vs name.** Step 5 says to get trademark advice "before incorporating, applying for grants under this name". The government track says "Now: grants and fellowships. The IndiaAI fellowship is already planned."
  2. **Who touches documents in the concierge test.** The strategy says "30 real denial cases, handled by the team with the tool, every output checked by an expert". The pilot plan says "Maintainer ... never looks at a participant's document". The interview guide says "Do not ask for or accept documents". The human-validation study design has volunteers run their own documents on their own device. None of the four documents defines the concierge data flow, but the ethics committee and the lawyer will need one.
  3. **Interviews wait behind step 1 (release) and step 2 (re-positioning).** They need no code. Only the college ethics question (guide section 8) gates them.
  4. **Helper sample (3-5) is too small.** The strategy's best commercial hypothesis is a helper licence (`BUSINESS_STRATEGY:221`), and helpers see many cases, so 8-10 helper interviews across consultant, agent or broker, consumer organisation, hospital TPA desk and law-school legal-aid clinic give more decision value per hour. The eligibility list also includes "government scheme" beneficiaries. PM-JAY disputes generally go through the scheme's own grievance system rather than the GRO → Bima Bharosa → Ombudsman path the tool models (unverified; check before counting those interviews toward the pass test).
  - Also, step 2 is not yet done: `README.md:20-27` still leads with hospital bills "far above government reference rates (CGHS)". The strategy itself says CGHS rates give private patients no price cap, so that framing invites hospital hostility.
- Consequence: Grant applications could go out under a name that may have to change. The concierge test can't get ethics approval without a document-handling protocol. Weeks lost.
- Proposed fix: Reorder to: (0) ethics question to the guide and a quick knock-out trademark search, now; (1) interviews in parallel with the release; (2) **secure one insurance-law practitioner first**, because one person gates pilot-gate item 2, the concierge expert checker and the rule extension in T12-02; (3) write the concierge protocol (who sees documents, where, for how long, consent) and give it to the lawyer with the existing question list; (4) concierge; (5) partner pilot. Apply for grants with a "working name, subject to clearance" caveat only if the scheme permits it. Alternative: use a neutral working title for all external submissions until clearance.
- Verification procedure: An updated roadmap showing the order and a concierge protocol document.

### T12-05  The competitive picture is understated in academic material and partly outdated in the strategy
- Severity / Class / Evidence level: P2 / Verified limitation / C + web (dated 2026-12-11)
- Component & location: `docs/academic/exam/report-source/content/02_lit.txt:9-21`; `docs/academic/presentations/college-format-source/build.js:143-150`; `BUSINESS_STRATEGY:114`
- Evidence: The exam table and slide list PM-JAY portal, Bima Bharosa, Pharma Sahi Daam, Jan Aushadhi Sugam, e-pharmacy apps, insurer/TPA apps and payer analytics. They omit claim-recovery firms, broker and aggregator claim help, BillOkay and general AI assistants, and the slide rates the project "Y" on "Denial check" and "Scheme check" (`"ArogyaRakshak (proposed)", "YHYYYYH"`). The strategy describes BillOkay as "human-reviewed letters", but BillOkay's page (fetched 2026-12-11) states "no human review during launch".
- Benchmark (not like-for-like: the human services carry legal accountability and case history; this product is an unreviewed preparation aid):

| Alternative | What it does | Price / model (source, date) | How this product differs |
|---|---|---|---|
| Insurer GRO → Bima Bharosa → Insurance Ombudsman | Mandatory first steps; Ombudsman award binding on insurer, within 3 months of complete complaint; filing within 1 year | Free, no lawyer (Ombudsman Rules 2017 r.17 via indiankanoon/IRDAI FAQ summaries; searched 2026-12-11) | Prepares inputs to these; cannot replace them |
| Insurance Samadhan | Human-led grievance and claim recovery; reports 14,500+ grievances, ₹80 cr claims (undated press release) | ₹500 registration + ~15% + GST of recovery (Business Today 2020 and a third-party profile; **not from an official fee page**) | Free, self-serve, no experts, no outcome record |
| Policybazaar claim support / Claim Samadhan Diwas | Bi-monthly events with insurers for rejected or stalled claims; claims ₹24 cr settled since 2023 (self-reported) | Free to its customers (own page) | Works for any insurer, but has no insurer relationship |
| Ditto (Joinditto) | Free advisor guidance; claims team for policies bought through Ditto | Free (own pages) | Same gap: covers non-Ditto policyholders; no human |
| Beshak | Independent advice platform; advisor-led help in a claim case | Not found | — |
| BillOkay | WhatsApp hospital-bill audit vs CGHS, NPPA, PMJAY, GIPSA, IRDAI non-payables; reviews settlement letters and deduction sheets; dispute letter | First check free during launch; ₹499 re-check; no sign-up; "no human review during launch" (billokay.com, 2026-12-11) | BillOkay has more reference data and less friction; this product has an audit trail, a denial tracker and multilingual UI (unreviewed) |
| Pharma Sahi Daam, Jan Aushadhi Sugam | Official price and generic lookups | Free | DawaCheck (11 formulations) has no room |
| PM-JAY beneficiary portal / 14555 | Authoritative eligibility | Free | SchemeSetu cannot match it |
| Free web guides (Policybazaar, Ditto, insurers, RTI wiki) | Step-by-step rejection guides, ranking for the exact searches the strategy plans to target | Free | Competes for the same discovery channel |
| General AI assistants | Explain letters, draft appeals | Free or subscription | Default substitute; this product's edge must be verified rules, deadlines and a record |
| Bima Sugam | Planned marketplace incl. claims; May 2026 reports a motor-first phased rollout, health pending | Free (planned) | Watch; could absorb filing and tracking |

- Consequence: Examiners, grant reviewers and the paper's readers get a feature-checklist comparison that favours the project. The strategy's BillOkay row is stale, and BillOkay now overlaps the part-paid segment.
- Proposed fix: Add claim-recovery firms, aggregator claim desks, BillOkay and AI assistants to the paper and any grant text, with "not like-for-like" notes. Change "Denial check: Y" to "partial (2 grounds)". Date every competitor row and re-check quarterly. Alternative: drop the matrix and use the strategy's narrative table.
- Verification procedure: A diff of the paper or slide sources; the strategy updated with a dated BillOkay row.

### T12-06  Adoption barriers at the point of need: sign-in, web-only, no WhatsApp, a crowded search channel, a trust deficit
- Severity / Class / Evidence level: P2 / Design concern / C + E
- Component & location: `apps/web/app/components/public/copy/en.ts` FAQ "account" ("Uploading a document, running a check and keeping a case do [need an account]"); `AGENTS.md` (mobile "not published to any store"); `BUSINESS_STRATEGY:140-148`
- Evidence: An account is needed before any value is shown. There is no store build and no WhatsApp channel. BillOkay runs on WhatsApp with no sign-up. Interview-guide section 5 itself notes IRDAI's warning about a fake Bima Bharosa site, and IRDAI has warned about fake portals charging "facilitation fees", so people are primed to distrust unknown sites asking for insurance documents.
- Other barriers (assessed, not measured):
  - **Literacy and language:** Hindi and Marathi are unreviewed machine translations (T12-01).
  - **Capture quality:** Devanagari OCR is not enabled by default (`phase4-expansion-plan.md` table). The extraction input is truncated at 6,000 characters (`kadi/extraction.py:127`).
  - **Timing:** The bill-desk moment is minutes, too short for sign-up plus upload. The claim-rejection moment is days, which fits better.
  - **Insurer and hospital response:** Template letters may be ignored. Hospitals have reason to resist CGHS-based bill challenges (T12-04 README framing).
  - **Liability:** A wrong deadline or ground costs the user money. The pilot plan's stop rule is good.
- Consequence: Low completion even among people with a real need. This is the stage-3 failure mode the strategy names ("traffic without completed cases").
- Proposed fix: For the concierge and partner stages, go **helper-mediated** (the helper holds the account; the person never signs up), which sidesteps sign-in and trust. Show a no-upload preview (deadline calculator from a typed rejection date) before sign-in. Defer any WhatsApp channel decision until after the partner pilot; it raises DPDP and third-party-processor questions. Alternative: an institutional front door (legal-aid clinic or consumer organisation page) that lends trust.
- Verification procedure: Partner-pilot metric: share of cases reaching a sent letter, split by helper-mediated vs direct.

### T12-07  Legal and regulatory questions: success fee correctly excluded, two questions missing from the lawyer list
- Severity / Class / Evidence level: P2 / Unverified risk / E
- Component & location: `docs/BUSINESS_MODEL.md:40-60`; `docs/validation/human-validation-plan.md:58-74`
- Evidence: The lawyer question list covers DPDP fiduciary, consent, cross-border processing (Groq), backups, citations, "does a draft letter ... count as giving legal advice", the signature wording, breach and study approval. It does not ask: (a) whether helping policyholders with claims, unpaid or paid, needs IRDAI registration or falls under intermediary rules (`BUSINESS_MODEL:56` raises "insurance intermediation" but the lawyer list does not), and (b) what changes if the paid reviewer or helper is an advocate. BCI Rule 20 bars advocates from contingency fees (iPleaders; a 2025 report of the Supreme Court upholding a suspension), so a success-fee or percentage model through advocates is closed. An industry opinion (General Insurance Council site) argues only insurers and registered intermediaries should assist with claims. This is an industry view, not a regulator's.
- Consequence: Paid expert review and a helper licence, the two plausible revenue lines, both depend on these answers.
- Proposed fix: Add both questions to the lawyer list. Ask a law-school legal-aid clinic or a District Legal Services Authority to be both the legal adviser and a helper partner; this route is free, credible and inside legal practice. Alternative: keep everything free and grant-funded until the lawyer answers (the current recommendation).
- Verification procedure: Lawyer answers recorded with date in `human-validation-plan.md`.

### T12-08  Unit economics: LLM cost is negligible; fixed hosting and expert time dominate and expert time is unpriced
- Severity / Class / Evidence level: Info / Improvement recommendation / C (call sites and caps) + web prices
- Component & location: `packages/kadi/kadi/extraction.py:127,152-161` (6,000-character input cap, `max_tokens=1024`, one call); BimaNyay makes **no** LLM calls (`git grep` of `packages/bimanyay`); BillNyay appeal: auditor 1024, clinician 1024, barrister 2048 × up to 3 drafts (`feedback_loop.py:20 DEFAULT_MAX_ATTEMPTS = 2`); `packages/kadi/kadi/llm/config.py:105 case_token_budget = 0  # unlimited`; branch `docs/operations/aws-cost-estimate-2026-12.md`
- Evidence (scratch calculation; assumptions: ≤6,000 input tokens per extraction (generous for Devanagari), ≤20,000 input tokens per full BillNyay run, outputs at their caps, ₹93/USD):

| Price basis (USD per M in/out) | Denial case | Full BillNyay appeal run |
|---|---|---|
| $0.15 / $0.60 (Groq list per third-party trackers, 2026) | ≈ ₹0.14 | ≈ ₹0.79 |
| $0.33 / $0.75 (upper figure in branch cost doc) | ≈ ₹0.26 | ≈ ₹1.26 |

- Hosting: ₹17,000 a month budget (branch estimate, not a quote). At 30 concierge cases over 2 months that is about ₹1,100 per case. At 1,000 cases a month it is about ₹17 per case.
- Expert review: not priced anywhere in the repo. At an **assumed** 30-60 minutes per case, this will exceed LLM plus hosting by one to two orders of magnitude at any volume. No rate is cited because none was found.
- Willingness to pay: none measured. Paid comparators: ₹500 registration + ~15% recovery fee (Insurance Samadhan, third-party sources) and ₹499 re-check (BillOkay). Individual-policy holders (about 6 crore lives per the strategy) are the only segment with plausible WTP. PM-JAY beneficiaries have essentially none. Group-insured people already have broker or HR help.
- B2B2C options ranked: (1) grants or CSR to fund free use through legal-aid clinics and consumer organisations; (2) helper seat licence for independent consultants and NGOs; (3) employer or broker: weak, they already have claim desks; (4) hospital desk: conflicted; (5) government grievance cell: only after a track record. A success fee is ruled out by the project's own rule 3 and BCI Rule 20 for advocates.
- Proposed fix: Measure expert minutes per case in the concierge test. That one number decides whether "optional paid expert review" can work at a flat fee below the ₹500 + 15% benchmark. Set `LLM_CASE_TOKEN_BUDGET` for any public deployment (a cost-abuse guard, not a cost driver).
- Verification procedure: Concierge log of expert minutes per case.

### T12-09  Unmarked aspirational planning docs contradict the roadmap and the no-outcome-probability rule
- Severity / Class / Evidence level: P3 / Design concern / C
- Component & location: `docs/planning/futuristic-scope.md:1-13,49`; `docs/planning/phase4-expansion-plan.md:3-4`; `docs/README.md:57`
- Evidence: `futuristic-scope.md` describes a "Zero-Knowledge Ledger (Autonomic Payouts)", a "JARVIS" AR interface and a "Success Probability Gauge" from a Monte Carlo simulation of IRDAI disputes, with no status or superseded note. The roadmap and `BUSINESS_STRATEGY:175` forbid approval odds, and the owner states there is no ZKP and no outcome probability. `phase4-expansion-plan.md` records "expand rather than scope down", which the roadmap's no-new-features rule overrides. Neither file is marked.
- Consequence: Grant reviewers, judges or new teammates reading `docs/planning/` see plans that contradict the stated focus and integrity rules.
- Proposed fix: Add a one-line "Superseded by roadmap-2026-12; not planned" banner to both, or move them to an archive folder. Alternative: delete `futuristic-scope.md`.
- Verification procedure: `grep -n Superseded docs/planning/*.md`.

### T12-10  Name and trademark risk (from repo docs only)
- Severity / Class / Evidence level: P2 / Unverified risk / E
- Component & location: `PROJECT_CONTEXT.md:249,614`; `docs/planning/roadmap-2026-12.md:65-71`; `docs/architecture/decisions/ADR-037-agpl-relicensing.md:45`
- Summary: LIC has sold a health plan, "LIC's Arogya Rakshak", since 2021. That is the same name in the same field (health insurance) as this product. No trademark-register search or legal advice has been done. Filing packs sit in the git-ignored `legal-private/` (not opened). The roadmap correctly puts clearance before incorporation and filing, but the name is already in public use: the public GitHub repo, the exam report and poster, and the README. Module names built on "Bima" sit next to government brands (Bima Bharosa, Bima Sugam), which could suggest government affiliation. That is a question for the lawyer, not a conclusion.
- Consequence: A forced rebrand after grants, incorporation or a paper submission costs credibility and rework. That risk is higher the longer the name accumulates.
- Proposed fix: A quick knock-out search now (T12-04), and pick a fallback name early. Alternative: use the project name only for the academic project, and a different name for the venture from the start.
- Verification procedure: Dated clearance note in `legal-private/` and a one-line status in `PROJECT_CONTEXT.md`.

### T12-11  The interview guide (unpushed branch) names a team member and their personal email in a file meant for a public repo
- Severity / Class / Evidence level: P3 / Design concern / C
- Component & location: branch `docs/user-interviews`, `docs/validation/user-interviews/interview-guide.md` section 8 (second bullet)
- Evidence: Section 8 gives a team member's name and personal email as the withdrawal contact. Section 6 of the same guide says "This repository is public". The branch has no remote counterpart (`git branch -a`). (The README already names the team lead publicly; the new element is the personal email.)
- Consequence: Personal email exposed to scraping once pushed. Participants need a stable contact that outlives the team.
- Proposed fix: Use a role address (a project or college mailbox) in the public file and keep personal contacts in the private consent sheet. Alternative: keep the email but accept the exposure knowingly.
- Verification procedure: `git show docs/user-interviews:docs/validation/user-interviews/interview-guide.md | grep -c @` before pushing.

## Why the product might fail, and the minimum evidence that would de-risk it

| Failure reason | Likelihood (judgement) | Minimum evidence to de-risk |
|---|---|---|
| People do not know the tool exists when the rare event happens (episodic need, no brand) | High | Partner pilot: helpers bring cases unprompted for 8 weeks |
| Free routes plus a free chatbot are "good enough" | High | Interviews: share who used a chatbot or free guide and still lacked grounds, deadlines or documents; concierge: value over baseline (T12-02) |
| The tool says something definite too rarely to matter | High today | Practitioner-ranked top 5 reasons covered; ≥30% of concierge cases get a ground or document the person lacked |
| No practitioner or lawyer will put their name to it | Medium | One signed practitioner walk-through and a written legal opinion (gate items 2 and 4) |
| Wrong advice causes a missed deadline or a bad letter | Medium | Concierge with expert checking every output; zero serious incidents |
| Helpers will not pay, and grants do not renew | Medium | One helper renews after the pilot, or one funder commits for a second year |
| Forced rebrand | Unknown | Clearance note before external submissions |
| Team capacity after graduation (5 students; owner's exam 2026-12-10) | High (judgement) | Named owners for data upkeep, support (gate item 8) and the expert relationship beyond May 2027 |

**Is the roadmap the right order?** Yes in substance: focus, then users before code, then the non-code gate, then concierge, then partner, then money. Freezing features is correct. The changes I recommend are in T12-04: run interviews now, secure the practitioner first, resolve grants vs name, write the concierge data protocol, and add more helper interviews. Nothing in the evidence argues for building more code before stage 0. The one code item that is justified is T12-03, because it directly affects the lead journey in any pilot.

## Things that are genuinely good (with evidence)

- **Strict honesty about evidence.** `BUSINESS_STRATEGY` tags every claim [E]/[C]/[A]/[H]/[R] and refuses to invent market sizes. A public-site test blocks testimonial, user-count, accuracy and partner wording (`apps/web/tests/public_site.test.ts:84-85`).
- **A sound, self-critical verdict** ("not viable as a consumer business in its current form", "no current moat"), with stop rules at every stage (`BUSINESS_STRATEGY:24-37,197-206`).
- **Monetisation guardrails:** no data sale, no insurer or hospital money that could change a finding, no result-linked fee (`BUSINESS_MODEL.md:40-46`). This matches BCI Rule 20 and avoids the incentive to overstate findings.
- **A careful interview guide:** no pitching, non-leading questions, no documents, no health identifiers, an advice-refusal script that points to the official channels and warns about the fake Bima Bharosa site, and pre-set pass/stop rules.
- **BimaNyay does not overclaim:** three outcomes, never a probability. The tracker cites its rule sources and states the calendar-day assumption (`tracker.py:60`). It makes no LLM calls.
- **LLM cost control exists:** per-run token budget support (`kadi/llm/budget.py`), PII masking before the model, and an input cap.

## Module verdicts (product lens)

| Module | Verdict | Reason |
|---|---|---|
| BimaNyay | **Improve** (lead) | Only module with a paying market; needs practitioner-ranked rules (T12-02) and a fix to the retention clash (T12-03) |
| Kadi + tracker | **Retain** | Infrastructure; the tracker is the return reason |
| BillNyay | **Freeze** | BillOkay is free, has more data and less friction; CGHS has no legal force on private bills |
| DaaviSetu | **Freeze, remove from patient navigation** | A hospital-desk task with a conflict of interest |
| SchemeSetu | **Replace** with a signpost to PM-JAY and state portals | An official source answers this authoritatively |
| DawaCheck | **Remove**, signpost to Pharma Sahi Daam and Jan Aushadhi Sugam | 11 formulations vs official apps |

## Open questions / not verified

- Competitor prices come from third-party summaries, except BillOkay (own page, 2026-12-11). Insurance Samadhan's current fee page and Insurance Resolve's terms were not found.
- The Groq price is from third-party trackers; the official console page was not opened.
- Whether PM-JAY claim disputes fall outside the IRDAI GRO → Ombudsman path (T12-04 item 4) is not verified.
- The Ombudsman monetary cap differs between sources (₹50 lakh vs ₹30 lakh); not resolved.
- Not executed: the T12-03 retention clash is traced in code but not run.
- `consent-script.md`, the academic PDFs and DOCX files, and `legal-private/` were not read.
- The real share of rejection reasons covered by BimaNyay rules is unknown. It needs practitioner data or the interview tracker.
