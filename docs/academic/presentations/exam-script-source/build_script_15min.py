"""Builds ArogyaRakshak_Exam_Presentation_Script_15min.pdf: the 15-minute cut of the speaker script.

Run with the project venv:
  .venv/Scripts/python.exe docs/academic/presentations/exam-script-source/build_script_15min.py
Reuses the styles and helpers of build_script.py (full 49-minute version).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_script import (AMBER, BODY, CELL, CELLB, CELLW, DEEP, GREY, SOFT, NOTE, P, SL, H1, TEAM,  # noqa: E402
                          colors, footer, fmt_time, header_bar, slide_block)
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate,  # noqa: E402
                                Spacer, Table, TableStyle)

# (number, title, seconds, [spoken], remember, hand-over)
ARYA_1 = ("Arya Chandak", "Part 1: Opening, problem and literature", "Slides 1, 3, 5, 8, 9", [
    (1, "Title", 25, [
        "Good morning, respected guide and examiners. We are Group C2 from PES Modern College of Engineering. Our project is "
        "<b>ArogyaRakshak</b>, 'health protector'. It helps a patient or family check a hospital bill, medicine prices, an "
        "insurance denial and scheme eligibility, from their own documents. Our guide is Prof. Dr. Deipali Gore. I am Arya; with "
        "me are Viraj, Sanjali, Anurag and Raj. Each of us presents one block."], None, None),
    (3, "Introduction: one patient journey", 50, [
        "When a family member is admitted, they meet five questions. Before admission: am I covered? That is <b>SchemeSetu</b>. "
        "Cashless request: is it complete? <b>DaaviSetu</b>. Pharmacy: is the medicine above the legal ceiling? <b>DawaCheck</b>. "
        "Discharge: does the bill differ from the government reference? <b>BillNyay</b>. Claim denied: is there a ground to "
        "dispute it? <b>BimaNyay</b>.",
        "All five share one layer, <b>Kadi</b>, Hindi for 'link'. It reads the document once and links the facts. The need is real: "
        "about <b>43.4%</b> of India's health spending is paid out of pocket (NHA 2022-23), and the rules that protect patients are "
        "public but scattered."], "43.4% out-of-pocket. Five modules, one shared layer.", None),
    (5, "Literature survey (slides 5 to 7 together)", 35, [
        "We surveyed eleven works. Our base paper is Rahulprasath et al., ETCC 2025, on simplifying medical reports with OCR and "
        "language models; we have not yet confirmed its record on IEEE Xplore, so we quote no results from it. The rest cover OCR, "
        "prescription classification, claim fraud detection and Indian-language components.",
        "The common gap: they serve hospitals or insurers, one document type, mostly English. Existing portals each answer one "
        "step. We take three lessons: extract first, show uncertainty, and compare with published rates."],
     "Base paper record unconfirmed. Never quote its results.", None),
    (8, "Need, objectives and scope", 25, [
        "The need: turn public rules into an explained check on the patient's own document. We read documents without keeping the "
        "file, compare with public data, check denials and schemes with cited rules, and draft letters for a human to review.",
        "Out of scope: no diagnosis, no legal advice or filing, no record vault, no final claim decision. We never say a hospital "
        "broke the law; we show a difference and its source."], "Say the out-of-scope list clearly.", None),
    (9, "Problem statement", 25, [
        "Our problem: a platform that reads a person's own documents once, without keeping the files, and with consent gives "
        "evidence-grounded outputs on five concerns. <b>Every finding states its source. No evidence, no finding.</b> One platform, "
        "because all five checks need the same documents."], "No finding without evidence.",
     "Viraj will now explain the architecture."),
])

VIRAJ_1 = ("Viraj Jadhao", "Part 2: Architecture and maths", "Slides 10, 11, 13 (hide 12)", [
    (10, "Architecture: layered design", 45, [
        "Two thin clients, web and mobile, call <b>one FastAPI service</b>. An access gate checks session, owner and consent first. "
        "Routes are thin; shared use cases live in services; background jobs handle processing. Below sit five independent domain "
        "packages and the shared layer <b>Kadi</b>: OCR, redaction, extraction, entity resolution. Data is PostgreSQL plus packaged "
        "public reference data. Rules stay in their own packages, so each module is tested alone."], None, None),
    (11, "Deployment and data boundary", 30, [
        "Three Docker containers: web, API, database. The file is read in memory and dropped. Checks run on local data. Groq and "
        "Gmail are optional, used only if a key is set, and identifiers must be masked before text goes to the model. By default "
        "nothing leaves the machine."], "Default: nothing leaves the machine.", None),
    (13, "Mathematical model: formulae", 35, [
        "The system is S = inputs, outputs, functions, constraints, and every operation is polynomial. Two formulae to show. "
        "<b>Match confidence</b> is a noisy-OR of lexical, phonetic and semantic scores: lexical 0.8 and phonetic 1.0 give "
        "<b>0.916</b>. <b>Medicine price</b>: Rs 33 for 15 tablets is Rs 2.20 each; the NPPA ceiling with GST is Rs 2.15, so it is "
        "flagged."], "Two examples: 0.916, and Rs 2.20 vs Rs 2.15.", "Sanjali will explain the algorithms."),
])

SANJALI = ("Sanjali Paygude", "Part 3a: Two key algorithms", "Slides 15, 16 (hide 14)", [
    (15, "Algorithm 1: document ingestion", 45, [
        "Follow one upload. Is the user signed in and the file allowed? If not, refuse. Same digest already seen? Call it a "
        "duplicate. Then find text, from the PDF layer or OCR; if none, the job fails with a reason. Extract facts, with Groq if a "
        "key is set, otherwise a local parser. Resolve entities and keep a <b>masked excerpt, never the file</b>. If unsure, ask "
        "the user; if OCR is poor, a person transcribes. With consent, the checks run."], "File is never stored.", None),
    (16, "Algorithm 2: entity resolution", 45, [
        "Is 'Paracetamol' on the bill the same as on the prescription? A conflict like 500 mg against 650 mg always keeps them apart. "
        "We <b>merge only if confidence is at least 0.90 and three guards pass</b>. From 0.70 we <b>ask the user</b>. Otherwise "
        "it is new. The semantic score can only make us ask, never merge, because a false merge is worse than a missed one."],
     "Merge 0.90 plus guards. 0.70 to 0.90 asks.", "Anurag will continue."),
])

ANURAG = ("Anurag Pawar", "Part 3b: Bill audit, appeal chain, other modules", "Slides 17, 18, 19", [
    (17, "Algorithm 3: bill audit (BillNyay)", 40, [
        "<b>Matching refuses far more readily than it guesses.</b> Exact or whole-word match to a CGHS row, or the line is 'not "
        "benchmarked'. If rows disagree, refuse as ambiguous. Per-day or per-visit rates need a stated count. Then, if the charge is "
        "above rate times count, flag it with the difference and source. 'Above reference' is <b>not</b> overcharging; CGHS rates "
        "are a reference, not a cap for private hospitals."], "Refuse rather than guess.", None),
    (18, "Algorithm 4: five-agent appeal chain", 25, [
        "Five agents pass typed objects: Auditor, Clinician, Regulatory, Barrister, Judge. The Judge may ask for at most two "
        "revisions. The PDF carries a SHA-256 digest and an HMAC, which is an integrity check, not a digital signature. The user "
        "reviews every draft."], None, None),
    (19, "Algorithms 5 to 8: other four modules", 25, [
        "DawaCheck, BimaNyay, SchemeSetu and DaaviSetu each give a sourced finding, or say what they cannot decide: 'cannot "
        "compare', 'needs more information', 'verification needed', or a missing item."], None,
     "Viraj will show the sequence diagram."),
])

VIRAJ_2 = ("Viraj Jadhao", "Part 4: Sequence diagram", "Slide 21 (hide 20, 22)", [
    (21, "Sequence diagram: upload and processing", 30, [
        "The app uploads; the route checks owner and digest, saves a job and answers at once with <b>202</b>. A background job "
        "extracts, resolves and saves entities, then drops the file, while the app follows progress over a stream. It is "
        "asynchronous because OCR is slow on a CPU. The file exists only in memory."], None,
     "Raj will cover data and expected results."),
])

RAJ = ("Raj Janvekar", "Part 5: Data sets and expected results", "Slides 24, 26, 27, 29, 33 (hide 23, 25, 28, 30-32, 34)", [
    (24, "Data sets: reference data", 30, [
        "The system compares against government data: the 332-page CGHS schedule, from which we selected <b>48 benchmark rows</b>, "
        "NPPA ceiling prices for <b>11 formulations</b>, a 5-provision IRDAI law library, and two schemes, PM-JAY and MJPJAY. "
        "Anything outside this data is 'not benchmarked', <b>never estimated</b>."], "332 pages, 48 rows, 11 formulations.", None),
    (26, "Evaluation data sets", 20, [
        "Our test sets are synthetic and team-written: for example 78 bill lines, 52 medicine queries, 25 denial scenarios, 100 "
        "entity pairs and 259 prompt-injection strings. Real bills hold personal health information, so real documents come later, "
        "with consent."], "No real patient data.", None),
    (27, "Expected results", 30, [
        "Each module is expected to give a sourced finding, or say what it cannot determine. BillNyay: line-by-line difference from "
        "CGHS, else 'not benchmarked'. DawaCheck: unit price against the ceiling, else 'cannot compare'. DaaviSetu: readiness "
        "checklist. BimaNyay: a cited ground. SchemeSetu: provisional verdict with reasoning. Every output is a draft for the person "
        "to act on; <b>the system submits nothing</b>."], None, None),
    (29, "Outcome: BillNyay", 20, [
        "The screen shows total billed, the CGHS reference for compared lines, the amount above reference, and each flagged line "
        "with its source. Lines we cannot benchmark say so."], "Mock-up with sample data.", None),
    (33, "Outcome: DawaCheck", 15, [
        "Rs 33 for a strip of 15 is Rs 2.20 per tablet against Rs 2.15 with GST. If the unit count is unknown, it says 'cannot "
        "compare'."], None, "Viraj will now show the prototype."),
])

DEMO = ("Viraj Jadhao", "Part 6: Demo (3 minutes)", "Follow docs/academic/exam/demo-backup/RUNSHEET.md section 2 for setup", None)

ARYA_2 = ("Arya Chandak", "Part 7: Tests, targets, limits, conclusion", "Slides 35, 36, 37, 39, 40, 43 (hide 38, 41, 42)", [
    (35, "Planned test cases", 30, [
        "Testing is layered: unit, API, fault-injection, client and static checks. Three of the ten planned cases: a case opened "
        "without a session must be refused with 401; a bill line 'Appendectomy' must never be priced at the protective-kit rate; and "
        "after any upload, no copy of the file may exist on disk or in the database."], None, None),
    (36, "Evaluation measures", 25, [
        "We will measure mapping accuracy, extraction and anomaly F1, entity precision and recall, OCR error rates and response time. "
        "Targets: under <b>10 seconds</b>, over <b>95%</b> of draft statements grounded, under <b>2%</b> hallucinated. These are "
        "<b>targets, not measured results</b>."], "Targets, not results.", None),
    (37, "Advantages and limitations", 25, [
        "Advantages: one reading serves five checks, every finding names its source, it refuses instead of guessing, and files are not "
        "kept. Limitations: a curated subset of rates and two schemes, rules need expert review, accuracy depends on scan quality, "
        "redaction is not anonymisation, and the system drafts but never decides."], None, None),
    (39, "Conclusion", 35, [
        "In simple words. The problem: bills and insurance letters are hard to understand, and the rules that protect patients are "
        "public but hard to use. Our solution: one app that checks bills, medicine prices, denials and schemes, and shows where each "
        "answer comes from. Our promise: the file is not kept, and if the app is unsure it says so. The patient decides. Next: build, "
        "test, measure accuracy, and have experts check the rules."], None, None),
    (40, "Paper published", 10, ["No paper has been published or presented yet. One is in preparation."], None, None),
    (43, "Thank you", 10, ["Thank you. We are happy to take your questions; each of us will answer for our own block."], None, None),
])

DEMO_STEPS = [
    ("Say first (15 s)", "\"We have described the design. This is the prototype running locally on this laptop, on synthetic data only.\""),
    ("1. DEMO MODE banner (10 s)", "Show the banner. \"No real patient data, and no language-model key, so everything is rule-based.\""),
    ("2. Scenario A, BillNyay (60 s)", "Load Scenario A, open BillNyay, <b>Run the CGHS audit</b>. Expect billed Rs 1,47,750; reference Rs 50,050; "
     "above reference Rs 46,750. \"This is a difference from a reference, not a claim of overcharging.\""),
    ("3. Scenario D (30 s)", "Back to my cases, load Scenario D. Expect the red URGENT possible-stroke warning. \"A keyword safety floor, not a "
     "clinical assessment.\""),
    ("4. Scenario E, DaaviSetu (45 s)", "Load Scenario E, DaaviSetu, hospital desk, <b>Check documentation readiness</b>. Expect HbA1c and glucose "
     "found, renal function <b>not found</b>. \"Missing stays missing.\""),
    ("Close (10 s)", "\"Read once, check against dated sources, abstain when evidence is missing.\" Hand over to Arya."),
]

FAIL = ("If anything is slow or fails (over 20 s)", "Stop and play the backup video "
        "(docs/academic/exam/demo-backup/ArogyaRakshak_demo_backup.webm). Say: \"This is a recording made on this laptop, on the same "
        "synthetic data.\" Rate limit hit: wait 60 s, do not refresh. Never show or read the operator key.")

QA = [
    ("Which expert", "Question", "Short answer"),
    ("Arya", "Why not just use a chatbot?", "A chatbot can invent rates or rules. Our checks are deterministic on dated sources; the model is optional."),
    ("Arya", "How is this different from fraud detection?", "Fraud detection uses large institutional claim data. We check one patient's own document against published rules."),
    ("Arya", "What is the biggest limitation?", "A small curated set of reference data that must be kept current."),
    ("Viraj", "Is it P or NP? Do you use a vector database?", "All operations are polynomial. No vector database; the design needs none."),
    ("Viraj", "Which Expo version?", "Slides say SDK 52 (proposed); the prototype has since moved to about 58."),
    ("Sanjali", "Why not merge on embeddings?", "Similar names can be different drugs; a false merge is worse than a missed one."),
    ("Sanjali", "What is stored?", "Entities, amounts, a masked excerpt, warnings and a SHA-256 digest. Never the file."),
    ("Anurag", "Does it say the hospital overcharged?", "No. CGHS rates are a reference, not a cap for private hospitals."),
    ("Anurag", "What is signed in the appeal PDF?", "A SHA-256 digest and an HMAC; not a digital-signature certificate."),
    ("Raj", "Why only 48 rows? Why synthetic data?", "Each row is checked against the source page, and coverage will grow. Real bills need consent."),
]


def build(path):
    doc = BaseDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                          bottomMargin=17 * mm, title="ArogyaRakshak - Exam Presentation Script (15 min)", author="Group C2")
    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")],
                                       onPage=footer)])
    parts = [ARYA_1, VIRAJ_1, SANJALI, ANURAG, VIRAJ_2, RAJ, DEMO, ARYA_2]
    slide_secs = sum(s[2] for p in parts if p[3] for s in p[3])
    total = slide_secs + 170
    story = [P("ArogyaRakshak", H1),
             P("15-minute presentation script", ParagraphStyle("t2", parent=H1, fontSize=15, leading=19, textColor=GREY)),
             P("BE Project Stage-I exam, 10 December 2026. Group C2. Guide: Prof. Dr. Deipali V. Gore.", BODY), Spacer(1, 6),
             P("Who speaks when", SL)]
    rows = [[P("Speaker", CELLW), P("Part", CELLW), P("Slides to present", CELLW), P("Time", CELLW)]]
    for who, part, sl, items in parts:
        secs = 170 if items is None else sum(s[2] for s in items)
        rows.append([P(who, CELLB), P(part, CELL), P(sl.split(" (")[0] if items else "demo", CELL), P(fmt_time(secs), CELL)])
    rows.append([P("Total", CELLB), P("", CELL), P("", CELL), P(f"about {total // 60} min {total % 60:02d} s", CELLB)])
    t = Table(rows, colWidths=[34 * mm, 78 * mm, 38 * mm, 24 * mm], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), DEEP), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT]),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story += [t, Spacer(1, 6)]

    story.append(P("What was cut", SL))
    for tip in [
        "<b>Hide these 18 slides</b> in PowerPoint (right-click, Hide Slide) so nobody clicks past them: 2, 4, 6, 7, 12, 14, 20, 22, 23, "
        "25, 28, 30, 31, 32, 34, 38, 41, 42. The other 25 are presented. Slide 5 covers the whole literature survey (5 to 7). "
        "Hidden slides stay in the file for questions.",
        "Skipped slides are still fair game for examiners: the full 49-minute script has notes for every slide.",
        "Same ground rules: the slides describe the <b>proposed design, targets and mock-ups</b>. Do not say \"we measured\". Never quote the base "
        "paper's results. Never say a hospital or insurer broke the law.",
        "Numbers to know: 43.4%; 332 pages; 48 rows; 11 formulations; merge at 0.90, ask at 0.70; 0.916; Rs 2.20 vs Rs 2.15; targets under "
        "10 s, over 95%, under 2%.",
    ]:
        story.append(P("&bull; " + tip, BODY))

    for who, part, sl, items in parts:
        story += [PageBreak() if False else Spacer(1, 10), KeepTogether([header_bar(f"{who}: {part}", sl)])]
        if items is None:
            story.append(Spacer(1, 4))
            rows = [[P("Step", CELLW), P("What to do and say", CELLW)]]
            for a, b in DEMO_STEPS:
                rows.append([P(a, CELLB), P(b, CELL)])
            dt = Table(rows, colWidths=[46 * mm, 128 * mm], repeatRows=1)
            dt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), DEEP), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT]),
                                    ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
            ft = Table([[P(FAIL[0], CELLW)], [P(FAIL[1], CELL)]], colWidths=[174 * mm])
            ft.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), AMBER), ("BACKGROUND", (0, 1), (-1, 1), SOFT),
                                    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
            story += [dt, Spacer(1, 6), ft]
            continue
        for s in items:
            story.append(KeepTogether(slide_block(s)))

    story += [PageBreak(), P("Likely questions: who answers", SL)]
    rows = [[P(c, CELLW) for c in QA[0]]]
    for r in QA[1:]:
        rows.append([P(r[0], CELLB), P(r[1], CELL), P(r[2], CELL)])
    qt = Table(rows, colWidths=[24 * mm, 56 * mm, 94 * mm], repeatRows=1)
    qt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), DEEP), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, SOFT]),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story.append(qt)
    doc.build(story)


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "ArogyaRakshak_Exam_Presentation_Script_15min.pdf"
    build(out)
    print(out)
