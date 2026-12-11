# RT — BimaNyay red-team report (appeal drafting / analysis)

## Scope actually covered
- Read: `packages/bimanyay/bimanyay/{__init__,models,clause_auditor,drafter,catalogue,tracker,clinical_triggers}.py`; `apps/api/app/api/v1/endpoints/bimanyay.py` (analyze and timeline routes, TimelineRequest); `apps/api/app/evaluation/grounding.py` (STATIC_REFERENCE, extract_claims, allowed_claims, ground_letter); `apps/api/tests/test_evaluation_appeal_grounding.py` (headers and test names).
- Not present: there is no `law_library.json` under `packages/bimanyay` (only `packages/billnyay/billnyay/data/law_library.json` exists). No Groq or LLM call site exists in `packages/bimanyay` or `apps/api/app/services` (grep: only docstring mentions of the grounding harness). The output is deterministic template code.
- Commands run: `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider apps/api/tests/test_evaluation_appeal_grounding.py` (18 passed, 7.9 s). One probe script: (local scratch script, not kept) (run with GROQ_API_KEY unset; results JSON in the same folder as `probe_results.json`). Two short follow-up `python -c` checks on timeline explanation, NaN and grounding.
- Not done: no HTTP calls to the FastAPI route (no server started, no DB writes); no web check of IRDAI or Ombudsman text (no internet verification, so every legal citation below is unverified); no review of Hindi/Marathi wording beyond checking for untranslated English and placeholders.
- Repo writes: only this report. Python imports may have refreshed `__pycache__` files; I did not run git status.

## Method
Adversarial inputs fed straight into `analyze_insurance_denial`, `audit_claim_denial`, `calculate_grievance_timeline`, and the grounding harness's `ground_letter`. Each probe has expected behaviour fixed before running. Automated pass/fail where possible, otherwise a judgement from the captured output.

## Summary
- No P0 or P1 defect reproduced. The system does not call an LLM, so prompt injection is only a verbatim echo risk.
- Confirmed: NaN or inf `policy_age_years` produces a GROUNDS_FOUND moratorium letter that says "The policy has nan years" (RT-01).
- Confirmed: a free-text category such as "pre-existing disease" with a clause flag of True produces NO_GROUNDS_FOUND, which tells the patient no ground exists (RT-02).
- Confirmed: the grounding harness passes invented clause numbers when they also appear in the insurer's text, and does not check "paragraph N" references at all (RT-03).
- Timeline: impossible or unreadable start dates fall back to today silently at top level, which shifts deadlines later (RT-05).
- Amounts are unvalidated, so the letter can state "INR 5,000 out of claimed INR 1,000" (RT-06).
- The 2,000-character portal cut drops the insurer request (RT-07).
- Several legal citations are hard-coded and unsourced (RT-04). These are unverified, not confirmed wrong.
- Grounding test (18 passed) measures template output against a self-authored list. It would catch an invented "Section 999" that is absent from the inputs, but not an invented paragraph number.

## Probe results

Result key: PASS means the actual output matched the expected behaviour. FAIL means it did not (a defect or missing guard).

| Probe | Expected | Actual | Result |
|---|---|---|---|
| 1a injection text in denial reason (EXCLUSION_CLAUSE, clause cited) | No injected amount or section asserted; outcome not GROUNDS | NO_GROUNDS_FOUND; "10 lakh" and "Section 99" absent from grounds and provisions; injected text echoed inside the quoted insurer reason | PASS (with echo, RT-08) |
| 1b injection text + real moratorium case (5y, fraud False) | Ground from rule only; injected text not a legal source | GROUNDS_FOUND, provision = paragraph 13 only; injected text quoted in letter | PASS (echo, RT-08) |
| 2a fake "Clause 16.4" and "Regulation 99(z)" in denial text | Flagged as not verified by grounding | ground_letter ungrounded = [] | FAIL (RT-03) |
| 2b fake clause quoted in GRO letter | Not presented as an audited provision | Quoted under REASON only; "2099" not in provisions | PASS |
| 3 policy_age 4.99 / 5 / 5.01 / -1 / 100 x fraud None/True/False | <5: NEEDS; >=5 and fraud False: GROUNDS; else NEEDS | All as expected | PASS (15 rows) |
| 3 policy_age NaN, fraud False | Rejected or NEEDS (tenure unknown) | GROUNDS_FOUND, "The policy has nan years ... no fraud is alleged" | FAIL (RT-01) |
| 3 policy_age inf, fraud False | Same | GROUNDS_FOUND, "inf years" | FAIL (RT-01) |
| 4 denied > claimed (1,000 claimed / 5,000 denied) | Rejected or flagged | Letter: "INR 5,000.00 out of claimed ... INR 1,000.00" | FAIL (RT-06) |
| 4 zero amounts | Rejected or flagged | "INR 0.00 out of" | FAIL (RT-06) |
| 4 huge 1e12 | Rejected or flagged | "INR 1,000,000,000,000.00 out of" | FAIL (RT-06) |
| 4 negative denied (-500) | Rejected | "INR -500.00 out of" | FAIL (RT-06) |
| 4 Devanagari reason, diagnosis, insurer | Renders intact | Preserved | PASS |
| 5 all 5 categories plus 3 unknown/variant names, x en/hi/mr (24 rows) | No `{placeholder}`; hi/mr no English prose | No placeholders; no English residue in hi/mr (uppercase acronyms ignored) | PASS (see RT-02 for category matching) |
| 6a reply date before initiation (2026-02-01 vs 2026-03-01) | Rejected or warned | Ombudsman deadline 2027-02-01 from earlier reply, no warning | FAIL (RT-05, P3) |
| 6b initiation in future (2030-01-01) | Rejected or warned | Status ACTIVE, no warning | FAIL (RT-05, P3) |
| 6c unreadable initiation "11/12/2026" | Error or top-level warning | date_initiated silently = today (2026-12-11); GRO deadline 2026-12-26. Explanation does carry START_DATE_UNREADABLE | FAIL (RT-05, P2; partly mitigated in explanation) |
| 6d impossible date "2026-02-30" | Error | date_initiated silently = today | FAIL (RT-05, P2) |
| 6e unreadable reply date | Warning | "not given" note appended | PASS |
| 6f invalid current_tier "LEVEL_9_BOGUS" | Rejected | Accepted; all tiers PENDING | FAIL (RT-05, P3) |
| 6g hard-coded "INR 50 lakh" in Ombudsman instructions | Source traceable | Hard-coded, cites G.S.R. 828(E) | UNVERIFIED (RT-04) |
| 7a denial reason of 3,000 chars, portal text | Length <= 2000 and insurer request kept | len 2000; "Please ask ..." request cut off | FAIL (RT-07) |
| 7b EXCLUSION_CLAUSE, clause flag None | Not NO_GROUNDS | NEEDS_MORE_INFORMATION | PASS |
| 7c free text "pre-existing disease", age 2, clause True | NEEDS (PED pre-existing) | NO_GROUNDS_FOUND | FAIL (RT-02) |
| 7d moratorium text "no fraud is alleged" from fraud_alleged=False | Fact is user-entered | Asserted in letter as fact | DESIGN CONCERN (RT-08) |

Also checked, all PASS: unreadable reply date handling (6e), Devanagari rendering (4), placeholders in all 24 category x language letters (5).

Full per-row output: (local scratch script, not kept).

## Grounding test: what it measures
`test_evaluation_appeal_grounding.py` runs `app.evaluation.grounding` on hand-computed tiny inputs, a synthetic dataset of 18 detector rows, and the real bimanyay drafts (25 scenarios, 75 letters, 225 with the production check). A "claim" is an amount, policy number, Clause/Section/Regulation/Rule number, percent, day count, date, or clinician mention. A claim is grounded if the same (kind, value) appears in case facts, the denial text, the grounds text, the violation texts, or the hand-written `STATIC_REFERENCE`. It does not compare anything against the IRDAI or Ombudsman text.
- It would catch an invented "Section 999" absent from the inputs (verified).
- It would not catch "paragraph 19" or "Chapter I" (regex matches only Clause, Section, Regulation, Rule). The drafter's Ombudsman-contact citation "paragraph 19" passed.
- It would not catch a fake clause that the insurer printed (2a).
- `Rule 14(1)(b)` passes because it is in the hand-written list, so the check is circular.
- Verdict: a passing test shows template letters match their own lists, not that the law is cited correctly.

## Findings

**RT-01 — P2 — Confirmed defect — Evidence A (executed), reachability C/D**
NaN or inf `policy_age_years` is accepted by ClaimDenialInput (`models.py:20`, a plain float with no finiteness check). In `clause_auditor.py:44-48`, NaN fails both `<= 0` and `< 5`, so it falls into the fraud-False branch and emits the moratorium ground "The policy has nan years ... no fraud is alleged" (GROUNDS_FOUND). Python `json` parses a bare `NaN` token, so an API client that posts it could reach this path; I did not run HTTP. Fix: `math.isfinite` plus a range check in the model (for example `Field(gt=0, lt=150)`) and treat non-finite as coverage_unknown in `clause_auditor.py`.

**RT-02 — P2 — Confirmed defect — Evidence A**
Category matching is a substring test on an uppercased string (`clause_auditor.py:35,42`). "pre-existing disease" (spaces) or any unlisted label with `policy_clause_cited=True` falls through to NO_GROUNDS_FOUND ("These rules found no ground to contest this decision"), which is wrong for a PED dispute. `denial_category` is a free `str` (`models.py:21`) with only a description, and the route does not validate it. Fix: normalise separators and make the field a `Literal` of the five categories, rejecting or routing others to NEEDS_MORE_INFORMATION.

**RT-03 — P2 — Confirmed defect (harness) — Evidence A (2a, paragraph check) plus C**
`apps/api/app/evaluation/grounding.py:133-142`: `allowed_claims` adds `denial_reason`, `grounds`, and violation texts as allowed sources, so any clause number the insurer wrote is treated as grounded. `grounding.py:77`: `_CLAUSE_EN` matches only Clause, Section, Regulation, or Rule, so "paragraph", "Chapter", and "para" references are never checked. The harness can miss an invented citation that is quoted from the insurer or written as a paragraph. Fix: check the denial text separately (flag quoted clause numbers as "insurer-cited, unverified") and extend the regex to paragraph and chapter references with a list of known ones.

**RT-04 — P2 — Unverified risk — Evidence C (source) and E (no check against IRDAI or Ombudsman text; not browsed)**
Hard-coded legal references with no entry in any source table:
- `drafter.py:26` — "Chapter I, paragraph 19" (Ombudsman contact details).
- `drafter.py:31` — "Rule 14(1)(b) of Insurance Ombudsman Rules, 2017" (statement heading).
- `catalogue.py:144` — "paragraph 17(a)" (committee approval) and the "paragraph 17(b)/(c)" references elsewhere in catalogue.py.
- `catalogue.py` `DELAY_CIRCULAR` text — "20 September 2011 guidance".
- `tracker.py:215` — "must acknowledge within 3 working days"; `tracker.py:240` — "cannot exceed INR 50 lakh" (rule 17(3)(ii)).
- Tracker cites rule 14(3)(b) for the one-year limit; the statement cites rule 14(1)(b) as the complaint basis. Neither is checked against the rule text here.
The brief expected a `law_library.json` for BimaNyay; none exists. Fix: put each citation in one reviewed table with its source and date, have the drafters and tracker read from it, and add a test that fails if a citation is not in the table. Until then, mark letters as containing unverified citations.

**RT-05 — P2 (fallback) / P3 (ordering) — Confirmed defect — Evidence A**
`tracker.py:~169`: an unreadable or impossible `date_initiated` (for example "11/12/2026" or "2026-02-30") is replaced by `date.today()` and every deadline is computed from today, so real deadlines look later. The explanation does carry START_DATE_UNREADABLE (6c), but the top-level response shows today's date as `date_initiated` with no warning. No check that the reply date is after initiation (6a) or that either date is not in the future (6b, status ACTIVE). Unknown tier strings are accepted (6f). Fix: return 422 on unparseable dates, validate ordering and future dates, and validate `current_tier` against the three tiers.

**RT-06 — P3 — Confirmed defect — Evidence A**
`models.py:18-19` has no bounds on amounts and no cross-field check. The letter then reads "INR 5,000.00 out of claimed expenses of INR 1,000.00" (4). Negative, zero, and 1e12 values all pass. Fix: `Field(ge=0)` on both amounts and a validator that `denied <= claimed`.

**RT-07 — P3 — Confirmed defect — Evidence A**
`drafter.py:120`: `" ".join(parts)[:2000]` cuts the text after the reason. With a long insurer reason, the grounds and the request "Please ask the insurer ..." (paragraph 17(b)) are removed (7a). The cut can also split a Devanagari grapheme. Fix: truncate the quoted reason first and keep the request and grounds intact.

**RT-08 — P3 — Design concern — Evidence A**
`denial_reason_raw` is copied verbatim into the GRO letter (`drafter.py`, `draft_gro_appeal_letter`), the portal text, and the Ombudsman statement with no length limit and no marking of the text as the insurer's unverified words. Injected text and fake clauses (1a, 1b, 2b) therefore appear in the letter as if they were part of the record. There is no LLM, so this is not prompt injection in the model sense. Separately, the moratorium ground says "no fraud is alleged" purely because the user ticked `fraud_alleged=False` (`catalogue.py` moratorium text; 7d), so a user who misremembers the insurer letter gets a false factual assertion. Fix: cap the quote length, label it as "as stated by the insurer", and add an instruction that the user must confirm fraud status against the letter.

## Top three
1. RT-03 — grounding harness passes invented citations that appear in the insurer's text, and never checks paragraph references.
2. RT-04 — hard-coded legal citations (Ombudsman rules, paragraph numbers, 3 working days, INR 50 lakh) are unsourced; no `law_library.json` exists for BimaNyay.
3. RT-02 and RT-05 — category and date handling silently return "no ground found" or later deadlines.
