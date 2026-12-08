// Speaker notes, one entry per slide, in slide order. The deck is the Stage-I (analysis and design) presentation.
const EXTRA = "Supporting slide: keep it short, or skip it if time is tight.";
const note = (presenter, ...lines) => [`Presenter: ${presenter}`, "", ...lines].join("\n");
const RAJ = "Raj Janvekar", VIRAJ = "Viraj Jadhao", SANJALI = "Sanjali Paygude", ANURAG = "Anurag Pawar", ARYA = "Arya Chandak";

module.exports = [
  // 1 Title
  note(RAJ, "Good morning. We are Group C2. ArogyaRakshak is designed to help a patient or family check hospital bills, medicine prices, insurance denials and scheme eligibility from their own documents.",
    "Introduce the guide and each member. Each member presents one continuous block of slides."),
  // 2 Contents
  note(RAJ, "The contents follow the college format. Do not read the list; say that we go from the problem to design, algorithms, diagrams, data, expected results and conclusion."),
  // 3 Introduction
  note(RAJ, "During one episode of care a family meets five questions, one at each step, and one module is proposed for each.",
    "The need: about 43.4% of India's health expenditure was paid out of pocket (National Health Accounts 2022-23). The rules that protect the patient are public but scattered, mostly in legal English.",
    "All five modules share one layer, Kadi, Hindi for 'link', and share context only with the user's consent.",
    "", "Q: What is new compared with existing apps?", "A: One patient case links bill audit, medicine price, pre-authorisation, denial check and scheme check, and abstains when evidence is missing."),
  // 4 Why needed
  note(RAJ, "The patient will upload their own document and get an explained check and a next step.", EXTRA),
  // 5 Literature 1
  note(RAJ, "Eleven works over two slides. The common gap: they serve hospitals or insurers, study one document type, and are mostly in English. Dwell on rows 1, 2, 5 and 7.",
    "Row 1 is our base paper. Its record is not yet confirmed on IEEE Xplore, so do not quote results from it.",
    "", "Q: How is your approach different from fraud detection?", "A: Fraud detection works on large institutional claim datasets. We work on one patient's own document with rules and reference tables."),
  // 6 Literature 2
  note(RAJ, "Rows 10 and 11 are components for matching names across scripts: IndicSBERT is proposed as an optional signal; transliteration is later scope."),
  // 7 Existing systems
  note(RAJ, "Read across the last row: it is what we propose to cover, on a small subset of the reference data.",
    "From public descriptions surveyed on 4 November 2026. A half disc means partial.",
    "", "Q: Will your system be better than these portals?", "A: Not in coverage or authority. It is broader across steps and will read the user's document."),
  // 8 Objectives
  note(RAJ, "Read the objectives briefly. Each can be checked by a planned test.",
    "Then the boundary: no diagnosis, no legal filing, no link to insurers, no record vault, no final eligibility or claim decision.",
    "We will never say a hospital or insurer broke the law. We show a difference and its source.",
    "", "Q: Why not simply ask a chatbot?", "A: It can invent rates or rules. Our checks are deterministic on dated sources; the language model is optional."),
  // 9 Problem statement
  note(RAJ, "Say the first sentence of the statement, then the rule at the end: every finding states its source, and there is no finding without evidence.",
    "Why one platform and not five tools: the same documents and entities are needed by all five checks.", "Hand over to Viraj Jadhao."),
  // 10 Architecture
  note(VIRAJ, "Two clients call one FastAPI service. Routes are thin, shared use cases live in services, domain rules in independent packages, and Kadi is the shared layer.",
    "", "Q: Why a single process?", "A: Background jobs and progress streaming are held in the process.",
    "Q: Do you use a vector database?", "A: No. The design needs no vector column or similarity search."),
  // 11 Deployment
  note(VIRAJ, "Three containers run with Docker Compose. Dashed boxes are optional outside services, used only when a key is configured.",
    "The design requires identifiers to be masked before any text is sent to the model provider."),
  // 12 Math 1
  note(VIRAJ, "The system is a set of inputs, outputs, functions and constraints; the equations are on the next slide.",
    "", "Q: Is this P or NP?", "A: All operations are polynomial."),
  // 13 Math 2
  note(VIRAJ, "Worked example 1: lexical 0.8 and phonetic 1.0 give c = 1 - (1 - 0.72)(1 - 0.7) = 0.916.",
    "Worked example 2: Rs 33 for 15 tablets is Rs 2.20 each against round(1.05 x 2.05, 2) = Rs 2.15, so it would be flagged."),
  // 14 Features
  note(VIRAJ, "Left is the scope of this project; right is later scope. We train no model: pre-trained OCR, an optional language model and optional sentence embeddings.",
    "", "Q: Where is the AI?", "A: Pre-trained OCR (EasyOCR), an optional large language model for reading and drafting, optional IndicSBERT."),
  // 15 Ingestion
  note(VIRAJ, "Follow one upload. The route validates and returns 202; the rest runs in a background job. The file is processed in memory and never stored.",
    "", "Q: What exactly will be stored?", "A: Extracted entities and amounts, a masked excerpt, warnings and a SHA-256 digest."),
  // 16 Entity resolution
  note(VIRAJ, "A new mention is compared with entities of the same type in the same case. A conflict, such as a different strength, always keeps them apart.",
    "A merge needs c of at least 0.90 and three guards. Otherwise doubtful pairs are put to the user. The semantic score is optional and can only make the system ask.",
    "", "Q: Why not merge on embeddings?", "A: Similar names can be different drugs. A false merge is worse than a missed one."),
  // 17 Bill audit
  note(VIRAJ, "Matching refuses far more readily than it guesses: no fuzzy matching. Per day, visit or session rates are compared only if the bill states a count.",
    "CGHS rates are a reference, not a cap on private hospitals.",
    "", "Q: How is the amount above reference computed?", "A: Charged minus reference over compared lines only, floored at zero.", "Hand over to Sanjali Paygude."),
  // 18 Appeal chain
  note(SANJALI, "Auditor reads denial facts, Clinician writes a rationale, Regulatory returns provisions from a fixed law library, Barrister drafts, Judge scores and may ask for at most two revisions.",
    "Regulatory and Judge are rule based. The user reviews every draft before using it.",
    "", "Q: What is signed?", "A: The PDF has a SHA-256 digest and an HMAC. It is not a digital signature certificate."),
  // 19 Other modules
  note(SANJALI, "One line per module: what it checks, what it gives, and when it stops or asks.",
    "BimaNyay states only two grounds. PM-JAY depends on listing, occupation or age, which are not collected, so it is reported as verification needed."),
  // 20 Use case
  note(SANJALI, "The main actor is a signed-in patient or caregiver. A reviewer confirms clinical facts, transcribes unreadable text and approves safety rules.",
    "Groq and Gmail are secondary and optional.", "", "Q: Can a guest use it?", "A: No. Sign-in is mandatory for patient features."),
  // 21 Sequence
  note(SANJALI, "The upload returns 202 at once; the background job does the work and the client follows progress. The file exists only in memory.",
    "", "Q: Why asynchronous?", "A: OCR can be slow on a CPU; the interface must stay responsive.", "Hand over to Anurag Pawar."),
  // 24 Class diagram
  note(ANURAG, "A user owns cases; a case links to entities through a link table, so one entity can be reused. Module records carry the case id.",
    "No class holds an uploaded file: only a digest and extension.", EXTRA),
  // 26 System spec
  note(ANURAG, "The proposed environment. It runs offline except the optional language model and e-mail. Hardware figures are estimates.",
    "", "Q: Is a GPU needed?", "A: No."),
  // 27 Reference data
  note(ANURAG, "State the numbers: 332-page CGHS schedule, 48 benchmark rows taken from it, 11 medicine formulations.",
    "", "Q: Why only 48 rows?", "A: Each row is checked against the source page; coverage will grow in later work."),
  // 28 Public document sets
  note(ANURAG, "These are for reading text from images and Indian-language documents. The prescriptions are computer-rendered, not real ones."),
  // Evaluation sets
  note(ANURAG, "All are synthetic and written by the team, with one labelled record per line.",
    "", "Q: Why synthetic data?", "A: Real bills hold personal health information and need consent."),
  // 29 Expected outputs
  note(ANURAG, "One line per module, then each module on its own slide."),
  // Kadi
  note(ANURAG, "Kadi is the shared layer: read once, link the facts, discard the file."),
  // BillNyay
  note(ANURAG, "The screen shows the billed total, the reference for compared lines and the difference. 'Above reference' is not a finding of overcharging."),
  // DaaviSetu
  note(ANURAG, "The checklist shows what is found and what is missing. It does not predict approval.", "Hand over to Arya Chandak."),
  // BimaNyay
  note(ARYA, "Three possible outcomes and no score. Only two grounds are proposed, both from the IRDAI Master Circular."),
  // SchemeSetu
  note(ARYA, "PM-JAY depends on facts that are not collected, so it is reported as verification needed."),
  // DawaCheck
  note(ARYA, "Example on screen: Rs 33 for a strip of 15 is Rs 2.20 per tablet against Rs 2.15 with GST."),
  // Common screens
  note(ARYA, "Landing page, case list, Claim Pack download and Marathi interface. Hindi and Marathi text will need native-speaker review.", EXTRA),
  // Planned tests
  note(ARYA, "Testing is planned in layers: unit, API integration, property and fault-injection, client and browser, static checks, and checks on a running system. Pick two or three cases from the table."),
  // 31 Planned evaluation
  note(ARYA, "These are targets, not results. A result will be reported with the size and origin of its data set. A false merge or false finding counts as worse than a refusal."),
  // 36 Advantages and limitations
  note(ARYA, "State two advantages and two limitations; leave the rest for questions.",
    "", "Q: What is the biggest limitation?", "A: A small, curated set of reference data that must be kept current."),
  // 37 Future scope
  note(ARYA, "Near term first. The long term items are ideas, not commitments."),
  // 38 Conclusion
  note(ARYA, "Say it in your own simple words: the problem, our solution, our promise, what comes next.",
    "", "Q: What did each member do?", "A: Each answers for their own part."),
  // 39 Paper
  note(ARYA, "State plainly: nothing has been published or presented yet; a research paper is in preparation."),
  // 40 References I
  note(ARYA, "Sixteen references over two slides; the project report has the full list.", "Confirm the entry marked with a dagger on IEEE Xplore before the exam."),
  // 41 References II
  note(ARYA, "Items 12 to 16 are the government sources behind the rules and prices."),
  // 42 Thank you
  note(ARYA, "Thank the examiners. Each member answers questions on their own block."),
];
