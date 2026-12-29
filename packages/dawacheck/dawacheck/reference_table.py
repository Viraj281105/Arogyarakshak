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
from dawacheck.price_list import BRANDS, ceiling_records, same_words, special_pack_records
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
# Remarks of the list that change nothing about the product; and one that adds a release form.
_REMARK_RE = re.compile(r"\(\s*as (?:per ip|licen[sc]ed?|trihydrate)\s*\)", re.IGNORECASE)
_ALSO_CHEWABLE_RE = re.compile(r"\(\s*including chewable tablets?\s*\)", re.IGNORECASE)
_UNIT_AFTER_SPACE_RE = re.compile(r"(?<=\d)\s+(?=(?:mcg|mg|gm?|iu|%)(?![a-z]))", re.IGNORECASE)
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
    more_strengths: Tuple[Tuple[Strength, ...], ...] = ()  # others that the same price covers, printed in the row or in a note

    @property
    def comparable(self) -> bool:
        return bool(self.strengths and self.forms and self.unit and self.price > 0)

    @property
    def all_strengths(self) -> Tuple[Tuple[Strength, ...], ...]:
        return (self.strengths, *self.more_strengths) if self.strengths else ()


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
               price: Any, *, letters_agree: bool, pack_condition: bool, aliases: Iterable[str], entry: Mapping[str, Any],
               more_strengths: Iterable[str] = ()) -> ReferenceRow:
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
        more_strengths=tuple(read_medicine_name(text).strengths for text in more_strengths),
    )


def _split_name(name: str) -> List[MedicineName]:
    return [read_medicine_name(_PART_LETTER_RE.sub(" ", part)) for part in name.split("+")]


def row_from_record(record: Mapping[str, Any], number: int = 0) -> ReferenceRow:
    """One row of a price table with the columns name, strength, form, unit and price.

    `ingredient` is the name to match by, where the printed name has a second name or a remark in it."""
    name, strength = str(record.get("ingredient") or record["name"]), str(record.get("strength") or "")
    form, unit = str(record.get("form") or ""), str(record["unit"])
    printed = _FOOTNOTE_RE.sub(" ", f"{form} {strength}")
    printed = _ALSO_CHEWABLE_RE.sub(" conventional chewable ", _REMARK_RE.sub(" ", printed))
    in_row, in_note = tuple(record.get("also_strength") or ()), tuple(record.get("also_in_note") or ())
    pack_condition = any(_PACK_WORD_RE.search(b) for b in _BRACKET_RE.findall(printed)) or bool(_PACK_WORD_RE.search(printed))
    name_letters, strength_letters = _letters_in_order(name), _letters_in_order(printed)
    details = read_medicine_name(_PART_LETTER_RE.sub(" ", printed))
    return _build_row(
        str(record.get("key") or f"row {number}"), _label(name, form, strength), _split_name(name), details,
        OfficialRow(name=str(record["name"]), strength=", ".join((strength, *in_row)), form=form, unit=unit), record["price"],
        letters_agree=not strength_letters or name_letters == strength_letters, pack_condition=pack_condition or bool(details.volumes_ml),
        aliases=record.get("aliases") or (), entry=record, more_strengths=in_row + in_note,
    )


def _label(name: str, form: str, strength: str) -> str:
    """"Paracetamol 650mg", "Amoxicillin 500mg + Clavulanic acid 125mg", "Ondansetron 2mg/mL, Injection"."""
    names = [" ".join(_PART_LETTER_RE.sub(" ", part).split()) for part in name.split("+")]
    text = " ".join(_FOOTNOTE_RE.sub(" ", _PART_LETTER_RE.sub(" ", _REMARK_RE.sub(" ", strength))).split())
    parts = [_UNIT_AFTER_SPACE_RE.sub("", part.strip()) for part in text.split("+")]
    if len(parts) == len(names):
        label = " + ".join(f"{n} {s}".strip() for n, s in zip(names, parts))
    else:
        label = f"{' + '.join(names)} {text}".strip()
    return label if form.lower() in ("tablet", "capsule", "") else f"{label}, {form}"


class ReferenceTable:
    def __init__(self, rows: Iterable[ReferenceRow], *, special_packs: Iterable[ReferenceRow] = (), same_words: Optional[Mapping[str, str]] = None) -> None:
        self.rows: Tuple[ReferenceRow, ...] = tuple(rows)
        self.same_words: Mapping[str, str] = same_words or {}
        # Which order sets a ceiling of its own for a bag or pack with special features of these ingredients.
        self.special_pack_orders: Dict[FrozenSet[str], str] = {frozenset(r.ingredients): r.entry["so_number"] for r in special_packs}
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

    def special_kinds(self, row: ReferenceRow) -> Tuple[ReferenceRow, ...]:
        """Rows with a longer name that are otherwise this product and have another ceiling: liposomal, or in a pen."""
        words = [set(i.split()) for i in row.ingredients]
        return tuple(
            r for r in self.by_word.get(row.ingredients[0].split()[0], ())
            if len(r.ingredients) == len(words) and r.price != row.price and r.forms & row.forms
            and set(r.all_strengths) & set(row.all_strengths)
            and all(w <= set(i.split()) for w, i in zip(words, r.ingredients)) and r.ingredients != row.ingredients
        )

    @property
    def unread_rows(self) -> List[ReferenceRow]:
        """Rows that can be shown but never compared: whoever loads a list must look at these."""
        return [r for r in self.rows if not r.comparable]


def table_from_records(records: Iterable[Mapping[str, Any]], **more: Any) -> ReferenceTable:
    return ReferenceTable((row_from_record(record, number) for number, record in enumerate(records, start=1)), **more)


def _facts(row: ReferenceRow) -> Tuple[FrozenSet[Tuple[str, Strength]], FrozenSet[str], FrozenSet[str]]:
    return frozenset(zip(row.ingredients, row.strengths)), row.forms, row.releases


def _with_brands(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Gives each brand's names to the one row that is the same product; stops when there is not exactly one."""
    by_facts: Dict[Any, List[int]] = {}
    for position, record in enumerate(records):
        by_facts.setdefault(_facts(row_from_record(record)), []).append(position)
    for brand in BRANDS:
        wanted = _facts(row_from_record({"name": brand.name, "form": brand.form, "strength": brand.strength, "unit": "", "price": "0"}))
        found = by_facts.get(wanted, [])
        if len(found) != 1:
            raise ValueError(f"{len(found)} rows of the price list are {brand.name} {brand.strength} {brand.form}")
        record = records[found[0]]
        note = f"A generic {_label(brand.name, 'Tablet', brand.strength)} may be stocked at PMBJP Jan Aushadhi Kendras. Check the current price there."
        records[found[0]] = {**record, "aliases": (*record["aliases"], *brand.aliases), "generic_info": note}
    return records


@lru_cache(maxsize=1)
def current_table() -> ReferenceTable:
    return table_from_records(_with_brands(ceiling_records()), special_packs=[row_from_record(r) for r in special_pack_records()], same_words=same_words())
