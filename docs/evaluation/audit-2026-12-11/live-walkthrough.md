# Audit baseline and live walkthrough — 2026-12-11

## Done
- Baseline: branch `release/1.0.0` @ `e970bef`; 1,591 tracked files; owner's uncommitted edits untouched.
- Automated checks: pytest **2990 passed, 9 skipped, 0 failed** (9m45s); lint-imports pass; CI ruff (E9,F63,F7,F82) pass; full ruff: 2,097 auto-fixable style issues (not CI-gated); root `npm test` pass; `check:generated` pass; web eslint pass; web `tsc` pass. Test runs leaked no new `test_temp_*.db` files (7 older ones sit in repo root, gitignored).
- The first round of ten parallel specialist agents stopped at a usage limit before finishing; a reduced second round (security, regulatory, backend probes, BimaNyay red-team) produced the reports in this folder.
- Live walkthrough on an isolated copy (SQLite, no Groq key, ports 47120/47121, now stopped): register → sign in → upload synthetic bill A → automatic checks → CGHS audit → ICD-10 check → plausibility check → offline appeal draft. Denial-letter (D) upload started, not reviewed.

## Findings from the live walkthrough (evidence level A: reproduced in the browser)
- **CHIEF-01 (P1, confirmed defect, clinical-logic):** The ICD-10 coding check on bill A (diagnosis K35.8 appendicitis) says "Consistent with the code", because its rule is "at least one billed procedure matches". It ignores a ₹48,000 laparoscopic **cholecystectomy** (gallbladder surgery) and an MRI brain on an appendicitis bill. The clinical-plausibility check on the same page flags the cholecystectomy as mixed. Two checks give opposite answers, and the overview card repeats "consistent". This is false reassurance on the demo bill's biggest red flag. Fix: report "partially consistent" plus the list of unmatched procedures; share one verdict between the two checks.
- **CHIEF-02 (P2, defect, extraction):** "Paracetamol IV" is extracted as a *procedure*, so DawaCheck says the case has no medicine ("Missing from the case: Medicine").
- **CHIEF-03 (P2, design concern, entity resolution):** Kadi asks whether "Laparoscopic Cholecystectomy" and "Laparoscopic Appendectomy" are duplicates (73% match). They are clinically distinct procedures. If a patient clicks "Same — merge", a ₹48,000 line drops out of the audit. The suggestion should be suppressed when procedure head nouns differ.
- **CHIEF-04 (P3, defect, copy):** The offline appeal for a *hospital-bill* query shows "Denial details could not be extracted… fill in the denial code, insurer reason, policy clause". That text belongs to insurer-denial appeals.
- **CHIEF-05 (P3, UX):** The overview card shows "Potential savings 46750" with no ₹ sign and labels it "in its own units". The "Download signed appeal PDF" button: the signature is an HMAC integrity tag (and uses the insecure default secret when unset), not a legal signature, so the word "signed" overstates it.
- **Good (verified live):** wording is careful throughout ("not proof of overcharging", "CGHS does not cap private hospitals", unbenchmarked lines are listed as NOT verified); consent gate works; identifiers are redacted from the kept excerpt; registration does not reveal whether an account exists; the offline mode is clearly labelled; the CGHS audit maths is correct (5 lines compared: ₹96,800 billed vs ₹50,050 reference = ₹46,750).


## Remaining scope (not done)
Architecture/DB, backend API abuse tests, frontend code audit, AI/ML evaluation, healthcare/regulatory fact-check, security PoCs, QA/perf, infra/dependency audit (`pip-audit`, `npm audit`), docs/academic claims register, red-team, consolidation.

