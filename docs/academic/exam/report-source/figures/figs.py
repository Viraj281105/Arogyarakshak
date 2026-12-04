"""All report figures. Black Times New Roman, white or very light grey fills.
Usage: python figs.py <outdir>   (writes <outdir>/src/*.html and <outdir>/png/*.png)"""
import sys
from svglib import *

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
T, S = 18, 16          # title and line sizes on a 960 px wide canvas


def bx(f, x, y, w, h, title, lines=(), fill=WHITE, dash=False, fs=T, lfs=S):
    f.box(x, y, w, h, title, list(lines), fill=fill, fs=fs, lfs=lfs, dash=dash)


def lab(f, x, y, s, anchor="middle", fs=15):
    f.label(x, y, s, fs, GRAPH, anchor)


def ell(f, cx, cy, rx, ry, lines, fill=WHITE, fs=16):
    f.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="#000" stroke-width="1.4"/>')
    y = cy - (len(lines) - 1) * (fs + 2) / 2 + fs / 3
    for i, s in enumerate(lines):
        f.text(cx, y + i * (fs + 2), s, fs)


def store(f, x, y, w, name):
    f.rect(x, y, w, 36, "#F2F2F2", "none", 0, 0)
    f.line(x, y, x + w, y, arrow=False)
    f.line(x, y + 36, x + w, y + 36, arrow=False)
    f.text(x + w / 2, y + 24, name, 16)


def actor(f, x, y, name):
    f.add(f'<circle cx="{x}" cy="{y}" r="11" fill="none" stroke="#000" stroke-width="1.6"/>')
    f.add(f'<path d="M{x} {y+11} L{x} {y+42} M{x-18} {y+22} L{x+18} {y+22} M{x} {y+42} L{x-14} {y+64} '
          f'M{x} {y+42} L{x+14} {y+64}" stroke="#000" stroke-width="1.6" fill="none"/>')
    for i, part in enumerate(name.split("\n")):
        f.text(x, y + 84 + i * 18, part, 16, weight="600")


def fig_problem():
    f = Fig(960, 300)
    steps = [("Admission", "treatment begins", None), ("Pre-authorisation", "form, documents", "DaaviSetu"),
             ("Itemised bill", "fair rates?", "BillNyay"), ("Claim denied", "grounds, dates?", "BimaNyay"),
             ("Medicines", "within ceiling?", "DawaCheck")]
    for i, (t, s, m) in enumerate(steps):
        x = 10 + i * 192
        bx(f, x, 20, 172, 80, t, [s], fill=WHITE if m is None else "#F2F2F2", fs=17, lfs=15)
        if m:
            f.pill(x + 34, 115, m, fs=16)
        if i < 4:
            f.line(x + 172, 60, x + 192, 60)
    bx(f, 10, 170, 940, 70, "Is the family covered by PM-JAY or MJPJAY at all?", ["SchemeSetu"])
    f.text(480, 278, "Kadi connects the steps: one case, read once.", 17, italic=True)
    return f.save("fig_problem", OUT)


def fig_method():
    f = Fig(960, 220)
    st = [("Plan", "issue, milestone"), ("Build", "small change"), ("Test", "unit, contract"),
          ("Verify", "stack, browser"), ("Audit", "adversarial review"), ("Record", "ADR, changelog")]
    for i, (t, a) in enumerate(st):
        x = 10 + i * 160
        bx(f, x, 30, 140, 80, t, [a], fill="#F2F2F2" if i % 2 == 0 else WHITE, lfs=15)
        if i < 5:
            f.line(x + 140, 70, x + 160, 70)
    f.path([(880, 110), (880, 170), (80, 170), (80, 110)], dash=True)
    lab(f, 480, 176, "next increment: audit findings return to the backlog as issues", fs=17)
    return f.save("fig_method", OUT)


def fig_dfd0():
    f = Fig(960, 430)
    ell(f, 480, 210, 130, 80, ["0", "ArogyaRakshak", "decision support"], "#F2F2F2", 18)
    bx(f, 10, 170, 170, 80, "Patient")
    bx(f, 780, 170, 170, 80, "Reviewer")
    bx(f, 230, 10, 200, 60, "Public publishers")
    bx(f, 530, 10, 220, 60, "Groq (optional)")
    bx(f, 380, 360, 200, 60, "E-mail (optional)")
    f.line(180, 195, 352, 195); lab(f, 266, 187, "documents, facts")
    f.line(352, 230, 182, 230); lab(f, 266, 250, "findings, drafts")
    f.line(608, 195, 778, 195); lab(f, 694, 187, "items to review")
    f.line(778, 230, 610, 230); lab(f, 694, 250, "decisions")
    f.line(340, 70, 415, 138); lab(f, 340, 112, "rates, rules")
    f.line(550, 132, 600, 72, both=True); lab(f, 590, 112, "text, extraction", "start")
    f.line(480, 290, 480, 358); lab(f, 492, 330, "account links", "start")
    return f.save("fig_dfd0", OUT)


def fig_dfd1():
    f = Fig(960, 620)
    bx(f, 10, 260, 120, 70, "Patient")
    for x, y, t, ry in [(330, 55, ["1.0", "Account, case,", "consent"], 48), (330, 185, ["2.0", "Ingest and", "resolve"], 48),
                        (330, 315, ["3.0", "Audit bill", "and price"], 48), (330, 445, ["4.0", "Denial, scheme,", "pre-auth"], 48),
                        (610, 560, ["5.0", "Draft and track"], 40)]:
        ell(f, x, y, 105, ry, t, "#F2F2F2")
    store(f, 650, 37, 300, "D1  Users and sessions")
    store(f, 650, 177, 300, "D2  Case, entities, results")
    store(f, 650, 317, 300, "D3  Reference rates and rules")
    store(f, 650, 437, 300, "D4  Drafts and actions")
    f.line(435, 55, 648, 55, both=True); lab(f, 540, 47, "credentials")
    f.line(435, 185, 648, 190); lab(f, 540, 178, "entities, excerpt")
    f.line(648, 205, 428, 297); lab(f, 535, 252, "case facts")
    f.line(648, 335, 437, 320); lab(f, 545, 317, "rates")
    f.line(648, 350, 428, 428); lab(f, 565, 390, "rules")
    f.line(640, 522, 710, 475); lab(f, 690, 505, "drafts, status", "start")
    f.line(425, 468, 525, 535); lab(f, 490, 495, "verdicts", "start")
    for y, s in ((55, "sign-in"), (185, "file"), (315, "query"), (445, "facts")):
        f.path([(130, 295), (150, 295), (150, y), (223, y)])
        lab(f, 160, y - 8, s, "start")
    f.path([(505, 560), (70, 560), (70, 332)]); lab(f, 270, 552, "findings, drafts, explanations")
    bx(f, 10, 5, 110, 40, "E-mail", fs=16)
    f.line(223, 35, 122, 25, dash=True)
    bx(f, 450, 95, 130, 44, "Groq", fs=16)
    f.line(450, 125, 400, 152, both=True, dash=True); lab(f, 440, 160, "text", "start")
    bx(f, 740, 240, 190, 44, "Public publishers", fs=16)
    f.line(835, 284, 835, 316); lab(f, 845, 305, "rates, rules", "start")
    bx(f, 830, 548, 120, 50, "Reviewer", fs=16)
    f.line(716, 570, 828, 573, both=True); lab(f, 772, 592, "reviews")
    return f.save("fig_dfd1", OUT)


def fig_dfd2():
    f = Fig(960, 500)
    bx(f, 10, 40, 130, 70, "Patient")
    for x, y, t in [(260, 75, ["2.1", "Validate", "and digest"]), (500, 75, ["2.2", "Read text", "or OCR"]),
                    (750, 75, ["2.3", "Extract", "entities"]), (750, 270, ["2.4", "Mask and", "build mentions"]),
                    (500, 270, ["2.5", "Resolve", "entities"]), (260, 270, ["2.6", "Save and", "trigger checks"])]:
        ell(f, x, y, 90, 52, t, "#F2F2F2")
    f.line(140, 75, 168, 75); lab(f, 154, 62, "file")
    f.line(350, 75, 408, 75); lab(f, 380, 62, "bytes")
    f.line(590, 75, 658, 75); lab(f, 624, 62, "text")
    f.line(750, 127, 750, 216); lab(f, 740, 178, "entities", "end")
    f.line(658, 270, 592, 270); lab(f, 625, 258, "mentions")
    f.line(408, 270, 352, 270); lab(f, 380, 258, "merges")
    bx(f, 750, 390, 190, 70, "Groq (optional)")
    f.line(820, 103, 880, 388, both=True, dash=True); lab(f, 872, 300, "text", "start")
    store(f, 150, 410, 440, "D2  Case facts, digests, jobs, decisions")
    f.line(260, 322, 260, 408); lab(f, 270, 370, "records", "start")
    f.line(480, 408, 490, 324); lab(f, 495, 370, "candidates", "start")
    bx(f, 10, 235, 120, 70, "Person")
    f.path([(500, 218), (500, 165), (70, 165), (70, 233)], dash=True); lab(f, 300, 160, "unsure merges, unclear readings")
    return f.save("fig_dfd2", OUT)


def fig_usecase():
    f = Fig(960, 690)
    f.rect(150, 10, 660, 665, "#FBFBFB", "#000", 10)
    f.text(480, 36, "ArogyaRakshak", 18, weight="700")
    left = ["Sign up and sign in", "Create case, choose consent", "Upload a document", "Audit a hospital bill",
            "Check a medicine price", "Check a claim denial", "Check scheme eligibility", "Prepare pre-auth form",
            "Draft appeal or grievance", "Track actions; delete data"]
    for i, s in enumerate(left):
        ell(f, 330, 75 + i * 62, 150, 24, [s])
    right = [("Review delegated evidence", 130), ("Confirm a clinical fact", 220), ("Transcribe unclear text", 340),
             ("Approve safety rules", 460), ("Load demo scenarios", 590)]
    for s, y in right:
        ell(f, 645, y, 140, 24, [s])
    actor(f, 60, 290, "Patient or\ncaregiver")
    for i in range(10):
        f.line(80, 330, 180, 75 + i * 62, arrow=False, sw=1)
    for name, y, idx in [("Clinical\nreviewer", 120, (0, 1)), ("Pharmacist or\ntranscriber", 285, (2,)),
                         ("Safety board\nmember", 420, (3,)), ("Demo\noperator", 555, (4,))]:
        actor(f, 885, y - 30, name)
        for j in idx:
            f.line(865, y, 785, right[j][1], arrow=False, sw=1)
    return f.save("fig_usecase", OUT)


def fig_arch():
    f = Fig(960, 650)
    f.group(10, 10, 940, 110, "Clients", fs=16)
    bx(f, 30, 40, 440, 66, "Web: Next.js 16.4, React 19", ["public site, workspace, review page"])
    bx(f, 490, 40, 440, 66, "Mobile: Expo SDK 52", ["sign-in, camera, five modules"])
    f.line(480, 120, 480, 150, both=True)
    lab(f, 492, 142, "REST and SSE; session cookie or bearer token", "start")
    f.group(10, 150, 940, 180, "API: FastAPI modular monolith, one process", fs=16)
    bx(f, 30, 182, 280, 62, "Middleware, sign-in", ["rate limit, headers, logs"])
    bx(f, 330, 182, 340, 62, "Routes /api/v1/<module>", ["113 paths, 126 operations"])
    bx(f, 690, 182, 240, 62, "Access control", ["owner only; consent"])
    bx(f, 30, 256, 440, 62, "Application services", ["ingestion, audit, appeal, accounts"], fill="#EDEDED")
    bx(f, 490, 256, 440, 62, "Background work", ["jobs, triggers, 90-day purge"], fill="#EDEDED")
    f.line(480, 330, 480, 355)
    f.group(10, 355, 940, 160, "Domain packages (no web framework)", fs=16)
    for i, n in enumerate(["BillNyay", "DaaviSetu", "BimaNyay", "SchemeSetu", "DawaCheck"]):
        bx(f, 30 + i * 182, 388, 170, 42, n)
    bx(f, 30, 442, 902, 62, "Kadi shared layer",
       ["OCR, extraction, redaction, resolution, review, explanations, action rules"], fill="#F2F2F2")
    bx(f, 10, 540, 300, 100, "PostgreSQL 16", ["33 tables", "Alembic migrations"], fill="#F4F4F4")
    bx(f, 325, 540, 310, 100, "Reference tables", ["CGHS 48 rows, NPPA 11", "scheme criteria, law library"], fill="#F4F4F4")
    bx(f, 650, 540, 300, 100, "Optional external", ["Groq, Hugging Face,", "Gmail"], dash=True)
    f.line(160, 515, 160, 540, both=True)
    f.line(480, 515, 480, 540)
    f.line(800, 515, 800, 540, dash=True)
    return f.save("fig_arch", OUT)


def fig_layers():
    f = Fig(960, 390)
    bx(f, 260, 10, 440, 64, "Route modules", ["never import each other"])
    bx(f, 260, 104, 440, 64, "Application services", ["shared use cases"], fill="#EDEDED")
    bx(f, 10, 104, 200, 64, "Infrastructure", ["models, auth"], fill="#F4F4F4")
    f.line(480, 74, 480, 104)
    f.line(320, 74, 180, 104)
    f.line(260, 136, 212, 136)
    for i, n in enumerate(["billnyay", "daavisetu", "bimanyay", "schemesetu", "dawacheck"]):
        x = 10 + i * 192
        bx(f, x, 215, 172, 48, n)
        f.line(x + 86, 263, x + 86, 300)
    f.line(480, 168, 480, 215)
    f.line(400, 168, 130, 215)
    f.line(560, 168, 830, 215)
    bx(f, 10, 300, 940, 52, "kadi (shared; imports no domain module)", fill="#F2F2F2")
    f.text(480, 378, "Arrows show permitted imports. Domain modules never import each other.", 16, italic=True)
    return f.save("fig_layers", OUT)


def fig_sequence():
    f = Fig(960, 640)
    for n, x in [("Client", 70), ("API route", 250), ("Job record", 420), ("Kadi", 570), ("Modules", 720), ("Database", 880)]:
        bx(f, x - 65, 10, 130, 40, n, fill="#F2F2F2", fs=17)
        f.line(x, 50, x, 630, color="#777777", sw=1, dash=True, arrow=False)
    steps = [(70, 250, 82, "create case (consent)"), (250, 70, 114, "case id"),
             (70, 250, 146, "upload file"), (250, 420, 178, "create job"), (250, 70, 210, "202 Accepted"),
             (250, 570, 244, "background task; bytes in memory"), (570, 570, 276, "read, extract, redact"),
             (570, 880, 322, "persist entities"), (570, 720, 354, "consented triggers"), (720, 880, 386, "store results"),
             (570, 420, 418, "job completed"), (70, 250, 452, "open progress stream"), (250, 70, 486, "stage events"),
             (70, 250, 520, "request result"), (250, 720, 554, "run module"), (720, 880, 586, "read case"),
             (250, 70, 618, "findings, explanations")]
    for a, b, y, s in steps:
        if a == b:
            f.path([(a, y - 4), (a + 40, y - 4), (a + 40, y + 12), (a + 4, y + 12)])
            lab(f, a + 48, y + 9, s, "start")
        else:
            f.line(a + (5 if b > a else -5), y, b - (5 if b > a else -5), y, dash=(b < a))
            lab(f, (a + b) / 2, y - 6, s)
    return f.save("fig_sequence", OUT)


def fig_erd():
    f = Fig(960, 625)

    def ent(x, y, name, cols, w=260):
        h = 32 + 21 * len(cols) + 8
        f.rect(x, y, w, h, WHITE, "#000", 4, 1.4)
        f.rect(x, y, w, 32, "#EDEDED", "#000", 4, 1.4)
        f.text(x + w / 2, y + 22, name, 17, weight="700")
        for i, c in enumerate(cols):
            f.text(x + 10, y + 52 + 21 * i, c, 15.5, "start")

    ent(10, 10, "kadi_users", ["PK id", "email (unique)", "password_hash"])
    ent(10, 150, "kadi_sessions", ["PK id, FK user_id", "token_hash, expires_at"])
    ent(350, 10, "kadi_cases", ["PK id", "FK owner_user_id", "consent_opt_in", "total_charged, expires_at"])
    ent(690, 10, "kadi_case_entities", ["PK, FK case_id", "PK, FK entity_id"])
    ent(690, 120, "kadi_entities", ["PK id", "entity_type, name", "value, metadata (JSON)"])
    ent(10, 270, "kadi_case_documents", ["PK id, FK case_id", "sha256 digest only"])
    ent(10, 390, "kadi_resolution_decisions", ["PK id, FK case_id", "decision, status"])
    ent(10, 510, "kadi_document_jobs", ["PK id, FK case_id", "state, stage"])
    ent(350, 250, "kadi_module_insights", ["PK id, FK case_id", "module, check, result"])
    ent(350, 370, "kadi_case_actions", ["PK id, FK case_id", "status, amounts"])
    ent(350, 490, "kadi_case_action_events", ["PK id, FK action_id", "event, date"])
    ent(690, 250, "billnyay_appeals", ["PK id, FK case_id (unique)", "letter, pdf, signature"])
    ent(690, 370, "daavisetu_claims", ["PK id, FK case_id (unique)", "form data"])
    ent(690, 490, "kadi_clinical_reviews", ["PK id, FK case_id", "FK reviewer, status"])
    f.line(140, 150, 140, 113, arrow=False); lab(f, 150, 137, "N : 1", "start")
    f.line(270, 60, 350, 60, arrow=False); lab(f, 310, 52, "1 : N")
    f.line(610, 50, 690, 50, arrow=False); lab(f, 650, 42, "1 : N")
    f.line(820, 84, 820, 120, arrow=False); lab(f, 830, 108, "N : 1", "start")
    f.path([(350, 100), (310, 100), (310, 550), (270, 550)], arrow=False)
    for y in (310, 430):
        f.line(270, y, 310, y, arrow=False)
    f.line(310, 290, 350, 290, arrow=False)
    f.line(310, 410, 350, 410, arrow=False)
    lab(f, 310, 200, "1 : N")
    f.line(480, 452, 480, 490, arrow=False); lab(f, 490, 477, "1 : N", "start")
    f.path([(610, 100), (650, 100), (650, 530), (690, 530)], arrow=False)
    f.line(650, 290, 690, 290, arrow=False)
    f.line(650, 410, 690, 410, arrow=False)
    lab(f, 650, 200, "1 : N")
    f.text(480, 610, "14 of the 33 tables are shown.", 15, italic=True)
    return f.save("fig_erd", OUT)


def fig_security():
    f = Fig(960, 400)
    stages = [("Rate limit", "429 if exceeded"), ("Sign-in", "401 if no session"), ("Ownership", "own cases only"),
              ("Consent", "cross-module reads"), ("Service", "module logic")]
    for i, (n, s) in enumerate(stages):
        x = 10 + i * 192
        bx(f, x, 40, 172, 80, n, [s], fill="#F2F2F2" if 0 < i < 4 else WHITE, lfs=15)
        if i < 4:
            f.line(x + 172, 80, x + 192, 80)
    f.group(10, 150, 940, 140, "Data minimisation on every path", fs=16)
    items = [("No file stored", "bytes in memory"), ("Redaction", "stored excerpt"), ("Digest only", "SHA-256"),
             ("Erasure", "delete; 90 days"), ("Logs", "no case input"), ("Screening", "injection marks")]
    for i, (n, s) in enumerate(items):
        bx(f, 22 + i * 154, 190, 146, 75, n, [s], fs=16, lfs=14)
    bx(f, 10, 310, 940, 70, "Open gap: with a Groq key, up to 6,000 characters reach the provider unmasked",
       ["Local deployment only; transport security and a data-protection review come first"], dash=True, fs=17, lfs=15)
    return f.save("fig_security", OUT)


def fig_deploy():
    f = Fig(960, 380)
    f.group(10, 10, 460, 360, "Supported: local Docker Compose", fs=16)
    bx(f, 30, 50, 200, 70, "web", ["127.0.0.1:3000"])
    bx(f, 250, 50, 200, 70, "api (1 worker)", ["127.0.0.1:8000"])
    bx(f, 250, 170, 200, 70, "PostgreSQL 16", ["local only"], fill="#F4F4F4")
    bx(f, 30, 170, 200, 70, "Model cache", ["optional volume"], dash=True)
    f.line(230, 85, 250, 85)
    f.line(350, 120, 350, 170, both=True)
    bx(f, 30, 270, 420, 75, "Optional observability override", ["metrics, logs, traces; nothing sent out"], dash=True, lfs=15)
    f.group(490, 10, 460, 360, "Validated only: Kubernetes", dash=True, fs=16)
    bx(f, 510, 50, 420, 70, "kustomize base and example overlay", ["rendered and policy-tested in CI"], dash=True)
    bx(f, 510, 140, 200, 70, "api Deployment", ["one replica"], dash=True)
    bx(f, 730, 140, 200, 70, "Probes", ["live, ready"], dash=True)
    bx(f, 510, 230, 420, 70, "Migration job", ["alembic upgrade head"], dash=True)
    f.text(720, 345, "Not deployed anywhere.", 17, italic=True)
    return f.save("fig_deploy", OUT)


def fig_kadi():
    f = Fig(960, 430)
    st = [("1 Read", ["PDF text layer", "or image OCR"]), ("2 Line items", ["one parser;", "rupee formats"]),
          ("3 Extract", ["Groq model or", "heuristic"]), ("4 Ground", ["medicine lines;", "redact excerpt"]),
          ("5 Resolve", ["merge, ask", "or new"]), ("6 Persist", ["save; consented", "checks"])]
    f.text(10, 22, "THE FILE STAYS IN MEMORY AND IS NEVER WRITTEN TO DISK", 16, "start", weight="700")
    for i, (t, ls) in enumerate(st):
        x = 10 + i * 160
        bx(f, x, 40, 140, 110, t, ls, fill="#F2F2F2" if i % 2 == 0 else WHITE, fs=17, lfs=15)
        if i < 5:
            f.line(x + 140, 95, x + 160, 95)
    bx(f, 10, 190, 460, 100, "Uncertain OCR reading of a medicine",
       ["transcription task (no image);", "price check held until two readings agree"], lfs=15)
    bx(f, 490, 190, 460, 100, "Safety screening", ["prompt-injection markers;", "approved red-flag rules raise a card"], lfs=15)
    f.line(80, 150, 80, 190)
    f.line(560, 150, 560, 190)
    bx(f, 10, 320, 940, 95, "Also in Kadi", ["FHIR R4 bundle import, case timeline, case graph, explanation type, review layer,",
                                              "action tracking rules, resilient model client, privacy leaf package"], fill="#FBFBFB")
    return f.save("fig_kadi", OUT)


def fig_resolution():
    f = Fig(960, 420)
    bx(f, 10, 160, 140, 80, "Mention", ["same case,", "same type"], lfs=15)
    for i, (t, s) in enumerate([("Lexical, w 0.9", "edit distance, tokens"), ("Phonetic, w 0.7", "Indic phonetic key"),
                                ("Semantic, w 0.5", "IndicSBERT, optional")]):
        y = 60 + i * 105
        bx(f, 190, y, 220, 78, t, [s], fill="#F2F2F2", dash=(i == 2), lfs=15)
        f.path([(150, 200), (170, 200), (170, y + 39), (190, y + 39)])
        f.path([(410, y + 39), (430, y + 39), (430, 204), (450, 204)])
    bx(f, 450, 164, 180, 80, "Noisy-OR", ["confidence c"])
    bx(f, 440, 20, 200, 105, "Hard guards", ["strength, form,", "side, variant,", "hyper or hypo"], dash=True, lfs=15)
    f.line(540, 125, 540, 164)
    for i, (t, s) in enumerate([("MERGE", "c at least 0.90, no semantic"), ("ASK THE PERSON", "c 0.70, semantic 0.80, or 2+"),
                                ("NEW ENTITY", "otherwise, or guard conflict")]):
        y = 60 + i * 105
        bx(f, 680, y, 270, 78, t, [s], lfs=15)
        f.path([(630, 204), (655, 204), (655, y + 39), (680, y + 39)])
    f.text(480, 400, "The person's answers may recalibrate the thresholds, within bounds.", 16, italic=True)
    return f.save("fig_resolution", OUT)


def fig_billnyay():
    f = Fig(960, 510)
    f.text(10, 22, "DETERMINISTIC AUDIT", 17, "start", weight="700")
    for i, (t, ls) in enumerate([("Bill lines", ["from Kadi"]), ("Match", ["48 CGHS rows,", "whole words"]),
                                 ("Rate basis", ["stated count", "needed"]), ("Verdict", ["within, above,", "bundled, none"]),
                                 ("ICD-10 check", ["plausibility", "only"])]):
        x = 10 + i * 192
        bx(f, x, 40, 172, 100, t, ls, lfs=15)
        if i < 3:
            f.line(x + 172, 90, x + 192, 90)
    f.text(10, 190, "APPEAL DRAFTING CHAIN (model or offline template)", 17, "start", weight="700")
    for i, (t, s) in enumerate([("Auditor", "dispute facts"), ("Clinician", "rationale"), ("Regulatory", "law library"),
                                ("Barrister", "three languages"), ("Judge", "fixed checks")]):
        x = 10 + i * 192
        bx(f, x, 210, 172, 80, t, [s], fill="#F2F2F2", lfs=15)
        if i < 4:
            f.line(x + 172, 250, x + 192, 250)
    f.path([(850, 290), (850, 325), (660, 325), (660, 290)], dash=True); lab(f, 755, 330, "revise (bounded)")
    f.path([(930, 290), (930, 375)])
    bx(f, 600, 375, 350, 80, "Appeal PDF", ["digest and HMAC; web and mobile"], lfs=15)
    bx(f, 10, 370, 560, 125, "Open defect on the fallback path",
       ["canned DEN-999 denial facts can appear;", "only denial_facts_extracted = false marks them"], dash=True)
    return f.save("fig_billnyay", OUT)


def fig_scheme_ready():
    f = Fig(960, 420)
    f.group(10, 10, 460, 400, "SchemeSetu", fs=16)
    bx(f, 30, 45, 200, 75, "State", ["income not used"])
    bx(f, 250, 45, 200, 75, "Normaliser", ["spellings, cities"], fill="#F2F2F2")
    f.line(230, 82, 250, 82)
    bx(f, 30, 160, 200, 90, "PM-JAY", ["always", "verification needed"])
    bx(f, 250, 160, 200, 90, "MJPJAY", ["follows state of", "residence"])
    f.path([(350, 120), (350, 140), (130, 140), (130, 160)])
    f.line(350, 120, 350, 160)
    bx(f, 30, 290, 420, 100, "Verdict, trace, sources", ["provisional ranking;", "open: Mumbai trace mismatch"], fill="#F2F2F2")
    f.line(130, 250, 130, 290)
    f.line(350, 250, 350, 290)
    f.group(490, 10, 460, 400, "DaaviSetu", fs=16)
    bx(f, 510, 45, 200, 75, "Case facts", ["from Kadi"])
    bx(f, 730, 45, 200, 75, "Playbook", ["institution private"])
    bx(f, 510, 160, 420, 90, "Checklist", ["present, missing,", "needs clinical confirmation"], fill="#F2F2F2")
    f.line(610, 120, 610, 160)
    f.line(830, 120, 830, 160)
    bx(f, 510, 290, 200, 100, "Reviewer", ["confirms clinical", "facts"])
    bx(f, 730, 290, 200, 100, "Package", ["PDF and ZIP;", "never submits"])
    f.line(610, 250, 610, 290)
    f.line(830, 250, 830, 290)
    return f.save("fig_scheme_ready", OUT)


def fig_bimanyay():
    f = Fig(960, 430)
    bx(f, 10, 20, 260, 95, "Denial facts", ["category, months of cover,", "fraud alleged, clause cited"], lfs=15)
    bx(f, 300, 20, 280, 95, "Two grounds only", ["moratorium (para 13);", "no policy term (17(b))"], fill="#F2F2F2", lfs=15)
    f.line(270, 67, 300, 67)
    for i, t in enumerate(["GROUNDS_FOUND", "NEEDS_MORE_INFORMATION", "NO_GROUNDS_FOUND"]):
        y = 8 + i * 46
        bx(f, 630, y, 320, 38, t, fs=16)
        f.path([(580, 67), (605, 67), (605, y + 19), (630, y + 19)])
    bx(f, 10, 170, 940, 75, "Drafts in English, Hindi and Marathi",
       ["grievance officer, Bima Bharosa, Insurance Ombudsman; they allege only a ground that was found"], lfs=15)
    f.line(440, 115, 440, 170)
    f.line(60, 325, 920, 325, sw=2.5)
    for x, d, t in [(130, "Day 0", "representation"), (390, "Day 15", "insurer window"), (630, "Day 30", "portal window"),
                    (840, "Within 1 year", "Ombudsman")]:
        f.add(f'<circle cx="{x}" cy="325" r="8" fill="#fff" stroke="#000" stroke-width="3"/>')
        f.text(x, 303, d, 17, weight="700")
        f.text(x, 357, t, 16)
    f.text(480, 405, "The 15-day periods are not yet verified against a source.", 16, italic=True)
    return f.save("fig_bimanyay", OUT)


def fig_pricebasis():
    f = Fig(960, 330)
    bx(f, 10, 110, 150, 80, "Medicine", ["entry"])
    bx(f, 190, 110, 170, 80, "Trust gate", ["settled reading?"], dash=True, lfs=15)
    bx(f, 390, 110, 180, 80, "Find basis", ["stated, never", "assumed"], fill="#F2F2F2", lfs=15)
    bx(f, 620, 20, 330, 90, "Per-unit price", ["compare with ceiling plus 5% GST:", "within or above"], lfs=15)
    bx(f, 620, 190, 330, 90, "CANNOT_COMPARE", ["unknown or contradictory basis,", "other form or strength"], dash=True, lfs=15)
    f.line(160, 150, 190, 150)
    f.line(360, 150, 390, 150)
    f.path([(570, 150), (595, 150), (595, 65), (620, 65)])
    f.path([(570, 150), (595, 150), (595, 235), (620, 235)])
    f.text(480, 315, "Example: ₹33 for 15 tablets is ₹2.20 a tablet; ceiling ₹2.05, ₹2.15 with GST: above.", 16, italic=True)
    return f.save("fig_pricebasis", OUT)


def fig_gantt():
    f = Fig(960, 420)
    months = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr"]
    x0, x1 = 360, 950
    mw = (x1 - x0) / 10
    for i, m in enumerate(months):
        f.rect(x0 + i * mw, 10, mw, 30, "#F2F2F2", "#000", 0, 0.8)
        f.text(x0 + i * mw + mw / 2, 31, m, 16, weight="600")
    f.text(x0 - 10, 31, "July 2026 to April 2027", 16, "end")

    def pos(mo, day):
        return x0 + (mo + (day - 1) / 31) * mw
    rows = [("Phase 0: scoping, scaffold", (0, 14), (1, 9), "done"), ("Phase 1: Kadi, modules, CI", (0, 24), (1, 18), "done"),
            ("Phase 2: BimaNyay, mobile", (1, 18), (2, 13), "done"), ("Phase 3: resolution, triggers", (1, 25), (2, 13), "done"),
            ("Clinical review and safety", (2, 16), (2, 27), "done"), ("Phase 4: hardening, evaluation", (2, 15), (5, 10), "active"),
            ("Accounts, redesign, outcomes", (4, 1), (4, 30), "done"), ("Partial project report", (4, 1), (5, 10), "active"),
            ("Real-data validation, review", (6, 1), (7, 28), "plan"), ("Deployment decision, demo", (7, 1), (8, 31), "plan"),
            ("Final report and submission", (8, 15), (9, 30), "plan")]
    for i, (n, a, b, s) in enumerate(rows):
        y = 52 + i * 30
        f.text(x0 - 10, y + 17, n, 16, "end")
        f.rect(pos(*a), y + 3, max(6, pos(*b) - pos(*a)), 18, {"done": "#B3B3B3", "active": "#E6E6E6", "plan": WHITE}[s],
               "#000", 3, 1.2, dash=(s == "plan"))
    tx = pos(5, 4)
    f.line(tx, 40, tx, 386, sw=1.4, dash=True, arrow=False)
    f.text(tx, 404, "4 Dec 2026", 15)
    f.text(10, 404, "grey: complete;  light: in progress;  dashed: planned", 15, "start")
    return f.save("fig_gantt", OUT)


def fig_eval():
    rows = [("Procedure and medicine extraction F1", 1.000), ("Billing anomaly, line F1", 0.952), ("Medicine mapping accuracy", 0.942),
            ("Letter grounding detector F1", 0.938), ("Benchmark mapping accuracy", 0.923), ("Entity merge F1 (lexical and phonetic)", 0.843),
            ("Passage retrieval MRR (not used)", 0.607), ("Appeal completeness", 0.551), ("Denial scenarios fully correct", 0.480)]
    f = Fig(960, 50 + 38 * len(rows))
    x0, x1 = 360, 880
    for t in (0, 0.25, 0.5, 0.75, 1.0):
        x = x0 + (x1 - x0) * t
        f.line(x, 8, x, 12 + 38 * len(rows), color="#BBBBBB", sw=1, arrow=False)
        f.text(x, 36 + 38 * len(rows), f"{t:.2f}", 15)
    for i, (n, v) in enumerate(rows):
        y = 14 + i * 38
        f.text(x0 - 10, y + 19, n, 17, "end")
        f.rect(x0, y + 2, (x1 - x0) * v, 24, "#E0E0E0", "#000", 0, 1.2)
        f.text(x0 + (x1 - x0) * v + 8, y + 20, f"{v:.3f}", 16, "start", weight="600")
    return f.save("fig_eval", OUT)


def fig_roadmap():
    f = Fig(960, 430)
    cols = [("Near term", ["Mask text sent to model", "Fix fallback and Mumbai", "OCR of scanned PDFs", "Real-document error rates",
                           "Fuller CGHS and NPPA", "Read denial reasons", "Device and language review"]),
            ("Medium term", ["ABDM sandbox", "Insurer templates", "IndicXlit", "Clinical NER", "Outcome base rates",
                             "Secure hosting review"]),
            ("Long term", ["Consent verification", "Voice intake", "Strip screening models", "Bill-rate observatory",
                           "Legal-aid workspace"])]
    for i, (t, items) in enumerate(cols):
        x = 10 + i * 320
        f.rect(x, 10, 300, 410, "#FBFBFB", "#000", 6, 1.3)
        f.rect(x, 10, 300, 40, "#E6E6E6", "#000", 6, 1.3)
        f.text(x + 150, 37, t, 18, weight="700")
        for j, it in enumerate(items):
            y = 62 + j * 50
            f.rect(x + 12, y, 276, 40, WHITE, "#000", 4, 1)
            f.text(x + 150, y + 26, it, 17)
    return f.save("fig_roadmap", OUT)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("fig_") and callable(fn):
            print(fn())
