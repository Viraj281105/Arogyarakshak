"""Colour figures for the ArogyaRakshak C2 project report.
Usage: python figs.py <outdir> [name ...]   (writes <outdir>/src/*.html and <outdir>/png/*.png)
Canvas width is 1000 px, printed at 6.7 in, so 16 px text is about 7.7 pt."""
import html, math, pathlib, subprocess, sys

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
ONLY = set(sys.argv[2:])
FONT = "'Times New Roman', serif"
INK, LINE, WHITE = "#111827", "#374151", "#FFFFFF"
# (fill, stroke) per role; used consistently across every figure
BLUE = ("#DCEBFA", "#1D5FA8")      # clients, actors
TEAL = ("#D3F0EA", "#0F766E")      # API and application services
GREEN = ("#DEF0D6", "#2F6B2A")     # Kadi shared layer
AMBER = ("#FDEBC4", "#A8520A")     # BillNyay
VIOLET = ("#EADFFA", "#6D28D9")    # DaaviSetu / reviewers
ROSE = ("#FCE0E5", "#B5123B")      # BimaNyay / refusals
INDIGO = ("#E0E6FF", "#3730A3")    # SchemeSetu
CYAN = ("#D5F1F8", "#0B6E8A")      # DawaCheck
SLATE = ("#E7ECF2", "#475569")     # data stores
ORANGE = ("#FFF0E2", "#C2410C")    # optional or external
PLAIN = (WHITE, "#4B5563")
MODS = [("BillNyay", AMBER), ("DaaviSetu", VIOLET), ("BimaNyay", ROSE), ("SchemeSetu", INDIGO), ("DawaCheck", CYAN)]


class F:
    def __init__(self, w, h):
        self.w, self.h, self.s = w, h, []

    def add(self, x):
        self.s.append(x)

    def text(self, x, y, t, fs=16, a="middle", c=INK, b=False, i=False, u=False):
        st = (' font-style="italic"' if i else "") + (' text-decoration="underline"' if u else "")
        self.add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{fs}" text-anchor="{a}" fill="{c}" '
                 f'font-weight="{"bold" if b else "normal"}"{st}>{html.escape(str(t))}</text>')

    def rect(self, x, y, w, h, col=PLAIN, r=8, sw=1.6, dash=False):
        d = ' stroke-dasharray="7 4"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{col[0]}" stroke="{col[1]}" stroke-width="{sw}"{d}/>')

    def box(self, x, y, w, h, title, lines=(), col=PLAIN, fs=18, lfs=15.5, r=8, dash=False):
        self.rect(x, y, w, h, col, r, 1.7, dash)
        total = fs + len(lines) * (lfs + 3)
        y0 = y + (h - total) / 2 + fs - 3
        self.text(x + w / 2, y0, title, fs, b=True)
        for i, ln in enumerate(lines):
            self.text(x + w / 2, y0 + (i + 1) * (lfs + 3), ln, lfs)

    def group(self, x, y, w, h, label, col):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{col[0]}" fill-opacity="0.32" stroke="{col[1]}" stroke-width="1.4"/>')
        self.text(x + 12, y + 21, label, 16.5, "start", col[1], True)

    def line(self, pts, dash=False, head="arrow", tail=None, c=LINE, sw=1.7):
        d = ' stroke-dasharray="7 4"' if dash else ""
        p = "M " + " L ".join(f"{a} {b}" for a, b in pts)
        self.add(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{sw}"{d}/>')
        if head:
            self._head(pts[-2], pts[-1], head, c)
        if tail:
            self._head(pts[1], pts[0], tail, c)

    def _head(self, p0, p1, kind, c):
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])

        def pt(dist, off):
            return (p1[0] - dist * math.cos(ang) + off * math.sin(ang), p1[1] - dist * math.sin(ang) - off * math.cos(ang))

        def poly(points, fill):
            s = " ".join(f"{a:.1f},{b:.1f}" for a, b in points)
            self.add(f'<polygon points="{s}" fill="{fill}" stroke="{c}" stroke-width="1.4"/>')

        if kind == "arrow":
            poly([p1, pt(11, 5), pt(11, -5)], c)
        elif kind == "open":
            a, b = pt(11, 6), pt(11, -6)
            self.add(f'<path d="M {a[0]} {a[1]} L {p1[0]} {p1[1]} L {b[0]} {b[1]}" fill="none" stroke="{c}" stroke-width="1.6"/>')
        elif kind == "tri":
            poly([p1, pt(14, 8), pt(14, -8)], WHITE)
        elif kind == "diamond":
            poly([p1, pt(9, 6), pt(18, 0), pt(9, -6)], c)
        elif kind == "hollow":
            poly([p1, pt(9, 6), pt(18, 0), pt(9, -6)], WHITE)

    def lab(self, x, y, t, fs=14.5, a="middle", c=INK, i=False):
        w = len(str(t)) * fs * 0.44 + 6
        ax = {"middle": x - w / 2, "start": x - 3, "end": x - w + 3}[a]
        self.add(f'<rect x="{ax}" y="{y - fs + 1}" width="{w}" height="{fs + 4}" fill="white" fill-opacity="0.93"/>')
        self.text(x, y, t, fs, a, c, i=i)

    def ellipse(self, cx, cy, rx, ry, lines, col=PLAIN, fs=16):
        self.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{col[0]}" stroke="{col[1]}" stroke-width="1.7"/>')
        y = cy - (len(lines) - 1) * (fs + 1) / 2 + fs / 3
        for i, s in enumerate(lines):
            self.text(cx, y + i * (fs + 1), s, fs)

    def diamond(self, cx, cy, rx, ry, lines, col=PLAIN, fs=15):
        self.add(f'<polygon points="{cx},{cy-ry} {cx+rx},{cy} {cx},{cy+ry} {cx-rx},{cy}" fill="{col[0]}" stroke="{col[1]}" stroke-width="1.7"/>')
        y = cy - (len(lines) - 1) * (fs + 1) / 2 + fs / 3
        for i, s in enumerate(lines):
            self.text(cx, y + i * (fs + 1), s, fs)

    def actor(self, x, y, name, col=BLUE):
        c = col[1]
        self.add(f'<circle cx="{x}" cy="{y}" r="11" fill="{col[0]}" stroke="{c}" stroke-width="2"/>')
        self.add(f'<path d="M{x} {y+11} V{y+40} M{x-18} {y+21} H{x+18} M{x} {y+40} L{x-14} {y+60} M{x} {y+40} L{x+14} {y+60}" stroke="{c}" stroke-width="2" fill="none"/>')
        for i, part in enumerate(name.split("\n")):
            self.text(x, y + 78 + i * 17, part, 16, b=True)

    def klass(self, x, y, w, name, attrs, ops=(), col=PLAIN, stereo=None, underline=False, fs=15.5):
        head = 30 + (15 if stereo else 0)
        ha = 8 + 18 * len(attrs)
        ho = 8 + 18 * len(ops) if ops else 0
        self.rect(x, y, w, head + ha + ho, (WHITE, col[1]), 3)
        self.rect(x, y, w, head, col, 3)
        if stereo:
            self.text(x + w / 2, y + 15, f"«{stereo}»", 13.5, i=True)
        self.text(x + w / 2, y + head - 9, name, 16.5, b=True, u=underline)
        for i, a in enumerate(attrs):
            self.text(x + 8, y + head + 18 + 18 * i, a, fs, "start")
        if ops:
            self.add(f'<line x1="{x}" y1="{y+head+ha}" x2="{x+w}" y2="{y+head+ha}" stroke="{col[1]}" stroke-width="1.3"/>')
            for i, o in enumerate(ops):
                self.text(x + 8, y + head + ha + 18 + 18 * i, o, fs, "start")
        return head + ha + ho

    def save(self, name):
        src, png = OUT / "src", OUT / "png"
        src.mkdir(parents=True, exist_ok=True)
        png.mkdir(parents=True, exist_ok=True)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
               f'<rect width="100%" height="100%" fill="white"/>' + "".join(self.s) + "</svg>")
        hp = (src / f"{name}.html").resolve()
        hp.write_text(f'<!doctype html><meta charset="utf-8"><body style="margin:0;overflow:hidden">{svg}', encoding="utf-8")
        out = (png / f"{name}.png").resolve()
        edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2.5",
                        f"--window-size={self.w},{self.h}", f"--screenshot={out}", hp.as_uri()], check=True, capture_output=True)


FIGS = {}


def fig(fn):
    FIGS[fn.__name__] = fn
    return fn


@fig
def problem():
    f = F(1000, 270)
    steps = [("Admission", "treatment begins", None, PLAIN), ("Pre-authorisation", "form and documents", "DaaviSetu", VIOLET),
             ("Itemised bill", "are the rates fair?", "BillNyay", AMBER), ("Claim denied", "grounds and dates?", "BimaNyay", ROSE),
             ("Medicines", "within the ceiling?", "DawaCheck", CYAN)]
    for i, (t, s, m, c) in enumerate(steps):
        x = 8 + i * 201
        f.box(x, 10, 180, 74, t, [s], c)
        if m:
            f.line([(x + 90, 84), (x + 90, 106)])
            f.box(x + 25, 106, 130, 38, m, (), c, fs=17, r=19)
        if i < 4:
            f.line([(x + 180, 47), (x + 201, 47)])
    f.box(8, 160, 984, 48, "SchemeSetu: is the family covered by PM-JAY or MJPJAY at all?", (), INDIGO)
    f.box(8, 218, 984, 44, "Kadi: one case, each document read once, shared only with consent", (), GREEN)
    return f


@fig
def sdlc():
    f = F(1000, 262)
    st = [("Plan", ["labelled issue,", "milestone"], BLUE), ("Design", ["decision record", "(ADR)"], VIOLET),
          ("Build", ["smallest change in", "owning package"], TEAL), ("Test", ["unit, API,", "contract, browser"], GREEN),
          ("Audit", ["adversarial review", "for false claims"], ROSE), ("Record", ["project context,", "changelog"], AMBER)]
    for i, (t, l, c) in enumerate(st):
        x = 8 + i * 167
        f.box(x, 40, 148, 100, t, l, c)
        if i < 5:
            f.line([(x + 148, 90), (x + 167, 90)])
    f.line([(917, 140), (917, 196), (82, 196), (82, 140)], dash=True)
    f.lab(500, 202, "next increment: findings return to the backlog as new issues", 17)
    f.text(500, 24, "One increment of the iterative and incremental model", 17, b=True)
    f.text(500, 240, "Gates in every increment: tests pass, import contracts hold, guardrails pass, documents updated", 16, i=True)
    return f


@fig
def gantt():
    f = F(1000, 330)
    months = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr"]
    x0, mw = 380, 61
    for i, m in enumerate(months):
        f.rect(x0 + i * mw, 6, mw, 28, SLATE, 0, 1)
        f.text(x0 + i * mw + mw / 2, 26, m, 16, b=True)
        f.line([(x0 + i * mw, 34), (x0 + i * mw, 300)], head=None, c="#D1D5DB", sw=1)
    f.text(10, 26, "Phase (July 2026 to April 2027)", 16, "start", b=True)
    rows = [("Problem identification and literature survey", 0.45, 1.9, GREEN), ("Requirement analysis and feasibility", 1.3, 3.0, GREEN),
            ("Architecture, data model and module design", 2.3, 5.7, GREEN), ("Implementation of shared layer and modules", 5.4, 8.0, PLAIN),
            ("Integration of web and mobile clients", 6.2, 8.6, PLAIN), ("Testing, evaluation and validation", 7.0, 9.0, PLAIN),
            ("Final demonstration and report", 8.8, 9.9, PLAIN)]
    for i, (t, a, b, c) in enumerate(rows):
        y = 44 + i * 32
        f.text(10, y + 17, t, 16, "start")
        f.rect(x0 + a * mw, y + 3, (b - a) * mw, 20, c, 4, 1.5, c == PLAIN)
    f.text(10, 322, "green: Term I (analysis and design)   dashed: Term II (planned)", 15, "start", i=True)
    return f


@fig
def arch():
    f = F(1000, 640)
    f.group(8, 6, 984, 112, "Presentation tier", BLUE)
    f.box(26, 36, 466, 70, "Web client: Next.js 16, React 19", ["public site, case workspace, reviewer page"], BLUE)
    f.box(508, 36, 466, 70, "Mobile client: Expo SDK 52, React Native", ["sign-in, camera capture, five module screens"], BLUE)
    f.line([(500, 118), (500, 152)], tail="arrow")
    f.lab(514, 140, "HTTPS/REST (JSON) and Server-Sent Events; session cookie or bearer token", 15, "start")
    f.group(8, 152, 984, 184, "Application tier: FastAPI modular monolith, one process", TEAL)
    f.box(26, 182, 296, 66, "Middleware", ["CORS, rate limit, headers, logs"], TEAL)
    f.box(336, 182, 330, 66, "Routes  /api/v1/<module>", ["versioned REST routes"], TEAL)
    f.box(680, 182, 294, 66, "Access control", ["session, case owner, consent"], TEAL)
    f.box(26, 258, 466, 66, "Application services", ["ingestion, audit, appeal, accounts, purge"], TEAL)
    f.box(508, 258, 466, 66, "Background work", ["document jobs, module triggers, 90-day sweep"], TEAL)
    f.line([(500, 336), (500, 362)])
    f.group(8, 362, 984, 160, "Domain tier: Python packages with no web-framework imports", GREEN)
    for i, (n, c) in enumerate(MODS):
        f.box(26 + i * 191, 392, 180, 44, n, (), c)
        f.line([(116 + i * 191, 436), (116 + i * 191, 448)])
    f.box(26, 448, 948, 66, "Kadi shared intelligence layer",
          ["OCR, extraction, redaction, entity resolution, explanations, clinical review, resilient model client"], GREEN)
    f.box(8, 548, 312, 86, "PostgreSQL 16", ["33 tables; Alembic", "migrations"], SLATE)
    f.box(344, 548, 312, 86, "Dated reference data", ["CGHS 48 rows, NPPA 11,", "scheme criteria, law library"], SLATE)
    f.box(680, 548, 312, 86, "Optional external services", ["Groq inference, Hugging Face,", "Gmail API"], ORANGE, dash=True)
    f.line([(164, 522), (164, 548)], tail="arrow")
    f.line([(500, 522), (500, 548)], tail="arrow")
    f.line([(836, 522), (836, 548)], dash=True, tail="arrow")
    return f


@fig
def layers():
    f = F(1000, 380)
    f.box(260, 8, 480, 62, "Route modules (app/api/v1)", ["HTTP only; never import each other"], BLUE)
    f.box(260, 100, 480, 62, "Application services (app/services)", ["use cases shared by routes and background work"], TEAL)
    f.box(8, 100, 206, 62, "Infrastructure", ["ORM models, auth"], SLATE)
    f.box(786, 100, 206, 62, "Configuration", ["typed settings"], SLATE)
    f.line([(500, 70), (500, 100)])
    f.line([(260, 55), (110, 100)])
    f.line([(260, 131), (214, 131)])
    f.line([(740, 131), (786, 131)])
    for i, (n, c) in enumerate(MODS):
        x = 8 + i * 199
        f.line([(500, 162), (x + 94, 212)])
        f.box(x, 212, 188, 46, n.lower(), (), c)
        f.line([(x + 94, 258), (x + 94, 296)])
    f.box(8, 296, 984, 48, "kadi: shared layer; imports no domain module", (), GREEN)
    f.text(500, 370, "Arrows show the only permitted import direction; import-linter contracts will enforce it.", 16, i=True)
    return f


@fig
def kadi():
    f = F(1000, 452)
    f.text(500, 20, "The uploaded bytes stay in memory and are discarded at the end of the pipeline", 16.5, b=True)
    st = [("1 Read", ["PDF text layer", "or EasyOCR"], BLUE), ("2 Screen", ["hidden characters,", "injection markers"], ROSE),
          ("3 Line items", ["table-aware", "bill parser"], AMBER), ("4 Extract", ["Groq model, or", "offline rules"], ORANGE),
          ("5 Redact", ["direct identifiers", "removed"], VIOLET)]
    for i, (t, l, c) in enumerate(st):
        x = 8 + i * 201
        f.box(x, 36, 180, 84, t, l, c)
        if i < 4:
            f.line([(x + 180, 78), (x + 201, 78)])
    f.line([(902, 120), (902, 170)])
    st2 = [("8 Trigger", ["read-only checks,", "only with consent"], TEAL), ("7 Persist", ["entities, excerpt,", "SHA-256 digest"], SLATE),
           ("6 Resolve", ["merge, ask the", "person, or new"], GREEN)]
    for i, (t, l, c) in enumerate(st2):
        x = 8 + (2 + i) * 201 if False else 410 + i * 201
        f.box(x, 170, 180, 84, t, l, c)
    f.line([(812, 212), (791, 212)])
    f.line([(611, 212), (590, 212)])
    f.box(8, 170, 370, 84, "Uncertain medicine reading", ["transcription task; two blind human readings", "price check withheld until they agree"], VIOLET, dash=True)
    f.line([(98, 120), (98, 170)], dash=True)
    f.lab(110, 150, "low OCR confidence", 14.5, "start")
    f.group(8, 280, 984, 164, "", GREEN)
    f.text(980, 304, "Triggers call the same services as the routes", 16, "end", GREEN[1], True)
    for i, (n, d, c) in enumerate([("BillNyay", "bill audit; ICD check", AMBER), ("DawaCheck", "medicine ceilings", CYAN),
                                   ("SchemeSetu", "needs income profile", INDIGO), ("DaaviSetu", "readiness; user starts", VIOLET),
                                   ("BimaNyay", "denial facts; user starts", ROSE)]):
        f.box(24 + i * 192, 340, 180, 80, n, [d], c, dash=i > 2)
    f.line([(500, 254), (500, 318), (306, 318), (306, 340)])
    f.line([(500, 318), (114, 318), (114, 340)])
    f.line([(500, 318), (498, 318), (498, 340)])
    return f


def store(f, x, y, w, name, h=36):
    f.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{SLATE[0]}"/>')
    f.line([(x, y), (x + w, y)], head=None, c=SLATE[1], sw=2)
    f.line([(x, y + h), (x + w, y + h)], head=None, c=SLATE[1], sw=2)
    f.text(x + w / 2, y + h / 2 + 6, name, 16)


@fig
def dfd0():
    f = F(1000, 372)
    f.ellipse(500, 186, 132, 78, ["0", "ArogyaRakshak", "decision support"], TEAL, 18)
    f.box(8, 146, 166, 80, "Patient", ["or caregiver"], BLUE, r=0)
    f.box(826, 146, 166, 80, "Reviewer", ["doctor, pharmacist"], VIOLET, r=0)
    f.box(170, 8, 240, 60, "Public publishers", ["CGHS, NPPA, IRDAI, NHA"], SLATE, r=0)
    f.box(600, 8, 240, 60, "Groq (optional)", ["language model"], ORANGE, r=0, dash=True)
    f.box(380, 306, 240, 60, "E-mail (optional)", ["Gmail API"], ORANGE, r=0, dash=True)
    f.line([(174, 166), (371, 166)]); f.lab(270, 159, "documents, facts, consent")
    f.line([(371, 212), (176, 212)]); f.lab(270, 232, "findings, drafts, packages")
    f.line([(826, 166), (629, 166)]); f.lab(728, 159, "statements, readings")
    f.line([(629, 212), (824, 212)]); f.lab(728, 232, "evidence to review")
    f.line([(340, 68), (428, 120)]); f.lab(372, 96, "rates, ceilings, rules")
    f.line([(560, 115), (650, 68)]); f.lab(584, 92, "document text", a="end")
    f.line([(690, 68), (600, 136)]); f.lab(656, 112, "extraction, drafts", a="start")
    f.line([(500, 264), (500, 306)]); f.lab(510, 290, "account links only", a="start")
    return f


@fig
def dfd1():
    f = F(1000, 596)
    f.box(8, 230, 130, 90, "Patient", (), BLUE, r=0)
    procs = [(300, 62, ["1.0 Account,", "case, consent"], TEAL), (300, 192, ["2.0 Ingest and", "resolve"], GREEN),
             (300, 322, ["3.0 Audit bill", "and price"], AMBER), (300, 452, ["4.0 Denial, scheme,", "pre-auth"], ROSE),
             (560, 534, ["5.0 Draft, review", "and export"], VIOLET)]
    for x, y, l, c in procs:
        f.ellipse(x, y, 100, 48, l, c, 16.5)
    for y, t in [(62, "credentials, consent"), (192, "file"), (322, "query"), (452, "stated facts")]:
        f.line([(138, 275), (172, y), (200, y)])
        f.lab(205, y - 10, t, a="end")
    store(f, 560, 44, 250, "D1  Users and sessions")
    store(f, 560, 192 - 18, 250, "D2  Cases, entities, excerpts")
    store(f, 560, 322 - 18, 250, "D3  Reference rates and rules")
    store(f, 560, 430, 250, "D4  Findings, drafts, actions")
    f.line([(400, 62), (560, 62)], tail="arrow")
    f.line([(400, 192), (560, 192)]); f.lab(478, 184, "entities, redacted excerpt")
    f.line([(560, 204), (388, 300)]); f.lab(470, 252, "case facts")
    f.line([(560, 322), (400, 322)]); f.lab(486, 342, "CGHS, NPPA rows")
    f.line([(560, 322), (390, 428)]); f.lab(486, 384, "rules, criteria")
    f.line([(398, 340), (560, 438)])
    f.line([(398, 458), (560, 452)]); f.lab(480, 476, "verdicts, explanations")
    f.line([(640, 466), (600, 490)])
    f.box(870, 8, 122, 56, "Groq", ["optional"], ORANGE, r=0, dash=True)
    f.line([(370, 158), (440, 112), (850, 112), (890, 64)], dash=True, tail="arrow"); f.lab(660, 105, "text / entities")
    f.box(870, 292, 122, 62, "Publishers", ["curated"], SLATE, r=0)
    f.line([(870, 322), (812, 322)])
    f.box(870, 506, 122, 56, "Reviewer", (), VIOLET, r=0)
    f.line([(660, 522), (870, 522)]); f.lab(765, 515, "evidence")
    f.line([(870, 548), (660, 548)]); f.lab(765, 568, "statement")
    f.line([(462, 540), (73, 540), (73, 322)]); f.lab(260, 533, "findings, drafts, Claim Pack")
    return f


@fig
def dfd2():
    f = F(1000, 372)
    f.box(8, 40, 104, 60, "Patient", (), BLUE, r=0)
    top = [(222, ["2.1 Validate", "and digest"]), (416, ["2.2 Read text", "or OCR"]), (610, ["2.3 Screen and", "parse lines"]), (820, ["2.4 Extract", "entities"])]
    for x, l in top:
        f.ellipse(x, 70, 82, 44, l, GREEN, 16)
    bot = [(820, ["2.5 Redact and", "ground"]), (554, ["2.6 Resolve", "mentions"]), (270, ["2.7 Persist and", "trigger"])]
    for x, l in bot:
        f.ellipse(x, 224, 86, 44, l, GREEN, 16)
    f.line([(112, 70), (140, 70)]); f.lab(122, 58, "file")
    f.line([(304, 70), (334, 70)]); f.lab(319, 58, "bytes")
    f.line([(498, 70), (528, 70)]); f.lab(513, 58, "text")
    f.line([(692, 70), (738, 70)]); f.lab(715, 58, "lines")
    f.line([(820, 114), (820, 180)]); f.lab(830, 152, "entities", a="start")
    f.line([(734, 224), (640, 224)]); f.lab(688, 216, "mentions")
    f.line([(468, 224), (356, 224)]); f.lab(412, 216, "merge / new")
    f.box(8, 194, 140, 60, "Person", ["answers"], BLUE, r=0)
    f.line([(148, 238), (186, 232)])
    f.line([(520, 183), (470, 140), (90, 140), (78, 194)], dash=True); f.lab(280, 133, "uncertain match: ask")
    store(f, 220, 320, 640, "D2  Cases, entities, excerpt, digest, job state, decisions")
    f.line([(270, 268), (270, 320)]); f.lab(280, 298, "records", a="start")
    f.line([(554, 320), (554, 268)]); f.lab(564, 298, "existing candidates", a="start")
    f.line([(222, 114), (222, 124), (180, 124), (180, 320), (220, 330)], dash=True); f.lab(176, 296, "digest", a="end")
    f.box(890, 136, 102, 44, "Groq", (), ORANGE, r=0, dash=True)
    f.line([(880, 94), (940, 136)], dash=True, tail="arrow")
    return f


@fig
def usecase():
    f = F(1000, 640)
    f.rect(152, 6, 696, 628, ("#F8FAFC", "#475569"), 8)
    f.text(500, 30, "ArogyaRakshak", 18, b=True)
    left = [("Register and sign in", BLUE), ("Create case, give consent", TEAL), ("Upload a document", GREEN), ("Audit a hospital bill", AMBER),
            ("Check a medicine price", CYAN), ("Check a claim denial", ROSE), ("Check scheme eligibility", INDIGO),
            ("Prepare pre-authorisation", VIOLET), ("Draft appeal or grievance", ROSE), ("Record actions, delete data", SLATE)]
    ys = [64 + i * 59 for i in range(len(left))]
    for (t, c), y in zip(left, ys):
        f.ellipse(325, y, 134, 22, [t], c)
        f.line([(92, 326), (191, y)], head=None, sw=1.2)
    f.actor(62, 292, "Patient or\ncaregiver")
    f.ellipse(576, 64, 86, 22, ["Verify password"], PLAIN)
    f.line([(459, 64), (490, 64)], dash=True, head="open")
    f.lab(474, 48, "«include»", 13.5)
    f.ellipse(576, 182, 90, 22, ["Read and extract"], PLAIN)
    f.line([(459, 182), (486, 182)], dash=True, head="open")
    f.lab(480, 165, "«include»", 13.5)
    f.ellipse(576, 241, 90, 22, ["Explain finding"], PLAIN)
    f.line([(458, 241), (486, 241)], dash=True, head="open")
    f.lab(480, 224, "«include»", 13.5)
    right = [("Review shared evidence", 322), ("Confirm a clinical fact", 380), ("Transcribe unclear text", 456), ("Approve safety rules", 532)]
    for t, y in right:
        f.ellipse(690, y, 134, 22, [t], VIOLET)
    f.line([(528, 262), (640, 301)], dash=True, head="open")
    f.lab(600, 280, "«extend»", 13.5)
    for name, y, ids in [("Clinical\nreviewer", 250, (0, 1)), ("Pharmacist or\ntranscriber", 410, (2,)), ("Safety board\nmember", 530, (3,))]:
        f.actor(930, y, name, VIOLET)
        for j in ids:
            f.line([(908, y + 30), (824, right[j][1])], head=None, sw=1.2)
    return f


@fig
def classes():
    f = F(1000, 636)
    f.klass(8, 8, 238, "KadiCase", ["- id : str", "- owner_user_id : str", "- consent_opt_in : bool", "- total_charged : float", "- expires_at : datetime"], col=SLATE, stereo="entity")
    f.klass(8, 214, 238, "KadiEntity", ["- id : str", "- type : str", "- name : str", "- value : float", "- meta : JSON"], col=SLATE, stereo="entity")
    f.klass(8, 420, 238, "KadiUser", ["- id : str", "- email : str", "- password_hash : str"], col=SLATE, stereo="entity")
    f.line([(120, 420), (120, 392), (264, 392), (264, 130), (246, 130)], head="arrow")
    f.lab(130, 385, "owns 0..*", 14, "start")
    f.line([(60, 214), (60, 156)], head=None, tail="hollow")
    f.lab(70, 190, "1 .. 0..*", 14, "start")
    f.klass(300, 8, 330, "ResolutionDecision", ["+ action : MERGE | ASK | NEW", "+ confidence : float", "+ signals : list[SignalScore]", "+ conflicts : list[str]", "+ reasons : list[str]"], col=GREEN, stereo="pydantic")
    f.klass(666, 8, 326, "ResolutionThresholds", ["+ merge : float = 0.90", "+ ask : float = 0.70", "+ source : str"], ["- ask_not_above_merge()"], col=GREEN, stereo="pydantic")
    f.line([(630, 60), (666, 60)], head=None, tail="diamond")
    f.klass(300, 168, 330, "EntityMention", ["+ name : str", "+ entity_type : str"], col=GREEN, stereo="pydantic")
    f.klass(666, 168, 326, "CandidateEntity", ["+ id : str", "+ name : str", "+ entity_type : str", "+ aliases : list[str]"], col=GREEN, stereo="pydantic")
    f.line([(465, 168), (465, 143)], dash=True, head="open")
    f.klass(300, 308, 330, "Explanation", ["+ finding_type : str", "+ headline : str", "+ not_recorded : list[str]", "+ generated_by : str", "+ disclaimer : str"], col=TEAL, stereo="pydantic")
    f.klass(666, 308, 326, "EvidenceItem", ["+ label : str", "+ value : str", "+ provenance : ProvenanceClass", "+ source_text : str"], col=TEAL, stereo="pydantic")
    f.klass(666, 452, 326, "RuleUsed", ["+ kind : RuleKind", "+ name : str", "+ source : str"], col=TEAL, stereo="pydantic")
    f.line([(630, 360), (666, 360)], head=None, tail="diamond")
    f.line([(630, 420), (648, 420), (648, 500), (666, 500)], head=None, tail="diamond")
    f.klass(300, 484, 330, "ResilientLlmClient", ["- api_key : str", "- model : str"], ["+ complete(LlmRequest) : LlmResponse", "+ complete_shadow(LlmRequest)"], col=ORANGE)
    f.klass(8, 538, 238, "GroqClient", ["- used_fallback : bool"], ["+ generate(prompt) : str"], col=AMBER)
    f.line([(246, 575), (300, 560)], dash=True, head="open")
    f.lab(272, 553, "uses", 14)
    f.text(830, 600, "filled diamond: composition", 15, i=True)
    f.text(830, 620, "dashed arrow: dependency", 15, i=True)
    return f


@fig
def objects():
    f = F(1000, 330)
    f.klass(8, 108, 236, "u1 : KadiUser", ["email = \"demo@…\""], col=SLATE, underline=True)
    f.klass(300, 90, 250, "c1 : KadiCase", ["id = \"CASE-51853626\"", "consent_opt_in = true", "total_charged = 109550", "status = \"active\""], col=SLATE, underline=True)
    f.klass(620, 8, 372, "e1 : KadiEntity", ["type = \"billing_item\"", "name = \"Complete Blood Count\"", "value = 1300"], col=GREEN, underline=True)
    f.klass(620, 124, 372, "e2 : KadiEntity", ["type = \"billing_item\"", "name = \"Nursing Charges\"", "value = 4500"], col=GREEN, underline=True)
    f.klass(620, 240, 372, "x1 : Explanation", ["finding_type = \"BILLNYAY_LINE\"", "headline : above CGHS reference"], col=TEAL, underline=True)
    f.line([(244, 140), (300, 140)], head=None); f.lab(272, 132, "owns")
    f.line([(550, 120), (620, 62)], head=None)
    f.line([(550, 150), (620, 170)], head=None)
    f.line([(992, 62), (997, 62), (997, 270), (992, 270)], head="arrow")
    f.text(300, 300, "Example instances for one appendectomy bill", 16, i=True)
    return f


@fig
def sequence():
    f = F(1000, 640)
    lanes = [("Client", 62, BLUE), ("API route", 236, TEAL), ("Job record", 408, SLATE), ("Kadi", 580, GREEN), ("Module service", 748, AMBER), ("Database", 930, SLATE)]
    for n, x, c in lanes:
        f.box(x - 62, 6, 124, 38, n, (), c, fs=16.5, r=3)
        f.line([(x, 44), (x, 636)], dash=True, head=None, c="#9CA3AF", sw=1.2)
    for x, a, b in [(236, 72, 214), (580, 236, 420), (236, 450, 620)]:
        f.rect(x - 6, a, 12, b - a, TEAL if x == 236 else GREEN, 0, 1)
    steps = [(62, 236, 76, "POST /kadi/cases (consent)"), (236, 62, 106, "201 case id"),
             (62, 236, 140, "POST upload (file)"), (236, 408, 168, "create job: queued"), (236, 62, 200, "202 Accepted"),
             (236, 580, 236, "background task, bytes in memory"), (580, 408, 266, "state: processing"), (580, 580, 292, "read, screen, extract, redact, resolve"),
             (580, 930, 336, "persist entities and digest"), (580, 748, 366, "consented triggers"), (748, 930, 392, "store module insights"),
             (580, 408, 420, "state: completed"), (62, 236, 454, "GET progress stream (SSE)"), (236, 62, 484, "stage events"),
             (62, 236, 516, "POST /billnyay/.../audit"), (236, 748, 546, "run audit"), (748, 930, 576, "read case facts"),
             (748, 236, 600, "lines, verdicts, explanations"), (236, 62, 628, "200 JSON")]
    for a, b, y, s in steps:
        if a == b:
            f.line([(a + 6, y), (a + 46, y), (a + 46, y + 18), (a + 8, y + 18)])
            f.lab(a + 54, y + 14, s, 14.5, "start")
        else:
            back = b < a
            f.line([(a + (-6 if back else 6), y), (b - (-6 if back else 6), y)], dash=back, head="open" if back else "arrow")
            f.lab((a + b) / 2, y - 6, s)
    return f


@fig
def auth():
    f = F(1000, 392)
    f.box(8, 40, 150, 62, "Request", ["any /api/v1 route"], BLUE)
    chain = [(236, ["Rate limit", "exceeded?"]), (418, ["Public", "route?"]), (600, ["Live session", "cookie/token?"]), (782, ["Case belongs", "to this user?"])]
    for x, l in chain:
        f.diamond(x, 71, 74, 46, l, AMBER)
    f.line([(158, 71), (162, 71)])
    f.line([(310, 71), (344, 71)]); f.lab(327, 62, "no")
    f.line([(492, 71), (526, 71)]); f.lab(509, 62, "no")
    f.line([(674, 71), (708, 71)]); f.lab(691, 62, "yes")
    f.line([(856, 71), (884, 71)]); f.lab(870, 62, "yes")
    f.box(884, 40, 108, 62, "Consent", ["for reads"], TEAL)
    for x, t, s, lbl in [(236, "429", "Retry-After", "yes"), (600, "401", "sign in first", "no"), (782, "refused", "not the owner", "no")]:
        f.line([(x, 117), (x, 156)]); f.lab(x + 8, 141, lbl, a="start")
        f.box(x - 66, 156, 132, 56, t, [s], ROSE)
    f.line([(418, 25), (418, 12), (938, 12), (938, 40)]); f.lab(520, 17, "yes: no session needed", a="start")
    f.line([(938, 102), (938, 156)])
    f.box(868, 156, 124, 56, "Module", ["service runs"], GREEN)
    f.group(8, 234, 984, 150, "Session issue at sign-in", BLUE)
    st = [("Credentials", ["e-mail, password"]), ("Throttle", ["repeated failures"]), ("scrypt verify", ["constant-time"]),
          ("Random token", ["only hash stored"]), ("Cookie", ["HttpOnly, Strict;", "7 d cap, 2 h idle"])]
    for i, (t, l) in enumerate(st):
        x = 24 + i * 196
        f.box(x, 272, 172, 90, t, l, BLUE if i < 4 else TEAL)
        if i < 4:
            f.line([(x + 172, 317), (x + 196, 317)])
    return f


@fig
def communication():
    f = F(1000, 420)
    f.box(392, 168, 216, 76, ": AppealService", ["orchestrates the run"], TEAL, r=3)
    nodes = [(8, 20, ": AuditorAgent", "dispute facts", AMBER), (392, 8, ": ClinicianAgent", "care rationale", CYAN),
             (776, 20, ": RegulatoryAgent", "law-library entries", INDIGO), (776, 316, ": BarristerAgent", "drafts the letter", ROSE),
             (392, 340, ": JudgeAgent", "deterministic checks", GREEN), (8, 316, ": PdfCompiler", "digest and HMAC", SLATE)]
    for x, y, n, d, c in nodes:
        f.box(x, y, 216, 72, n, [d], c, r=3)
    msgs = [((392, 182), (200, 92), "1: extract(case text)", 262, 130), ((500, 168), (500, 80), "2: rationale(facts)", 500, 126),
            ((608, 182), (800, 92), "3: retrieve(facts)", 738, 130), ((608, 228), (800, 316), "4: draft(evidence, language)", 722, 276),
            ((500, 244), (500, 340), "5: verify(draft, case facts)", 500, 296), ((392, 228), (200, 316), "6: compile(approved letter)", 270, 276)]
    for a, b, t, x, y in msgs:
        f.line([a, b])
        f.lab(x, y, t, 15)
    f.line([(608, 360), (776, 360)], dash=True)
    f.lab(692, 352, "5.1: revise (bounded)", 14.5)
    return f


@fig
def state():
    f = F(1000, 330)
    f.add(f'<circle cx="26" cy="92" r="12" fill="{INK}"/>')
    f.line([(38, 92), (96, 92)]); f.lab(66, 82, "upload")
    f.box(96, 62, 158, 60, "queued", (), BLUE, r=22)
    f.box(398, 62, 178, 60, "processing", (), AMBER, r=22)
    f.box(792, 8, 170, 56, "completed", (), GREEN, r=22)
    f.box(792, 92, 170, 56, "duplicate", (), SLATE, r=22)
    f.box(792, 176, 170, 56, "failed", (), ROSE, r=22)
    f.box(398, 236, 178, 60, "interrupted", (), VIOLET, r=22)
    f.line([(254, 92), (398, 92)]); f.lab(326, 82, "task starts")
    f.line([(576, 78), (792, 36)]); f.lab(680, 46, "facts stored")
    f.line([(576, 94), (792, 120)]); f.lab(690, 100, "digest already seen")
    f.line([(576, 112), (792, 204)]); f.lab(680, 172, "error (id logged)")
    f.line([(487, 122), (487, 236)]); f.lab(497, 184, "server restart", a="start")
    f.line([(175, 122), (175, 266), (398, 266)]); f.lab(260, 256, "server restart")
    f.add(f'<circle cx="974" cy="278" r="14" fill="white" stroke="{INK}" stroke-width="2"/><circle cx="974" cy="278" r="8" fill="{INK}"/>')
    f.line([(962, 36), (986, 36), (986, 262)], head="arrow")
    f.line([(962, 204), (986, 204)], head=None)
    f.line([(962, 120), (986, 120)], head=None)
    f.line([(576, 278), (958, 278)]); f.lab(760, 270, "client asked to upload again")
    return f


@fig
def activity():
    f = F(1000, 520)
    f.add(f'<circle cx="500" cy="18" r="11" fill="{INK}"/>')
    f.line([(500, 29), (500, 46)])
    f.box(380, 46, 240, 40, "Take next bill line", (), BLUE, fs=16.5, r=20)
    f.line([(500, 86), (500, 104)])
    f.diamond(500, 146, 156, 42, ["Whole-word match with", "exactly one CGHS row?"], AMBER)
    f.line([(656, 146), (762, 146)]); f.lab(704, 138, "no")
    f.box(762, 120, 230, 52, "NOT BENCHMARKED", ["never assumed fair"], SLATE, fs=16)
    f.line([(500, 188), (500, 216)]); f.lab(510, 206, "yes", a="start")
    f.diamond(500, 256, 150, 40, ["Bundled item (usually", "inside another tariff)?"], AMBER)
    f.line([(350, 256), (238, 256)]); f.lab(298, 248, "yes")
    f.box(8, 230, 230, 52, "USUALLY INCLUDED", ["ask why billed again"], VIOLET, fs=16)
    f.line([(500, 296), (500, 322)]); f.lab(510, 314, "no", a="start")
    f.diamond(500, 362, 150, 40, ["Rate is per day or visit:", "is the count stated?"], AMBER)
    f.line([(650, 362), (762, 362)]); f.lab(706, 354, "no")
    f.box(762, 336, 230, 52, "NOT COMPARED", ["no count is guessed"], SLATE, fs=16)
    f.line([(500, 402), (500, 430)]); f.lab(510, 421, "yes or per service", a="start")
    f.box(350, 430, 300, 40, "Compare billed with rate × count", (), BLUE, fs=16.5, r=20)
    f.line([(350, 450), (238, 450)])
    f.box(8, 424, 230, 52, "WITHIN REFERENCE", (), GREEN, fs=16)
    f.line([(650, 450), (762, 450)])
    f.box(762, 424, 230, 52, "ABOVE REFERENCE", ["difference shown"], ROSE, fs=16)
    f.text(500, 505, "Every outcome carries an explanation naming the rule, the reference row and the inputs.", 16, i=True)
    return f


def comp(f, x, y, w, h, name, lines, col):
    f.rect(x, y, w, h, col, 3)
    for dy in (8, 20):
        f.rect(x - 8, y + dy, 18, 8, (WHITE, col[1]), 0, 1.4)
    f.text(x + w / 2 + 5, y + 22, "«component»", 13.5, i=True)
    f.text(x + w / 2 + 5, y + 42, name, 17, b=True)
    for i, ln in enumerate(lines):
        f.text(x + w / 2 + 5, y + 62 + i * 17, ln, 15)


def lollipop(f, x, y, name, below=True):
    f.add(f'<circle cx="{x}" cy="{y}" r="8" fill="white" stroke="{INK}" stroke-width="1.8"/>')
    f.lab(x, y + (26 if below else -14), name, 14.5)


@fig
def component():
    f = F(1000, 470)
    comp(f, 20, 20, 196, 86, "Web app", ["Next.js"], BLUE)
    comp(f, 20, 140, 196, 86, "Mobile app", ["Expo"], BLUE)
    comp(f, 20, 300, 196, 90, "Shared TS", ["API types, i18n,", "design tokens"], PLAIN)
    comp(f, 386, 80, 216, 90, "API application", ["routes and services"], TEAL)
    lollipop(f, 300, 124, "")
    f.lab(300, 164, "REST + SSE", 14.5)
    f.line([(216, 62), (292, 120)], head=None)
    f.line([(216, 183), (292, 130)], head=None)
    f.line([(308, 124), (378, 124)], head=None)
    f.line([(118, 300), (118, 226)], dash=True, head="open")
    f.lab(128, 270, "vendored into both", 14.5, "start")
    comp(f, 386, 232, 216, 90, "Domain modules", ["five packages"], AMBER)
    comp(f, 386, 370, 216, 90, "Kadi", ["OCR, extraction,", "resolution, privacy"], GREEN)
    f.line([(494, 170), (494, 232)], dash=True, head="open")
    f.line([(494, 322), (494, 370)], dash=True, head="open")
    f.line([(386, 130), (350, 130), (350, 400), (378, 400)], dash=True, head="open")
    comp(f, 780, 20, 212, 86, "PostgreSQL 16", ["relational store"], SLATE)
    comp(f, 780, 232, 212, 90, "Reference tables", ["CGHS, NPPA, rules"], SLATE)
    comp(f, 780, 370, 212, 90, "Groq API", ["optional"], ORANGE)
    lollipop(f, 690, 62, "")
    f.lab(700, 36, "SQL (async ORM)", 14.5)
    f.line([(780, 62), (698, 62)], head=None)
    f.line([(602, 105), (682, 66)], head=None)
    lollipop(f, 690, 415, "HTTPS", False)
    f.line([(780, 415), (698, 415)], head=None)
    f.line([(610, 415), (682, 415)], head=None)
    f.line([(602, 277), (772, 277)], dash=True, head="open")
    return f


def node(f, x, y, w, h, name, col, dash=False):
    d = 12
    f.add(f'<polygon points="{x},{y} {x+d},{y-d} {x+w+d},{y-d} {x+w+d},{y+h-d} {x+w},{y+h} {x+w},{y}" fill="{col[0]}" stroke="{col[1]}" stroke-width="1.5"/>')
    f.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col[0]}" fill-opacity="0.35" stroke="{col[1]}" stroke-width="1.6"{" stroke-dasharray=\"7 4\"" if dash else ""}/>')
    f.line([(x + w, y), (x + w + d, y - d)], head=None, c=col[1])
    f.text(x + 10, y + 21, name, 16, "start", col[1], True)


@fig
def deployment():
    f = F(1000, 450)
    node(f, 8, 40, 176, 130, "«device» Browser", BLUE)
    f.box(20, 80, 150, 62, "Web UI", ["localhost"], BLUE)
    node(f, 8, 230, 176, 130, "«device» Phone", BLUE)
    f.box(20, 270, 150, 62, "Expo app", ["Android / iOS"], BLUE, dash=True)
    node(f, 240, 40, 738, 396, "«execution environment» Docker Compose on one machine; ports bound to 127.0.0.1", TEAL)
    f.box(262, 80, 200, 76, "web container", ["Next.js, port 47100", "non-root"], BLUE)
    f.box(262, 220, 200, 90, "api container", ["Uvicorn, one worker", "port 47101", "EasyOCR on CPU"], TEAL)
    f.box(520, 220, 200, 90, "postgres container", ["PostgreSQL 16", "port 47107", "volume pgdata"], SLATE)
    f.box(262, 352, 200, 62, "model cache", ["OCR / SBERT weights"], SLATE)
    f.box(520, 80, 440, 76, "optional observability override", ["Prometheus, Grafana, Alertmanager,", "Tempo, OpenTelemetry collector"], VIOLET, dash=True)
    f.box(758, 220, 202, 90, "Groq cloud", ["only if a key is set;", "outbound HTTPS"], ORANGE, dash=True)
    f.line([(170, 110), (262, 112)], tail="arrow"); f.lab(214, 100, "HTTP")
    f.line([(170, 300), (262, 280)], dash=True, tail="arrow")
    f.line([(362, 156), (362, 220)], tail="arrow"); f.lab(372, 194, "REST, SSE", a="start")
    f.line([(462, 265), (520, 265)], tail="arrow")
    f.line([(362, 310), (362, 352)])
    f.line([(462, 235), (520, 140)], dash=True); f.lab(520, 190, "metrics, traces", a="start")
    f.line([(440, 310), (440, 336), (860, 336), (860, 310)], dash=True)
    f.text(620, 390, "Public hosting is outside the", 15.5, "start", i=True)
    f.text(620, 410, "scope of the project.", 15.5, "start", i=True)
    return f


@fig
def erd():
    f = F(1000, 600)
    def ent(x, y, name, cols, col, w=262):
        return f.klass(x, y, w, name, cols, col=col)
    ent(8, 8, "kadi_users", ["PK id", "email (unique)", "password_hash"], BLUE)
    ent(8, 140, "kadi_sessions", ["PK id   FK user_id", "token_hash, expires_at"], BLUE)
    ent(369, 8, "kadi_cases", ["PK id   FK owner_user_id", "consent_opt_in, status", "total_charged, expires_at"], GREEN)
    ent(730, 8, "kadi_case_entities", ["PK,FK case_id", "PK,FK entity_id", "source_module"], GREEN)
    ent(730, 136, "kadi_entities", ["PK id", "type, name, value", "meta (JSON)"], GREEN)
    ent(8, 252, "kadi_case_documents", ["PK id   FK case_id", "sha256 (no file)"], GREEN)
    ent(8, 364, "kadi_document_jobs", ["PK id   FK case_id", "state, error_id"], GREEN)
    ent(8, 476, "kadi_resolution_decisions", ["PK id   FK case_id", "action, confidence, signals"], GREEN)
    ent(369, 180, "kadi_module_insights", ["PK id   FK case_id", "module_check, summary"], TEAL)
    ent(369, 292, "kadi_case_actions", ["PK id   FK case_id", "module, status, amounts"], TEAL)
    ent(369, 420, "kadi_case_action_events", ["PK id   FK action_id", "sequence, status, note"], TEAL)
    ent(730, 264, "billnyay_appeals", ["PK id   FK case_id", "letter, pdf, signature"], AMBER)
    ent(730, 376, "daavisetu_claims", ["PK id   FK case_id", "policy, diagnosis, status"], VIOLET)
    ent(730, 488, "bimanyay_cases", ["PK id   FK case_id", "category, outcome"], ROSE)
    def rel(pts, a, b):
        f.line(pts, head=None, c="#4B5563")
        for (x, y), t, (dx, dy) in [(pts[0], a, (0, 0)), (pts[-1], b, (0, 0))]:
            pass
    def card(x, y, t):
        f.lab(x, y, t, 14.5)
    f.line([(100, 140), (100, 100)], head=None); card(114, 114, "1"); card(114, 136, "N")
    f.line([(270, 50), (369, 50)], head=None); card(284, 42, "1"); card(355, 42, "N")
    f.line([(631, 50), (730, 50)], head=None); card(646, 42, "1"); card(716, 42, "N")
    f.line([(861, 98), (861, 136)], head=None); card(873, 112, "N"); card(873, 132, "1")
    # case spine: one case has many records
    f.line([(320, 90), (320, 514), (270, 514)], head=None)
    f.line([(369, 90), (320, 90)], head=None); card(356, 84, "1")
    for y in (290, 402):
        f.line([(320, y), (270, y)], head=None); card(284, y - 6, "N")
    card(284, 508, "N")
    for y in (216, 328):
        f.line([(320, y), (369, y)], head=None); card(355, y - 6, "N")
    f.line([(500, 382), (500, 420)], head=None); card(514, 398, "1"); card(514, 416, "N")
    f.line([(631, 90), (680, 90), (680, 526), (730, 526)], head=None)
    for y in (300, 412):
        f.line([(680, y), (730, y)], head=None); card(716, y - 6, "N" if y > 300 else "0..1")
    card(716, 520, "N")
    return f


@fig
def interaction():
    f = F(1000, 420)
    f.box(360, 150, 280, 120, "Kadi case context", ["entities, bill lines, excerpt,", "consent flag, module insights"], GREEN)
    spots = [(8, 12, "BillNyay", ["reads: bill lines, diagnosis", "writes: audit insight, appeal"], AMBER),
             (360, 8, "DaaviSetu", ["reads: facts, medicines", "writes: claim form"], VIOLET),
             (712, 12, "BimaNyay", ["reads: nothing automatic", "writes: denial record, dates"], ROSE),
             (60, 320, "SchemeSetu", ["reads: income profile", "writes: eligibility insight"], INDIGO),
             (660, 320, "DawaCheck", ["reads: medicines, price basis", "writes: price insight"], CYAN)]
    for x, y, n, l, c in spots:
        f.box(x, y, 280, 88, n, l, c)
    f.line([(200, 100), (380, 150)], tail="arrow")
    f.line([(500, 96), (500, 150)], tail="arrow")
    f.line([(800, 100), (620, 150)], tail="arrow", dash=True)
    f.line([(240, 320), (390, 270)], tail="arrow")
    f.line([(760, 320), (610, 270)], tail="arrow")
    f.lab(176, 200, "modules never call", 17, i=True)
    f.lab(176, 222, "each other", 17, i=True)
    f.lab(824, 200, "Claim Pack gathers", 17, i=True)
    f.lab(824, 222, "every module's output", 17, i=True)
    return f


@fig
def resolution():
    f = F(1000, 394)
    f.box(8, 150, 150, 80, "New mention", ["same case,", "same type"], BLUE)
    sig = [(30, "Lexical  w = 0.9", ["edit distance,", "token overlap"]), (150, "Phonetic  w = 0.7", ["Devanagari romanised,", "Indic phonetic key"]),
           (270, "Semantic  w = 0.5", ["IndicSBERT", "(optional, off)"])]
    for i, (y, t, l) in enumerate(sig):
        f.box(214, y, 230, 90, t, l, GREEN, dash=i == 2)
        f.line([(158, 190), (214, y + 45)])
        f.line([(444, y + 45), (500, 190)], dash=i == 2)
    f.box(500, 150, 160, 80, "Noisy-OR", ["c = 1 − Π(1 − wᵢsᵢ)"], TEAL)
    f.box(486, 8, 190, 94, "Hard guards", ["strength, form, side,", "variant letter,", "hyper / hypo"], ROSE)
    f.line([(580, 102), (580, 150)])
    out = [(30, "MERGE", ["lexical + phonetic", "c ≥ 0.90"], GREEN), (150, "ASK THE PERSON", ["c ≥ 0.70, semantic ≥ 0.80", "or several candidates"], AMBER),
           (270, "NEW ENTITY", ["otherwise, or a", "guard conflicts"], SLATE)]
    for y, t, l, c in out:
        f.box(750, y, 242, 90, t, l, c)
        f.line([(660, 190), (750, y + 45)])
    f.text(500, 386, "The semantic signal may ask a question but never merges on its own.", 16, i=True)
    return f


@fig
def pricebasis():
    f = F(1000, 330)
    f.box(8, 40, 180, 80, "Medicine and", ["amount paid"], BLUE)
    f.diamond(330, 80, 112, 56, ["Held by the", "trust gate?"], VIOLET)
    f.diamond(590, 80, 112, 56, ["Unit basis", "stated?"], AMBER)
    f.box(756, 40, 236, 80, "u = amount ÷ units", ["strip of 15, user entry", "or bill heading"], TEAL)
    f.line([(188, 80), (218, 80)])
    f.line([(442, 80), (478, 80)]); f.lab(460, 71, "no")
    f.line([(702, 80), (756, 80)]); f.lab(729, 71, "yes")
    f.line([(330, 136), (330, 192)]); f.lab(340, 170, "yes", a="start")
    f.box(222, 192, 216, 60, "Withheld", ["until two readers agree"], VIOLET)
    f.line([(590, 136), (590, 192)]); f.lab(600, 170, "no", a="start")
    f.box(482, 192, 216, 60, "CANNOT COMPARE", ["no percentage shown"], ROSE)
    f.line([(874, 120), (874, 150)])
    f.diamond(874, 196, 112, 46, ["u > ceiling", "× 1.05 (GST)?"], AMBER)
    f.line([(874, 242), (874, 266)]); f.lab(884, 260, "no", a="start")
    f.box(766, 266, 216, 56, "WITHIN CEILING", (), GREEN)
    f.line([(762, 196), (730, 196), (730, 294), (700, 294)]); f.lab(736, 250, "yes", a="start")
    f.box(482, 266, 218, 56, "ABOVE CEILING", ["difference per unit"], ROSE)
    f.text(8, 300, "Example: ₹33 for 15 tablets = ₹2.20", 16, "start", i=True)
    f.text(8, 320, "against ₹2.05 (₹2.15 with GST).", 16, "start", i=True)
    return f


@fig
def bimanyay():
    f = F(1000, 380)
    f.box(8, 30, 220, 100, "Stated denial facts", ["category, months of", "cover, fraud alleged,", "policy term named"], BLUE)
    f.box(280, 30, 250, 100, "Two provisions only", ["moratorium (para 13)", "no policy term named", "(para 17(b))"], ROSE)
    f.line([(228, 80), (280, 80)])
    for i, (t, c) in enumerate([("GROUNDS FOUND", GREEN), ("NEEDS MORE INFORMATION", AMBER), ("NO GROUNDS FOUND", SLATE)]):
        y = 14 + i * 52
        f.box(630, y, 362, 40, t, (), c, fs=17)
        f.line([(530, 80), (630, y + 20)])
    f.box(8, 164, 984, 62, "Drafts in English, Hindi or Marathi",
          ["a draft alleges a ground only when one was found; otherwise it asks the insurer written questions"], VIOLET)
    f.line([(500, 130), (500, 164)])
    stages = [("Day 0", "Insurer's Grievance Officer"), ("Day 15", "Bima Bharosa portal"), ("Day 30", "Insurance Ombudsman"), ("Within 1 year", "Ombudsman time limit")]
    for i, (d, t) in enumerate(stages):
        x = 8 + i * 252
        f.box(x, 260, 228, 70, d, [t], TEAL if i < 3 else SLATE)
        if i < 3:
            f.line([(x + 228, 295), (x + 252, 295)])
    f.text(500, 362, "The two 15-day periods are to be verified against the published rules before use.", 16, i=True)
    return f


@fig
def scheme_ready():
    f = F(1000, 340)
    f.group(8, 6, 484, 328, "SchemeSetu: eligibility rules", INDIGO)
    f.box(26, 38, 210, 66, "State, income", ["income is recorded only"], BLUE)
    f.box(264, 38, 210, 66, "Normaliser", ["spellings, cities"], INDIGO)
    f.line([(236, 71), (264, 71)])
    f.box(26, 132, 210, 78, "PM-JAY", ["always", "verification needed"], AMBER)
    f.box(264, 132, 210, 78, "MJPJAY", ["follows state of", "residence"], GREEN)
    f.line([(369, 104), (369, 132)]); f.line([(320, 104), (150, 132)])
    f.box(26, 240, 448, 76, "Result", ["reasoning trace, criteria checked and not checked,", "cited sources, steps to confirm"], TEAL)
    f.line([(131, 210), (131, 240)]); f.line([(369, 210), (369, 240)])
    f.group(508, 6, 484, 328, "DaaviSetu: pre-authorisation readiness", VIOLET)
    f.box(526, 38, 210, 66, "Case facts", ["from Kadi"], GREEN)
    f.box(764, 38, 210, 66, "Hospital playbook", ["private, optional"], BLUE)
    f.box(526, 132, 448, 78, "Checklist", ["each item: present, missing, or needing", "clinical confirmation (software never satisfies it)"], VIOLET)
    f.line([(631, 104), (631, 132)]); f.line([(869, 104), (869, 132)])
    f.box(526, 240, 210, 76, "Reviewer", ["confirms clinical", "facts"], AMBER)
    f.box(764, 240, 210, 76, "Package", ["request PDF and ZIP;", "never submitted"], TEAL)
    f.line([(631, 210), (631, 240)]); f.line([(736, 278), (764, 278)])
    return f


@fig
def results():
    f = F(1000, 330)
    rows = [("Procedure extraction F1", 1.000), ("Billing anomaly, line F1", 0.952), ("Medicine mapping accuracy", 0.942),
            ("Benchmark mapping accuracy", 0.923), ("Entity merge F1", 0.843), ("Retrieval MRR (not in product)", 0.607),
            ("Appeal completeness", 0.551), ("Denial scenarios fully correct", 0.480)]
    x0, sc = 300, 620
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        x = x0 + v * sc
        f.line([(x, 8), (x, 300)], head=None, c="#E5E7EB", sw=1)
        f.text(x, 320, f"{v:.2f}", 15)
    for i, (n, v) in enumerate(rows):
        y = 14 + i * 36
        f.text(x0 - 10, y + 18, n, 16, "end")
        f.rect(x0, y + 2, v * sc, 24, GREEN if v >= 0.9 else AMBER if v >= 0.7 else ROSE, 3, 1.3)
        f.text(x0 + v * sc + 8, y + 19, f"{v:.3f}", 16, "start", b=True)
    return f


for name, fn in FIGS.items():
    if not ONLY or name in ONLY:
        fn().save(name)
        print(name)
