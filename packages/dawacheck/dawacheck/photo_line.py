"""
DawaCheck: a bill line from the words read on a strip, a pack or a prescription (ADR-078).

Kadi reads the words; here they are only put in the fields of the bill check. What the words do not say, or say in two ways, stays
empty and is asked for. The person confirms name, strength and price before anything is compared.
"""

import re
from typing import Optional, Sequence, get_args

from dawacheck.bill_check import FormName, MedicineLine, ReleaseName
from dawacheck.medicine_name import read_medicine_name

_MAX_NAME, _MAX_STRENGTH, _MAX_PACK = 200, 120, 10_000
_MAX_PRICE = 10_000_000
_CONTENT_UNITS = {
    "tab": "tablet", "cap": "capsule", "sof": "capsule", "ml": "ml", "g": "g", "gm": "g", "gms": "g", "via": "vial", "amp": "ampoule", "sac": "sachet",
    "sup": "suppository", "pes": "pessary", "pat": "patch", "loz": "lozenge",
}


def line_from_photo(
    name: Optional[str], strength: Optional[str], form_words: Sequence[str], contents: Optional[str], price: Optional[str]
) -> MedicineLine:
    """A text that is too long for its field is left out: a name cut short may be another medicine."""
    read = [read_medicine_name(words) for words in form_words]
    forms = {form for r in read for form in r.forms} & set(get_args(FormName))
    releases = {release for r in read for release in r.releases} & set(get_args(ReleaseName))
    filled: dict = {}
    if len(forms) == 1:
        filled["form"] = next(iter(forms))
        if len(releases) == 1:
            filled["release"] = next(iter(releases))
    held = re.fullmatch(r"([0-9]{1,4})\s*([A-Za-z]+)", contents or "")
    unit = _CONTENT_UNITS.get(held[2].lower() if held and len(held[2]) <= 3 else held[2][:3].lower()) if held else None
    if held and unit and 0 < int(held[1]) <= _MAX_PACK:
        filled |= {"quantity": 1, "quantity_unit": "pack", "pack_size": int(held[1]), "pack_unit": unit}
    if price and re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,2})?", price) and 0 < float(price) < _MAX_PRICE:
        filled["amount_paid"] = price
    return MedicineLine(
        name=name if name and len(name) <= _MAX_NAME else "", strength=strength if strength and len(strength) <= _MAX_STRENGTH else None, **filled)
