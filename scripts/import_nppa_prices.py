"""Builds DawaCheck's price list from NPPA's own orders and checks NPPA's price table against them (plan item M1). Offline.

    python scripts/import_nppa_prices.py <folder with the NPPA files> --draft    drafts the table of new orders for nppa_readings.py
    python scripts/import_nppa_prices.py <folder with the NPPA files>            checks only
    python scripts/import_nppa_prices.py <folder with the NPPA files> --write    also writes the price list and the comparisons

The steps of a yearly reload are in docs/operations/nppa-yearly-reload.md.

The files are the ones named in data/official_downloads/README.md; each is compared with its hash in sha256.txt first.
The orders are the authority. NPPA's table on its website is only compared with them, and every difference is listed.
Needs PyMuPDF, which Kadi already installs. What a person decided while reading is in nppa_readings.py, never here.
"""

import argparse
import hashlib
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nppa_draft_orders  # noqa: E402
import nppa_list_changes as changes  # noqa: E402
import nppa_readings as readings  # noqa: E402
import nppa_table_check  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "packages" / "dawacheck" / "dawacheck" / "data" / "nppa_ceilings.json"
REPORT = ROOT / "docs" / "evaluation" / "nppa-price-list.md"
HASHES = ROOT / "data" / "official_downloads" / "sha256.txt"
# Where sentences state the dates and the size of the list. Those that a program can fill in are not written out there.
SENTENCES = [ROOT / place for place in ("README.md", "apps/web/app", "apps/mobile/src", "apps/api/app", "packages/dawacheck/dawacheck", "packages/dawacheck/README.md", "docs/api")]

SERIAL = re.compile(r"(\d{1,3})\.?")
REPLACES = re.compile(r"(\d{4})\(E\).*?Sl\. ?No\. ?(\d{1,3})")


def check_hashes(folder):
    known = dict(reversed(line.split()) for line in HASHES.read_text(encoding="utf-8").splitlines() if f"{readings.FOLDER}/" in line)
    if not known:
        return [f"{HASHES.name} names no file under {readings.FOLDER}"]
    found = {f"{readings.FOLDER}/{p.name}": hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.is_file()}
    return [f"{name}: missing, or not the file that was downloaded" for name in known if found.get(name) != known[name]]


# --- reading a table by its printed lines -------------------------------------------------------


def _lines(page):
    """The positions of the vertical and the horizontal lines of a page."""
    vertical, horizontal = [], []
    for drawing in page.get_cdrawings():
        for item in drawing["items"]:
            if item[0] == "re":
                x0, y0, x1, y1 = item[1]
            elif item[0] == "l":
                (x0, y0), (x1, y1) = item[1], item[2]
            else:
                continue
            (x0, x1), (y0, y1) = sorted((x0, x1)), sorted((y0, y1))
            if x1 - x0 < 2 <= y1 - y0:
                vertical.append(((x0 + x1) / 2, y0, y1))
            elif y1 - y0 < 2 <= x1 - x0:
                horizontal.append(((y0 + y1) / 2, x0))
    return vertical, horizontal


def _distinct(values, gap=3):
    out = []
    for value in sorted(values):
        if not out or value - out[-1] > gap:
            out.append(value)
    return out


def table_rows(page):
    """The cells of every ruled row of a page. A line of text belongs to the cell its middle lies in."""
    vertical, horizontal = _lines(page)
    if not vertical:
        return
    left = min(x for x, _, _ in vertical)
    edges = _distinct(y for y, x0 in horizontal if x0 < left + 6)
    text = [(line["bbox"], "".join(s["text"] for s in line["spans"]).strip())
            for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])]
    for top, bottom in zip(edges, edges[1:]):
        columns = _distinct(x for x, y0, y1 in vertical if y0 - 1 <= (top + bottom) / 2 <= y1 + 1)
        cells = [[] for _ in columns[:-1]]
        for (x0, y0, _, y1), words in text:
            if not words or not top <= (y0 + y1) / 2 < bottom:
                continue
            for i in range(len(cells)):
                if columns[i] - 2 <= x0 < columns[i + 1] - 2:
                    cells[i].append((round(y0), x0, words))
                    break
        if cells:
            yield [" ".join(" ".join(w for _, _, w in sorted(cell)).split()) for cell in cells]


def order_rows(folder, order):
    """(page, cells) for every numbered row of the price table in the English part of an order."""
    pymupdf = nppa_draft_orders.pdf_library()

    with pymupdf.open(folder / order["file"]) as document:
        named = [i for i, page in enumerate(document) if re.search(rf"S\.\s?O\.\s*{order['so']}\s?\(E\)", page.get_text())]
        # The English text starts where its number is printed; `first_page` is for the order whose English table stands on a page without it.
        starts = [order["first_page"] - 1] if named and order["first_page"] > 1 else named
        if not starts:
            return []
        return [(i + 1, cells) for i in range(starts[0], len(document)) for cells in table_rows(document[i])
                if len(cells) == order["columns"] and SERIAL.fullmatch(cells[0])]


# --- one row ------------------------------------------------------------------------------------


def split_form(text):
    """"Tablet 500 mg" is the form and the strength; a cell that starts with a figure has no form in front."""
    match = re.match(r"[^\d]*", text)
    form = match.group(0)
    if form.rstrip().endswith("("):  # "As licensed (250 IU)"
        form = form.rstrip()[:-1]
    return form.strip(" -–"), text[len(form):].strip(" -–")


def make_row(order, page, cells):
    serial = int(SERIAL.fullmatch(cells[0]).group(1))
    if order["columns"] == 4:  # stents: no column for a form or a strength
        name, printed, unit, price = cells[1], "", cells[2], cells[3]
    else:
        name, printed, unit, price = cells[1], cells[2], cells[3], cells[order["price_column"] - 1]
    name, printed, unit = (readings.PRINT_FIXES.get(text, text) for text in (name, printed, unit))
    one = {"order": order["number"], "serial": serial, "page": page, "name": name}
    reading = readings.NAMES.get(name)
    if reading:
        one["ingredient"], one["also_called"] = reading
    in_row, in_note = readings.MORE_STRENGTHS.get((order["so"], serial), ([printed], []))
    one["form"], one["strength"] = split_form(in_row[0])
    if len(in_row) > 1:
        if not all(loosely(split_form(p)[1]) in loosely(printed) for p in in_row):
            raise ValueError(f"{order['number']} Sl. No. {serial}: MORE_STRENGTHS does not agree with {printed!r}")
        one["also_strength"], one["also_in_note"] = [split_form(p)[1] for p in in_row[1:]], in_note
    return {**one, "unit": unit, "price": price}


def check_row(row):
    problems = []
    where = f"{row['order']} Sl. No. {row['serial']}"
    try:
        if not re.fullmatch(r"\d{1,6}\.\d{2}", row["price"]) or Decimal(row["price"]) <= 0:
            problems.append(f"{where}: the price is not in rupees and paise: {row['price']!r}")
    except InvalidOperation:
        problems.append(f"{where}: no price")
    if not row["name"] or not row["unit"]:
        problems.append(f"{where}: name or unit is empty")
    if re.search(r"[(/\[]", re.sub(r"\([A-C]\)", "", row["name"])) and "ingredient" not in row:
        problems.append(f"{where}: {row['name']!r} has a second name or a remark; say in nppa_readings.py which it is")
    if re.search(r"[^\x20-\x7e–≤≥]", " ".join(str(v) for v in row.values())):
        problems.append(f"{where}: an unexpected character")
    return problems


def loosely(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def check_notes(rows):
    """Notes that name a row by order and serial number hold for one year only."""
    names = {(r["order"], r["serial"]): r["name"] for r in rows}
    problems = [f"nppa_readings.py: MORE_STRENGTHS names S.O. {so}(E) Sl. No. {serial}, which was not read"
                for so, serial in readings.MORE_STRENGTHS if (f"S.O. {so}(E)", serial) not in names]
    for word, (same, where) in readings.SAME_WORDS.items():
        number, serial = where.split(" Sl. No. ")
        if loosely(same) not in loosely(names.get((number, int(serial)), "")):
            problems.append(f"nppa_readings.py: SAME_WORDS says that {word!r} is {same!r} in {where}, but that row is {names.get((number, int(serial)))!r}")
    return problems


def build(folder):
    """(the content of the price list, problems that stop the import)."""
    problems, rows, special, replaced = [], [], [], []
    orders = []
    for order in readings.ORDERS:
        found = order_rows(folder, order)
        serials = [int(SERIAL.fullmatch(cells[0]).group(1)) for _, cells in found]
        if serials != list(range(1, order["rows"] + 1)):
            problems.append(f"{order['number']}: expected serial numbers 1 to {order['rows']}, read {serials[:5]} ... {serials[-3:]}")
            continue
        made = [make_row(order, page, cells) for page, cells in found]
        orders.append({k: order[k] for k in ("number", "date", "effective_from", "nlem", "file")} | {"rows": len(found)})
        if order["kind"] == "special packs":
            special += made
            continue
        if order["kind"] == "revision":
            for row, (_, cells) in zip(made, found):
                old_order, old_serial = REPLACES.search(cells[order["replaces_column"] - 1]).groups()
                row["replaces"] = {"order": f"S.O. {old_order}(E)", "serial": int(old_serial)}
                row["old_price"] = cells[4] if order["price_column"] == 6 else None
        rows += made
    hand = [dict(row) for row in readings.HAND_READ]
    orders += [dict(order) for order in readings.HAND_READ_ORDERS]

    for row in [r for r in rows if "replaces" in r] + hand:
        old = [r for r in rows if r["order"] == row["replaces"]["order"] and r["serial"] == row["replaces"]["serial"]]
        old_price = row.pop("old_price", None)
        if len(old) != 1 or loosely(old[0]["name"]) != loosely(row["name"]) or old_price not in (None, old[0]["price"]) or \
                sorted(re.findall(r"\d+", old[0]["strength"])) != sorted(re.findall(r"\d+", row["strength"])):
            problems.append(f"{row['order']} Sl. No. {row['serial']} does not agree with the row it replaces: {old}")
            continue
        rows.remove(old[0])
        replaced.append({k: old[0][k] for k in ("order", "serial", "name", "form", "strength", "price")} | {"replaced_by": row["order"]})
        for key in ("ingredient", "also_called"):
            if key in old[0]:
                row[key] = old[0][key]
    for row in rows + special + hand:
        problems += check_row(row)
    if not problems:
        problems += check_notes(rows + special + hand + [{**r} for r in replaced])
    left = set(readings.NAMES) - {r["name"] for r in rows + special + hand}
    if left and not problems:
        problems.append(f"nppa_readings.py explains names that no order has: {sorted(left)}")
    return {
        "source": readings.SOURCE, "read_on": readings.READ_ON, "orders": orders, "rows": rows, "hand_read": hand,
        "same_words": [{"word": word, "same_as": same, "seen_in": where} for word, (same, where) in readings.SAME_WORDS.items()],
        "special_packs": special, "replaced": replaced, "no_price": readings.NO_PRICE,
    }, problems


def as_text(content):
    """JSON with one row on a line, so that a change of one price is a change of one line."""
    parts = []
    for key, value in content.items():
        if isinstance(value, list):
            body = ",\n".join("  " + json.dumps(v, ensure_ascii=False) for v in value)
            parts.append(f" {json.dumps(key)}: [\n{body}\n ]")
        else:
            parts.append(f" {json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--old", type=Path, default=OUT, help="the list to compare with; the one in the app, if not given")
    args = parser.parse_args()
    if args.draft:
        print("\n".join(nppa_draft_orders.draft(args.folder)))
        return 0
    problems = check_hashes(args.folder)
    content = None
    if not problems:
        content, problems = build(args.folder)
    if problems:
        print("\n".join(problems[:40]), file=sys.stderr)
        return 1
    old = json.loads(args.old.read_text(encoding="utf-8"))
    report = nppa_table_check.report(content, args.folder)
    print(f"{len(content['rows'])} rows from the text of the orders, {len(content['hand_read'])} read by hand, "
          f"{len(content['special_packs'])} for special packs only, {len(content['replaced'])} replaced by a later order")
    print(report.splitlines()[-1] if not args.write else f"wrote {OUT.relative_to(ROOT)} and {REPORT.relative_to(ROOT)}")
    found = changes.compare(old, content)
    print(changes.summary(found))
    print(f"The orders print a change of the wholesale price index of {', '.join(nppa_draft_orders.index_change(args.folder)) or '?'}%.")
    if args.write:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(as_text(content), encoding="utf-8", newline="\n")
        REPORT.write_text(report, encoding="utf-8", newline="\n")
        if changes.in_force(old) != changes.in_force(content):
            page = REPORT.with_name(f"nppa-changes-{changes.in_force(content)}.md")
            page.write_text("\n".join(changes.as_page(found, old, content)) + "\n", encoding="utf-8", newline="\n")
            print(f"wrote {page.relative_to(ROOT)}: look at every price in it")
        for path, line in changes.old_figures(old, content, SENTENCES):
            print(f"still states the old list: {path.relative_to(ROOT).as_posix()}:{line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
