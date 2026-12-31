"""Compares NPPA's price table (the web page, saved as a CSV) with NPPA's orders, and writes down every difference.

The orders win: no price is taken from the table. Each row of an order is paired with the most similar row of the same order
in the table; what still differs after the pairing is listed for a person to look at.
"""

import csv
import re
from collections import defaultdict
from difflib import SequenceMatcher

_TABLE_PRICE = re.compile(r"₹\s*([\d.,]+)\s*\((.*)\)\s*$")


def _plain(text):
    """Spelling of units, spaces, capitals, the marks (A), (B) and (p) make no difference."""
    text = re.sub(r"\(\s*[abcp]\s*\)", " ", text.lower())
    for pattern, same in ((r"\bgms?\b", "g"), (r"(?<=\d)gm\b", "g"), (r"\b(per|each|1)\b(?!\s*:)", " "), (r"tablets?", "tablet"), (r"\binj\b", "injection"), (r"(\d)\.0+\b", r"\1")):
        text = re.sub(pattern, same, text)
    return re.sub(r"[^a-z0-9.%:]", "", text)


def _figures(text):
    return sorted(float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text))


def _table(path):
    rows = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            price, unit = _TABLE_PRICE.match(row["ceiling_price"]).groups()
            rows["S.O. " + row["so_number"]].append(
                {"sl_no": row["sl_no"], "name": row["formulation"], "printed": row["dosage_strength"], "price": price.replace(",", ""), "unit": unit})
    return rows


def _order_rows(content):
    """The rows as the orders of 25 March printed them, with those a later order has replaced since."""
    rows = defaultdict(list)
    for row in content["rows"] + content["special_packs"] + content["replaced"]:
        for strength in (row["strength"], *row.get("also_strength", ())):  # the table has one row for each
            rows[row["order"]].append({**row, "printed": f"{row['form']} {strength}".strip()})
    return rows


def _likeness(one, two):
    score = 3 * SequenceMatcher(None, _plain(one["name"]), _plain(two["name"])).ratio()
    score += 2 * SequenceMatcher(None, _plain(one["printed"]), _plain(two["printed"])).ratio()
    score += 1.5 * (_figures(one["printed"]) == _figures(two["printed"]))
    gap = abs(float(one["price"]) - float(two["price"])) / float(one["price"])
    return score + (3 if gap == 0 else 2.5 if gap < 0.002 else 0)


def _same_rows(ordered, table):
    """Rows without any difference are paired first; only the few others are compared one by one."""
    waiting = defaultdict(list)
    for j, t in enumerate(table):
        waiting[_plain(t["name"]), _plain(t["printed"]), t["price"]].append(j)
    paired = {}
    for i, o in enumerate(ordered):
        same = waiting[_plain(o["name"]), _plain(o["printed"]), o["price"]]
        if same:
            paired[i] = same.pop(0)
    return paired, set(paired.values())


def compare(content, folder):
    """[(kind of difference, order, order row or None, table row or None)], in the order of the orders."""
    if not (folder / "ceiling-prices.csv").exists():
        return None  # NPPA's table was not saved for this list
    listed = _table(folder / "ceiling-prices.csv")
    for number, rows in _table(folder / "special-packs.csv").items():
        listed[number] += rows
    found = []
    for number, ordered in _order_rows(content).items():
        table = listed.pop(number, None)
        if table is None:
            continue  # an order later than the table
        paired, taken = _same_rows(ordered, table)
        rest = [(_likeness(o, t), i, j) for i, o in enumerate(ordered) if i not in paired for j, t in enumerate(table) if j not in taken]
        for score, i, j in sorted(rest, key=lambda p: (-p[0], p[1], p[2])):
            if i not in paired and j not in taken and score > 3.5:
                paired[i] = j
                taken.add(j)
        for i, row in enumerate(ordered):
            if i not in paired:
                found.append(("not in the table", number, row, None))
                continue
            other = table[paired[i]]
            if row["price"] != other["price"]:
                found.append(("price", number, row, other))
            if _figures(row["printed"]) != _figures(other["printed"]):
                found.append(("strength", number, row, other))
            elif _plain(row["printed"]) != _plain(other["printed"]):
                found.append(("form", number, row, other))
            if _plain(row["name"]) != _plain(other["name"]):
                found.append(("name", number, row, other))
        found += [("not in the order", number, None, t) for j, t in enumerate(table) if j not in taken]
    found += [("not in the order", number, None, t) for number, rows in listed.items() for t in rows]
    return found


_KINDS = (
    ("price", "Price", "The price in the order is used."),
    ("not in the order", "In the table, not in the orders", ""),
    ("not in the table", "In the orders, not in the table", ""),
    ("strength", "Strength or a figure in it", "The wording of the order is used."),
    ("name", "Name", "The order's name is shown. Where both names mean one medicine, the matcher knows both (`scripts/nppa_readings.py`)."),
    ("form", "Form or wording", "Mostly \"per ml\" missing from the table, which would make a strength per ml look like the content of a vial."),
)


def _cell(row, order_side):
    if row is None:
        return "-"
    text = f"{row['name']}, {row['printed']}: {row['price']}"
    return (text if order_side else f"no. {row['sl_no']}: {text}").replace("|", "/")


def report(content, folder):
    found = compare(content, folder)
    lines = [
        "# NPPA price list: what was read and where NPPA's table differs", "",
        "Made by `scripts/import_nppa_prices.py`; do not edit by hand. Source: National Pharmaceutical Pricing Authority (NPPA).", "",
        "The prices in `packages/dawacheck/dawacheck/data/nppa_ceilings.json` come from the text of the orders. NPPA's own price table "
        "(`ceiling-prices.csv`, `special-packs.csv`) was only compared with them.", "",
        "## Orders", "", "| Order | Date | Rows read | File |", "|---|---|---|---|",
        *(f"| {o['number']} | {o['date']} | {o['rows']}{' (by hand)' if o['number'] in {r['order'] for r in content['hand_read']} else ''} | {o['file']} |" for o in content["orders"]),
        "", "## Rows replaced by a later order", "", "These prices are not used.", "", "| Order | No. | Medicine | Old price | Replaced by |", "|---|---|---|---|---|",
        *(f"| {r['order']} | {r['serial']} | {r['name']}, {r['form']} {r['strength']} | {r['price']} | {r['replaced_by']} |" for r in content["replaced"]),
        "", "## Orders without a price", "", *(f"- {n['order']} ({n['date']}): {n['why']}" for n in content["no_price"]),
    ]
    if found is None:
        return "\n".join([*lines, "", "## NPPA's own table", "", "Not saved for this list, so nothing was compared with it."]) + "\n"
    for kind, title, remark in _KINDS:
        rows = [f for f in found if f[0] == kind]
        lines += ["", f"## {title}: {len(rows)}", ""]
        if rows:
            lines += [*([remark, ""] if remark else []), "| Order | No. | The order says | The table says |", "|---|---|---|---|"]
            lines += [f"| {number} | {row['serial'] if row else '-'} | {_cell(row, True)} | {_cell(other, False)} |" for _, number, row, other in rows]
    return "\n".join(lines) + "\n"
