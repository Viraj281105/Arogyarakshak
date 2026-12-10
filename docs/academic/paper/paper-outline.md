# Paper outline — ArogyaRakshak (IEEE conference format)

Status: outline, 2026-12-10. No prose drafted yet. Every number below comes from
`apps/api/app/evaluation/baseline/phase4_baseline.json` or `docs/evaluation/`. All datasets
are synthetic or team-written, and the paper must say so wherever a figure appears.

## Working title

**Refuse Rather Than Guess: Rule-First Auditing of Indian Hospital Bills and Medicine Prices
with a Grounded LLM Drafting Layer**

Shorter alternative: *ArogyaRakshak: Deterministic Benchmarking and Grounded Letter Drafting
for Patient-Side Healthcare Billing Disputes in India*

## Target

An IEEE conference paper: 6 pages, two-column IEEEtran (`\documentclass[conference]{IEEEtran}`).
Candidate venues include IEEE INDICON, IEEE CONECCT and IEEE ICHI. Check each venue's current
call for papers (dates, page limit, scope) before choosing; none has been checked yet.

## The claim (one paragraph to defend)

Patient-side tools that compare a bill with a reference price give wrong answers when they
compare amounts with different bases: a strip with a tablet, or a stay with a day. Generative
models make this worse by writing fluent letters around numbers they did not check.
ArogyaRakshak puts the deterministic work first. It benchmarks bill lines against CGHS rates
(13 October 2025, NABH, Tier I) and medicine prices against NPPA ceilings. It converts an
amount to a per-unit price only from counts the document states, and otherwise refuses with
a stated reason. The language model is used only to draft letters, every draft is checked
against the audit's facts, and the system still works with no model at all. We evaluate each
stage with separate harnesses and a CI regression gate.

## Contributions (keep to what the code and data support)

1. **Price-basis resolution before comparison** (`dawacheck/price_basis.py`, ADR-012). It
   converts only from stated counts and otherwise returns CANNOT_COMPARE with a reason code.
   Evidence: DawaCheck ceiling accuracy 1.00 and mapping F1 0.943 (52 rows). Mutation testing
   killed 381 of 395 mutants; the 14 survivors are equivalent.
2. **A rule-first pipeline with an optional LLM.** The CGHS and NPPA audits and the scheme
   eligibility checks are rule-based. The five-agent letter chain (Auditor → Clinician →
   Regulatory → Barrister → Judge) adds drafting, and an offline path produces a
   deterministic letter when no model is available.
3. **Grounding check on generated letters.** Detector precision 1.00 and recall 0.882 on 18
   labelled letters with injected errors. Across 225 template-path drafts, 0 of 891 claims
   were ungrounded. There is no hallucination figure for live LLM output, and the paper must
   say so.
4. **Privacy by construction.** Uploaded documents are processed in memory and never stored,
   and record numbers and document text are masked before any model call (ADR on redaction).
5. **An evaluation suite plus a regression gate** covering eight harnesses, with
   reproducible commands.

Do **not** claim: real-patient accuracy, clinical validity, FAISS/pgvector retrieval,
IndicXlit or IndicSBERT in production, or any user study. None of these exist yet.

## Section plan (about 6 pages)

| § | Section | Length | Content |
|---|---|---|---|
| I | Introduction | 0.75 p | Out-of-pocket spending and billing disputes in India (cite official sources: NHA / National Health Accounts estimates). The patient's information gap. The basis-mismatch failure, with one worked example: a ₹33 strip of 15 tablets compared with a ₹2.30 per-tablet ceiling reads as "1,335% overcharged". Contributions list. |
| II | Related work | 1 p | Four short paragraphs, one per cluster (A–D below). Each ends with the gap ArogyaRakshak fills. |
| III | System design | 1.25 p | Architecture figure (Kadi shared context → BillNyay, DawaCheck, BimaNyay, SchemeSetu, DaaviSetu). The data path from OCR to entities to rules to the letter. The privacy boundary. |
| IV | Method | 1 p | (a) CGHS line benchmarking and rate basis. (b) Price-basis resolution: rules and refusal codes, given as an algorithm box. (c) The agent chain and the Judge scorecard. (d) Grounding check: claim extraction and matching against audit facts. |
| V | Evaluation | 1.25 p | Table of all harnesses (below), the setup, and reproduction commands. A mutation-testing paragraph. Latency (docs/evaluation/latency.md). |
| VI | Limitations and ethics | 0.5 p | Synthetic data; no clinician, lawyer or translation review yet; CGHS is a reference rate, not a legal cap; OCR WER 0.381 on Devanagari; machine-translated Hindi/Marathi; not medical or legal advice. |
| VII | Conclusion and future work | 0.25 p | Human validation (Phase 4 packs), a pilot, and the entity-resolution ablation on real data. |

### Table for §V (measured values; n is the dataset size)

| Harness | Metric | Value | n |
|---|---|---|---|
| Benchmark mapping (BMA) | accuracy / mapping F1 | 0.923 / 0.889 | 78 rows |
| Procedure extraction (PEA) | F1, all items | 1.000 | 28 bills |
| Billing anomaly | line F1 / bill F1 | 0.952 / 0.947 | 70 lines, 39 bills |
| Claim-rejection mapping (CRMA) | CRMA / wrongful-denial F1 | 0.48 / 0.381 | 25 scenarios |
| OCR (utility only) | CER / WER | 0.090 / 0.381 | 15 rows |
| DawaCheck | accuracy / ceiling accuracy | 0.942 / 1.000 | 52 rows |
| Appeal completeness | mean score (justification 0.107) | 0.551 | 75 letters |
| Grounding detector | precision / recall | 1.000 / 0.882 | 18 letters |
| Retrieval | MRR / abstention | 0.607 / 0.952 | 63 queries |
| Context reuse | modelled DPR | 0.842 | 5 scenarios, 22 reads |

Report the weak results (CRMA, appeal justification, OCR WER) as weaknesses. Hiding them is
what reviewers punish.

## Related work: real IEEE papers found (2026-12-10)

Found through IEEE Xplore search results. **Before citing, open each link and copy the
authors, venue, year and DOI from Xplore. Do not cite from this list as it stands.** Read
at least the abstract of each, and the full paper for any you discuss in detail.

**A. Healthcare billing fraud and claim anomaly detection** (what they do: insurer-side
fraud models on claim datasets; the gap: no patient-side, price-basis-aware comparison
against public reference rates)
- A Sequence Mining-Based Novel Architecture for Detecting Fraudulent Transactions in Healthcare Systems — https://ieeexplore.ieee.org/abstract/document/9764751/
- An Anomaly Detection Method for Medicare Fraud Detection — https://ieeexplore.ieee.org/abstract/document/8023435/
- Identifying frauds and anomalies in Medicare-B dataset — https://ieeexplore.ieee.org/document/8037652/
- A Framework for Fraud Detection in Government Supported National Healthcare Programs — https://ieeexplore.ieee.org/document/9042126/
- Enhancing Medicare Fraud Detection Through Machine Learning: Addressing Class Imbalance With SMOTE-ENN — https://ieeexplore.ieee.org/document/10494514/
- Detecting Anomalies in Medical Claims with Clustering Algorithm — https://ieeexplore.ieee.org/document/10673480/

**B. Claim denial prediction and claim automation** (the gap: these predict or process
claims for payers; none drafts a patient's appeal and checks its facts)
- Assessment of healthcare claims rejection risk using machine learning — https://ieeexplore.ieee.org/document/8210758/
- Predicting Medical Claim Denial Using Logistic Regression and Decision Tree Algorithm — https://ieeexplore.ieee.org/iel8/11063693/11063663/11064794.pdf
- Explainable AI (XAI) on Health Insurance Claim Prediction — https://ieeexplore.ieee.org/document/11053049/
- Automation of Medical Insurance Post-Claims using OCR and RAG Models — https://ieeexplore.ieee.org/abstract/document/11126787/ (the closest to ours; read it in full)

**C. Prescription and medical-document OCR** (the gap: handwriting accuracy, little
Devanagari work, and extraction stops before price checking)
- Automated Information Extraction From Medical Prescriptions — https://ieeexplore.ieee.org/document/11298003/
- Intelligent Prescription Digitization: Leveraging Multi-Engine OCR and Deep Contextual NLP for Reliable Medical Data Structuring — https://ieeexplore.ieee.org/abstract/document/11302457/
- Leveraging Deep Learning With Multi-Head Attention for Accurate Extraction of Medicine From Handwritten Prescriptions — https://ieeexplore.ieee.org/document/10894218/
- Medical Text Extraction and Classification from Prescription Images — https://ieeexplore.ieee.org/document/10055123/

**D. LLM hallucination, grounding and multi-agent design** (the gap: grounding is evaluated
on QA, not on dispute letters checked against a rule audit)
- A Multi-Stage Hallucination Reduction Framework for Large Language Models using Retrieval-Augmented Generation and NLI-based Verification — https://ieeexplore.ieee.org/abstract/document/11485254
- Mitigating Bias and Hallucinations in LLMs Through Prompt Engineering and Knowledge-Grounded Approaches in Healthcare Domain — https://ieeexplore.ieee.org/document/11453821
- StagRAG: Explaining Where RAG Systems Go Wrong in Medical Reasoning — https://ieeexplore.ieee.org/document/11402407/
- TRACE-Med: Policy-based Abstention to Mitigate Hallucinations in LLM-Generated Clinical Case Analysis (IEEE ICHI 2026) — https://www.computer.org/csdl/proceedings-article/ichi/2026/642600b498/2iTi21yNyuY
- From LLM Reasoning to Autonomous AI Agents: A Comprehensive Review — https://ieeexplore.ieee.org/document/11540994/

**E. Privacy: de-identification of clinical text** (for §III's privacy boundary)
- Improving Clinical Note De-identification via Post-NER Verification and Candidate Expansion — https://ieeexplore.ieee.org/document/11668004/
- Redaction of Protected Health Information in EHRs using CRFs and Bi-directional LSTMs — https://ieeexplore.ieee.org/abstract/document/8748713/

**Non-IEEE but directly relevant** (citable as preprints; label them so):
- Grahak-Nyay: consumer grievance redressal in India with LLMs — https://arxiv.org/pdf/2507.04854
- LLMs for appealing denied radiotherapy claims (medRxiv) — https://www.medrxiv.org/content/10.1101/2024.04.30.24306634.full.pdf
- AI-generated prior authorization letters — https://arxiv.org/pdf/2603.29366
- PragyaDoc: multilingual medical document understanding in low-resource settings — https://arxiv.org/pdf/2608.07478
- Agentic AI for claim denial analysis, policy-grounded — https://arxiv.org/pdf/2611.09423

**Already in the repository** (`docs/academic/research-and-literature/papers/`, 13 PDFs):
check which are IEEE and fold them into the clusters above.

**Primary sources to cite** (official, not papers): the CGHS rate list of 13 October 2025,
NPPA ceiling notifications and DPCO 2013, the IRDAI health insurance regulations and
Ombudsman rules, the DPDP Act 2023, and the PM-JAY / MJPJAY eligibility criteria.

## Writing rules (so the paper passes a plagiarism check honestly)

- Write every sentence in our own words from our own system and results. Related work
  summarises each paper in one or two sentences of our own, with a citation.
- Quote sparingly, in quotation marks, with a citation, and only when the exact wording
  matters.
- Do not copy a paragraph from a paper and reword it to get past a checker. Even reworded,
  that is plagiarism, and the checker is not the only reader.
- Figures and tables are ours (from the repository); do not reuse a figure from another paper.
- Run the college's plagiarism check on our draft before submitting. Similarity should come
  only from citations, standard terms and the IEEE template.
- Reuse of our own report text (`docs/academic/exam/ArogyaRakshak_C2_Project_Report_Final`)
  is fine, but some venues ask authors to disclose overlap with a thesis or report.

## Next steps

1. Open each IEEE link, record the full citation in a BibTeX file (`docs/academic/paper/refs.bib`),
   and drop any paper that turns out off-topic.
2. Read in full the five closest papers: B4, C2, D1, TRACE-Med and Grahak-Nyay.
3. Choose the venue and check its call for papers.
4. Draft §III–§V first (our own material), then §II, then §I, and the abstract last.
5. Get the guide to review the claims list before drafting.
