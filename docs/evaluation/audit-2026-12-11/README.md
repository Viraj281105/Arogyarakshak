# ArogyaRakshak — consolidated audit (2026-12-11, reduced scope)

> Point-in-time record. Findings marked FIXED were fixed on branch `fix/audit-2026-12-11` (PR 226). Specialist reports were written by Claude Haiku agents and spot-checked, not fully re-verified; evidence levels are given per finding.

Read-only audit of `release/1.0.0` @ `e970bef`. No project files changed.
Detail: [live-walkthrough.md](live-walkthrough.md) (baseline, live walkthrough), [SEC-haiku.md](SEC-haiku.md) (security), [REG-haiku.md](REG-haiku.md) (regulatory fact-check), [API-haiku.md](API-haiku.md) (backend input probes), [RT-bimanyay-haiku.md](RT-bimanyay-haiku.md) (BimaNyay red-team). Raw test logs and the partial product/business review were kept out of the repository.

**Scope limits (be honest):** the full 14-team plan was cut for budget. Done: automated suite, live walkthrough of the bill flow, security code review, regulatory fact-check (search excerpts only), backend input probes. **Not done:** architecture/DB review, frontend code + accessibility audit, AI/ML evaluation reproduction, infra/CI review, docs/academic claims register, performance, red-team. Rated areas below only where evidence exists.

## Evidence summary
| Check | Result | Level |
|---|---|---|
| pytest (whole repo) | 2990 passed, 9 skipped, 0 failed, 9m45s | A |
| import-linter, CI ruff, web eslint, web tsc, root npm test, generated-files check | all pass | A |
| full ruff (not CI-gated) | 2,097 auto-fixable style issues | A |
| Case authorisation (48 case-scoped handlers) | all carry the ownership check; IDOR probe: other user gets 403 | A (probe) + C |
| Auth crypto | scrypt N=2^15, 256-bit tokens hashed at rest, single-use reset, constant-time compare | C |
| Uploads | 0-byte → 400, 11 MB → 413; no temp files left on disk | A |
| pip-audit / npm audit (prod) | 0 known vulnerabilities | D |
| Secrets in tracked files/history | none found | C |

## Findings register (ranked)
| ID | Sev | Class | Where | Finding | Fix |
|---|---|---|---|---|---|
| CHIEF-01 | **P1 — FIXED** | Confirmed defect (false reassurance) | `packages/billnyay/billnyay/agents/icd_audit.py:143` | ICD-10 check returns "consistent" if *any* billed procedure matches. Appendicitis bill with a ₹48,000 cholecystectomy and an MRI brain was shown as "Consistent"; the plausibility check on the same page says "mixed". | Return per-procedure results and a `partially_consistent` status listing unmatched procedures; make the overview card use it. Add a regression test with demo bill A. |
| REG-01 | **P1 — FIXED** | Confirmed defect (legal date) | `packages/bimanyay/bimanyay/tracker.py:155` | Ombudsman 1-year limit counted from the date the grievance started; the rule (Insurance Ombudsman Rules 2017, r.14(3)) counts from the insurer's reply/rejection. Wrong deadlines in the chosen focus product. | Take the insurer's final-reply date as input (or "unknown → say so"); compute from it. Verify against the official rules PDF. |
| CHIEF-03 | P2 | Design concern | Kadi entity resolution | Suggests "Lap. cholecystectomy" ≈ "Lap. appendectomy" (73%) as a duplicate; merging drops ₹48,000 from the audit. | Never suggest merging procedures whose head terms differ; require identical amount+date for bill-line merges. |
| CHIEF-02 | P2 | Confirmed defect | Kadi extraction | "Paracetamol IV" extracted as a procedure, so DawaCheck reports "no medicine in case". | Classify drug-name lines as medicines (NPPA list lookup) before procedure fallback. |
| REG-02 | P2 | Unverified/conflicting | `packages/billnyay/billnyay/data/law_library.json:26` | 30-day settlement rule vs IRDAI FAQ (15 days for some claims). | Check the Master Circular text; cite clause, or show "verify with insurer". |
| REG-03 | P2 | Unsupported claim | DawaCheck | "Ceiling + 5%" tolerance has no legal source. | Cite the source or remove the band. |
| SEC-04 | P3 (lowered from P2) | Design concern | `config.py:39` | Public default HMAC secret; **refused at start-up under `APP_ENV=production`** (`config.py:166`), warned otherwise. Risk only if deployed without production profile. | Keep; also refuse when bound to non-loopback host. |
| CHIEF-05 | P3 | UX/accuracy | case overview, appeal PDF | "Potential savings 46750" without ₹; "signed appeal PDF" is an integrity HMAC, not a signature. | Format currency; rename to "tamper-check code". |
| CHIEF-04 | P3 | Confirmed defect | offline appeal template | Bill query letter shows insurer-denial instructions. | Branch the notice on appeal type. |
| API-01 / SEC-05 | P3 | Confirmed defect | `apps/api/app/api/v1/endpoints/kadi/cases.py:106` | Upload type check is extension-only (text renamed .pdf accepted). | Magic-byte sniff before parsing. |
| API-02 | P3 | Defect | same | Client filename stored/echoed verbatim (`../../evil.txt`); no file written, so not exploitable today. | Store basename only. |
| API-03 | P3 | Unverified risk | `GET /api/v1/kadi/cases/{id}` | `<script>` text stored and returned raw; web escapes via React; mobile/PDF/exports not checked. | Confirm PDF/mobile rendering escapes it. |
| SEC-01 | P3 | Design concern | `case_auth.py:57` | 404 vs 403 reveals whether a case id exists. | Return 404 for both. |
| REG (9 claims) | Info | Unverified | see [REG-haiku.md](REG-haiku.md) | NPPA S.O. 1575(E), circular ref number, others unconfirmed from excerpts. | Check against official PDFs before the viva/pilot. |

## Verdicts (on the evidence above only)
- **Academic submission:** ready. Large, well-tested codebase (2,990 passing tests), careful honest wording in the product. Fix CHIEF-01 before demoing bill A — examiners will spot the "consistent" verdict.
- **Demonstration:** ready after CHIEF-01, CHIEF-03, CHIEF-04 (small fixes).
- **Controlled pilot (BimaNyay focus):** not yet — REG-01 gives wrong legal deadlines, and 9 regulatory claims are unverified. Needs a lawyer/insurance-practitioner review of every hardcoded rule, plus REG-01 fix.
- **Production / commercial:** not assessed in depth (infra, ops, DB, performance, user demand not audited). No evidence of real users yet — see the owner's roadmap (`docs/planning/roadmap-2026-12.md`).

## What is genuinely good
Honest product copy (states CGHS does not cap private hospitals, lists unchecked lines as NOT verified, labels AI drafts); consent gate; zero-retention of original files observed; identifier redaction; sound authentication; complete case authorisation; clean dependency audit; strong automated test suite.

## Most important remaining work
1. Fix CHIEF-01 and REG-01 (both small, both P1).
2. Have a domain expert verify every hardcoded IRDAI/NPPA rule (the REG table is the checklist).
3. Then the owner's roadmap: user interviews and the 30-case concierge test — the code is ahead of user evidence.

## Remediation — awaiting your approval
Proposed batch 1 (≈ half a day, low risk, each with a regression test): CHIEF-01, REG-01, CHIEF-03, CHIEF-04, CHIEF-02. Nothing will be changed until you approve.

## Update 2026-12-11 (later) — P1 fixes and BimaNyay red-team

**Fixed (uncommitted, working tree of `release/1.0.0`), test-first, verified in the browser:**
- CHIEF-01: new ICD status `mixed` + `conflicting_procedures`; demo bill A now reads "Partly consistent — worth a human review" and names the cholecystectomy.
- REG-01: optional `insurer_reply_date` on `POST /bimanyay/timeline` and a date field in the web form; Ombudsman year counts from it. Finding was worse than first reported: web and mobile always sent *today* as the start, so the shown deadline could be later than the real one. Without the date, the response now says the real deadline may be earlier. A passed Ombudsman limit is now `OVERDUE` whatever the current tier. Mobile does not send the date yet.

**BimaNyay red-team** ([RT-bimanyay-haiku.md](RT-bimanyay-haiku.md), 61 probes, 14 failed; no P0/P1):
| ID | Sev | Finding | Checked by chief |
|---|---|---|---|
| RT-01 | P2 | `policy_age_years` accepts NaN/inf → "GROUNDS_FOUND" letter saying "The policy has nan years" (`bimanyay/models.py:17`, no bounds) | reproduced |
| RT-02 | P2 | Free-text category "pre-existing disease" (not the enum) → NO_GROUNDS_FOUND; category is an unvalidated `str` | — |
| RT-03 | P2 | Grounding check accepts clause numbers copied from the insurer's text and never checks "paragraph N" citations — it would not catch an invented paragraph | — |
| RT-04 | P2 | Hard-coded citations (paragraph 19, rule 14(1)(b), 3 working days, ₹50 lakh) have no source record in the package | — |
| RT-05 | P2 | Unreadable start date silently becomes today (disclosed as `START_DATE_UNREADABLE`, but deadlines shift later) | — |
| RT-06 | P3 | Amounts unvalidated: letter says "INR 5,000 out of claimed INR 1,000" | reproduced |
| RT-07 | P3 | Bima Bharosa portal text cut at 2,000 chars drops the request line | — |
| RT-08 | P3 | User's "fraud alleged: no" answer is asserted as fact in the letter | — |

**Suggested batch 2 (small, BimaNyay pilot blockers):** validate inputs at the model (finite, 0–100 years; amounts ≥ 0, denied ≤ claimed; category as an enum) — fixes RT-01/02/06; reject unreadable dates with 422 instead of using today (RT-05); add "paragraph N" to the grounding check (RT-03); give every hard-coded citation a source record and have a practitioner verify it (RT-04, with REG table).

## Batch 2 fixed (uncommitted)
RT-01, RT-02, RT-03 (paragraph citations; insurer-quoted clauses stay allowed by design), RT-05, RT-06 — each with tests. Still open: RT-04 (needs a practitioner), RT-07, RT-08.

## Batch 3 fixed (branch `fix/audit-2026-12-11`)
RT-07, RT-08, mobile reply date (+ no offline-queue for 422), CHIEF-03 (`procedure_conflict`, ER eval: 0 false merges, ask rate 0.14 → 0.13), CHIEF-04 (`letter_kind`). Open: RT-04 + regulatory claims (practitioner), CHIEF-02, CHIEF-05, REG-02/03; Judge still scores offline bill queries against denial criteria.
