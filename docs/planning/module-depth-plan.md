# Module depth plan, December 2026 to July 2027

**Written:** 2026-12-16, against `main` at `fe4b3b3`. **Status:** accepted in full by the maintainer on 2026-12-28.

**Progress on 2026-12-28:** 20 of 55 items built (BillNyay 8 of 9, BimaNyay 6 of 10, Kadi 5 of 12, SchemeSetu 1 of 9, DawaCheck 0 of 8, DaaviSetu 0 of 7). "Built" is not "finished": most of it is tested on invented documents only, and K5 misses its limit.

**Why:** the maintainer wants every module as deep and finished as possible, not only the claim-rejection flow.

**What this changes:** [`roadmap-2026-12.md`](roadmap-2026-12.md) says to build only on claim rejections and park most
other module work. With this plan accepted, that rule is replaced for the five modules and Kadi. Everything else in the
roadmap stands: no new modules, no company or government work before July 2027, the pilot gate, the award dates and the
no-fabrication rule.

**Assumed, and open to change:** one module at a time, after a small shared foundation. The other orders considered are in
section 9.

---

## 1. What "deep" means

A module is finished only when it passes all twelve. Without a written bar, "perfect" never ends.

| # | Direction | Passes when |
|---|---|---|
| D1 | **Coverage** | It handles the common real cases, from named, dated sources |
| D2 | **Rules** | Every rule and number cites an official source, and a qualified person has checked the legal or medical ones |
| D3 | **Measured accuracy** | Measured on data the builder has not seen, against a pass mark fixed beforehand |
| D4 | **Input** | Typed text, digital PDF, scan and phone photo all work, or are clearly refused |
| D5 | **Honest failure** | When it cannot answer, it says why and what would let it answer |
| D6 | **Journey** | A person gets from their problem to a next action without help |
| D7 | **Phone** | Everything on the web works on a real Android phone |
| D8 | **Languages** | English, Hindi and Marathi, including text the server writes, reviewed by native speakers |
| D9 | **Accessibility** | Keyboard, screen reader, large text, read-aloud |
| D10 | **Privacy and security** | No document kept, identifiers masked, inputs bounded, red-teamed |
| D11 | **Speed and reliability** | A stated time budget, and nothing fails silently |
| D12 | **Upkeep** | Tests, documents, telemetry, and a named date when its data expires |

**Levels:** *works* (demo cases), *solid* (common real cases, measured), *deep* (all twelve).

### Where each module is today

From the audit of 2026-12-16. Test coverage is high everywhere (90 to 98 percent of package statements), which shows the
code is exercised, not that it covers real life.

| Module | Level | Evidence |
|---|---|---|
| BimaNyay | works | 6 denial categories; a ground is stated in 2 situations; 13 of 25 team-labelled cases agree |
| BillNyay | works | 48 rate names (24 distinct prices); 3 of 25 ordinary bill lines matched in an informal probe |
| DawaCheck | works | 11 formulations; 5 of 20 common medicines found in the same kind of probe |
| SchemeSetu | works | 2 schemes; PM-JAY always answers "ambiguous"; MJPJAY rests on state alone |
| DaaviSetu | works | One generic pre-authorisation form; no insurer's own form |
| Kadi | solid in parts | Letter reader on the fourth held-out set: recall 58.0%, wrong-value rate 8.3% (synthetic) |

The two probes used line and medicine lists written during the audit. Some bill lines have no single official rate, so
"not matched" is not always a fault. They show the size of the gap and are not accuracy figures.

---

## 2. Shared foundation (before the module work)

| ID | Work | Done when |
|---|---|---|
| F1 | **Clear the deck:** rerun the failed `main` CI job (a model download returned 504), release `v1.2.0`, decide pull requests 145 and 150 | `main` is green; no stale pull request |
| F2 | **One format for reference data:** every row carries source document, page or code, effective date, expiry and who checked it; one loader; a test that fails when data has expired | CGHS, NPPA, scheme rules and denial provisions all load through it |
| F3 | **Held-out sets per module**, each written by someone who has not read the code, scored once | Every module has one before its work starts |
| F4 | **Scorecard:** one command prints D1 and D3 numbers per module; the result is committed with each release | Progress is a number, not a feeling |
| F5 | **Official sources folder:** each document saved with its address, date and checksum | No rule cites a page nobody can open |

F5 needs downloads from government sites, which are outside the package registries. **Each one needs the maintainer's
approval first.**

---

## 3. Module plans

Sizes: **S** small, **M** medium, **L** large. They compare items with each other and are not time estimates.

### 3.1 BillNyay: hospital bills

**Goal:** a person photographs a real bill and learns which lines can be compared, which look high, which should not be
charged twice, and what to ask the hospital.

| ID | Work | Size | Done when |
|---|---|---|---|
| B1 | Load the CGHS rate list from `data/raw/cghs_rates.pdf` (332 pages) by script, with a hand check of a random sample. Issue 13 | L | Every priced service has a row with its code and page; sample errors are zero. **Done for Tier I on 2026-12-22** (ADR-043) |
| B2 | City tier, ward and accreditation variants; ask the person which applies, "I don't know" allowed | M | The rate shown states its tier, ward and accreditation. **Done on 2026-12-23** (ADR-044) |
| B3 | Matching: abbreviations (CBC, LFT, 2D Echo), Indian hospital wording, Hindi and Marathi item names. Ambiguous lines show the candidates and let the person choose | L | Pass mark below. **Done on 2026-12-22, Hindi and Marathi item names on 2026-12-25** (ADR-049); tested on invented lines only, word list unreviewed |
| B4 | Arithmetic checks that need no rate: duplicate lines, totals that do not add up, days billed against admission dates, items usually inside a package billed again | M | Each finding shows the lines and the sum. **Done on 2026-12-25** (ADR-047) |
| B5 | Package view: match a procedure to its package rate and list what was billed on top, with implants separate | M | Shown only where the CGHS document itself states the inclusion. **Done on 2026-12-26** (ADR-050); no real bill tried |
| B6 | Bill reading: multi-page bills, two columns, stamps, phone photos | M | Line recall measured per file type. **Built on 2026-12-26** (ADR-051), figures in `docs/evaluation/bill-reading.md`: 73% of the lines on unseen invented bills, 31% before. Item codes followed on the same day (ADR-053): 76% on new unseen bills, 58% before. Open: a discount column, a date behind the name. No real bill tried |
| B7 | Result screen: comparable / not comparable / worth asking, a chart, a plain question per line, a letter that includes only lines the person selects. Issues 98, 99 | M | A new user finds the biggest item without help. **Built on 2026-12-26** (ADR-054): the biggest item is first on the screen. Issue 98 became one question for each point instead of a chat. Open: not tried with a new user, nor on a phone |
| B8 | The letter pipeline with a real model key: measure grounding, make the judge step check figures line by line | M | No figure in a letter is absent from the bill or the rate table. **Measured on 2026-12-26** (ADR-056, `docs/evaluation/letter-figures.md`): none in 8 drafts of 8 held-back invented cases. Open: the arguments are weak in places and need a lawyer; no real document tried |
| B9 | A clinician reviews the medical-justification wording and the plausibility table | S | Signed notes recorded. **Pack ready on 2026-12-26** (`docs/validation/clinician-review/`); no reviewer found yet |

**Pass mark (fix before running):** on an unseen set of bills, at least 60% of lines get either a rate or a correct "no
single CGHS rate", and at most 1% get the wrong rate. **Every screen keeps saying CGHS rates do not cap private hospitals.**

### 3.2 BimaNyay: rejected and part-paid claims

**Goal:** any common rejection gets its own path: what the insurer must show, what to collect, a letter, and dates.

| ID | Work | Size | Done when |
|---|---|---|---|
| I1 | Source pack: the current IRDAI health circular, the Ombudsman Rules, the delay guidance. Read the text; check the deadline counts and the 15-day wording. Audit item RT-04 | M | Every provision used has a saved source and clause number. **Done 2026-12-27** (ADR-058, `data/legal_sources/`); IRDAI's current list of circulars still has to be looked at by hand |
| I2 | New categories: waiting period, non-payable items, "reasonable and customary" charges, missing documents, cashless refused, sub-limit or co-payment | L | Each has facts to ask, evidence list, questions for the insurer and a test. **Done.** Waiting period, non-payable items and missing documents on 2026-12-23 (ADR-045); the other three on 2026-12-24 (ADR-046) |
| I3 | Rules that use what the letter says: the stated reason, dates, amounts and clause, each confirmed by the person | L | No rule fires on an unconfirmed value. **Done 2026-12-27** (ADR-059) |
| I4 | Ask only the missing facts, one question at a time, then re-run | M | "Needs more information" always ends in a next question. **Done 2026-12-27** (ADR-060). When only the insurer or the hospital can answer, it ends in the first fact to find out |
| I5 | Policy reader: find the cited clause in the person's own policy and show it beside the insurer's claim; say "not found" instead of guessing | L | Quoted text always comes from the uploaded file. **Done 2026-12-28 (ADR-066), merged as PR 279** |
| I6 | Whole dispute: follow-up to the insurer's reply, hearing preparation, attachment list, correct office by state. **Done on web and phone 29 December 2026** (ADR-076) | M | One case can be taken from letter to Ombudsman statement |
| I7 | **Built 2026-12-17, not merged.** An uncovered category is answered "not covered by these rules" (not refused: the paragraph 17(b) ground can apply to any category), and web and phone offer "Another reason (not listed)" | S | A test proves only uncovered categories get that answer |
| I8 | Part-payment matching fed by BillNyay: percentage and room-rent proportion, not only sums of lines | M | Each shown calculation can be redone by hand. **Done 2026-12-27** (ADR-061, ADR-062): room limit, two rooms, co-payment, deductible, and limits on the claim or one item, from what the person reads in the policy. Tested on invented bills only |
| I9 | Practitioner review of every rule and letter | S | Changes made and recorded in `docs/validation/` |
| I10 | Measure extraction on consented, de-identified real letters. Issue 186 | M | Figures published, including failures |

**Pass marks:** held-out letter reading recall 80% and wrong-value rate 3% or lower; every category reviewed by the
practitioner; team-labelled rule cases improve through better facts and sources, never by editing labels. **No success
percentage, ever, without real outcomes (issue 90).**

### 3.3 DawaCheck: medicine prices

**Goal:** a person photographs a strip or prescription and sees the official ceiling, whether they paid more, and where
to ask about a cheaper generic.

| ID | Work | Size | Done when |
|---|---|---|---|
| M1 | Full NPPA ceiling list in force. Pull request 150 has 748 rows and a script, but its prices cite 2024 orders, older than the April 2026 ones the app uses: reuse the structure, load current prices. Pull request 150, issue 184 | L | Every row has its order number and date. **Done 29 December 2026** (ADR-072), 913 rows |
| M2 | Brand names to ingredients, from a source whose terms allow it; unknown brands ask for the composition printed on the pack | L | Source and licence recorded |
| M3 | Combinations, strengths, release forms, injections per vial, syrups per ml | M | No price is ever scaled from another strength. **Done 2026-12-28** (ADR-067), merged as PR 279. Salt names added 30 December 2026 (ADR-079) |
| M4 | Strip and prescription photo reading, with a confirm screen. Issue 24; review pull request 145, which includes an archive and debug files that should not be merged | L | Name, strength and price confirmed by the person before comparison. **Done 30 December 2026** (ADR-078); reader below its own pass mark on unseen packs, `docs/evaluation/medicine-packs.md`. No code of pull request 145 used |
| M5 | Check a whole bill or prescription at once, with the total paid above ceiling | S | Total equals the sum of shown lines. **Done 2026-12-28 (ADR-067), merged as PR 279** |
| M6 | Jan Aushadhi: link, and price list and store finder only from an official source. Issues 74, 76 | M | Dated source shown, or a link only. Pointer built 31 December 2026 (ADR-081); lists and links to their site wait for permission |
| M7 | April 2027 revision: scripted reload and a warning when out of date | S | New prices loaded in April. Script, comparison and warning ready since 31 December 2026 (ADR-080); the prices themselves wait for NPPA |
| M8 | Recognition test on unseen names and photos. Issue 108 | S | Figures committed |

**Pass marks:** at least 90% of scheduled medicines in an unseen list resolve; wrong medicine zero. **Not planned:** strip
authenticity or pill-identification models (issues 75, 77): no dataset exists, and a wrong "genuine" could harm someone.

### 3.4 SchemeSetu: government schemes

**Goal:** a few plain questions end in "you qualify because", "you do not because" or "this one thing will decide it".

| ID | Work | Size | Done when |
|---|---|---|---|
| S1 | **Built 2026-12-17, not merged.** **Ask age and ASHA/Anganwadi membership.** The cited sources already make people aged 70 or above and these workers' families eligible for PM-JAY; the form asks neither | S | Those two cases answer "eligible", with the source |
| S2 | **Built 2026-12-29 (ADR-073), merged as PR 279.** Three open points are restated with a reason. Read the MJPJAY government resolution and state portal; record required documents. Audit note in `thresholds.py` | S | No "verification gap" left, or it is restated with a reason |
| S3 | Ask ration-card type and other deciding facts; keep "unclear" where only an official database can decide, and link to the official check | M | Every "unclear" names the step that resolves it. **Done 2026-12-28 (ADR-068), merged as PR 279; the Antyodaya card on 2026-12-31 (ADR-082), PR 288** |
| S4 | **Search built 2026-12-29 (ADR-073), web only, merged as PR 279.** The official list prints no amounts, so there are none. Treatment coverage: is this procedure in the scheme's package list, and at what package amount | L | Official list, dated |
| S5 | Network hospital finder for the person's district. Issue 14 | L | Official data with a retrieval date, or a link only |
| S6 | More schemes, each only with an official source (candidates to check: other state and central health schemes) | L | Added one at a time, each cited |
| S7 | A document checklist, a printable page for the help desk, a path when refused | M | Person knows what to carry. **Done 2026-12-28 (ADR-068), merged as PR 279** |
| S8 | Source-tracing view and an alert when a cited page changes. Issues 59, 100 | M | A stale source is visible. **Done 2027-01-01 (ADR-085)**; compared by hand, not by a crawler. Three of seven pages have a fingerprint so far |
| S9 | Ranking and retrieval evaluation only if there are enough schemes to rank. Issues 110, 111 | S | Closed or measured |

**Pass mark:** an unseen set of household profiles gets no wrong "eligible" or "not eligible".

### 3.5 DaaviSetu: before admission

**Goal:** the family and hospital desk send a complete, correct pre-authorisation the first time.

| ID | Work | Size | Done when |
|---|---|---|---|
| P1 | Full standard pre-authorisation form, every field, checked against the current official version | M | Field-for-field match. **Done 2026-12-29 (ADR-074), merged as PR 279; the 2019 form is not confirmed as the one in force** |
| P2 | Fill from Kadi facts, each confirmed; show progress and what is missing. Issue 83 | M | No unconfirmed value on the form. **Done 2026-12-28 (ADR-069), merged as PR 279** |
| P3 | Insurers' own forms, taken only from their official sites, each with version and date; check reuse terms. Issue 78 | L | At least two verified forms |
| P4 | Check the finished PDF by reading it back. Issue 82 | S | Every field reads back as entered. **Done 2026-12-28 (ADR-069), merged as PR 279** |
| P5 | Coverage warnings from the policy: sum insured, room limit, waiting periods, co-payment (shares I5) | M | Each warning quotes the policy. **Done 2026-12-31 (ADR-083); no score on unseen papers** |
| P6 | Readiness checklists per procedure, reviewed by a hospital billing person | M | Reviewed |
| P7 | Query and refusal handling: draft the reply, then hand the case to BimaNyay | M | One case flows through both. **Done 2026-12-28 (ADR-069), merged as PR 279** |

**Pass mark:** a billing-desk reviewer accepts the package for an unseen set of admissions without adding a field.

### 3.6 Kadi: the shared reading and memory layer

| ID | Work | Size | Done when |
|---|---|---|---|
| K1 | OCR: compare the current engine with a layout-aware one on the same pages (roadmap experiment 4; model download needs approval) | M | A measured decision |
| K2 | Photo quality check on the phone, before upload (experiment 3) | M | Flags most unreadable photos, rarely blocks a good one |
| K3 | Letter reader: clause, date, insurer name; fix on the development set, measure on a new held-out set | M | BimaNyay pass mark. **Measured 2026-12-27 on 36 new letters: not met.** Wrong values 2.8% (limit 3%), recall 68.8% (needs 80%). Clause, date and insurer name are done (recall 55.3% before, 87.2% after). |
| K3b | Letter reader: claimed, paid and refused amounts (24 of 35 claimed amounts missed), then a tenth held-out set | M | BimaNyay pass mark. **Measured 2026-12-27 on 36 new letters: not met.** Recall 82.1% (needs 80%), wrong values 4.3% (limit 3%). The amounts are done (recall 43.1% before, 86.2% after); 12 of the 14 wrong values are the stated reason. |
| K3c | Letter reader: choose the stated reason better (12 of 36 wrong), then an eleventh held-out set | M | BimaNyay pass mark. **Measured 2026-12-28 on 36 new letters: met.** Recall 84.6% (needs 80%), wrong values 1.5% (limit 3%). The reason is right in 30 of 36 (11 before). Invented letters only. |
| K3d | Letter reader: the claimed amount again (11 of 34 missed on the eleventh set). No new set for this alone | S | The wording of the eleventh set is read, no new wrong values. **Done 2026-12-28:** all 11 are read, no new wrong value on the 222 letters read so far. No unseen score for the change. |
| K4 | Readers for policy documents, discharge summaries and prescriptions, with a confirm screen each | L | Recall and wrong-value rate per document type. **Measured 2026-12-29 on 21 new invented papers** (ADR-077): policy schedule 77.6% and 0%, discharge summary 71.1% and 4.8%, prescription 92.9% and 0%, with one medicine line left out. Improved after that; no unseen score for the present rules. On the phone too since 29 December. |
| K5 | Identifier masking for unlabelled names and numbers (known issue 5) | M | Measured miss rate; server masking stays on. **Measured 2026-12-28 on 36 new documents: limit not met.** Missed 29.2% (limit 5%, 69.6% before), needed content lost 0.3% (limit 2%). The rules were improved after that; no unseen score for them yet. |
| K5b | Names the rules cannot know: try a small name-finding model on our own server (needs approval of the download), with a new unseen set | M | Missed at most 5%, lost at most 2% |
| K6 | One case, one set of facts: a fact confirmed once is reused by all five modules | M | Nothing is typed twice. **Done 2027-01-01 (ADR-084), merged as PR 290**; DawaCheck already asked for nothing the case holds |
| K7 | Entity matching on harder name pairs; keep zero false merges. Issues 29, 62, 63, 85 stay as experiments | S | False merges zero. **Done 2027-01-02 (ADR-086)**: 0 of 60 on a second unseen set; the first unseen half had 1 of 65, since fixed |
| K8 | Simplify the most complex functions when they are touched (the FHIR import, the PDF text check, plausibility, the price-basis resolver) | S | Tests unchanged and green. **Done 2027-01-02**, with the rejection check as well; the largest left are `double_metaphone` (a published algorithm) and two scripts |

---

## 4. How the modules connect

The depth that no single module shows: one illness, one case.

| Moment | Module | Carries forward |
|---|---|---|
| Before admission | SchemeSetu, then DaaviSetu | Scheme status, policy limits |
| During the stay | BillNyay, DawaCheck | Bill lines, medicine prices |
| At discharge | BillNyay | What to query before paying |
| After the insurer decides | BimaNyay | Deductions matched to bill lines, policy clause |

Work: one "next step" across modules; a helper invited to one case and removable; a one-page family handover; deadlines
from any module in one list and calendar file.

---

## 5. Across everything

| Area | Work | Done when |
|---|---|---|
| **Languages** | Localise server text (issue 189); plain-language glossary; two native reviewers each (issues 37, 35) | No mixed-language screen; corrections applied |
| **Web** | One question at a time; save and return; low-bandwidth mode; bring routes within the 170 KB budget | Budget list empty |
| **Phone** | Device testing, tracking and overview parity (issue 190), camera guidance, offline drafts, read-aloud | Every web flow done on a real phone |
| **Accessibility** | Screen readers on web and Android (issue 191), large text, contrast | Audit repeated per release |
| **Privacy and security** | Threat model per new document type; rate limits; upload type check by content; outside security test (issue 188) | No open high finding |
| **Speed** | Time budget per document type, measured with a real model key and real OCR; show progress | Slowest 5% stated and within budget |
| **Operations** | Host, TLS, backup and restore rehearsed, alerts, real email sender (issue 192), protect `main` (issue 194) | Runbook followed by someone else |
| **Data hygiene** | Large unused files and download scripts (issue 195) | Decided |
| **Issue tracker** | Close finished issues; update 193 (the app is on Expo SDK 58) | Open issues match this plan |
| **Documents** | Module pages state coverage and limits from the scorecard, never by hand | No stale number |
| **Research** | Each measured change records before and after; this feeds the report and paper | Every claim has a result file |

---

## 6. Order and dates

**Decided 2026-12-28:** DawaCheck, SchemeSetu and DaaviSetu are built in full, not only their core. Nothing is dropped in advance; the drop order below is only for when time runs out.
The January and February module work is mostly done, so the March items (I5 first) start now. The table keeps the original target months.

Months are targets. Scope is cut before dates are moved. Exam and college dates for Term II are not in the repository.

| When | Build | Alongside (does not wait for code) |
|---|---|---|
| **17 to 20 Dec** | F1, F2, S1, I7 | Guide consulted; study plan and consent form (due 20 Dec) |
| **21 Dec to 15 Jan** | F3 to F5, **BillNyay** B1 to B4 | CHI study and interviews come first; go or no-go 15 Jan |
| **16 Jan to Feb** | BillNyay B5 to B9; **BimaNyay** I1 to I4, I8; K3, K5; hosted server and phone build | CHI submission 20 Jan; find the practitioner; iF entry 3 Feb |
| **March** | BimaNyay I5, I6, I9; K1, K2, K4; **DawaCheck** M1 to M3 | Native-speaker reviews; WSIS 12 March |
| **April** | DawaCheck M4 to M8; **SchemeSetu** S2 to S7 | New NPPA prices; pilot gate |
| **May** | **DaaviSetu** P1 to P7; section 4 | Concierge test begins |
| **June** | Fixes only, no new features | Concierge test; Global Undergraduate Awards entry |
| **July** | Scorecard, report, paper | Open the roadmap's parked section |

**This is a full schedule.** If something has to go, drop in this order: S6, S8, S9, P3 beyond one insurer, M6, B5,
experiments K1 and K2. Never drop I1, I9, B9 or the privacy work: those protect the person using it.

---

## 7. What code alone cannot do

Start these now; they have the longest waits.

| Needed | For | Without it |
|---|---|---|
| Insurance-law practitioner | BimaNyay rules, letters | Stays "not reviewed"; pilot waits |
| Clinician | Medicine and necessity wording, plausibility table | Same |
| Two native speakers each for Hindi and Marathi | All modules | Text stays marked unreviewed |
| Consented, de-identified documents | Every real accuracy figure | Only synthetic figures can be quoted |
| Hospital billing-desk person | DaaviSetu, BillNyay wording | Checklists stay the team's guess |
| Approval to download official documents and any model | F5, M1, S2, K1 | Coverage cannot grow |
| Teammates' time | Sample checks of loaded rates, held-out sets, form collection, interviews | One person does all of it |

Held-out sets and sample checks suit teammates well, because they should be done by someone who did not write the code.

---

## 8. Rules that do not change

- No fabricated rate, rule, form, outcome or capability.
- No uploaded document is kept.
- No self-hosted large language model and no AI-simulated patients (rejected 2026-12-13).
- No new module.
- A pass mark is fixed before the measurement and never moved afterwards; a failed result is recorded.

## 9. Orders considered

| Order | For | Against |
|---|---|---|
| **One module at a time (assumed)** | Something is finished and measurable at each step | Later modules stay thin until spring |
| All data first, then accuracy, then polish | Everything improves together | Nothing is finished for months |
| Claim flow only, others where they feed it | Safest for the dates | Not the depth asked for |

BillNyay goes first because its official rates are already in the repository and its bill lines feed the deduction
matching in BimaNyay. BimaNyay remains the lead in the demo, the awards and the pilot.
