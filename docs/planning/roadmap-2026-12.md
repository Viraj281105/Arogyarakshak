# Roadmap from December 2026: build until July 2027, then decide on the company and government

**Date:** 2026-12-11. **Revised:** 2026-12-13 (maintainer decision, below). It replaces nothing in
`docs/business/BUSINESS_STRATEGY_2026-11-25.md`; it puts that strategy's gates (section 12) into an order.

## Decision of 2026-12-13

The maintainer cannot manage everything at once, so **until the end of the final year (July 2027) there is
no intellectual-property registration, no company formation and no approach to government.** That means no
trademark filing or name change, no incorporation, no DPIIT (Startup India) application, no grant or
fellowship applications, no government sales and no health-mission sandbox work. Everything in those groups
is parked in the **After July 2027** section below, unchanged except where noted. Until then the work is to
keep building and testing the product.

The legal advice that the pilot gate needs (privacy notice, consent text) is **not** part of this
parking: it is about protecting real users and stays on the pilot gate. Do not run a pilot with real people
before it is done.

## Why this plan

- The code is close to production grade: signed releases, dependency audits, a rehearsed TLS deployment
  with backup and restore, and a large test suite (`PROJECT_CONTEXT.md`, section 15).
- The product is not. The business strategy found it **not viable as a consumer business in its current
  form**. The one need with a paying market is helping a person challenge a rejected or part-paid health
  insurance claim (BimaNyay). Free government services already answer most of what SchemeSetu and DawaCheck
  do.
- The pilot gate (`docs/validation/pilot-plan.md`) is blocked on eight items, and none of them is code.

**Rule for the build period:** build on the claim-rejection focus (BimaNyay with Kadi). No new modules.
Code work fixes defects, deepens the claim-rejection flow, makes the app usable on a real phone, or links
to public services. Every new capability is labelled with what is and is not measured; the no-fabrication
rule in `AGENTS.md` still applies.

## Now to July 2027: build and test

### 1. Release and baseline (done)
`v1.0.0` and `v1.1.0` are tagged and released. Audit fixes continue on `fix/audit-*` branches.

### 2. Make the claim-rejection flow the product
- Lead the landing page, README and demo with it. Where a public service already does the job (PM-JAY
  eligibility, Jan Aushadhi prices, Bima Bharosa grievances), link to it.
- Finish the remaining audit items (RT-04 and the regulatory claims need a practitioner; the rest is code).

### 3. A working phone app
- The phone app needs an API it can reach. Until a hosted server exists it runs against the maintainer's PC
  over the home network (plain HTTP, synthetic documents only).
- Next: design the hosted deployment (single server, TLS, backup and restore, `docs/operations/runbook.md`),
  then a real build with `MOBILE_API_URL` set. A hosted deployment needs the data-protection review noted
  in the pilot gate before real users.
- Plan the Expo SDK upgrade that clears the remaining mobile advisories.

### 4. Build deeper where it supports the claim-rejection flow
Ordered by how directly each helps a person challenge a rejection. None needs outside approval.
- Analysis of the insurer's stated reason text (grounds extraction beyond the current rules).
- Verified insurer form templates (only forms that have been checked against the insurer's own published form).
- Wider CGHS and NPPA reference coverage (issue #13), with a named yearly update owner (NPPA revises on 1 April).
- Measurement of OCR and extraction on consented, de-identified documents, as soon as a consented set exists.
- Localise the text the API supplies (errors, timeline events, explanations) into Hindi and Marathi.

### 5. Learn from users (strategy stage 0)
15 to 20 interviews with people who had a claim rejected or part-paid in the last two years, plus 3 to 5
claim consultants, brokers or consumer-organisation volunteers. Materials are on the `docs/user-interviews`
branch. Record what they did, what they did not know, what they paid for help, and whether a tool would have
changed anything. No health details in the notes without consent. This needs people, not code, and it decides
which of step 4's items matter.

### 6. The pilot gate and the 30-case concierge test
Items in `docs/validation/pilot-plan.md`: Hindi and Marathi review (two native speakers each), a practitioner
walk-through of the denial rules, a clinician review of the medicine messages, written legal advice and an
approved privacy notice, a server behind TLS with a rehearsed restore, an outside security test, a named
person for problem reports and a college committee approval route. Then the 30-case concierge test, which can
double as the Term II implementation and evaluation and gives the research paper real data.

## Development milestones, December 2026 to July 2027

Added 2026-12-13. Months are targets, not promises. The first week is planned day by day in
[`week-2026-12-14.md`](week-2026-12-14.md). College dates for Term II are not in the repository; move the
milestones if they clash.

| When | Milestone | Finished when |
|---|---|---|
| 14 to 20 Dec | **Read the denial letter** (`v1.2.0`) | Upload, confirm, appeal and reminders work on synthetic letters |
| 21 to 31 Dec | **Harden it** | Interview findings applied; scanned and poor-quality letters handled or clearly refused |
| January | **Hosted test server and real phone build** | TLS, backup and restore rehearsed on the server; APK uses it; synthetic data only |
| February | **Part payments and language** | Deductions matched to bill lines; API text in Hindi and Marathi; native-speaker corrections applied |
| March | **Reviewed rules** | A practitioner has checked every denial rule and citation; changes made |
| April | **Yearly price update; pilot gate** | New NPPA prices loaded (revised on 1 April); every line of the pilot gate is "Yes" or the pilot waits |
| May to June | **30-case concierge test** | Results recorded, including failures; issue 186 measured on consented letters |
| July | **Final report, paper and decision** | Evaluation written up; then open the parked section below |

### Features, in order of value

| Feature | Why it matters | When |
|---|---|---|
| Read the denial letter and let the person confirm it | Removes the typing that stops people at the first step | This week |
| Own path for exclusions and "not medically necessary" | The rules have nothing specific to say about either today | This week |
| Evidence checklist for each rejection type | Tells the person what to collect before they write | This week |
| Deadline reminders and a calendar file | A missed date can end a dispute | This week |
| Second letter that answers the insurer's reply | The dispute rarely ends with one letter | This week if time allows |
| Match part-payment deductions to bill lines | Uses BillNyay for the main flow instead of beside it | Start this week, finish in February |
| Read the policy document and show the clause the insurer cites | Lets the person check the insurer's claim against the actual wording | January to February |
| Helper view: one person managing several cases, with consent | Consultants and NGOs are the likely first regular users | After the interviews support it |
| Ombudsman office finder by state | Sends the complaint to the right office | February |

### Improvements to what exists

- **Accuracy:** the denial rules match the team's own synthetic labels in about half of 25 cases. Improve through
  better facts and sourced rules, never by editing labels.
- **Evidence:** nearly every measurement uses synthetic data. Consented real letters are worth more than new features.
- **Language:** all Hindi and Marathi text is unreviewed.
- **Phone:** test on a real device, with a screen reader, on a slow connection.
- **Operations:** protect `main`, test account email with a real sender, choose a host.
- **Issue tracker:** close finished issues, and label those outside the claim-rejection focus as parked.

### Not now

Issues 59, 63, 69, 74 to 78, 83, 85, 90, 91, 93, 98 to 100, 110 and 111 do not support the claim-rejection flow
or lack the data they need. Issue 90 (predicting appeal outcomes) must wait for real outcomes; a score without
them would be invented. Issues 46 and 56 (health-mission sandbox) are parked by the decision above.

## Academic track (runs alongside)

- Term II of the BE project: use the concierge test as the implementation and evaluation.
- Research paper (`docs/academic/paper/`): add the concierge results once they exist. Until then, report
  only what has been measured.

## After July 2027 (parked by the 2026-12-13 decision)

Nothing here starts before the final year ends. Re-read `BUSINESS_STRATEGY_2026-11-25.md` first and re-check
every scheme, term and amount, because none of it has been verified.

### Company and name
- **The name.** LIC has sold "LIC's Arogya Rakshak" since 2021. Search the trademark register and get legal
  advice **before** incorporating, applying for grants under this name, or filing a trademark. Be ready to
  rebrand.
- Decide who the founders are and how ownership is split (drafts are in the maintainer's private
  `legal-private/` folder), incorporate, then apply for DPIIT (Startup India) recognition.

### Government track (funding and credibility first, selling later)
1. Grants and fellowships: the IndiaAI fellowship, the college incubator, BIRAC programmes (for example BIG),
   Maharashtra State Innovation Society programmes and MeitY startup schemes. **The current terms, amounts
   and eligibility of every scheme named here have not been checked.** Read the official page before
   applying.
2. Government hackathons and challenges, for visibility and contacts. Never claim results the pilot has not
   produced.
3. Digital health mission (ABDM) sandbox integration: a later engineering task, only if a pilot needs it and
   after a sandbox account exists (ADR-007 covers consent).
4. Selling to government (a state health agency, a grievance cell, a GeM listing): only after a pilot has
   real outcomes, because procurement asks for a track record.

### Partner pilot and revenue (strategy stage 2)
- 2 or 3 helpers (claim consultants, NGOs, hospital help desks) use the tool for their own clients under
  written consent terms for 8 weeks. Pass if they keep using it and say it saves time. This is the first
  point where a revenue model can be tested.

### Later and conditional product ideas
Not promised, and each needs its own justification and measurement first.
- Voice intake in regional languages. A new kind of data (voice recordings); it must keep the
  zero-retention rule.
- A patient-held, privacy-preserving consent record shared across institutions. Needs a concrete design;
  zero-knowledge proofs and similar were ruled out earlier.
- IndicXlit transliteration. **Not implemented**; no code for it exists.
- Outcome base rates from cited dispute data. Depends on real outcomes from the concierge test.

## What this plan does not decide

- Pricing, fundraising and hiring. Revisit after the partner pilot.
- Whether the other four modules are dropped. Revisit after the interviews.
