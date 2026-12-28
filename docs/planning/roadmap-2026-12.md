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

**Changed 2026-12-28:** the maintainer accepted [`module-depth-plan.md`](module-depth-plan.md) in full, so all five modules and Kadi are deepened. "No new modules" still holds.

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

### Who we build for, and the expansion order

Decided by the maintainer on 2026-12-13: **the individual patient (or the relative acting for them) comes first.**
All five expansion ideas are kept, in the order that helps that person most. The months are proposals.

**Test for every feature:** does it remove a step, a worry or a missed date for someone who is ill, tired and
doing this alone on a phone? If not, it waits.

| Order | Idea | What the patient gets | When |
|---|---|---|---|
| 1 | Cover the whole life of a claim | Policy explained before admission, deduction warnings during the stay, paper check at discharge, help after a rejection | Rejection flow in December; policy reader January to February; hospital-stay steps from March |
| 2 | Reach more people | Read-aloud and simple language on the phone (the web app has both), then voice input in Hindi and Marathi | After native-speaker review. Voice needs its own privacy design; WhatsApp needs legal advice first |
| 3 | Learn from outcomes | "What happened in cases like this", only when there are enough real, consented cases | Starts with the concierge test, May to June |
| 4 | Support helpers | The patient can invite a relative or helper to their own case, and remove them | Family sharing first; a many-case workspace only if interviews support it |
| 5 | Other kinds of disputes | The same steps for motor, life or crop insurance | After July 2027 |

Ways to make it easier that fit the current flow:
- **One question at a time** instead of a seven-field form, with "I don't know" always allowed.
- **One next step** on the home screen: what to do, by when, and what to bring.
- **Save and return** at any point, without entering anything twice.
- **Ready to send:** the letter, the attachment list and the right address together. The person sends it; the app never does.
- **Plain words:** each insurance term is explained where it appears.
- **An honest stop:** when the app cannot help, it says so and points to a free public service.

### Patient idea list

Added 2026-12-13 at the maintainer's request. The aim is an app that sits beside the person through the claim, not only
a letter generator. Months are proposals, and the interviews may reorder the list. None of this is built yet.

| Idea | What the patient gets | Rule it must follow | When |
|---|---|---|---|
| **"What does this letter mean?"** | The rejection in three plain sentences: what they said, what it means, how much time is left | Each sentence points to the line it came from | Late December, after the letter reader |
| **Ask the hospital for me** | A draft request for a missing paper or a doctor's clarification | Asks for facts; never suggests what the doctor should conclude | January |
| **Policy in one page** | Cover, room limit, waiting periods, emergency contact | Quotes the policy; says "not found" instead of guessing | January to February |
| **Hospital-day checklist** | What to carry, ask and collect before leaving | Fixed, reviewed text; no AI needed | January |
| **Is this worth fighting?** | The amount, effort and time left, side by side | No success percentage; may say "this deduction looks correct" | February |
| **Phone call helper** | A short script, and a place to note date, name and promise | Typed notes only; no call recording | February |
| **Low-energy mode** | One small task a day with a time estimate | Urgent deadlines are always shown | February |
| **Family handover** | A one-page summary for a relative taking over | The patient sees it and chooses to share it | March |
| **Paper first** | Large-type, print-ready letters and attachment list | Works in all three languages | March |
| **One question at a time** | No long form; "I don't know" is always allowed | Asks only what the letter did not answer | After the letter reader |

### Technology experiments

Chosen by the maintainer on 2026-12-13. None is built. Each is a short experiment first, and enters the app only if it
meets its pass mark. Model names are candidates from memory: **licence, current version, size and Hindi/Marathi quality
are unchecked.** Pass marks are starting proposals; fix them before the experiment runs, not after.

| # | Experiment | Helps with | Candidates | Pass mark | When |
|---|---|---|---|---|---|
| 1 | Does the text really say this? Check each explanation against its source line | Every explanation | Multilingual entailment model | Catches at least 90% of planted unsupported sentences in each language; false alarms reported | January |
| 2 | Policy search across languages: ask in Marathi, find the English clause | Policy in one page; checking cited clauses | BGE-M3 or similar, with pgvector | Beats the existing BM25 search on a held-out set written by someone else | January |
| 3 | Photo quality check on the phone | Letter and bill photos | Small on-device vision model; try simple blur and brightness checks first | Flags most unreadable photos and rarely blocks a good one | January |
| 4 | Layout-aware reading of tables and columns | Bills, long policies | Surya, PaddleOCR, Docling | Fewer wrong amounts than EasyOCR on the same pages, at an acceptable speed on CPU | January to February |
| 5 | Two readers must agree on each amount | Amounts in letters and bills | Current reader plus the winner of 4 | Lower wrong-value rate, without asking the patient too often | February, after 4 |
| 6 | Policy limits, bill lines and deductions as linked facts | Showing why an amount was cut | PostgreSQL tables and code; no graph database | Every shown link has a source on both sides | February |
| 7 | Hide names and numbers on the device before upload | Privacy | Small model in the browser or phone, plus the existing rules | Misses no more than the server masking does; server masking stays on | March |
| 8 | Translate, then translate back | Hindi and Marathi text | Existing model client or an Indian-language translation model | Catches planted meaning changes; never replaces native-speaker review | March |
| 9 | Voice input and natural read-aloud | People who find typing or reading hard | AI4Bharat speech models | Word error rate measured on consented recordings; audio never stored | April, after a privacy design |
| 10 | Calibrated uncertainty: say "I'm not sure" at a chosen error rate | Every extracted fact | Conformal prediction | Measured error stays within the chosen rate on held-out data | Method January; real claims only after consented data |

Rules for all ten:
- **Approval first.** Model downloads come from outside the approved package registries, so the maintainer approves each one
  (source, size, licence). An upload must never trigger a download.
- **Compare on and off.** Run each with the feature off and on, and record the result even if it fails. This is also the
  evidence for the Term II report and the paper.
- **Run at most two at a time,** and never let one delay the main claim flow.
- Storage, masking and no-retention rules stay as they are. A new service or data store needs an ADR.

**Rejected by the maintainer on 2026-12-13:** a self-hosted large language model, and AI-simulated patients for testing.
Do not propose them again.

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

## Award goal

Set by the maintainer on 2026-12-13: **win at least one award by the end of the final year (July 2027), aiming for
international recognition.** Nobody can guarantee a win. The plan is a few well-matched entries backed by evidence.
Student awards are back in scope; company, grant and government applications stay parked.

Searched on 2026-12-13. "Official" means the date or rule was read on the organiser's site. Re-check before entering.

| Priority | Award | Deadline | Why it fits | Watch out for |
|---|---|---|---|---|
| 1 | **Global Undergraduate Awards 2027** | Early June (official; exact day not given) | Free, final-year students worldwide, blind judged, computer science up to 12,000 words | Coursework must have an A grade or equivalent. Group-entry rules unconfirmed. Results come in September, after July |
| 2 | **iF Design Student Award 2027** | 3 February (listing sites only) | Free; judges a design idea tied to a UN goal, not a finished product | Listed limit is four people and the team has five. The official site must be checked by hand |
| 3 | **CHI 2027 Student Research Competition** | 21 January (official) | A leading human-computer interaction conference; undergraduate teams allowed; medals and US$200 to 500 | Needs a 5-page research abstract with results. Attendance in Pittsburgh, 10 to 14 May, is expected and not funded |
| 4 | **WSIS Prizes 2027** (ITU, United Nations) | 12 March (official) | High recognition; academia is invited; winners announced 24 June | Must show measurable impact. A long shot without real users |
| 5 | **James Dyson Award 2027** | Not announced; 2026 closed in July | Student engineering award with a national stage in India | Whether software alone qualifies is unconfirmed |
| 6 | **Google Solution Challenge 2027** | Not announced; may open in March | Student teams solving a UN goal | Likely four people; may require Google technology |

Sources: <https://undergraduateawards.com/how-to-submit/>, <https://chi2027.acm.org/authors/student-research-competition/>,
<https://www.itu.int/net4/wsis/stocktaking/Prizes/2027>, <https://ifdesign.com/en/if-design-student-award>,
<https://www.jamesdysonaward.org/how-to-enter/>.

Not suitable: Imagine Cup 2027 (needs a registered company) and WSA Young Innovators (2026 call closed; needs a launched
product with proven impact).
Optional practice in India: PICT InC "Concepts", Mexhibit (19 February) and GYTI.

**One message for every entry:** an assistant for patients that refuses to guess, shows its source, and says when it cannot help.

| By | Ready |
|---|---|
| 20 December | Guide consulted; team settles the four-person limit; consent route for interviews agreed |
| 10 January | Interviews done with consent; one comparison measured: explanations with and without the source check |
| 21 January | CHI abstract, only if the evidence is real and travel is possible |
| 3 February | iF entry: patient story, screens and short explanation |
| 12 March | WSIS entry, only if the impact claim is honest |
| May | Report written to the Global Undergraduate Awards format, up to 12,000 words, anonymised |
| June to July | Global Undergraduate Awards entry; Dyson if eligible |

**Rules:** never claim users, savings or accuracy that were not measured. Credit all five team members, whatever an entry
form allows. Ask the guide whether interviews need college approval before starting. Fees and travel are the team's decision.

### CHI 2027 student research entry

Added 2026-12-13: the maintainer confirmed that one team member could travel to Pittsburgh in May. Entry is planned; the
final go or no-go is 15 January.

**Proposed question:** when an assistant explains an insurance rejection letter, does showing the source line, and saying
"I can't tell", help people notice a wrong explanation?

**Proposed study:** volunteers read invented rejection letters with two kinds of explanation: plain, and with the source
line and stated uncertainty. Some explanations contain a planted mistake. Measure how often people notice it, whether they
know the right next step, how long they take and how sure they feel. Everyone sees both kinds, in varied order. Volunteers
are told beforehand that some explanations may be wrong, and are shown the mistakes afterwards.
Use printed or static screens, not the live app. No real letters and no health details are collected.

| By | Step |
|---|---|
| 16 December | Ask the guide about the idea and which college approval is needed |
| 20 December | One-page study plan, consent form and questions drafted |
| 27 December | Eight invented letters and both kinds of explanation ready; tried on two people |
| 2 January | Approval received. Without it, no volunteers take part |
| 3 to 11 January | Study with 12 to 20 adults; analysis method fixed before the first one |
| 14 January | Results and figures, including anything that did not work |
| 15 January | **Go or no-go** |
| 19 January | Five-page abstract and poster finished; guide has commented |
| 20 January | Submit a day early |
| 18 February | Decision from CHI; visa and travel steps start at once if accepted |

**If approval is late:** enter only with a technical result (planted errors caught with and without the source check), say
plainly that no people were tested, and expect a weaker entry. If that is not ready either, skip CHI and use the study for
the Global Undergraduate Awards.

**Rules from the CHI page:** undergraduate-only author team; the guide cannot be an author; one presenter, who needs ACM
student membership and conference registration; attendance expected; travel not funded by this track (the Gary Marsden
Travel Award is a separate application). Ask ACM how entering affects other ACM student competitions in the same year.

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
