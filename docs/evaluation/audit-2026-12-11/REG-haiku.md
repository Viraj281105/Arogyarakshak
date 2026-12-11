# REG (Regulatory fact check) — report

Date of checks: 2026-12-11. Read-only. No repo files changed except this report.

## Scope actually covered
- Grep only (no full-file reads) over: packages/bimanyay, packages/schemesetu (incl. thresholds.py, agent.py, README.md), packages/dawacheck (README.md, checker.py), packages/daavisetu (generator.py, schema.py), packages/billnyay (regulatory.py, bill_query_letter.py, data/law_library.json, data/cghs_rates.json), and data/raw (file-name hits only: 3 files; no legal claims read).
- Web: 8 WebSearch queries (generic wording; allowed_domains set to irdai.gov.in, pmjay.gov.in/pib.gov.in, nppaindia.nic.in, cghs.mohfw.gov.in where applicable). Search excerpts only; no full PDF was opened. WebFetch not used.
- Not checked: NPPA gazette text, full IRDAI Master Circular PDF, Insurance Ombudsman Rules text (only secondary excerpts of the 2017 rules), Bima Bharosa portal documentation, MJPJAY GR text, Rule-level numbering in code comments.

## Method
1. Grep for legal/regulatory tokens (IRDAI, Master Circular, days/hours/months, moratorium, Ombudsman, Bima Bharosa, lakh, SECC, Vay Vandana, DPCO, ceiling, GST, CGHS, PMJAY, MJPJAY).
2. Collected 20 distinct concrete claims with file:line.
3. Verified the highest-impact ones by search; marked status from search excerpts only (evidence level C/E for source-code claims, secondary-source for web claims).

## Summary
- 20 claims collected; 7 verified-current, 2 partly verified, 1 wrong, 10 unverified, 0 confirmed outdated.
- Wrong: the Ombudsman 365-day clock is anchored to the dispute start date (bimanyay/tracker.py:155). The Rules run the one-year period from receipt of the insurer's rejection order (Rule 14(3)(b), per secondary excerpt). This can give a deadline that is too late, which is the dangerous direction.
- Verified: IRDAI Master Circular on Health Insurance Business (29 May 2024) sets cashless pre-authorisation at 1 hour and discharge at 3 hours, and moratorium at 60 continuous months. The 30-day claim-settlement figure is NOT in the circular excerpt; IRDAI FAQ excerpt gives 15 days for non-cashless claims. The 30-day figure in law_library.json:26 is attributed to Reg 27 of the 2016 Regulations by secondary sources, but the sources conflict. Treat as unresolved.
- Verified: PMJAY covers persons aged 70+ irrespective of income (PIB 11 Sep 2024; live 29 Oct 2024). SECC-2011 6 rural / 11 urban criteria; ASHA/AWW/AWH families added March 2024.
- Verified: CGHS rate list effective 13.10.2025 (CGHS OM dated 03.10.2025). Matches billnyay version string.
- Unverified and important: NPPA S.O. 1575(E) effective 1 April 2026 (dawacheck README:11-13). Search returned no results. The "ceiling + 5 percent" flag band has no legal source found.

## Findings

| # | File:line | Claim | Status | Source (date) |
|---|---|---|---|---|
| C-01 | bimanyay/tracker.py:5-7, 32 | GRO must resolve within 15 days | verified-current (secondary) | IRDAI policyholder site via search excerpt (2026-12-11); one secondary says 14 days |
| C-02 | bimanyay/tracker.py:34, 155 | Ombudsman limitation 365 days counted from dispute start | WRONG (anchor) | Insurance Ombudsman Rules 2017 Rule 14(3)(b), financialservices.gov.in PDF last amended 18.5.2021 (secondary excerpt) |
| C-03 | bimanyay/tracker.py:33, 154 | Bima Bharosa review window 15 days after GRO window | unverified | none found |
| C-04 | catalogue.py:30-32; clause_auditor.py:16 | Moratorium = 60 months continuous cover | verified-current | IRDAI Master Circular on Health Insurance Business, 29 May 2024 (search excerpt). Older policies may carry 8 years |
| C-05 | catalogue.py:25 | Circular ref IRDAI/HLT/CIR/PRO/84/5/2024 | unverified (ref number) | Date 29 May 2024 confirmed; ref number not shown in excerpt |
| C-06 | catalogue.py:162-170 | Delayed-intimation guidance, IRDAI circular 20 Sep 2011 | unverified | not searched |
| C-07 | data/law_library.json:26 | Reg 27 (2016 Regs): settle/reject within 30 days; interest | conflicting | IRDAI FAQ excerpt gives 15 days non-cashless (irdai.gov.in, 2026-12-11); Reg 27 30-day wording via Bajaj TAT doc (secondary) |
| C-08 | data/law_library.json:26 | Late-payment interest 2% above bank rate | verified (secondary) | Bajaj General Insurance Service-Parameters-TAT.pdf citing Reg 27; Scribd cites 28(iv) instead; clause number unresolved |
| C-09 | bimanyay/drafter.py:114 | Bima Bharosa text limited to 2,000 characters | unverified | not searched |
| C-10 | schemesetu/thresholds.py:68-80; agent.py:82-89 | PMJAY: age 70+ eligible irrespective of income; no income ceiling | verified-current | PIB PRID 2053883 (11 Sep 2024); rollout 29 Oct 2024 per PIB summary |
| C-11 | schemesetu/thresholds.py:72-78 | PMJAY SECC-2011 6 deprivation / 11 occupational criteria | verified-current | PIB PRID 2116209 and Jan 2022 revision (search excerpt) |
| C-12 | schemesetu/thresholds.py:73-74 | ASHA / AWW / AWH families included since March 2024 | verified-current | PIB summary (37 lakh families, March 2024) |
| C-13 | schemesetu/README.md:15 | PIB PRID 2116209 dated 28 Mar 2025 | unverified date | PRID exists; date not shown in excerpt |
| C-14 | schemesetu/README.md:16; thresholds.py | MJPJAY GR dated 28 July 2023 extends cover to all families in Maharashtra | partly verified | GR dated 28 Jul 2023 exists per jeevandayee.gov.in document name (search); eligibility rules conflict across secondary sites; implementation from 1 Jul 2024 |
| C-15 | dawacheck/README.md:11-13 | NPPA S.O. 1575(E), effective 1 Apr 2026; 11 formulations; ceilings exclude GST | unverified | no search results (nppaindia.nic.in) |
| C-16 | dawacheck/README.md:13; checker.py:49 | Flag only above ceiling + 5 percent | unverified (no legal source) | law_library.json:48 says ceiling + applicable GST; 5% band not found in any source |
| C-17 | billnyay/data/cghs_rates.json:2; README.md:12 | CGHS rates effective 13 Oct 2025 | verified-current | CGHS OM dated 03.10.2025, effective 13.10.2025 (cghs.mohfw.gov.in, search excerpt) |
| C-18 | bimanyay/tracker.py:181 | Insurer must acknowledge in 3 working days and resolve in 15 days "by IRDAI mandate" | unverified | not searched; 15 days overlaps C-01 |
| C-19 | daavisetu/generator.py:96,146; schema.py:6 | Annexure-B is the IRDAI Standard Cashless Pre-Authorization form | unverified | not searched |
| C-20 | brief item (no code hit) | Cashless authorisation 1 hour; discharge 3 hours | verified-current | IRDAI Master Circular on Health Insurance Business, 29 May 2024 (search excerpt); no code citation found by grep |

Counts: verified-current 7 (C-01, C-04, C-10, C-11, C-12, C-17, C-20); partly/verified-secondary 2 (C-08, C-14); wrong 1 (C-02); conflicting 1 (C-07); unverified 9 (C-03, C-05, C-06, C-09, C-13, C-15, C-16, C-18, C-19); outdated 0.

### Findings REG-NN

**REG-01 (P1, Confirmed defect, evidence C+E):** Ombudsman deadline anchored to the wrong date. bimanyay/tracker.py:155 computes `init_date + 365` days. Rule 14(3)(b) of the Insurance Ombudsman Rules 2017 runs the one-year period from receipt of the insurer's rejection order (or end of the one-month no-reply wait). Impact: the tracker can show a deadline later than the real limitation date, so a user may miss it. Fix: anchor the Ombudsman deadline to the date the rejection (or the no-reply expiry) was received; add a test for both paths; cite Rule 14(3)(b) in the source line. Verify against the official amended Rules text first.

**REG-02 (P2, Unverified risk, evidence E):** Conflicting settlement timelines presented as settled law. law_library.json:26 states a 30-day Reg 27 rule. IRDAI FAQ excerpt gives 15 days for non-cashless claims. Fix: add a verification_note like the one in line 22 of the same file; confirm the clause and period against the gazette text before using it in an appeal draft.

**REG-03 (P2, Confirmed defect for the claim as written, evidence C+D):** The "ceiling + 5 percent" flag band (dawacheck/README.md:13; checker.py) has no legal source in the repo or the searches. law_library.json:48 says overcharging is ceiling plus applicable GST. Fix: either state the 5% as a project tolerance (not a legal rule) in the README and letter text, or remove it and flag any price above ceiling plus GST.

**REG-04 (P2, Unverified risk, evidence E):** NPPA S.O. 1575(E), effective 1 Apr 2026, and the 11-formulation table are not verified. The search returned nothing. Fix: check nppaindia.nic.in directly and record the gazette date, S.O. number and each ceiling before the next release; until then mark the table "unverified" in the README.

**REG-05 (P3, Unverified risk, evidence E):** Circular reference number IRDAI/HLT/CIR/PRO/84/5/2024 (bimanyay/catalogue.py:25) is not confirmed. The 29 May 2024 date is confirmed. Fix: copy the exact reference from the circular PDF's first page, or drop the number and keep the title and date.

Not filed as findings (unverified, low impact): C-06, C-09, C-13, C-18, C-19. Re-check when time allows.
