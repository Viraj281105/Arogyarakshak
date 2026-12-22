"""Reads the full CGHS rate list from data/raw/cghs_rates.pdf and checks it (issue 13). Offline.

    python scripts/import_cghs_rates.py            checks only
    python scripts/import_cghs_rates.py --write    also writes packages/billnyay/billnyay/data/cghs_full_tier1.json

Needs PyMuPDF, which Kadi already installs. The tables are read by their printed grid lines. Reading the PDF as plain text
puts prices on the wrong rows, so do not switch to text extraction.
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data" / "raw" / "cghs_rates.pdf"
DATA = ROOT / "packages" / "billnyay" / "billnyay" / "data"
OUT = DATA / "cghs_full_tier1.json"
CODE = re.compile(r"[A-Z]{1,4}\s?\d{1,4}[A-Z]?")
FIELDS = ("code", "name", "non_nabh", "nabh", "super_speciality", "speciality", "page")


def clean(cell):
    # A line break inside a cell is a space, unless the word was cut at a hyphen or slash.
    text = re.sub(r"(?<=[-/])\n(?=\S)", "", cell or "").replace("\n", " ")
    return " ".join(text.replace("\u2013", "-").replace("\u2019", "'").split())


def read_rows(pdf_path):
    """Three lists of rows, one for each city tier, and the table rows that could not be read."""
    import fitz

    tiers, unread = [], []
    with fitz.open(pdf_path) as document:
        for number, page in enumerate(document, 1):
            for table in page.find_tables().tables:
                rows = [[clean(c) for c in cells] for cells in table.extract()]
                is_rate = [len(cells) == 7 and cells[0].isdigit() and bool(CODE.fullmatch(cells[1])) for cells in rows]
                if not any(is_rate):
                    continue  # a list of cities, a worked example
                for cells, rate in zip(rows, is_rate):
                    if rate:
                        if cells[0] == "1":
                            tiers.append([])
                        tiers[-1].append((int(cells[0]), cells, number))
                    elif tiers and cells[2] and not any(cells[:2] + cells[3:]):
                        tiers[-1][-1][1][2] += " " + cells[2]  # a long name that runs on to the next page
                    elif any(cells) and not cells[0].startswith("Sr") and "NABH" not in " ".join(cells):
                        unread.append((number, cells))
    return tiers, unread


def as_row(entry):
    _, cells, page = entry
    rates = [int(c.replace(",", "")) if re.fullmatch(r"[\d,]+", c) else None for c in cells[3:6]]
    return dict(zip(FIELDS, [cells[1].replace(" ", ""), cells[2], *rates, cells[6], page]))


def check(tiers, unread):
    """(problems that stop the import, oddities in the document to list)."""
    problems, notes = [], []
    if len(tiers) != 3:
        return [f"expected three tier lists, found {len(tiers)}"], notes
    problems += [f"page {page}: a table row was not read: {cells}" for page, cells in unread]
    lists = [[as_row(e) for e in tier] for tier in tiers]
    for name, tier, rows in zip(("I", "II", "III"), tiers, lists):
        serials = [e[0] for e in tier]
        if serials != list(range(1, len(serials) + 1)):
            gaps = [(a, b) for a, b in zip(serials, serials[1:]) if b != a + 1]
            problems.append(f"Tier {name}: serial numbers are not continuous: {gaps[:8]}")
        for r in rows:
            if not r["name"] or None in (r["non_nabh"], r["nabh"], r["super_speciality"]) or not r["nabh"]:
                problems.append(f"Tier {name} page {r['page']}: incomplete row {r}")
        repeated = [c for c, n in Counter(r["code"] for r in rows).items() if n > 1]
        if repeated:
            notes.append(f"Tier {name}: codes printed on more than one row: {repeated}")
    if problems:
        return problems, notes
    one = lists[0]
    for name, share, rows in (("II", 0.9, lists[1]), ("III", 0.8, lists[2])):
        if len(rows) != len(one):
            notes.append(f"Tier {name} has {len(rows)} rows and Tier I has {len(one)}")
        by_code = {r["code"]: r for r in rows}
        for r in one:
            other = by_code.get(r["code"])
            if other is None:
                notes.append(f"{r['code']} is not in the Tier {name} list")
            elif other["nabh"] != r["nabh"] and abs(other["nabh"] - share * r["nabh"]) > 1:
                notes.append(f"{r['code']} {r['name'][:60]}: Tier I {r['nabh']}, Tier {name} {other['nabh']}, expected about {share * r['nabh']:.0f} or the same")
    for r in one:
        if r["non_nabh"] != r["nabh"] and abs(r["non_nabh"] - 0.85 * r["nabh"]) > 1:
            notes.append(f"{r['code']} {r['name'][:60]}: NABH {r['nabh']}, non-NABH {r['non_nabh']}, expected about {0.85 * r['nabh']:.0f} or the same")
        if r["super_speciality"] != r["nabh"] and abs(r["super_speciality"] - 1.15 * r["nabh"]) > 1:
            notes.append(f"{r['code']} {r['name'][:60]}: NABH {r['nabh']}, super speciality {r['super_speciality']}, expected about {1.15 * r['nabh']:.0f} or the same")
    return problems, notes


def compare_with_curated(rows):
    """The hand-picked rates in use were checked by eye earlier, so they test this import."""
    curated = json.loads((DATA / "cghs_rates.json").read_text(encoding="utf-8"))["rates"]
    by_code = {}
    for r in rows:
        by_code.setdefault(r["code"], []).append(r["nabh"])
    seen, wrong = set(), []
    for key, entry in curated.items():
        code = entry.get("code")
        if code and code not in seen:
            seen.add(code)
            if entry["benchmark_rate"] not in by_code.get(code, []):
                wrong.append(f"{key} ({code}): in use {entry['benchmark_rate']}, read from the PDF {by_code.get(code)}")
    return len(seen), wrong


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    tiers, unread = read_rows(PDF)
    problems, notes = check(tiers, unread)
    print("rows in each tier list:", [len(t) for t in tiers])
    rows = [as_row(e) for e in tiers[0]] if tiers else []
    compared, wrong = compare_with_curated(rows)
    print(f"rates already in use, compared by code: {compared}, different: {len(wrong)}")
    problems += wrong
    print(f"\noddities in the document: {len(notes)}")
    print("\n".join("  " + n for n in notes))
    if problems:
        print(f"\nPROBLEMS: {len(problems)}\n" + "\n".join("  " + p for p in problems[:40]))
        sys.exit(1)
    if args.write:
        head = {
            "document": "CGHS Office Memorandum F.No.5-16/CGHS(HQ)/HEC/2024(PartI), 3 October 2025, effective 13 October 2025",
            "file": "data/raw/cghs_rates.pdf",
            "list": "Annexure I, part A: Tier I cities, semi-private ward",
            "made_by": "scripts/import_cghs_rates.py --write. Do not edit by hand.",
            "fields": FIELDS,
        }
        lines = ",\n".join(json.dumps([r[f] for f in FIELDS], ensure_ascii=False) for r in rows)
        OUT.write_text(json.dumps(head, ensure_ascii=False, indent=1)[:-2] + ',\n "rows": [\n' + lines + "\n]}\n", encoding="utf-8", newline="\n")
        json.loads(OUT.read_text(encoding="utf-8"))
        print(f"\nwrote {len(rows)} rows to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
