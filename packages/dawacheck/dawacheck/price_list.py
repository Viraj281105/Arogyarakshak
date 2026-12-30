"""
DawaCheck: the ceilings NPPA has notified, as read from its orders (plan item M1, ADR-072).

`data/nppa_ceilings.json` is made by `scripts/import_nppa_prices.py` from the text of the orders in the
Gazette. Every row has the order, its serial number there and the page. A price is changed only by
running that script on a newer order, never by hand here.
"""

import json
from collections import Counter
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Tuple

DATA_FILE = Path(__file__).parent / "data" / "nppa_ceilings.json"


class BrandNames(NamedTuple):
    """Brand names of exactly one row of the list. The brands are the team's own list, not NPPA's."""

    name: str
    form: str
    strength: str
    aliases: Tuple[str, ...]


BRANDS: Tuple[BrandNames, ...] = (
    BrandNames("Paracetamol", "Tablet", "650 mg", ("dolo 650", "dolo 650mg", "crocin 650", "crocin 650mg", "calpol 650", "pacimol 650")),
    BrandNames("Paracetamol", "Tablet", "500 mg", ("dolo 500", "crocin 500", "calpol 500")),
    BrandNames("Amoxicillin", "Capsule", "500 mg", ("mox 500", "novamox 500", "amoxil 500")),
    BrandNames("Amoxicillin", "Capsule", "250 mg", ("mox 250", "novamox 250")),
    BrandNames("Amoxicillin (A) + Clavulanic acid (B)", "Tablet", "500 mg (A) + 125 mg (B)",
               ("augmentin 625", "augmentin 625 duo", "augmentin 625 duo tablet", "moxikind cv 625", "clavum 625")),
    BrandNames("Metformin", "Tablet", "500 mg", ("glycomet 500", "glyciphage 500")),
    BrandNames("Metformin", "Tablet", "1000 mg", ("glycomet 1000", "glyciphage 1000")),
    BrandNames("Meropenem", "Powder for Injection", "1000 mg", ("meronem 1g", "meromac 1g")),
    BrandNames("Meropenem", "Powder for Injection", "500 mg", ("meronem 500", "meromac 500")),
    BrandNames("Azithromycin", "Tablet", "500 mg", ("azithral 500", "aziwok 500", "zithrox 500")),
    BrandNames("Azithromycin", "Tablet", "250 mg", ("azithral 250", "aziwok 250")),
)


@lru_cache(maxsize=1)
def price_list() -> Dict[str, Any]:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def in_force_from(data: Dict[str, Any]) -> date:
    """The day the list as a whole came into force: the start date printed for most of its rows."""
    days: Counter = Counter()
    for order in data["orders"]:
        if order["effective_from"]:
            days[order["effective_from"]] += order["rows"]
    return date.fromisoformat(days.most_common(1)[0][0])


def latest_order(data: Dict[str, Any]) -> Optional[date]:
    """The newest order made after the list came into force, if there is one."""
    later = [day for day in (date.fromisoformat(order["date"]) for order in data["orders"]) if day > in_force_from(data)]
    return max(later, default=None)


def next_revision(start: date) -> date:
    """NPPA revises all ceilings every 1 April."""
    this_year = date(start.year, 4, 1)
    return this_year if start < this_year else date(start.year + 1, 4, 1)


def _records(rows: List[Dict[str, Any]], orders: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [
        {
            **row, "name": row["name"].rstrip("*"), "key": f"{row['order']} no. {row['serial']}", "aliases": row.get("also_called", ()),
            "so_number": row["order"], "so_date": orders[row["order"]]["date"], "effective_from": orders[row["order"]]["effective_from"],
        }
        for row in rows
    ]


def ceiling_records() -> List[Dict[str, Any]]:
    """The rows in force: the yearly orders with the later orders laid over them."""
    data = price_list()
    return _records(data["rows"] + data["hand_read"], {o["number"]: o for o in data["orders"]})


def special_pack_records() -> List[Dict[str, Any]]:
    """Ceilings for one maker's bag with special features. Never compared with: they only explain a higher price."""
    data = price_list()
    return _records(data["special_packs"], {o["number"]: o for o in data["orders"]})


def same_words() -> Dict[str, str]:
    """Two names for one ingredient ("aciclovir", "acyclovir"), each seen in an order or in NPPA's table."""
    return {pair["word"]: pair["same_as"] for pair in price_list()["same_words"]}
