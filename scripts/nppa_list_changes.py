"""Puts a new price list beside the one before it, so that a person sees what a reload changed (plan item M7, ADR-080).

Each April nearly all ceilings move by one percentage, the change of the wholesale price index. A price that moved
otherwise is the place where a reading fault would show, so those are listed one by one.
"""

import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages" / "dawacheck"))
from dawacheck.price_list import in_force_from as in_force  # noqa: E402

ROUNDING = 0.011  # rupees: both prices are rounded to a paisa
_TEXT_FILES = {".py", ".ts", ".tsx", ".md"}


def _plain(text):
    return re.sub(r"[^a-z0-9.%]", "", re.sub(r"(\d)\.0+(?=\D|$)", r"\1", text.lower()))


def _key(row):
    return tuple(_plain(row.get(k) or "") for k in ("form", "strength", "unit")) + (_plain(row.get("ingredient") or row["name"]),)


def _all_rows(content):
    return content["rows"] + content["hand_read"]


def compare(old, new):
    before = defaultdict(list)
    for row in sorted(_all_rows(old), key=lambda r: float(r["price"])):
        before[_key(row)].append(row)
    pairs, added = [], []
    for row in sorted(_all_rows(new), key=lambda r: float(r["price"])):
        same = before[_key(row)]
        if same:
            pairs.append((same.pop(0), row))
        else:
            added.append(row)
    # Prices of a rupee and more: below that, one paisa is more than a percent.
    ratios = [float(n["price"]) / float(o["price"]) for o, n in pairs if float(o["price"]) >= 1]
    usual = median(ratios) if ratios else 1.0
    unusual = [(o, n) for o, n in pairs
               if abs(float(n["price"]) - float(o["price"]) * usual) > ROUNDING + float(o["price"]) * 0.0005]
    return {
        "same_row": len(pairs), "same_price": sum(o["price"] == n["price"] for o, n in pairs), "usual_change": round((usual - 1) * 100, 2),
        "unusual": sorted(unusual, key=lambda p: (_key(p[1])[-1], _key(p[1]))), "gone": [row for rows in before.values() for row in rows], "new": added,
    }


def summary(found):
    return (f"Beside the list before: {found['same_row']} rows are in both, {found['same_price']} with the same price; the usual change is {found['usual_change']:+.2f}%. "
            f"To look at: {len(found['unusual'])} prices that moved otherwise, {len(found['gone'])} rows gone, {len(found['new'])} new.")


def _cell(row):
    return f"{row['name']}, {row['form']} {row['strength']}, {row['unit']}".replace("|", "/")


def as_page(found, old, new):
    lines = [
        f"# NPPA prices in force from {in_force(new)}: what changed", "",
        f"Made by `scripts/import_nppa_prices.py`; do not edit by hand. The list before was in force from {in_force(old)}.", "", summary(found), "",
        "A price that moved otherwise is right if the order prints it. Look up each one in the PDF.",
        "", f"## Prices that moved otherwise: {len(found['unusual'])}", "",
    ]
    if found["unusual"]:
        lines += ["| Order | No. | Medicine | Before | Now | Change |", "|---|---|---|---|---|---|"]
        lines += [f"| {n['order']} | {n['serial']} | {_cell(n)} | {o['price']} | {n['price']} | {(float(n['price']) / float(o['price']) - 1) * 100:+.1f}% |" for o, n in found["unusual"]]
    for title, rows in (("Rows that are gone, or are printed otherwise now", found["gone"]), ("New rows, or rows printed otherwise before", found["new"])):
        lines += ["", f"## {title}: {len(rows)}", ""]
        if rows:
            lines += ["| Order | No. | Medicine | Price |", "|---|---|---|---|"]
            lines += [f"| {r['order']} | {r['serial']} | {_cell(r)} | {r['price']} |" for r in sorted(rows, key=lambda r: (_key(r)[-1], _key(r)))]
    return lines


def _figures(content):
    """How a sentence states the facts of a list: its dates in words, and its number of rows."""
    days = {in_force(content), *(date.fromisoformat(o["date"]) for o in content["orders"]), *([date.fromisoformat(content["read_on"])] if content.get("read_on") else [])}
    return {f"{day.day} {day:%B %Y}" for day in days} | {str(len(_all_rows(content)))}


def old_figures(old, new, places):
    """[(file, line number)] of sentences that state a figure of the old list which the new one does not have."""
    gone = _figures(old) - _figures(new)
    if not gone:
        return []
    pattern = re.compile(r"(?<![\w.,])(?:" + "|".join(sorted(map(re.escape, gone))) + r")(?![\w]|[.,]\d)")
    found = []
    for place in places:
        for path in sorted(place.rglob("*")) if place.is_dir() else [place]:
            if path.suffix in _TEXT_FILES and not {"node_modules", "generated"} & set(path.parts):
                found += [(path, n) for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1) if pattern.search(line)]
    return found
