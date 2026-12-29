"""Reads the list of treatments from the Maharashtra order of 4 November 2025 on MJPJAY and PM-JAY, and checks it. Offline.

    python scripts/import_mjpjay_treatments.py --pdf <the order>            checks only
    python scripts/import_mjpjay_treatments.py --pdf <the order> --write    also writes mjpjay_treatments.json in packages/schemesetu/schemesetu/data

Needs PyMuPDF, which Kadi already installs. The order is not in git: data/official_downloads/README.md has its link, and this script refuses a
file with another hash. The two tables (Annexure 1, all treatments; Annexure 2, those kept for government hospitals) are read by their printed
grid. They are in English, so the text layer can be used; the Marathi pages of the same file garble letters and must not be read this way.
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Dict, FrozenSet, Iterable, List, NamedTuple, Set, Tuple

ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = ROOT / "data" / "official_downloads"
FILE = "2026-12-29/schemes/mjpjay-gr-2025-11-04.pdf"
OUT = ROOT / "packages" / "schemesetu" / "schemesetu" / "data" / "mjpjay_treatments.json"
FIELDS = ("number", "speciality", "package", "procedure", "page", "government_only")
HEAD = {
    "document": "Government of Maharashtra order (GR) मफुयो-2025/ई-1044494/MJPJAY & AB-PMJAY, 4 November 2025, Annexures 1 and 2",
    "date": "2025-11-04",
    "link": "https://gr.maharashtra.gov.in/gr/202511041057022117/mr",
    "made_by": "scripts/import_mjpjay_treatments.py --write. Do not edit by hand.",
    "notes": "Names as printed, with the order's own spelling. 'number' is the serial number in Annexure 1: the order prints no treatment code and "
             "no amount. government_only: Annexure 2 (treatments kept for government hospitals) has the same package and procedure. Its number 21 has no "
             "place in Annexure 1 and is left out.",
    "fields": FIELDS,
}


class Table(NamedTuple):
    first_page: int
    last_page: int
    columns: Tuple[int, ...]  # left edge of each column and the right edge of the last, in points
    rows: int  # as the order itself says, page 2, clause (1)


ALL_TREATMENTS = Table(5, 179, (66, 104, 216, 334, 549), 2399)
GOVERNMENT_ONLY = Table(180, 187, (71, 119, 221, 405, 575), 223)
_HEADER_WORDS = {"SR", "NO", "Sr.", "No", "Category", "Specialty"}
_PAGE_HEADER_ENDS = 80  # points from the top
_CELL_MARGINS = 19  # points, both sides together, with the space a next letter would need
# As wide as the cell, but a whole word all the same (looked through by eye; the script prints every word it puts together).
_WHOLE_WORDS = ("Chemoport/implantable", "Discotomy/nucleotomy", "Radiotherpay", "Anaesthesiology/Pain", "ENCEPHALOPATHY")
# Rows of Annexure 2 that stand in Annexure 1 in other words. Each was compared by eye with page 180, 181, 183, 185, 186 or 187.
_PLACED_BY_EYE: Dict[int, Tuple[int, ...]] = {
    4: (2021,), 7: (1336, 1337), 12: (2021,), 23: (2080,), 31: (1298, 1299, 1300), 45: (1298,), 97: (1810,), 165: (1426,), 195: (1615,), 213: (2079,),
}
_NOT_IN_ANNEXURE_1 = {21}  # haemorrhoidectomy and fistulectomy as one operation: left out rather than put on the nearest row

class Line(NamedTuple):
    text: str
    full: bool  # one unbroken run of letters as wide as the cell: the next line may be the rest of the same word


Cell = List[Line]


Texts = Tuple[str, str, str]  # speciality, package, procedure


class Row(NamedTuple):
    number: int
    cells: Tuple[Cell, Cell, Cell]
    page: int


def _grid(page) -> Tuple[Set[int], List[float]]:
    """Left edges of the vertical rules and tops of the horizontal ones."""
    upright: Set[int] = set()
    level: List[float] = []
    for drawing in page.get_drawings():
        for item in drawing["items"]:
            if item[0] == "re":
                x0, y0, x1, y1 = item[1]
            elif item[0] == "l":
                (xa, ya), (xb, yb) = item[1], item[2]
                x0, y0, x1, y1 = min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb)
            else:
                continue
            if x1 - x0 < 2 and y1 - y0 > 8:
                upright.add(round(x0))
            if y1 - y0 < 2 and x1 - x0 > 8:
                level.append(y0)
    return upright, sorted(level)


def _printed_lines(words: Iterable[tuple], cell_width: float) -> Cell:
    lines: List[List[tuple]] = []
    for word in sorted(words, key=lambda w: (w[3], w[0])):
        if lines and abs(lines[-1][0][3] - word[3]) < 4:
            lines[-1].append(word)
        else:
            lines.append([word])
    return [
        Line(" ".join(w[4] for w in sorted(line)), full=len(line) == 1 and line[0][2] - line[0][0] > cell_width - _CELL_MARGINS)
        for line in lines
    ]


def read_table(document, table: Table) -> Tuple[List[Row], List[str]]:
    rows: List[Row] = []
    problems: List[str] = []
    for number in range(table.first_page, table.last_page + 1):
        page = document[number - 1]
        upright, level = _grid(page)
        if upright != set(table.columns):
            problems.append(f"page {number}: the columns are not where they were: {sorted(upright)}")
            continue
        words = [w for w in page.get_text("words") if w[1] > _PAGE_HEADER_ENDS]
        bands: Dict[int, List[tuple]] = {}
        for w in words:
            middle = (w[1] + w[3]) / 2
            bands.setdefault(sum(y < middle for y in level), []).append(w)
        for _, band in sorted(bands.items()):
            columns: List[List[tuple]] = [[], [], [], []]
            for w in band:
                columns[sum(w[0] + 1 >= x for x in table.columns[1:4])].append(w)
            serial = " ".join(w[4] for w in columns[0])
            cells = tuple(_printed_lines(c, right - left) for c, left, right in zip(columns[1:], table.columns[1:], table.columns[2:]))
            if serial.isdigit():
                rows.append(Row(int(serial), cells, number))
            elif not serial and rows:
                # The rest of a row that began on the page before.
                rows[-1] = rows[-1]._replace(cells=tuple(a + b for a, b in zip(rows[-1].cells, cells)))
            elif number != table.first_page or not (_HEADER_WORDS & {w[4] for w in band} or "परि" in "".join(w[4] for w in band) or "2025" in serial or not serial.isascii()):
                problems.append(f"page {number}: not read: {[w[4] for w in band]}")
    return rows, problems


def _goes_on(first: str, rest: str) -> bool:
    same_case = rest[0].islower() or (rest[0].isupper() and first[-3:].isupper())
    return same_case and first[-1].isalpha() and not first.endswith(_WHOLE_WORDS)


def joined(cell: Cell) -> str:
    """One line of text. A word too long for a narrow cell is printed in two parts without a hyphen ("Endocrin/ology"); they are put together."""
    text, cut = "", False
    for line in cell:
        cut = (cut and _goes_on(text, line.text)) or (bool(re.search(r"\w-$", text)) and line.text[0].isalnum())
        text += line.text if cut or not text else " " + line.text
        cut = line.full
    return text


def _words(package: str, procedure: str) -> FrozenSet[str]:
    return frozenset(re.findall(r"[a-z0-9]+", f"{package} {procedure}".lower()))


def _kept_for_government(texts: Dict[int, Texts], kept: Dict[int, Texts]) -> Tuple[Set[int], List[int]]:
    """Numbers in Annexure 1 that Annexure 2 repeats, and the numbers of Annexure 2 with no place. The second list often repeats the package name
    inside the procedure name, so the words are compared and not their order; two rows of the first list with the same words are not told apart."""
    by_words: Dict[FrozenSet[str], List[int]] = {}
    by_text: Dict[str, List[int]] = {}
    for number, (_, package, procedure) in texts.items():
        by_words.setdefault(_words(package, procedure), []).append(number)
        by_text.setdefault(re.sub(r"[^a-z0-9]", "", (package + procedure).lower()), []).append(number)
    found: Set[int] = set()
    lost: List[int] = []
    for number, (_, package, procedure) in kept.items():
        same_words = by_words.get(_words(package, procedure), [])
        places = (
            _PLACED_BY_EYE.get(number)
            or by_text.get(re.sub(r"[^a-z0-9]", "", (package + procedure).lower()))
            or (same_words if len(same_words) == 1 else [])
        )
        found.update(places)
        if not places and number not in _NOT_IN_ANNEXURE_1:
            lost.append(number)
    return found, lost


def import_rows(path: Path) -> Tuple[List[list], List[str], List[str]]:
    """(rows as in FIELDS, problems that stop the import, words put together, to look through)."""
    import fitz

    with fitz.open(path) as document:
        everything, problems = read_table(document, ALL_TREATMENTS)
        kept, more = read_table(document, GOVERNMENT_ONLY)
    problems += more
    for name, table, rows in (("Annexure 1", ALL_TREATMENTS, everything), ("Annexure 2", GOVERNMENT_ONLY, kept)):
        if [r.number for r in rows] != list(range(1, table.rows + 1)):
            problems.append(f"{name}: expected the numbers 1 to {table.rows}, read {len(rows)} rows")
        problems += [f"{name}, number {r.number}: an empty cell" for r in rows if not all(r.cells)]
    texts, kept_texts = ({r.number: tuple(joined(c) for c in r.cells) for r in rows} for rows in (everything, kept))
    government, lost = _kept_for_government(texts, kept_texts)
    problems += [f"Annexure 2, number {number}, has no place in Annexure 1: {kept_texts[number]}" for number in lost]
    out = [[r.number, *texts[r.number], r.page, r.number in government] for r in everything]
    joins = [f"number {r.number}: {a.text} + {b.text}" for r in everything for c in r.cells for a, b in zip(c, c[1:]) if a.full and _goes_on(a.text, b.text)]
    return out, problems, joins


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=Path, default=DOWNLOADS / FILE)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    hashes = dict(reversed(line.split(maxsplit=1)) for line in (DOWNLOADS / "sha256.txt").read_text(encoding="utf-8").splitlines() if line.strip())
    expected = next(value for name, value in hashes.items() if name.strip().lstrip("*./").endswith("mjpjay-gr-2025-11-04.pdf"))
    if hashlib.sha256(args.pdf.read_bytes()).hexdigest() != expected:
        sys.exit(f"{args.pdf} is not the file recorded in {DOWNLOADS / 'sha256.txt'}")
    rows, problems, joins = import_rows(args.pdf)
    print(f"treatments: {len(rows)}, kept for government hospitals: {sum(r[-1] for r in rows)}, specialities as printed: {len({r[1] for r in rows})}")
    print(f"words put together: {len(joins)}\n" + "\n".join("  " + j for j in joins))
    if problems:
        print(f"PROBLEMS: {len(problems)}\n" + "\n".join("  " + p for p in problems[:40]))
        sys.exit(1)
    if args.write:
        lines = ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
        text = json.dumps(HEAD, ensure_ascii=False, indent=1)[:-2] + ',\n "rows": [\n' + lines + "\n]}\n"
        json.loads(text)
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
