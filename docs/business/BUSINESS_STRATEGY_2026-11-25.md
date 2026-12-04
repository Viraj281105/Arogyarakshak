# ArogyaRakshak: business viability and product strategy

**Date:** 2026-11-25. **Status:** analysis and recommendations. Nothing about payments is
implemented, and none is planned for launch.

## How to read this

| Tag | Meaning |
|---|---|
| **[E]** | Evidence from outside the project, with a source number from section 14 |
| **[C]** | Fact about this codebase, measured or read in it |
| **[A]** | Assumption. Not tested |
| **[H]** | Hypothesis, with a way to test it |
| **[R]** | Recommendation (judgement) |

**Limits of the research.** It is desk research only: no user interview, survey, usage data,
pricing test or legal opinion. Except for the CGHS notification (held in the repository), external
sources were read as search-result summaries, not opened and checked page by page. Several are
trade press, vendor pages or self-selected surveys. Verify any figure before quoting it outside the
team. No market-size, conversion or revenue estimate is made, because none could be supported.

## 1. Verdict

1. **As a standalone consumer business in its current form: not viable.** **[R]** The need behind one
   of the five modules (disputing an insurance claim) is real and has a paying market. The rest are
   either answered free by government services, rarely needed, or not reliable enough yet.
2. **The product is not safe to put in front of real users yet.** **[C]** When this analysis was first
   written its denial rules called every denial in four categories contestable; they now state a ground in only
   two situations and otherwise ask for facts (ADR-033), with no practitioner review. When this analysis was first written the hospital-rate and
   medicine-price tables were also out of date; they were replaced the same day with dated, cited values
   (ADR-032) that cover only a small set of items and have had no independent check.
3. **As an engineering project it is strong** (auditable rules, evidence trails, zero document
   retention, measured evaluation, tests). **[C]** Engineering quality is not evidence of demand.
4. **There is a narrow thing worth testing:** helping a person with a rejected or part-paid health
   insurance claim prepare a correct, complete, on-time challenge. Whether people would use this
   over free routes, an agent or a general AI assistant is unknown. **[H]**
5. **Nothing found shows a durable competitive advantage.** **[R]**

## 2. The problem, in evidence

| Observation | Tag | Source |
|---|---|---|
| Out-of-pocket spending was 43.4% of total health expenditure in 2022-23, down from 64.2% in 2013-14 | [E] | 1 |
| Insurers report 3.26 crore health claims settled and ₹94,248 crore paid in 2024-25. The annual report puts settlement near 87%, repudiation near 8% and pending near 5% of claims (check whether the shares are health-only before quoting) | [E] | 2, 3 |
| About 58 crore lives had health cover in 2024-25: about 27.5 crore group, 24.5 crore government schemes, 6.0 crore individual | [E] | 4 |
| Bima Bharosa received 2,57,790 grievances in 2024-25, 1,37,361 of them general and health; about 69% of general-insurer grievances concerned claims | [E] | 2, 3 |
| Insurance Ombudsmen received 31,490 health complaints in 2023-24; of about 29,000 disposed, about 6,200 ended in an award for the complainant and about 10,100 in a recommendation | [E] | 5 |
| An online panel survey (January 2025) reported more than half of recent claimants had a claim rejected or part-paid. Self-selected sample; not a population rate | [E], weak | 6 |
| The Supreme Court has been hearing a case on standard private-hospital rates; no order applying CGHS rates to private patients was confirmed | [E], weak | 7 |

**Reading.** **[R]** Claim friction is large in absolute numbers and shows up in official grievance
data. Hospital overcharging is widely discussed, but a private patient has weak leverage: CGHS rates
are set for CGHS: the October 2025 notification applies them to empanelled hospitals and to
beneficiaries' reimbursement claims. It gives other private patients no price cap. **[C]**

## 3. Who needs it, and when

| Person | Trigger | How badly | Can this product help today? |
|---|---|---|---|
| Individual-policy holder (or their child managing the claim) with a rejected or reduced claim | Insurer letter; money already spent | High, with a deadline | Partly: drafts, deadlines, documents. Legal reading unreliable **[C]** |
| Group-insured employee in the same position | Same | High, but often has an HR or broker claim desk **[A]** | Little more than they already get |
| Family at a hospital billing desk | Large bill at discharge | High, minutes to hours | Weakly: few reference rates, no legal cap to point to **[C]** |
| Low-income family before admission | "Is this covered free?" | High | Official PM-JAY and state channels answer this directly **[E]** 8 |
| Chronic-medication buyer | Monthly refill | Mild, recurring | Government apps do it with far more data **[E]** 9, 10 |
| Claim consultant, insurance agent, patient-support NGO | Many clients with the above | Moderate, repeated | Possibly, as a preparation aid **[H]** |

The people with the strongest need are in a stressful, one-off episode and have never heard of the
product. The people who would use it repeatedly are intermediaries. **[R]**

## 4. Usage pattern and frequency

No usage data exists. **[C]** The following is reasoning, not measurement. **[A]**

| Module | Natural frequency for one household | Pattern |
|---|---|---|
| BimaNyay (denial) | Rare: only after a disputed claim | Episodic emergency; one case followed for weeks |
| BillNyay (bill) | Rare: around a hospitalisation | One-time per admission |
| DaaviSetu (pre-authorisation) | Rare, and usually done by the hospital's insurance desk | Almost never a patient task |
| SchemeSetu (eligibility) | Once or twice in years | One-time lookup |
| DawaCheck (prices) | Could be monthly | Only recurring module, and the most substituted |
| Action tracker and timeline | During an open dispute | The one reason to come back within a case |

**This is an occasional emergency product, not a habit.** **[R]** Do not design for daily or monthly
retention. Measure whether a case reaches a sent letter and a recorded outcome.

## 5. Module assessment

Ratings are judgement **[R]** based on the facts in the last column.

| Module | Demand | Willingness to pay | Differentiation | Readiness | Decision | Basis |
|---|---|---|---|---|---|---|
| **BimaNyay** | Strong | Demonstrated for claim recovery (success-fee firms exist, **[E]** 11, 12) | Weak to moderate | Not ready: only two grounds, no practitioner review (ADR-033) | **Invest** | **[C]** two grounds, templates, no outcome data |
| **Kadi + action tracker** | Not a user need by itself | None | Shared plumbing, consent, evidence trail | Works; OCR accuracy on real documents unmeasured | **Keep as infrastructure** | **[C]** |
| **BillNyay** | Real concern | Unknown; a competitor launched free (**[E]** 13) | Weak | Current but narrow: only exact procedure names compare; rates not binding on private bills | **Fix data or freeze** | **[C]** benchmark mapping 0.885, anomaly recall 0.87 on synthetic bills |
| **DawaCheck** | Real, mild | Very unlikely | None found | Current but tiny: 11 formulations (April 2026 ceilings) | **Freeze**; link to official apps | **[E]** 9, 10, 14 |
| **DaaviSetu** | Hospital-side | Possible only for hospitals, which creates a conflict | Weak: no insurer templates | Works for a generic form | **Freeze** | **[C]** |
| **SchemeSetu** | Real | None | None: PM-JAY always answered "ambiguous"; MJPJAY now turns on residence | Thin | **Cut to a signpost** | **[C]**, **[E]** 8 |
| **Clinical review layer** | None without reviewers | Unclear | Unusual | Needs verified doctors; none engaged | **Freeze** | **[C]** |

**Gimmick or redundancy risks.** **[R]** Five modules look like breadth but dilute accuracy: each
needs its own current data, legal reading and translation. SchemeSetu, DawaCheck and DaaviSetu would
not be missed by a user with a denied claim. Read-aloud, the knowledge graph and multi-agent framing
do not create demand.

## 6. Alternatives a user already has

| Alternative | What it does | Cost | Implication |
|---|---|---|---|
| Insurer grievance officer, then Bima Bharosa **[E]** 15 | The required first steps | Free | The product must make these better, not replace them |
| Insurance Ombudsman **[E]** 12, 16 | Decides disputes up to ₹50 lakh; no lawyer needed | Free | Strong free remedy; many people may not know it |
| Insurance agent or broker; employer claim desk (e.g. Plum, which raised funding to expand claims service) **[E]** 17 | Hands-on help | Usually bundled | Takes much of the group-insured segment **[A]** |
| Claim-recovery firms (Insurance Samadhan reports 20,000+ grievances handled since 2018; others) **[E]** 11, 12, 18 | Human experts on a success fee, published figures roughly 8% to 22% | Paid on success | They have experts, case history and accountability |
| Licensed brokers' claim consultancy **[E]** 19 | Permitted within limits, including no percentage fee | Paid | A regulated route this product is not part of |
| BillOkay **[E]** 13 | Hospital bill audit over WhatsApp, states 74,000+ benchmark rates, human-reviewed letters | Free at launch | Direct competitor to BillNyay with more data and less friction (claims unverified) |
| Pharma Sahi Daam (NPPA), Jan Aushadhi Sugam **[E]** 9, 10 | Official price check; generic and store finder (38 lakh+ downloads reported, 2025) | Free | DawaCheck has no room |
| PM-JAY portals and 14555 **[E]** 8 | Authoritative eligibility | Free | SchemeSetu cannot match it |
| General AI assistants **[E]** 20 | Explain bills and draft appeals; OpenAI reports heavy health-insurance use globally | Free or subscription | The default substitute. The answer must be verified rules, current data, deadlines and a record |
| Bima Sugam **[E]** 21 | Announced insurance platform intended to include claims; live status not confirmed | Unknown | Watch it |

## 7. Competitive advantage, honestly

| Candidate | Real? |
|---|---|
| Shows the rule and row behind every finding | Real and useful, but copyable, and only as good as the data |
| Deletes uploaded documents after processing | Real trust point; also limits learning from cases |
| Hindi and Marathi | Not yet: machine translated and unreviewed |
| Free | Sustains nothing by itself |
| Open code | Helps trust and academic credit; no moat |
| Verified outcome history of appeals | **Does not exist.** It is the only plausible moat, and needs consent, volume and years **[H]** |

**Conclusion:** no current moat. **[R]**

## 8. Barriers

| Barrier | Why it matters | What would reduce it |
|---|---|---|
| Accuracy and liability | A wrong "you can challenge this" costs money, time and trust | Expert-reviewed rules; show "cannot assess"; named accountability |
| Trust in uploading medical documents | Unknown app, sensitive data | Plain retention statement, institutional partner, security review |
| Discovery | Need appears suddenly; no habit, no brand | Search content for the exact question; partners at the point of need |
| Mandatory sign-in before any value | Adds friction at a stressful moment **[A]** | Keep it (a security decision), but show what will happen before sign-up |
| Language and literacy | Unreviewed translations | Native review before any non-English outreach |
| No app-store build, no public hosting | Cannot be used by the public | Out of scope until accuracy and review gates pass |
| Law | Possible insurance-intermediation, legal-practice and data-protection duties; DPDP main obligations arrive about May 2027 **[E]** 22 | Written legal advice before a pilot with real documents |
| Data upkeep | The CGHS (October 2025) and NPPA (April 2026) revisions both went unnoticed until this audit **[C]** | Dated data with source, an owner and an expiry check |

## 9. Discovery, recommendation, retention, conversion

**Discovery** **[H]**, in order of likely fit: (1) search at the moment of the problem ("health claim
rejected what to do", in English, Hindi and Marathi); (2) an agent, consultant or helpline who uses
the tool with the person; (3) patient and consumer organisations; (4) friends who recently went
through a dispute. Paid acquisition for a rare event is unlikely to pay back, particularly with no
revenue. **[A]**

**Recommendation happens** only if the person ends with something concretely better: a clear answer,
a letter that was accepted, a deadline they did not miss. **[A]**

**Expectations.** No reliable figure for acquisition, retention or conversion in this niche was
found, so none is given. Expect low repeat use by design. Conversion to payment at launch is zero
because nothing is sold.

## 10. Positioning

| Option | Judgement **[R]** |
|---|---|
| General consumer health app | No: episodic need, high trust bar, crowded |
| "Healthcare assistance platform" | No: says nothing |
| Patient-protection platform | Right values, too broad to deliver or test |
| B2B for hospitals or insurers | No for now: conflicts with the patient's side |
| **Claim-dispute preparation tool, used directly or with a helper** | **Yes, as the thing to test** |

**Positioning statement (proposed):** "For a person whose health insurance claim was rejected or
reduced: see what the insurer's letter says, what published rules may apply, which documents are
missing, and what to send by when. You decide and you send it."

Never say: money back, approval odds, "illegal", "guaranteed".

**Initial audience** **[R]**: individual health-policy holders in Maharashtra with a written
rejection or deduction, reached through two or three helpers (an agent or consultant and a consumer
or patient organisation). Individual policyholders are the smaller group (about 6 crore lives
**[E]** 4) but the likelier to lack a claim desk **[H]**.

**Entry use case** **[R]**: photograph or upload the rejection letter, confirm the extracted facts,
get a checklist, a grievance-officer letter and a dated escalation plan.

## 11. Priorities

| Order | Work | Why |
|---|---|---|
| P0 | Have an insurance-law practitioner review the denial rules and extend them (the automatic "contestable" verdict is gone, ADR-033) | The core use case now rarely says anything definite |
| Done | CGHS rows and NPPA ceilings replaced with dated, cited values (ADR-032) | Needs an owner and a yearly update, and an independent check |
| P0 | Measure extraction on real, consented rejection letters | Everything depends on reading the letter |
| P1 | Native review of Hindi and Marathi; independent security review; legal opinion | Gates for any real user |
| P1 | Narrow navigation and public pages to the claim journey; keep other modules secondary | Focus |
| P2 | Bill check, only if rate data is complete and maintained | Competitive and legally weak |
| Stop | New modules, hospital maps, store locators, outcome prediction, monetisation build | No evidence they matter |

## 12. Go-to-market: gates, not forecasts

Thresholds are proposed decision rules **[R]**, not predictions.

| Stage | Do | Pass to the next stage if | Stop or change if |
|---|---|---|---|
| 0. Learn (no code) | 10 to 15 interviews: people with a recent denial, agents, a consumer organisation | Most describe not knowing grounds, documents or deadlines | They already get this free and are satisfied |
| 1. Concierge | 30 real denial cases, handled by the team with the tool, every output checked by an expert | Expert agrees with the grounds in at least 80%; at least half of users send something | Agreement stays low, or people want a human to do it all |
| 2. Partner pilot | 2 or 3 helpers use it for their own clients under written consent terms | Helpers keep using it for 8 weeks and say it saves time | Unused after onboarding |
| 3. Open access | Search content in three languages; public hosting after security and legal review | Users find it unaided and finish a case; no serious accuracy incident | Traffic without completed cases |

Record per case, with consent and no health content in analytics: reached a sent letter, expert
agreement, deadline met, outcome as reported by the user. Self-reported outcomes do not prove the
tool caused them.

## 13. Future money (not at launch)

Keep the individual journey free. The rules in [BUSINESS_MODEL](../BUSINESS_MODEL.md) stand: no data
sale, no advertising, no insurer, hospital or pharmacy payment that could change a finding, no fee
tied to a result.

| Model | Plausibility **[R]** | Precondition |
|---|---|---|
| Grants, CSR or academic funding | Most realistic first source **[H]** | A pilot with honest results |
| Seat or organisation licence for helpers (consultants, brokers, NGOs, employers) | The best commercial hypothesis **[H]** | Stage 2 passes; legal and data terms |
| Optional paid expert review through a licensed partner, flat fee | Possible | Legal opinion on permitted structures **[E]** 19 |
| Success fee | **No** | Conflicts with the project's own rules and, for brokers, percentage fees are barred **[E]** 19 |
| Consumer subscription | **No** | An episodic need does not support one |

**What would change this verdict:** evidence from Stage 1 that the tool materially improves what
people send; a partner willing to rely on it; or an outcome record nobody else has.

## 14. Sources

Accessed 2026-11-25.

1. [PIB: National Health Accounts 2022-23](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2265816&lang=1&reg=3)
2. [IRDAI Annual Report 2024-25 (copy hosted by the Life Insurance Council)](https://lifeinscouncil.org/component/IRDAI%20Annual%20Report%202024-25.pdf)
3. [Insurance Business: unpaid health claims](https://www.insurancebusinessmag.com/asia/news/life-insurance/irdai-cannot-explain-why-health-insurance-claims-go-unpaid-583814.aspx)
4. [ORF: health insurance and transparency](https://www.orfonline.org/expert-speak/india-s-health-insurance-boom-and-the-transparency-deficit) and [Outlook India: coverage mix](https://www.outlookindia.com/xhub/featured-insights/employer-led-insurance-becomes-indias-main-coverage-engine-irdai-annual-report)
5. [Cafemutual: Ombudsman health complaints](https://cafemutual.com/news/insurance/34181-55-of-health-insurance-complaints-are-resolved-in-favour-of-policyholders) and [Business Standard, FY24](https://www.business-standard.com/finance/personal-finance/star-health-care-niva-bupa-record-most-policyholder-complaints-in-fy24-125090100487_1.html)
6. [Business Today: LocalCircles survey](https://www.businesstoday.in/personal-finance/insurance/story/insurance-claims-over-50-health-cover-claims-faced-rejection-or-partial-approval-says-survey-459394-2025-01-02)
7. [The South First: standard hospital rates](https://thesouthfirst.com/health/why-private-hospitals-ima-oppose-standarised-healthcare-rates/) and [BillOkay guide to CGHS rates](https://billokay.com/guides/cghs-rates-explained/)
8. [PM-JAY coverage report](https://organiser.org/2026/09/25/382568/bharat/ayushman-bharat-completes-eight-years-with-48-5-crore-cards-distribution-and-13-25-crore-hospital-admissions/); official channels: pmjay.gov.in, beneficiary.nha.gov.in
9. [Policy Edge: Pharma Sahi Daam](https://www.policyedge.in/p/nppa-integrates-medicine-price-check-and-complaint-portals-into-a-single-platform)
10. [Organiser: Jan Aushadhi, including app downloads](https://organiser.org/2025/11/24/327164/bharat/generic-medicine-revolution-in-india-how-jan-aushadhi-push-triggered-a-177-fold-surge-in-sales-in-11-years/)
11. [Insurance Samadhan](https://www.insurancesamadhan.com/) (vendor page)
12. [Insurance Resolve](https://insuranceresolve.com/) (vendor page)
13. [BillOkay](https://billokay.com/) (vendor page)
14. [NPPA price list as on 1 April 2026, Kerala Drugs Control copy](https://dc.kerala.gov.in/wp-content/uploads/2026/04/NPPA-01_04_2026.pdf) (too large to open here; values seen in search summaries)
15. [Policyholder.gov.in complaint channels](https://policyholder.gov.in/complaint-channels)
16. [SJA In Law: remedies for rejected claims](https://sjainlaw.in/our-insights/health-insurance-claim-rejection-remedies-india/)
17. [Fintech Global: Plum Series B](https://fintech.global/2026/03/26/plum-raises-series-b-to-scale-claims-experience-in-india/)
18. [IT Brief India: Insurance Samadhan](https://itbrief.in/story/insurance-samadhan-tackles-india-s-claims-grievance-crunch)
19. [IRDAI document on broker claim consultancy](https://irdai.gov.in/document-detail?documentId=369232) and [a broker's description](https://www.riainsurance.com/claims-consultancy/) (confirm the current regulation)
20. [Analytics India Magazine: OpenAI health report](https://analyticsindiamag.com/ai-news-updates/40-million-people-use-chatgpt-daily-for-advice-on-health-openai-report-reveals/) and [Axios](https://axios.com/2026/01/05/chatgpt-openai-health-insurance-aca)
21. [NewKerala: Bima Sugam timeline](https://www.newkerala.com/news/a/bima-sugam-set-september-launch-consultation-paper-distribution-729.htm)
22. [YourStory: DPDP Rules 2025](https://yourstory.com/2025/11/digital-personal-data-protection-dpdp-rules-2025-rollout-over-18-months)

Repository evidence: `data/raw/cghs_rates.pdf` (CGHS Office Memorandum of 3 October 2025, effective
13 October 2025); evaluation harnesses in `apps/api/app/evaluation/`;
`packages/billnyay/billnyay/data/cghs_rates.json`; `packages/dawacheck/dawacheck/reference_data.py`;
`packages/bimanyay/bimanyay/clause_auditor.py`.
