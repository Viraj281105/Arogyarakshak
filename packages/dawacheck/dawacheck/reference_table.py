"""
DawaCheck: the official price list as facts that can be compared one by one.

A row is read once into its ingredients, the strength of each, the dosage form, the release form
and the unit its ceiling is for. It is indexed by its set of ingredients, so a list of a thousand
rows is searched without going through it. A row that cannot be read in full is kept, so it can be
shown, but it is never compared with a price.
"""

import re
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from functools import lru_cache
from typing import Any, Dict, FrozenSet, Iterable, List, Mapping, NamedTuple, Optional, Tuple

from pydantic import BaseModel

from dawacheck.medicine_name import MedicineName, read_medicine_name, specific_forms
from dawacheck.medicine_words import PLAIN
from dawacheck.metaphone import double_metaphone
from dawacheck.reference_data import NPPA_REFERENCE_DATA
from dawacheck.strength import Strength

# "1 Tablet", "Per 0.1 ML", "1 Metered Dose". A unit this does not read in full ("1 Vial of 10 ML",
# "1 GM/ML") is shown, never converted.
_UNIT_RE = re.compile(
    r"(?:per|each|one)?\s*(?P<amount>\d{1,4}(?:\.\d{1,4})?)?\s*"
    r"(?P<unit>tablet|capsule|vial|ampoule|ml|gm|g|metered dose|dose|suppository|pessary|sachet|patch|lozenge)s?",
    re.IGNORECASE,
)
_UNIT_NAME = {"gm": "g", "metered dose": "dose"}
_PART_LETTER_RE = re.compile(r"\(\s*([a-h])\s*\)", re.IGNORECASE)
_FOOTNOTE_RE = re.compile(r"\(\s*p\s*\)|(?<=release)\s?\d(?=\s)", re.IGNORECASE)
_BRACKET_RE = re.compile(r"\(([^()]{0,120})\)")
_PACK_WORD_RE = re.compile(r"\b(?:pack|more|less than)\b", re.IGNORECASE)


class OfficialRow(BaseModel):
    """How one row of the list reads, for the person. Never its price: it is not their medicine."""

    name: str
    strength: str
    form: str
    unit: str


class ReferenceRow(NamedTuple):
    key: str
    label: str
    shown: OfficialRow
    ingredients: Tuple[str, ...]
    strengths: Tuple[Strength, ...]  # one for each ingredient, or empty when they could not be read
    forms: FrozenSet[str]
    releases: FrozenSet[str]
    unit: Optional[str]  # what the ceiling is for: "tablet", "vial", "ml", "g", "dose", ...
    price: Decimal  # for one `unit`
    pack_condition: bool  # the ceiling holds only for some pack sizes
    aliases: Tuple[str, ...]
    entry: Mapping[str, Any]

    @property
    def comparable(self) -> bool:
        return bool(self.strengths and self.forms and self.unit and self.price > 0)

    def strength_of(self) -> Dict[str, Strength]:
        return dict(zip(self.ingredients, self.strengths))


class Brand(NamedTuple):
    words: FrozenSet[str]
    row: ReferenceRow
    number: Optional[Fraction]  # the number in the brand name ("Augmentin 625")


def _read_unit(text: str) -> Tuple[Optional[str], Decimal]:
    match = _UNIT_RE.fullmatch((text or "").strip())
    if not match:
        return None, Decimal(1)
    amount = Decimal(match["amount"] or "1")
    unit = match["unit"].lower()
    unit = _UNIT_NAME.get(unit, unit)
    if amount <= 0 or (amount != 1 and unit not in ("ml", "g")):
        return None, Decimal(1)
    return unit, amount


def _letters_in_order(text: str) -> List[str]:
    return [letter.lower() for letter in _PART_LETTER_RE.findall(text)]


def _build_row(key: str, label: str, parts: List[MedicineName], details: MedicineName, shown: OfficialRow,
               price: Any, *, letters_agree: bool, pack_condition: bool, aliases: Iterable[str], entry: Mapping[str, Any]) -> ReferenceRow:
    ingredients = tuple(" ".join(p.words) for p in parts)
    strengths = tuple(s for p in parts for s in p.strengths) or details.strengths
    unread = (
        not all(ingredients) or len(set(ingredients)) != len(ingredients) or not letters_agree
        or details.words or details.unreadable or any(p.unreadable or p.numbers for p in parts) or details.numbers
        or len(strengths) != len(ingredients)
    )
    forms = specific_forms(details.forms.union(*(p.forms for p in parts)))
    releases = details.releases.union(*(p.releases for p in parts))
    unit, amount = _read_unit(shown.unit)
    try:
        value = Decimal(str(price).replace(",", "")) / amount
    except InvalidOperation:
        value = Decimal(0)
    if not value.is_finite():
        value = Decimal(0)
    in_paise = value.quantize(Decimal("0.01")) if abs(value) < 10**9 else value
    return ReferenceRow(
        key=key, label=label, shown=shown, ingredients=ingredients, strengths=() if unread else strengths,
        forms=forms, releases=releases or frozenset({PLAIN}), unit=unit, price=in_paise if in_paise == value else value,
        pack_condition=pack_condition, aliases=tuple(aliases), entry=entry,
    )


def _split_name(name: str) -> List[MedicineName]:
    return [read_medicine_name(_PART_LETTER_RE.sub(" ", part)) for part in name.split("+")]


def row_from_record(record: Mapping[str, Any], number: int = 0) -> ReferenceRow:
    """One row of a price table with the columns name, strength, form, unit and price."""
    name, strength = str(record["name"]), str(record.get("strength") or "")
    form, unit = str(record.get("form") or ""), str(record["unit"])
    printed = _FOOTNOTE_RE.sub(" ", f"{form} {strength}")
    pack_condition = any(_PACK_WORD_RE.search(b) for b in _BRACKET_RE.findall(printed)) or bool(_PACK_WORD_RE.search(printed))
    name_letters, strength_letters = _letters_in_order(name), _letters_in_order(printed)
    details = read_medicine_name(_PART_LETTER_RE.sub(" ", printed))
    return _build_row(
        str(record.get("key") or f"row {number}"), f"{name} {strength}".strip(), _split_name(name), details,
        OfficialRow(name=name, strength=strength, form=form, unit=unit), record["price"],
        letters_agree=not strength_letters or name_letters == strength_letters, pack_condition=pack_condition or bool(details.volumes_ml),
        aliases=record.get("aliases") or (), entry=record,
    )


def row_from_entry(key: str, entry: Mapping[str, Any]) -> ReferenceRow:
    """One entry of `NPPA_REFERENCE_DATA`: a conventional (plain) form, unless it says otherwise."""
    label = entry["active_ingredient"]
    parts = _split_name(label)
    unit = {"injection": "vial"}.get(entry["unit_form"], entry["unit_form"])
    names = " + ".join(re.split(r"\s*\(?\d", part.strip())[0] for part in label.split("+"))
    strength = " + ".join(re.findall(r"\d+(?:\.\d+)?\s?(?:mcg|mg|g)\b", label))
    shown = OfficialRow(name=names, strength=strength, form=entry["unit_form"], unit=f"1 {unit}")
    details = MedicineName(forms=frozenset({entry["unit_form"]}), releases=frozenset({entry.get("release", PLAIN)}))
    return _build_row(key, label, parts, details, shown, entry["ceiling_price"],
                      letters_agree=True, pack_condition=False, aliases=(key, *entry.get("aliases", ())), entry=entry)


class ReferenceTable:
    def __init__(self, rows: Iterable[ReferenceRow]) -> None:
        self.rows: Tuple[ReferenceRow, ...] = tuple(rows)
        self.by_ingredients: Dict[FrozenSet[str], List[ReferenceRow]] = {}
        self.by_word: Dict[str, List[ReferenceRow]] = {}
        self.ingredients_by_word: Dict[str, List[str]] = {}
        self.brands_by_word: Dict[str, List[Brand]] = {}
        self.words_by_sound: Dict[str, List[str]] = {}
        for row in self.rows:
            self._index(row)
        for word in (*self.ingredients_by_word, *self.brands_by_word):
            for code in set(double_metaphone(word)) - {""}:
                sounds = self.words_by_sound.setdefault(code, [])
                if word not in sounds:
                    sounds.append(word)

    def _index(self, row: ReferenceRow) -> None:
        self.by_ingredients.setdefault(frozenset(row.ingredients), []).append(row)
        for ingredient in row.ingredients:
            for word in ingredient.split():
                names = self.ingredients_by_word.setdefault(word, [])
                if ingredient not in names:
                    names.append(ingredient)
                rows = self.by_word.setdefault(word, [])
                if row not in rows[-1:]:
                    rows.append(row)
        own_words = {w for i in row.ingredients for w in i.split()}
        for alias in row.aliases:
            read = read_medicine_name(alias)
            words = frozenset(read.words)
            if not words or words <= own_words:
                continue
            number = read.numbers[0] if read.numbers else (read.strengths[0].amount if read.strengths else None)
            brand = Brand(words, row, number)
            for word in words:
                self.brands_by_word.setdefault(word, []).append(brand)

    @property
    def unread_rows(self) -> List[ReferenceRow]:
        """Rows that can be shown but never compared: whoever loads a list must look at these."""
        return [r for r in self.rows if not r.comparable]


def table_from_records(records: Iterable[Mapping[str, Any]]) -> ReferenceTable:
    return ReferenceTable(row_from_record(record, number) for number, record in enumerate(records, start=1))


@lru_cache(maxsize=1)
def current_table() -> ReferenceTable:
    return ReferenceTable(row_from_entry(key, entry) for key, entry in NPPA_REFERENCE_DATA.items())
