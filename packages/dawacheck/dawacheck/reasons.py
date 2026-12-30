"""
DawaCheck: why a medicine was not compared, in words, and what would settle it.

The codes are what the apps translate; the sentences are the English of the same facts.
"""

from typing import Optional

from dawacheck import matching as m
from dawacheck.matching import MedicineMatch

SINGLE_ROW_NOTE = {
    m.FORM: "The dosage form was not stated. The list has this strength in one form only, and that row was used.",
    m.RELEASE: "It was not stated whether this is a plain or a slow-release product. The ceiling used is for the plain one.",
    m.SPELLING: "The name was matched by its spelling. Check that it is the same medicine.",
    m.STRENGTH_UNIT: "The strength has no unit in the name, so it was read as mg.",
    m.STRENGTH_PARTS: "The name gives one strength for the whole combination, not one for each ingredient.",
}
SALT_NOTE = (
    "The list names this medicine without “{salt}”, and its salts share one ceiling. "
    "If the pack shows two amounts, use the one after “equivalent to”."
)
_PART = {"strength": "the strength", "form": "the dosage form", "release": "the release form", "name": "the name"}

_MISSING = {
    m.SPELLING: "Is this “{suggestion}”? Correct the name if it is, so that the right medicine is compared.",
    m.STRENGTH: "The strength is not stated. Copy it from the pack, for example 500 mg.",
    m.STRENGTH_UNIT: "The strength has no unit. Copy it from the pack with mg, mcg, g or %.",
    m.STRENGTH_PARTS: "This is a combination. Copy the strength of each ingredient, for example 500 mg + 125 mg.",
    m.FORM: "The dosage form is not stated: tablet, capsule, injection, syrup or another.",
    m.RELEASE: "It is not stated whether this is a plain tablet or capsule, or one marked SR, ER, XR, MR, DT or enteric coated.",
}
_PROBLEM = {
    m.NOT_LISTED: "This medicine is not in the price list used here. That does not mean it has no ceiling price.",
    m.UNREADABLE: "The name could not be read as a medicine name.",
    m.NAME_INCOMPLETE: "The list has this word only as part of a longer name. Copy the full name from the pack.",
    m.SEVERAL_KINDS: "The list has more than one kind of this medicine, each with its own ceiling. Copy the full name from the pack. "
                     "If it is the ordinary kind, write “conventional” after the name.",
    m.INGREDIENTS_DIFFER: "The list has no row with exactly these ingredients.",
    m.FACTS_CONFLICT: "The name says one thing and the strength or form says another. Correct the one that is wrong.",
    m.STRENGTH_KIND: "The list gives this strength in another way, for example mg per ml. Copy the strength from the pack in that way.",
    m.SEVERAL_ROWS: "The list has more than one ceiling for this product, so none was chosen.",
    m.PACK_CONDITION: "The ceiling for this product depends on the pack size, which this check does not compare.",
    m.ROW_UNREAD: "The list has this product, but its unit or strength is written in a way this check does not convert.",
}
_QUANTITY = {
    "AMOUNT_MISSING": "The amount paid for this line is not stated.",
    "QUANTITY_MISSING": "How much was bought is not stated.",
    "PACK_SIZE_MISSING": "The ceiling is for one {unit}. State how much one strip, pack or bottle holds.",
    "INVALID_QUANTITY": "The quantity and the pack size must be above zero, and whole numbers for tablets, vials and packs.",
    "UNIT_NOT_CONVERTIBLE": "The ceiling is for one {unit}, and the quantity bought does not convert to that.",
    "PACK_SIZE_CONFLICT": "The name gives one pack size and the line gives another. Correct the one that is wrong.",
}
_UNIT_TEXT = {"g": "gram"}
SPECIAL_PACK_NOTE = (
    "Some packs of this medicine with special features, for example a dual chamber bag, have a higher ceiling of their own "
    "({order}). It is not used here, so check the pack."
)


def match_code(match: MedicineMatch) -> str:
    return match.problem or match.missing[0]


def explain_match(match: MedicineMatch) -> str:
    if match.problem == m.UNKNOWN_WORD:
        return (f"The word “{match.word}” in the name is not in the price list. It may mean a different product, "
                "so no price was compared.")
    if match.problem == m.FACTS_DIFFER:
        parts = " or ".join(_PART[p] for p in match.differs)
        return f"The list has this medicine, but not this product: {parts} differs. A price is never taken from another strength or form."
    if match.problem:
        return _PROBLEM[match.problem]
    return " ".join(_MISSING[code].format(suggestion=match.suggestion) for code in match.missing)


def explain_quantity(code: str, unit: Optional[str]) -> str:
    return _QUANTITY[code].format(unit=_UNIT_TEXT.get(unit or "", unit))
