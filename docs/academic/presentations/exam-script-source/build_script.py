"""Builds ArogyaRakshak_Exam_Presentation_Script.pdf (speaker script for the 10 Dec 2026 exam).

Run with the project venv:  .venv/Scripts/python.exe docs/academic/presentations/exam-script-source/build_script.py
Source deck: ArogyaRakshak_BE_Exam_Presentation_College_Format.pptx (43 slides).
"""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

FONTS = Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("Body", str(FONTS / "arial.ttf")))
pdfmetrics.registerFont(TTFont("Body-B", str(FONTS / "arialbd.ttf")))
pdfmetrics.registerFont(TTFont("Body-I", str(FONTS / "ariali.ttf")))
pdfmetrics.registerFont(TTFont("Body-BI", str(FONTS / "arialbi.ttf")))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-B", italic="Body-I", boldItalic="Body-BI")

DEEP = colors.HexColor("#1F4D3A")      # deep forest
SOFT = colors.HexColor("#E8F1EC")
AMBER = colors.HexColor("#B26A00")
GREY = colors.HexColor("#555555")

H1 = ParagraphStyle("H1", fontName="Body-B", fontSize=22, leading=27, textColor=DEEP, spaceAfter=6)
H2 = ParagraphStyle("H2", fontName="Body-B", fontSize=15, leading=19, textColor=colors.white)
SL = ParagraphStyle("SL", fontName="Body-B", fontSize=11.5, leading=15, textColor=DEEP, spaceBefore=9, spaceAfter=2)
BODY = ParagraphStyle("BODY", fontName="Body", fontSize=10.5, leading=15, spaceAfter=3)
SAY = ParagraphStyle("SAY", parent=BODY, fontSize=11, leading=16, leftIndent=8, spaceAfter=3)
NOTE = ParagraphStyle("NOTE", parent=BODY, fontSize=9.5, leading=13, textColor=GREY, leftIndent=8)
HAND = ParagraphStyle("HAND", parent=BODY, fontName="Body-I", textColor=DEEP, leftIndent=8)
CELL = ParagraphStyle("CELL", parent=BODY, fontSize=9.5, leading=12.5, spaceAfter=0)
CELLB = ParagraphStyle("CELLB", parent=CELL, fontName="Body-B")
CELLW = ParagraphStyle("CELLW", parent=CELL, fontName="Body-B", textColor=colors.white)


def P(t, s=BODY):
    return Paragraph(t, s)


# ---------------------------------------------------------------- content
# Each slide: (number, title, seconds, [spoken paragraphs], remember or None, hand-over or None)
ARYA_1 = dict(
    who="Arya Chandak", part="Part 1: Opening, introduction, literature survey, need and problem",
    slides_label="Slides 1 to 9",
    slides=[
        (1, "Title", 30, [
            "Good morning, respected guide and examiners. We are Group C2 from PES Modern College of Engineering, Pune. "
            "Our project is <b>ArogyaRakshak</b>. <i>Arogya</i> means health and <i>rakshak</i> means protector.",
            "In one line: it is a system that helps a patient or a family check their hospital bill, medicine prices, "
            "an insurance denial and government scheme eligibility, using their own documents.",
            "Our guide is Prof. Dr. Deipali Gore. The team is Viraj Jadhao, Anurag Pawar, Sanjali Paygude, Raj Janvekar "
            "and me, Arya Chandak. Each of us will present one block. I will start with the problem and the literature "
            "survey, Viraj will explain the architecture, Sanjali and Anurag the algorithms, Raj the data and results, "
            "Viraj will show a demo, and I will come back for the tests and the conclusion."],
         "Point to each teammate as you say the name. Smile, slow down.", None),
        (2, "Contents", 15, [
            "This is the contents slide, following the college format. We go from the problem, to the design, to the "
            "algorithms and diagrams, then the data, the expected results and the conclusion."],
         "Do not read the list.", None),
        (3, "Introduction: one patient journey", 90, [
            "Think about what happens when a family member is admitted to a hospital. They meet five different "
            "questions, one at each step.",
            "Before admission: <i>Am I covered by a government scheme?</i> That is <b>SchemeSetu</b>. "
            "When the hospital sends the cashless request: <i>Is the request complete?</i> That is <b>DaaviSetu</b>. "
            "At the pharmacy: <i>Is this medicine priced above the legal ceiling?</i> That is <b>DawaCheck</b>. "
            "At discharge: <i>Does the bill differ from the government reference rates?</i> That is <b>BillNyay</b>. "
            "And if the insurer rejects the claim: <i>Is there a ground to dispute it?</i> That is <b>BimaNyay</b>.",
            "All five share one common layer called <b>Kadi</b>. Kadi is a Hindi word for 'link'. It reads the document, "
            "hides personal identifiers, picks out the facts, links the same item across documents, and shares "
            "information between modules only when the user agrees.",
            "Why does this matter? About 43.4 percent of India's health spending is paid by families out of their own "
            "pocket (National Health Accounts 2022-23). The rules that protect patients are public, but they are "
            "scattered and written in legal English."],
         "43.4% out-of-pocket (NHA 2022-23). Five modules + one shared layer (Kadi).", None),
        (4, "Why such a system is needed", 45, [
            "Four reasons. First, an <b>information gap</b>: rates, ceiling prices and claim rules sit in separate "
            "government documents. Second, <b>hard documents</b>: bills and denial letters are abbreviated and legalistic. "
            "Third, <b>fragmented tools</b>: every portal answers one question and none reads the patient's own papers. "
            "Fourth, <b>privacy</b>: medical documents should not be kept just because they were checked.",
            "Our idea: upload your own document once, get an explained check with its source, and a next step. "
            "When the evidence is missing, the system says so instead of guessing."],
         "Supporting slide. Skip it if time is tight.", None),
        (5, "Literature survey (1 of 2)", 90, [
            "We studied eleven works, over two slides. The common gap is that existing work serves hospitals or insurers, "
            "studies one document type, and is mostly in English.",
            "Row 1 is our <b>base paper</b>: Rahulprasath and colleagues, ETCC 2025, which uses OCR, retrieval and a "
            "language model to simplify medical reports. It works in English, on one document, and the patient only reads. "
            "<b>Important:</b> we have not yet confirmed this paper's record on IEEE Xplore, so we do not quote any results from it.",
            "Rows 2 to 4 are about OCR in healthcare and classifying prescriptions. Rows 5 and 6 are about fraud detection "
            "in claims. That work is on the insurer's side, with large institutional data. We work on one patient's "
            "own document, using rules and published reference tables."],
         "Base paper = row 1, record not yet confirmed. Never quote its results.", None),
        (6, "Literature survey (2 of 2)", 60, [
            "Rows 7 to 9 are about language models on clinical documents, claims prediction and NLP in insurance. "
            "The lesson: model output needs checking, and most of it needs structured insurer data that a patient does not have.",
            "Rows 10 and 11 are Indian-language components: IndicSBERT for matching names across languages, and "
            "Aksharantar for transliteration. We propose IndicSBERT only as an optional signal. Transliteration is later scope.",
            "What we take from the survey: extract first and ground every statement; keep OCR and model uncertainty "
            "visible; compare with published rates instead of learning from institutional data."],
         "Three lessons: extract first, show uncertainty, use published rates.", None),
        (7, "Existing systems compared", 60, [
            "This table compares existing services. Each one answers one part of the journey. The PM-JAY portal checks "
            "schemes. IRDAI Bima Bharosa handles complaints. NPPA Pharma Sahi Daam gives medicine prices. Insurer apps "
            "help with pre-authorisation. None of them reads the patient's documents across all five steps.",
            "Read across the last row: it is what we <b>propose</b> to cover, on a small subset of the reference data. "
            "We do not claim to be better than these portals in authority or coverage. We are broader across steps "
            "and will read the user's own document."],
         "Full dot = yes, half dot = partial, dash = no. Surveyed 4 Nov 2026, not re-tested.", None),
        (8, "Need, objectives and scope", 75, [
            "The need is simple: turn public rules into an explained check on the patient's own document.",
            "Our objectives: read documents without keeping the file; link entities across documents and ask the user "
            "when unsure; compare bills and prices with public data; check denials and schemes with cited rules; draft "
            "letters and forms for a human to review; measure the pipelines with repeatable tests; and offer web and "
            "mobile clients with Hindi and Marathi text.",
            "Equally important is what is <b>out of scope</b>. No diagnosis or treatment advice. No legal advice and no "
            "filing with insurers. No health-record vault. No final claim or eligibility decision, and only two schemes. "
            "We never say a hospital or insurer broke the law. We show a difference and its source."],
         "Say the out-of-scope list clearly. Examiners like a clear boundary.", None),
        (9, "Problem statement", 60, [
            "Our problem statement: to design and develop a decision-support platform that reads a signed-in person's "
            "own healthcare documents once, without keeping the files, and, with the person's consent, produces "
            "evidence-grounded outputs on five concerns.",
            "The rule that matters most is the last one: <b>every finding states its source, and if the evidence is "
            "missing, there is no finding.</b>",
            "Why one platform and not five tools? Because all five checks need the same documents and the same facts. "
            "Otherwise the user would retype the same information five times."],
         "Key sentence: no finding without evidence.",
         "Now I hand over to Viraj, who will explain the architecture."),
    ],
    qa=[
        ("What is new compared with existing apps?",
         "One patient case links bill audit, medicine price, pre-authorisation, denial check and scheme check, and the "
         "system abstains when evidence is missing."),
        ("How is this different from fraud detection?",
         "Fraud detection works on large institutional claim datasets. We work on one patient's own document with "
         "rules and reference tables."),
        ("Will your system be better than the government portals?",
         "Not in authority or coverage. It is broader across steps and will read the user's document."),
        ("Why not simply ask a chatbot?",
         "A chatbot can invent rates or rules. Our checks are deterministic on dated sources. The language model is optional."),
    ])

VIRAJ_1 = dict(
    who="Viraj Jadhao", part="Part 2: Architecture and mathematical model",
    slides_label="Slides 10 to 13",
    slides=[
        (10, "Architecture (1 of 2): layered design", 90, [
            "This is the architecture, from top to bottom. At the top are two thin clients: a Next.js web app and an "
            "Expo mobile app. They talk to <b>one FastAPI service</b> over HTTPS, JSON and server-sent events for progress.",
            "Inside the service, an access gate checks the session, the owner and the consent first. Then thin routes. "
            "Shared use cases live in a services layer, and background jobs handle processing and progress.",
            "Below that are the five independent domain packages: BillNyay, DawaCheck, DaaviSetu, BimaNyay and "
            "SchemeSetu. Under them sits the shared layer, <b>Kadi</b>: text and OCR, redaction, extraction, entity "
            "resolution and case context. The data layer is PostgreSQL 16 plus packaged public reference data.",
            "The design idea: domain rules stay in their own packages, so each module can be tested alone, and nothing "
            "is duplicated across modules."],
         "Thin clients, one API, independent packages, Kadi underneath.", None),
        (11, "Architecture (2 of 2): deployment and data boundary", 75, [
            "This slide shows what runs where, and, more importantly, <b>what may leave the machine</b>.",
            "Three containers run with Docker Compose: web, API and PostgreSQL. The uploaded file is read in memory and "
            "then dropped. The checks run on local data.",
            "Two optional outside services, shown with dashed boxes: the Groq language model, and Gmail for account mail. "
            "They are used only if a key is configured. The design requires identifiers to be masked before any text "
            "is sent to the model provider. IndicSBERT runs locally and is off by default.",
            "So the default setup needs no external service at all."],
         "Default = nothing leaves the machine. Groq and Gmail optional.", None),
        (12, "Mathematical model (1 of 2)", 75, [
            "We describe the system as a set: S equals I, O, F, C. That is inputs, outputs, functions and constraints.",
            "<b>Inputs</b>: the uploaded documents, the facts the user types, the dated reference tables and the rules. "
            "<b>Outputs</b>: linked entities, audit findings, verdicts, draft letters and explanations. "
            "<b>Functions</b>: seven steps: extract, resolve, audit, price, denial, scheme and draft. "
            "<b>Constraints</b>: consent before sharing, the file is never retained, abstain without evidence, and a "
            "case expires in 90 days.",
            "Success means a finding with a cited source, or an explicit abstention. All operations are polynomial, so "
            "the problem is in class P."],
         "Success = finding with a source OR an abstention. Problem is in class P.", None),
        (13, "Mathematical model (2 of 2): formulae", 120, [
            "These are the formulae the checks use. I will explain the main ones with numbers.",
            "<b>Name similarity</b> is one minus the edit distance divided by the longer length. It tells how close two "
            "names are. <b>Match confidence</b> combines lexical, phonetic and semantic scores with weights 0.9, 0.7 and "
            "0.5 in a noisy-OR. Example: lexical 0.8 and phonetic 1.0 give c equal to 1 minus 0.28 times 0.30, which is "
            "<b>0.916</b>.",
            "<b>Bill audit</b>: the reference amount is the rate times the count. The deviation is charged minus "
            "reference, divided by reference, in percent. The amount above reference counts compared lines only and is "
            "never below zero.",
            "<b>Medicine price</b>: unit price is the amount divided by the number of units. It is flagged only if it is "
            "above the NPPA ceiling price plus 5 percent GST. Example: Rs 33 for 15 tablets is Rs 2.20 each. The "
            "ceiling is Rs 2.05, so with GST it is Rs 2.15. Rs 2.20 is higher, so it is flagged.",
            "<b>BimaNyay</b> has two grounds: moratorium, which applies when the disease was pre-existing, cover is at "
            "least 60 months and there is no fraud; and 'no clause cited'. Finally precision, recall and F1 are the "
            "evaluation metrics."],
         "Learn the two worked examples: 0.916 and Rs 2.20 vs Rs 2.15.",
         "Next, Sanjali will take you through the features and the first algorithms."),
    ],
    qa=[
        ("Is this problem P or NP?", "All operations are polynomial, so it is in class P."),
        ("Why a single process?", "Background jobs and progress streaming are held in the process, so the API runs as one process."),
        ("Do you use a vector database?", "No. The design needs no vector column or similarity search."),
        ("Which Expo version is the mobile app on?",
         "Be careful: slides 10 and 23 say Expo SDK 52, but the code now has Expo ~58. Say: 'the slide shows the "
         "proposed version; the current prototype has been upgraded'. Ask the team to fix the slide if possible."),
    ])

SANJALI = dict(
    who="Sanjali Paygude", part="Part 3a: Features and the first two algorithms",
    slides_label="Slides 14 to 16",
    slides=[
        (14, "Features and what is left for later", 75, [
            "On the left are the features of this project. Document reading: the PDF text layer, and EasyOCR for "
            "images. Entity resolution: lexical, phonetic and an optional semantic score. Bill matching and audit. "
            "Medicine price check on a per-unit basis. Denial rules with a deadline tracker. Scheme eligibility with a "
            "reasoning trace. An appeal-drafting chain of five agents. And security and privacy features.",
            "On the right is what we deliberately leave for later: reading the insurer's free-text reason, Devanagari OCR "
            "measured on real documents, full CGHS and NPPA data, layout-aware bill extraction, IndicXlit "
            "transliteration, verified insurer forms and voice intake.",
            "One important point: <b>we train no model ourselves</b>. We use pre-trained OCR, an optional language model "
            "and optional sentence embeddings."],
         "No model is trained by us.", None),
        (15, "Algorithm 1: document ingestion", 120, [
            "This flowchart follows one upload from start to finish. Diamonds are decisions.",
            "First, is the user signed in, is it their own case, and is the file type and size allowed? If not, we "
            "refuse with 401, 403, 415 or 413. Next, has the same file digest already been seen in this case? Then we "
            "call it a duplicate and do not process it again.",
            "Then we look for text: the PDF text layer, or OCR for an image. If none is found, the job fails with the "
            "reason. Then we extract the facts: with the Groq model if a key is set and the reply is valid, otherwise "
            "with a local heuristic parser. Then entities are resolved, and we keep a <b>masked excerpt, never the file</b>. "
            "If the system is unsure it asks the user, and if OCR confidence is too low a person transcribes it.",
            "Finally, if consent is stored on the case, the audit, price and scheme checks run and the job is marked "
            "completed. Without consent the module checks are not run."],
         "Validate, de-duplicate, read, extract, resolve, check. File never stored.", None),
        (16, "Algorithm 2: entity resolution (Kadi)", 120, [
            "The question here: <i>is this mention something the case already holds?</i> For example, is 'Paracetamol' "
            "on the bill the same as 'Paracetamol 500' on the prescription? The answer can be: merge, ask, or keep apart.",
            "Step one: is there a candidate of the same type in this case? If not, it is a new entity. Step two: is "
            "there a conflict, such as 500 mg against 650 mg? Then they are always kept apart.",
            "Step three: we compute the confidence c from lexical, phonetic and semantic scores. We <b>merge only if "
            "c is at least 0.90 and three guards pass</b>: enough structural support, c above 0.90 even without the "
            "semantic score, and no second candidate that is also above 0.90. If c is at least 0.70, we <b>ask the "
            "user</b>. Otherwise it is a new entity.",
            "The semantic score is optional and can only make the system ask, never merge. A false merge is worse than "
            "a missed one."],
         "Merge needs 0.90 + three guards. 0.70 to 0.90 = ask the user. Conflicts never merge.",
         "Now Anurag will continue with the bill audit, the appeal chain and the other modules."),
    ],
    qa=[
        ("What exactly will be stored?", "Extracted entities and amounts, a masked excerpt, warnings and a SHA-256 digest of the file. Never the file."),
        ("Why not merge on embeddings?", "Similar names can be different drugs. A false merge is worse than a missed one, so embeddings can only make us ask."),
        ("Where is the AI?", "Pre-trained OCR (EasyOCR), an optional large language model for reading and drafting, and optional IndicSBERT. We train nothing."),
    ])

ANURAG = dict(
    who="Anurag Pawar", part="Part 3b: Bill audit, appeal chain, other modules",
    slides_label="Slides 17 to 19",
    slides=[
        (17, "Algorithm 3: hospital bill audit (BillNyay)", 120, [
            "The rule for this algorithm: <b>matching refuses far more readily than it guesses</b>.",
            "For each bill line we ask: is there an exact or whole-word match to a CGHS row? If not, the line is 'not "
            "benchmarked'. If the best rows disagree on rate, unit or bundling, we refuse as ambiguous. There is no fuzzy matching.",
            "If the item is normally included in a package, we flag the whole charge. If the rate is per day, visit or "
            "session, we need the count stated on the bill, otherwise it is 'not benchmarked'. Finally, if the charge "
            "is more than the rate times the count, we flag it and show the difference and the source.",
            "One caution: 'above reference' is <b>not</b> a finding of overcharging. CGHS rates are a reference, not a "
            "cap on private hospitals. The amount above reference is charged minus reference over compared lines only, "
            "never below zero."],
         "Refuse rather than guess. Above reference is not overcharging.", None),
        (18, "Algorithm 4: five-agent appeal chain", 90, [
            "For a denied claim, we draft an appeal using five separate agents that pass typed objects to each other.",
            "The <b>Auditor</b> reads the denial facts. The <b>Clinician</b> writes a necessity rationale. The "
            "<b>Regulatory</b> agent returns provisions from a fixed law library, and it is rule-based. The "
            "<b>Barrister</b> drafts the letter. The <b>Judge</b> scores it and may ask for a revision, at most two times.",
            "If a doctor has given a statement, it is attached word for word. The PDF is signed with a SHA-256 digest "
            "and an HMAC. This is an integrity check, not a digital-signature certificate. Without a model key, fixed "
            "letter templates are used, and the user reviews every draft before using it."],
         "Five agents, typed objects, max 2 revisions. User reviews every draft.", None),
        (19, "Algorithms 5 to 8: the other four modules", 75, [
            "One line for each remaining module: what it takes, what it checks, what it gives, and when it stops or asks.",
            "<b>DawaCheck</b> matches name, strength and form, works out what the amount pays for, and gives the unit "
            "price against the ceiling plus GST. It stops when the medicine or the price basis is unknown. "
            "<b>BimaNyay</b> applies two cited grounds and gives a verdict, drafts and deadlines. It asks when a needed "
            "fact is missing. <b>SchemeSetu</b> applies PM-JAY and MJPJAY rules and gives a verdict with a reasoning "
            "trace. For PM-JAY it says 'verification needed', because listing, occupation and age are not collected. "
            "<b>DaaviSetu</b> gives a readiness checklist and a PDF and ZIP for review, and marks missing fields.",
            "The common pattern: every module either gives a sourced finding or tells you what it cannot decide."],
         "Pattern: finding with a source, or an honest 'I cannot decide'.",
         "I hand back to Viraj for the diagrams."),
    ],
    qa=[
        ("How is the amount above reference computed?", "Charged minus reference, over compared lines only, floored at zero."),
        ("What is signed in the appeal PDF?", "The PDF has a SHA-256 digest and an HMAC. It is not a digital-signature certificate."),
        ("Does the system say the hospital overcharged?", "No. CGHS rates are a reference, not a cap on private hospitals. We show a difference and its source."),
    ])

VIRAJ_2 = dict(
    who="Viraj Jadhao", part="Part 4: UML diagrams",
    slides_label="Slides 20 to 22",
    slides=[
        (20, "Use case diagram", 60, [
            "The main actor is the <b>patient</b> or caregiver, who must sign in. They can create a case, give consent, "
            "upload a document, and run the bill audit, medicine price, claim denial, scheme and pre-authorisation "
            "checks. They can also track actions and delete the case or account.",
            "The second actor is a <b>reviewer</b>. A reviewer confirms clinical facts, transcribes unclear text and "
            "approves safety rules, the things a machine should not decide.",
            "Groq and Gmail appear as secondary, optional actors. A guest cannot use patient features."],
         "Patient = main actor. Reviewer handles what a machine should not decide.", None),
        (21, "Sequence diagram: upload and processing", 75, [
            "This shows what happens in time when a document is uploaded. The patient app posts the file. The API route "
            "checks the owner and the digest, saves a job, and answers <b>at once with 202 and a job id</b>.",
            "The background job then does the work: it parses and extracts text, resolves entities, saves entities and "
            "the digest, and drops the file. The app follows progress through a server-sent events stream.",
            "Why asynchronous? OCR can be slow on a CPU, and the screen must stay responsive. The file exists only in memory."],
         "Return 202 immediately; job runs in background; file only in memory.", None),
        (22, "Class diagram: core persistent classes", 60, [
            "A case is the centre. A user owns cases. A case links to documents, entities and module records. Entities "
            "are linked through a link table, so one entity can be reused. Sessions store only a token hash. The "
            "BillNyay, DaaviSetu and BimaNyay records each carry the case id.",
            "Notice that <b>no class holds an uploaded file</b>: the document table keeps only a digest and the file extension."],
         "No class stores a file. Only digest and extension.",
         "Next Raj will cover the system specification, the data sets and the expected results."),
    ],
    qa=[
        ("Can a guest use the app?", "No. Sign-in is mandatory for patient features."),
        ("Why asynchronous upload?", "OCR can be slow on a CPU. The interface must stay responsive."),
    ])

RAJ = dict(
    who="Raj Janvekar", part="Part 5: System specification, data sets, expected results",
    slides_label="Slides 23 to 34",
    slides=[
        (23, "System specifications", 60, [
            "This is the proposed environment. Backend: Python 3.11 with FastAPI. Database: PostgreSQL 16. Documents: "
            "PyMuPDF and EasyOCR. Web: Next.js and React. Mobile: Expo. Docker Compose for running everything, and "
            "pytest, ESLint, Ruff and type checkers for quality.",
            "Hardware: 8 GB RAM minimum, 4 CPU cores, 15 GB disk, and <b>no GPU</b>. These are estimates. The system "
            "runs offline except for the optional language model and e-mail."],
         "No GPU needed. Hardware figures are estimates.", None),
        (24, "Data sets (1 of 3): reference data", 75, [
            "This is the government data the system compares against. The CGHS rate schedule is a <b>332-page</b> PDF "
            "from MoHFW. From it we selected <b>48 benchmark rate rows</b>. For medicines we have NPPA ceiling prices "
            "for <b>11 formulations</b>. We also have a law library of 5 IRDAI provisions, and a small file of bill-wording "
            "synonyms written by the team.",
            "Two schemes are covered: PM-JAY and MJPJAY. Anything outside this data is reported as 'not benchmarked', "
            "<b>never estimated</b>."],
         "332 pages, 48 rows, 11 formulations, 2 schemes.", None),
        (25, "Data sets (2 of 3): public document sets", 60, [
            "These public sets help us work on text and image reading: 50 invoice and receipt records, 5 computer-rendered "
            "prescription images, and 6 Hindi and Marathi government documents with 43 pages.",
            "<b>No real patient record is used.</b> The prescriptions are computer-rendered with fictional names."],
         "50 invoices, 5 prescriptions, 43 pages Indian-language text. No real patient data.", None),
        (26, "Data sets (3 of 3): labelled evaluation sets", 75, [
            "These are our test sets, written by the team as synthetic data, one record per line. For example: 78 bill "
            "lines mapped to rates, 39 bills for anomaly detection, 52 medicine name queries, 25 denial scenarios, 100 "
            "entity pairs in Latin and Devanagari, and 259 prompt-injection strings for safety testing.",
            "Why synthetic? Real bills contain personal health information and need consent. Real documents will be "
            "added later, only with consent and de-identification."],
         "All synthetic, team-written. Real documents later, with consent.", None),
        (27, "Expected results: module outputs", 60, [
            "This table shows what each module is expected to give, and what it says when evidence is missing. "
            "BillNyay gives a line-by-line difference from the CGHS reference; if missing, 'not benchmarked'. DawaCheck "
            "gives a per-unit price against the NPPA ceiling; if missing, 'cannot compare'. DaaviSetu gives a readiness "
            "checklist. BimaNyay gives a cited ground. SchemeSetu gives a provisional verdict with a reasoning trace. "
            "Kadi links entities across documents.",
            "Every output is a finding or a draft for the person to act on. <b>The system submits nothing.</b>"],
         "Each module: sourced finding, or an honest refusal.", None),
        (28, "Module outcome: Kadi", 40, [
            "Kadi reads a bill, prescription or insurer letter once. It picks out the hospital, diagnosis, procedures, "
            "medicines and amounts, and links the same item across documents. The original file is discarded after "
            "reading. When it is unsure, it asks the user, or sends unclear text to a person. The screen is a mock-up with sample data."],
         "Read once, link the facts, discard the file.", None),
        (29, "Module outcome: BillNyay", 50, [
            "The input is an itemised hospital bill. The output shows the total billed, the CGHS reference for the lines "
            "compared, the amount above the reference, and each flagged line with its reason and source, plus a draft "
            "dispute letter. A line that cannot be benchmarked is shown as 'not benchmarked'.",
            "Again: 'above reference' is not a finding of overcharging."],
         None, None),
        (30, "Module outcome: DaaviSetu", 40, [
            "Is the cashless request complete before it is sent? DaaviSetu shows a checklist of documents found and "
            "missing, items that need a doctor's confirmation, and a filled request form as PDF and ZIP for review. "
            "Missing items stay marked missing. The software never confirms a clinical fact. It does not predict approval."],
         None, None),
        (31, "Module outcome: BimaNyay", 40, [
            "Given the denial facts, BimaNyay shows one of three outcomes: grounds found, none found, or more "
            "information needed, with the exact questions. There is no score. Each ground rests on a cited IRDAI "
            "paragraph, and we propose only two grounds. It also gives drafts and follow-up dates up to the Ombudsman."],
         None, None),
        (32, "Module outcome: SchemeSetu", 40, [
            "SchemeSetu gives a provisional result for PM-JAY and MJPJAY, with reasoning on what was and was not "
            "evaluated, the official source, and steps to verify with the scheme. When facts are missing it says "
            "'verification needed', <b>never a refusal by guess</b>."],
         None, None),
        (33, "Module outcome: DawaCheck", 40, [
            "DawaCheck shows the price paid per tablet, the NPPA ceiling including 5 percent GST, the percentage above "
            "the ceiling if any, and a generic alternative. Example on screen: Rs 33 for a strip of 15 is Rs 2.20 per "
            "tablet against Rs 2.15. If the unit count is unknown it says 'cannot compare'."],
         None, None),
        (34, "Expected results: common screens", 40, [
            "These are the common screens shared by all modules: the landing page, my cases, the Claim Pack download "
            "and the Marathi interface. Hindi and Marathi text will need review by native speakers. All screens are "
            "mock-ups with sample data."],
         "Supporting slide.",
         "Now Viraj will show the working prototype in a short demo."),
    ],
    qa=[
        ("Why only 48 rows?", "Each row is checked against the source page. Coverage will grow in later work."),
        ("Why synthetic data?", "Real bills hold personal health information and need consent."),
        ("Is a GPU needed?", "No."),
    ])

DEMO = dict(
    who="Viraj Jadhao", part="Part 6: Demo",
    slides_label="About 5 minutes. Follows the run sheet in docs/academic/exam/demo-backup/RUNSHEET.md",
)

ARYA_2 = dict(
    who="Arya Chandak", part="Part 7: Tests, evaluation, limits, conclusion",
    slides_label="Slides 35 to 43",
    slides=[
        (35, "Planned test cases", 75, [
            "Testing is planned in layers: unit tests, API integration tests, fault-injection, client and browser "
            "checks, static checks, and checks on a running system. Here are ten of the planned cases. I will mention three.",
            "T1: opening a case without a session must be refused with status 401. T3: a bill line 'Appendectomy' must "
            "never be priced at the protective-kit rate. T9: after uploading any document, no copy of the file may exist "
            "on disk or in the database. T10: two medicine mentions that differ only in strength must stay as separate entities."],
         "Pick 2 or 3: T1, T3 or T9, T10.", None),
        (36, "Evaluation measures", 75, [
            "This is how the system will be measured: mapping accuracy for bill lines, extraction F1, billing anomaly F1, "
            "denial scenario accuracy, entity resolution precision and recall, letter grounding, character and word "
            "error rate for OCR, and response time.",
            "The targets: a result in <b>under 10 seconds</b> for a typical text document, <b>more than 95 percent</b> of "
            "draft statements grounded in case facts, and <b>under 2 percent</b> hallucinated statements.",
            "Please note: <b>these are targets, not measured results.</b> A result will always be reported with the size "
            "and origin of its data set. A false merge or a false finding counts as worse than a refusal."],
         "Targets, not results: under 10 s, over 95% grounded, under 2% hallucinated.", None),
        (37, "Advantages, limitations, applications", 60, [
            "Advantages: one reading of a document serves five checks; every finding names its rule, date and inputs; "
            "the system refuses instead of guessing; files are not retained and cases can be erased; and the rule checks "
            "run without a language model.",
            "Limitations, said honestly: we use a curated subset of rates, prices and two schemes; the rules need review "
            "by domain professionals; accuracy depends on scan quality; redaction is not anonymisation; and the system "
            "drafts and explains but does not submit or decide.",
            "Applications: patients and caregivers, hospital help desks, and legal-aid volunteers."],
         "Biggest limitation: a small curated set of reference data that must be kept current.", None),
        (38, "Future scope", 45, [
            "Near term: wider CGHS and NPPA coverage, OCR measurement on consented, de-identified documents, and "
            "professional review of rules and translations. Medium term: insurer reason-text analysis, verified insurer "
            "form templates, and a digital health mission sandbox. Long term: hosted deployment after a data-protection "
            "review, privacy-preserving consent across institutions, and voice intake in regional languages. The long-term "
            "items are ideas, not commitments."],
         None, None),
        (39, "Conclusion", 75, [
            "In simple words. <b>The problem:</b> hospital bills and insurance letters are hard to understand, and the "
            "rules that protect patients are public but few people can find and use them.",
            "<b>Our solution:</b> one app where a patient uploads a document. It checks bills, medicine prices, claim "
            "denials and government schemes, and shows where each answer comes from.",
            "<b>Our promise:</b> the uploaded file is not kept. If the app is not sure, it says so instead of guessing. "
            "The patient makes the final decision.",
            "<b>What comes next:</b> build the design, test it, measure how accurate it is, and ask experts to check the rules."],
         "Problem, solution, promise, next steps. Say it slowly and in your own words.", None),
        (40, "Paper published", 20, [
            "As on 10 December 2026, no paper has been published or presented yet. A research paper is in preparation. "
            "It has not been submitted or accepted."],
         "State it plainly. Do not suggest anything more.", None),
        (41, "References I", 10, [
            "Sixteen references over two slides. The project report has the full list. I will not read them."],
         "The base-paper entry is marked with a dagger: record not yet confirmed.", None),
        (42, "References II", 10, [
            "References 12 to 16 are the government sources behind the rules and prices: the IRDAI Master Circular, the "
            "Insurance Ombudsman Rules, the CGHS rate memorandum, the NPPA order and the National Health Accounts."],
         None, None),
        (43, "Thank you", 20, [
            "Thank you, respected guide and examiners. We would be happy to take your questions and suggestions. Each "
            "of us will answer questions on our own part."],
         "Smile, step back, let the examiners ask. Each member answers for their own block.", None),
    ],
    qa=[
        ("What is the biggest limitation?", "A small, curated set of reference data that must be kept current."),
        ("What did each member do?", "Each member answers for their own part: see the speaker table."),
        ("Is any of this published?", "No. A paper is in preparation, not submitted."),
    ])

DEMO_STEPS = [
    ("Start (before the exam)", "Follow RUNSHEET.md section 2: start the stack in Git Bash, check MAIL=disabled and groq=unset, reset the "
     "demo account, warm up OCR. Laptop screen is not projected during setup."),
    ("Say first (30 s)", "\"We have described the design. This is the working prototype on my laptop, running locally in Docker. "
     "It uses only synthetic data and the DEMO MODE banner shows what is simulated.\""),
    ("1. What is simulated?", "Show the DEMO MODE banner and the list. Say: \"No real patient data. No language-model key is set, so "
     "everything you see is rule-based.\""),
    ("2. Load Scenario A, run BillNyay", "Demo controls, load Scenario A, open BillNyay, <b>Run the CGHS audit</b>. Expect: billed Rs 1,47,750; "
     "compared reference Rs 50,050; above reference Rs 46,750. Say: \"This is a difference from a government reference, "
     "not a claim of overcharging.\""),
    ("3. Clinical plausibility", "Click <b>Check clinical plausibility</b>. Expect \"Clinical review recommended\". Say: \"The software never "
     "writes the doctor's opinion; it asks for a human.\""),
    ("4. Scenario D", "Back to my cases, Demo controls, load Scenario D. Expect the red URGENT possible-stroke warning. Say: \"This is a "
     "keyword safety floor, not a clinical assessment.\""),
    ("5. Scenario E, DaaviSetu", "Load Scenario E, DaaviSetu, hospital desk, <b>Check documentation readiness</b>. Expect HbA1c and glucose "
     "found, renal function <b>not found</b>, items needing a doctor. Say: \"Missing stays missing.\""),
    ("If time is long", "Add steps 5 to 8 of the run sheet (clinical review and signed appeal PDF) and Scenario D's BimaNyay check "
     "(\"More information needed\" is the correct result)."),
    ("Close the demo (15 s)", "\"That is the same pipeline from the architecture slide: read once, check against dated sources, and "
     "abstain when the evidence is missing.\" Then hand over: \"Arya will continue with tests and the conclusion.\""),
]

DEMO_FAIL = [
    ("Stack will not start", "Check Docker Desktop, run the up command again. After 2 minutes play the backup video: \"I will show a recording made on this laptop two days ago, on the same synthetic data.\""),
    ("Banner or controls vanish, or sign-in is rate-limited", "Wait 60 seconds, reload. Do not keep refreshing. \"The API limits requests per client; it will be back in a minute.\""),
    ("Operator key lost", "Skip Demo controls. The demo account already holds five cases (E, D, C, B, A from top to bottom), as long as you did not press Reset."),
    ("Upload or OCR is slow", "Do not wait beyond 30 seconds; use a scenario case. \"OCR runs on the CPU of this laptop.\""),
    ("Review steps go wrong", "Skip them and show the video from 1:30 (A) or 3:10 (E)."),
]

TEAM = [
    ("Arya Chandak", "Opening, introduction, literature survey, need, problem statement", "1 to 9", "Part 1"),
    ("Viraj Jadhao", "Architecture and mathematical model", "10 to 13", "Part 2"),
    ("Sanjali Paygude", "Features, ingestion and entity-resolution algorithms", "14 to 16", "Part 3a"),
    ("Anurag Pawar", "Bill audit, appeal chain, other four modules", "17 to 19", "Part 3b"),
    ("Viraj Jadhao", "Use case, sequence and class diagrams", "20 to 22", "Part 4"),
    ("Raj Janvekar", "System specification, data sets, expected results and module outcomes", "23 to 34", "Part 5"),
    ("Viraj Jadhao", "Live demo of the prototype", "demo", "Part 6"),
    ("Arya Chandak", "Tests, evaluation, limits, future scope, conclusion, references, thanks", "35 to 43", "Part 7"),
]


# ---------------------------------------------------------------- layout
def fmt_time(sec):
    m, s = divmod(sec, 60)
    return f"{m} min {s:02d} s" if m else f"{s} s"


def header_bar(text, sub):
    t = Table([[P(text, H2)], [P(sub, ParagraphStyle("sub", parent=CELL, textColor=colors.white, fontSize=10))]],
              colWidths=[174 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), DEEP), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, -1), (-1, -1), 8)]))
    return t


def slide_block(s):
    num, title, sec, say, remember, hand = s
    out = [P(f"Slide {num}: {title} <font color='#B26A00' size='9'>({fmt_time(sec)})</font>", SL)]
    for i, para in enumerate(say):
        out.append(P(("<b>Say:</b> " if i == 0 else "") + para, SAY))
    if remember:
        out.append(P(f"<b>Remember:</b> {remember}", NOTE))
    if hand:
        out.append(P(f"<b>Hand over:</b> {hand}", HAND))
    return out


def qa_block(qa):
    rows = [[P("If an examiner asks (suggested answers)", CELLW), ""]]
    for q, a in qa:
        rows.append([P(q, CELLB), P(a, CELL)])
    t = Table(rows, colWidths=[62 * mm, 112 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), AMBER), ("SPAN", (0, 0), (-1, 0)),
                           ("BACKGROUND", (0, 1), (-1, -1), SOFT), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("GRID", (0, 1), (-1, -1), 0.4, colors.white),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return [Spacer(1, 8), t]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Body", 8.5)
    canvas.setFillColor(GREY)
    canvas.drawString(18 * mm, 10 * mm, "ArogyaRakshak | Group C2 | Exam presentation script | 10 December 2026")
    canvas.drawRightString(192 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build(path):
    doc = BaseDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                          bottomMargin=17 * mm, title="ArogyaRakshak - Exam Presentation Script",
                          author="Group C2")
    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
                                                           id="f")], onPage=footer)])
    story = []
    sections = [ARYA_1, VIRAJ_1, SANJALI, ANURAG, VIRAJ_2, RAJ, DEMO, ARYA_2]
    total = sum(s[2] for sec in sections if "slides" in sec for s in sec["slides"]) + 5 * 60

    story += [P("ArogyaRakshak", H1), P("Presentation script, slide by slide", ParagraphStyle(
        "t2", parent=H1, fontSize=15, leading=19, textColor=GREY)),
        P("BE Project Stage-I exam, 10 December 2026. Group C2, PES Modern College of Engineering, Pune. "
          "Guide: Prof. Dr. Deipali V. Gore.", BODY), Spacer(1, 8)]

    story.append(P("Who speaks when", SL))
    rows = [[P("Speaker", CELLW), P("Block", CELLW), P("Slides", CELLW), P("Part", CELLW)]]
    for who, what, sl, part in TEAM:
        rows.append([P(who, CELLB), P(what, CELL), P(sl, CELL), P(part, CELL)])
    t = Table(rows, colWidths=[34 * mm, 90 * mm, 24 * mm, 26 * mm], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), DEEP),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT]),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story += [t, Spacer(1, 6),
              P(f"Times in brackets are suggested speaking times. All parts together come to about {total // 60} minutes "
                f"including a 5 minute demo.", NOTE)]

    story.append(P("How to use this script", SL))
    for tip in [
        "The words after <b>Say:</b> are meant to be spoken, in plain language. Put them in your own voice. Do not read them word for word.",
        "<b>Remember</b> is the one thing to get right on that slide. <b>Hand over</b> is the sentence that passes the floor to the next person.",
        "Each part ends with likely questions and short answers. Answer only for your own block. If a question is about another block, say \"my teammate can answer that\".",
        "Be honest about status. The slides describe the <b>proposed design, targets and mock-ups</b>. Where we say \"will\", do not say \"we have measured\". "
        "Never quote results from the base paper, and never say a hospital or insurer broke the law.",
        "Numbers to know cold: 43.4% out-of-pocket; 332-page CGHS schedule; 48 benchmark rows; 11 medicine formulations; "
        "merge at c of at least 0.90; ask at 0.70; 0.916 and Rs 2.20 vs Rs 2.15 worked examples; targets under 10 s, over 95%, under 2%.",
    ]:
        story.append(P("&bull; " + tip, BODY))

    for sec in sections:
        story.append(PageBreak())
        story.append(header_bar(f"{sec['who']}: {sec['part']}", sec["slides_label"]))
        story.append(Spacer(1, 4))
        if sec is DEMO:
            story += demo_story()
            continue
        for s in sec["slides"]:
            story.append(KeepTogether(slide_block(s)))
        story += qa_block(sec["qa"])
    doc.build(story)


def demo_story():
    out = [P("The earlier slides describe the proposed design. The demo shows the working prototype running on this laptop, "
             "with synthetic data only. Do the short path below (about 5 minutes). Full click order and the failure table "
             "are in the run sheet.", BODY), Spacer(1, 4)]
    rows = [[P("Step", CELLW), P("What to do and say", CELLW)]]
    for a, b in DEMO_STEPS:
        rows.append([P(a, CELLB), P(b, CELL)])
    t = Table(rows, colWidths=[42 * mm, 132 * mm], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), DEEP), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT]),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.lightgrey)]))
    out += [t, Spacer(1, 8)]
    rows = [[P("If something fails", CELLW), P("What to do and say", CELLW)]]
    for a, b in DEMO_FAIL:
        rows.append([P(a, CELLB), P(b, CELL)])
    t = Table(rows, colWidths=[52 * mm, 122 * mm], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), AMBER), ("BACKGROUND", (0, 1), (-1, -1), SOFT),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 1), (-1, -1), 0.4, colors.white),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    out += [t, Spacer(1, 6),
            P("Never read the operator key aloud or show it on the projected screen. Do not read the appeal letter aloud.", NOTE)]
    return out


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "ArogyaRakshak_Exam_Presentation_Script.pdf"
    build(out)
    print(out)
