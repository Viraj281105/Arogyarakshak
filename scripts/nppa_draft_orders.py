"""Drafts the ORDERS table of nppa_readings.py from new order files (plan item M7, ADR-080). Offline.

    python scripts/import_nppa_prices.py <folder> --draft

It prints one line for each PDF, to be copied into nppa_readings.py after a person compared it with the PDF. It decides
nothing: the import counts the rows again and stops when they differ from the table.
"""

import re
from datetime import date

_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
_DAY = re.compile(r"(\d{1,2})\s*(?:st|nd|rd|th)?\s+(" + "|".join(_MONTHS) + r"),?\s*(\d{4})", re.I)
_HEAD = re.compile(r"New Delhi, the (.{5,30}?)\s*S\.\s?O\.\s*(\d{1,5})\s?\(E\)")
_NUMBERS = re.compile(r"(\d{1,2})[.-](\d{1,2})[.-](\d{4})")
_IN_FORCE = re.compile(r"(?:with effect from|w\.e\.f\.?)\s*(.{8,30})")
_INDEX = re.compile(r"WPI\s*@\s*(-?[\d.]+)\s*%")
_PRICE = re.compile(r"\d{1,6}\.\d{2}")


def pdf_library():
    """PyMuPDF under the name the installed version has; the one CI pins knows only `fitz`."""
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    return pymupdf


def day_of(text):
    if found := _DAY.search(text):
        return date(int(found[3]), _MONTHS.index(found[2].capitalize()) + 1, int(found[1]))
    found = _NUMBERS.search(text)
    return date(int(found[3]), int(found[2]), int(found[1])) if found else None


def _iso(text):
    day = day_of(text) if text else None
    return day.isoformat() if day else None


def _header(document, table_rows):
    """(page number, cells) of the English header with the ceiling price."""
    for i, page in enumerate(document):
        for cells in table_rows(page):
            if any(re.search(r"ceiling\s+price", cell, re.I) for cell in cells):
                return i + 1, cells
    return None, []


def describe(path):
    """What `nppa_readings.order` needs to know about one order, and `doubt` for a person."""
    pymupdf = pdf_library()

    import import_nppa_prices as importer

    with pymupdf.open(path) as document:
        pages = [" ".join(page.get_text().split()) for page in document]
        if sum(map(len, pages)) < 200:
            return {"file": path.name, "doubt": "no text in this file, it is a scan: read it by hand (HAND_READ)"}
        heads = [found for found in map(_HEAD.search, pages) if found]
        page, header = _header(document, importer.table_rows)
        so = heads[0][2] if heads else None
        if not header:
            return {"file": path.name, "so": so, "date": _iso(heads[0][1]) if heads else None, "doubt": "no table with ceiling prices (NO_PRICE?)"}
        # A heading over two columns is one cell, so the rows say how many columns there are.
        rows = [cells for i in range(page - 1, len(document)) for cells in importer.table_rows(document[i]) if importer.SERIAL.fullmatch(cells[0])]
        rows = [cells for cells in rows if len(cells) == len(rows[0])]
    in_force = next((day for day in (_iso(found[1]) for text in pages for found in _IN_FORCE.finditer(text)) if day), None)
    replaces = next((i + 1 for i in range(len(rows[0]) if rows else 0) if all(importer.REPLACES.search(cells[i]) for cells in rows)), None)
    price = max(i + 1 for i, cell in enumerate(header) if re.search(r"ceiling\s+price", cell, re.I))
    special = re.search(r"special\s+feature", " ".join(pages[page - 1:]), re.I)
    order = {
        "file": path.name, "so": so, "date": _iso(heads[0][1]) if heads else None, "effective_from": in_force, "rows": len(rows), "columns": len(rows[0]) if rows else 0,
        "price_column": price, "replaces_column": replaces, "first_page": 1, "kind": "revision" if replaces else "special packs" if special else "ceilings",
    }
    serials = [importer.SERIAL.fullmatch(cells[0])[1] for cells in rows]
    doubts = []
    if not heads:
        doubts.append("its number and date were not found")
    if not rows or serials != [str(n) for n in range(1, len(rows) + 1)]:
        doubts.append(f"serial numbers {', '.join(serials[:12])}")
    if not all(_PRICE.fullmatch(cells[price - 1]) for cells in rows):
        doubts.append(f"column {price} is not a price in every row")
    if so and path.name != f"so-{so}.pdf":
        doubts.append(f"save the file as so-{so}.pdf")
    elif so and len(importer.order_rows(path.parent, {**order, "file": path.name})) != len(rows):
        order["first_page"] = page  # the Hindi table stands on the page with the English number
    order["doubt"] = "; ".join(doubts)
    return order


def as_line(order):
    if "rows" not in order:
        return f"    # {order['file']}: S.O. {order.get('so') or '?'}, {order.get('date') or 'date ?'}: {order['doubt']}"
    usual = {"price_column": 5, "replaces_column": None, "first_page": 1, "kind": "ceilings"}
    extra = "".join(f", {k}={order[k]!r}" for k, v in usual.items() if order[k] != v)
    line = f"    order({order['so']!r}, {order['rows']}, {order['columns']}, date={order['date']!r}, effective_from={order['effective_from']!r}{extra}),"
    return line + (f"  # LOOK: {order['doubt']}" if order["doubt"] else "")


def index_change(folder):
    """The yearly change of the wholesale price index, as the orders print it beside the ceiling price."""
    pymupdf = pdf_library()

    found = set()
    for path in sorted(folder.glob("*.pdf")):
        with pymupdf.open(path) as document:
            found |= {match[1] for page in document for match in _INDEX.finditer(" ".join(page.get_text().split()))}
    return sorted(found)


def draft(folder):
    return [f"    # change of the wholesale price index, as printed: {', '.join(index_change(folder)) or 'not found'} percent"] + [as_line(describe(path)) for path in sorted(folder.glob("*.pdf"))]
