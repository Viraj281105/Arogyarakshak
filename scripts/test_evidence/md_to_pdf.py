#!/usr/bin/env python3
"""Turn a Markdown report into a PDF: Times New Roman, black text, cover, contents with page numbers.

    python scripts/test_evidence/md_to_pdf.py report.md report.pdf --title "..." --subtitle "..." --meta "line" ...

Needs: markdown-it-py and PyMuPDF (both already in the project's venv) and Microsoft Edge for the print step.
Images referenced from the Markdown must be absolute file:// URLs or paths relative to the Markdown file.
"""

from __future__ import annotations

import argparse
import html
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import pymupdf
from markdown_it import MarkdownIt

EDGE_CANDIDATES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                   r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]
FONT = "C:/Windows/Fonts/times.ttf"
CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
* { font-family: 'Times New Roman', Times, serif !important; color: #000 !important; }
body { font-size: 10.5pt; line-height: 1.35; }
.cover { text-align: center; margin-top: 62mm; page-break-after: always; }
.cover h1 { font-size: 24pt; margin: 0 0 8mm 0; }
.cover .sub { font-size: 13pt; margin: 2mm 0; }
.cover .meta { font-size: 11pt; margin-top: 16mm; line-height: 1.6; }
.toc { page-break-after: always; }
.toc h2 { border: 0; font-size: 16pt; }
.toc table { width: 100%; border: 0; font-size: 11pt; }
.toc td { border: 0; padding: 2pt 0; }
.toc td.n { text-align: right; width: 12mm; }
h2 { font-size: 15pt; border-bottom: 1.2pt solid #000; padding-bottom: 2pt; margin: 16pt 0 6pt; break-after: avoid; }
h3 { font-size: 12pt; margin: 12pt 0 4pt; break-after: avoid; }
p { margin: 4pt 0; orphans: 2; widows: 2; }
p:has(+ table), p:has(+ figure), p:has(+ pre) { break-after: avoid; }
ul, ol { margin: 3pt 0 3pt 16pt; padding: 0; } li { margin: 1.5pt 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; font-size: 8.8pt; line-height: 1.25; }
tr { page-break-inside: avoid; }
th, td { border: 0.6pt solid #000; padding: 2.5pt 4pt; vertical-align: top; text-align: left; overflow-wrap: break-word; }
th:first-child, td:first-child { min-width: 17mm; }
th { background: #E7E6E6; font-weight: bold; }
code { background: #F0F0F0; padding: 0 1.5pt; font-size: 95%; overflow-wrap: break-word; }
pre { border: 0.6pt solid #000; background: #F7F7F7; padding: 5pt 7pt; font-size: 9.5pt; white-space: pre-wrap; margin: 6pt 0; }
pre code { background: none; padding: 0; }
figure { margin: 8pt 0; text-align: center; page-break-inside: avoid; }
figure img { width: 100%; }
figcaption { font-size: 9.5pt; font-style: italic; margin-top: 3pt; }
hr { display: none; }
"""


def plain(t: str) -> str:
    return re.sub(r"<[^>]+>", "", html.unescape(t))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--title", required=True); ap.add_argument("--subtitle", default="")
    ap.add_argument("--meta", action="append", default=[]); ap.add_argument("--header", default="")
    a = ap.parse_args()
    src, out = pathlib.Path(a.src).resolve(), pathlib.Path(a.out).resolve()
    md = src.read_text(encoding="utf-8")
    md = re.sub(r"^# .+\n", "", md, count=1)  # the cover carries the title
    body = MarkdownIt("commonmark", {"html": True}).enable("table").render(md)
    h2 = re.findall(r"<h2>(.*?)</h2>", body)
    edge = next((e for e in EDGE_CANDIDATES if pathlib.Path(e).exists()), None)
    if not edge:
        print("Microsoft Edge not found", file=sys.stderr); return 1
    work = pathlib.Path(tempfile.mkdtemp(prefix="mdpdf_"))

    def page(nums):
        toc = "".join(f"<tr><td>{html.escape(plain(t))}</td><td class='n'>{nums.get(i, '')}</td></tr>" for i, t in enumerate(h2))
        meta = "<br>".join(html.escape(m) for m in a.meta)
        return (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(a.title)}</title><style>{CSS}</style></head><body>"
                f"<div class='cover'><h1>{html.escape(a.title)}</h1><div class='sub'>{html.escape(a.subtitle)}</div>"
                f"<div class='meta'>{meta}</div></div><div class='toc'><h2>Contents</h2><table>{toc}</table></div>{body}</body></html>")

    def render(nums, pdf):
        f = work / "doc.html"; f.write_text(page(nums), encoding="utf-8")
        prof = tempfile.mkdtemp(prefix="edgeprof_")
        r = subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={prof}",
                            f"--print-to-pdf={pdf}", f.as_uri()], capture_output=True, text=True, timeout=300)
        shutil.rmtree(prof, ignore_errors=True)
        if r.returncode or not pathlib.Path(pdf).exists():
            raise SystemExit(f"edge failed: {r.returncode} {r.stderr[-300:]}")

    def find_pages(pdf):
        d = pymupdf.open(pdf); found = {}
        for i, t in enumerate(h2):
            key = plain(t)[:25]
            for pn in range(2, len(d)):
                if key in d[pn].get_text().replace("\n", " "):
                    blocks = d[pn].get_text("dict")["blocks"]
                    if any(l["spans"] and "".join(s["text"] for s in l["spans"]).strip().startswith(key) and l["spans"][0]["size"] > 13
                           for b in blocks if b["type"] == 0 for l in b["lines"]):
                        found[i] = pn + 1; break
        return found

    tmp = work / "pass.pdf"
    render({}, tmp); nums = find_pages(tmp); render(nums, tmp)
    assert nums == find_pages(tmp), "contents page numbers moved between passes"
    d = pymupdf.open(tmp)
    d.set_toc([[1, "Contents", 2]] + [[2, plain(t), nums[i]] for i, t in enumerate(h2) if i in nums])
    n, font = len(d), pymupdf.Font(fontfile=FONT)
    for i, p in enumerate(d):
        if i == 0: continue
        txt = f"Page {i + 1} of {n}"
        p.insert_text((p.rect.width / 2 - font.text_length(txt, 9) / 2, p.rect.height - 28), txt, fontsize=9, fontname="TNR", fontfile=FONT)
        if a.header: p.insert_text((45, 30), a.header, fontsize=8.5, fontname="TNR", fontfile=FONT)
    d.set_metadata({"title": a.title, "subject": a.subtitle})
    out.parent.mkdir(parents=True, exist_ok=True)
    d.save(out, garbage=3, deflate=True)
    shutil.rmtree(work, ignore_errors=True)
    print(f"{out} ({n} pages, {len(nums)}/{len(h2)} headings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
