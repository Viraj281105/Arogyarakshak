"""
DawaCheck: finding the one official row that is the same product.

The ingredients, the strength of each, the dosage form and the release form are separate facts, and
all of them must agree. The answer is one of three: the row; what is still missing, to be asked; or
what differs, with the official rows that do exist. A price is never taken from another strength,
another form or a similar name.
"""

import re
from difflib import SequenceMatcher
from fractions import Fraction
from typing import Dict, FrozenSet, List, NamedTuple, Optional, Sequence, Set, Tuple

from dawacheck.medicine_name import PLUS, MedicineName, read_medicine_name
from dawacheck.medicine_words import FORM_PARENT, FORMS, MODIFIED, MODIFIED_COVERS, PLAIN, RELEASE_FORMS, SOLID_ORAL
from dawacheck.metaphone import double_metaphone
from dawacheck.reference_table import Brand, ReferenceRow, ReferenceTable, current_table
from dawacheck.salt_names import SALT_WORDS
from dawacheck.strength import Strength

MAX_ROWS_SHOWN = 8

# What is still missing. The first three can be asked for; the rest say why the strength is not enough.
FORM, RELEASE, STRENGTH = "FORM_MISSING", "RELEASE_MISSING", "STRENGTH_MISSING"
STRENGTH_UNIT = "STRENGTH_UNIT_MISSING"  # "650" without mg
STRENGTH_PARTS = "STRENGTH_PARTS_MISSING"  # one number for a combination
STRENGTH_KIND = "STRENGTH_KIND_DIFFERS"  # "4 mg" where the list prints mg per ml
SPELLING = "SPELLING_UNCONFIRMED"
# Why no row can be the product, whatever else is said.
NOT_LISTED, UNKNOWN_WORD, INGREDIENTS_DIFFER = "NOT_LISTED", "UNKNOWN_WORD", "INGREDIENTS_DIFFER"
NAME_INCOMPLETE = "NAME_INCOMPLETE"  # "insulin", where the list has several insulins
SEVERAL_KINDS = "SEVERAL_KINDS"  # amphotericin B, where the list also has a liposomal one of the same strength and form
FACTS_DIFFER, FACTS_CONFLICT, UNREADABLE = "FACTS_DIFFER", "FACTS_CONFLICT", "NAME_UNREADABLE"
SEVERAL_ROWS, PACK_CONDITION, ROW_UNREAD = "SEVERAL_ROWS", "PACK_CONDITION", "ROW_NOT_COMPARABLE"


class MedicineMatch(NamedTuple):
    """`row` is set only when every fact is stated and agrees."""

    row: Optional[ReferenceRow] = None
    problem: Optional[str] = None  # set when no row fits
    missing: Tuple[str, ...] = ()
    candidates: Tuple[ReferenceRow, ...] = ()  # the rows that fit everything stated so far, or else the most of it
    differs: Tuple[str, ...] = ()  # "strength", "form", "release", "name"
    near_rows: Tuple[ReferenceRow, ...] = ()
    word: Optional[str] = None  # the word that is not understood
    suggestion: Optional[str] = None  # the listed name a misspelled word may mean
    by_brand: bool = False
    name: MedicineName = MedicineName()


# --- which medicine --------------------------------------------------------------------------


class _Named(NamedTuple):
    ingredients: FrozenSet[str] = frozenset()
    brands: Tuple[Brand, ...] = ()
    unknown: Tuple[str, ...] = ()


def _name(words: Sequence[str], table: ReferenceTable) -> _Named:
    present = set(words)
    full = {i for w in words for i in table.ingredients_by_word.get(w, ()) if set(i.split()) <= present}
    # "insulin glargine" is not also "insulin".
    ingredients = {i for i in full if not any(set(i.split()) < set(other.split()) for other in full)}
    brands = [b for w in words for b in table.brands_by_word.get(w, ()) if b.words <= present]
    longest = max((len(b.words) for b in brands), default=0)
    brands = [b for b in brands if len(b.words) == longest]
    covered = {w for i in ingredients for w in i.split()}
    if brands:
        sets = {frozenset(b.row.ingredients) for b in brands}
        if len(sets) > 1 or len({b.words for b in brands}) > 1:
            return _Named(unknown=tuple(sorted(brands[0].words)))
        covered |= brands[0].words
        ingredients |= next(iter(sets))
        if ingredients != next(iter(sets)):
            brands = []  # "Dolo 650 + Caffeine": more than the brand, so its strength says nothing
    unknown = [w for w in words if w not in covered and not (w == PLUS and len(ingredients) > 1 and not brands)]
    return _Named(frozenset(ingredients), tuple(brands), tuple(sorted(unknown, key=lambda w: w == PLUS)))


def _spelled_like(word: str, table: ReferenceTable) -> Optional[str]:
    """The one listed word this may be a misspelling of, or None. Two possible words are no answer."""
    if len(word) < 4 or not word.isalpha():
        return None
    similar = {
        w for code in set(double_metaphone(word)) - {""} for w in table.words_by_sound.get(code, ())
        if len(w) >= 4 and SequenceMatcher(None, word, w).ratio() >= 0.7
    }
    return similar.pop() if len(similar) == 1 else None


def _replace_words(name: str, words: Dict[str, Optional[str]]) -> str:
    return re.sub(r"[^\W\d_]+", lambda m: words.get(m[0].lower()) or m[0], name)


# --- which strength --------------------------------------------------------------------------


class _Stated(NamedTuple):
    by_ingredient: Optional[Dict[str, Strength]] = None
    unordered: Tuple[Strength, ...] = ()  # strengths printed without saying which ingredient each is of
    total: Optional[Fraction] = None  # one number for a whole combination
    brand_rows: Tuple[ReferenceRow, ...] = ()  # the rows a brand name with its number stands for
    missing: Optional[str] = None
    conflict: bool = False


def _pair(read: MedicineName, strengths: Sequence[Strength], ingredients: FrozenSet[str], printed_together: bool = True) -> Optional[Dict[str, Strength]]:
    """Joins each strength to the name it is printed with; None when the text does not say."""
    order: List[object] = []
    seen: Set[str] = set()
    for item in read.order:
        if isinstance(item, int):
            order.append(item)
            continue
        for ingredient in ingredients:
            if ingredient not in seen and ingredient.split()[0] == item:
                seen.add(ingredient)
                order.append(ingredient)
    names = [o for o in order if isinstance(o, str)]
    if len(names) != len(ingredients) or len(strengths) != len(names):
        return None
    if printed_together:
        kinds = "".join("n" if isinstance(o, str) else "s" for o in order)
        size = len(names)
        if kinds not in ("ns" * size, "sn" * size, "n" * size + "s" * size):
            return None
    return dict(zip(names, strengths))


def _numbers_explained(numbers: Sequence[Fraction], strengths: Sequence[Strength], brands: Sequence[Brand]) -> bool:
    known = {s.amount for s in strengths} | {s.amount * 1000 for s in strengths} | {s.amount / 1000 for s in strengths}
    known.add(sum((s.amount for s in strengths), Fraction(0)))
    return all(n in known for n in numbers)


def _state_strength(read: MedicineName, declared: Optional[MedicineName], named: _Named) -> _Stated:
    ingredients = named.ingredients
    strengths = read.strengths
    if len(ingredients) == 1:
        strengths = tuple(dict.fromkeys(strengths))  # "Dolo 650mg (Paracetamol 650mg)"
    brand_rows = _brand_rows(read, named)
    if declared is not None:
        if declared.unreadable or declared.words and not set(declared.words) <= {w for i in ingredients for w in i.split()}:
            return _Stated(missing=STRENGTH)
        if declared.numbers and not declared.strengths:
            return _bare(declared.numbers, ingredients)
        if strengths and sorted(strengths) != sorted(declared.strengths):
            if not (len(strengths) == 1 and strengths[0].amount == sum(s.amount for s in declared.strengths)):
                return _Stated(conflict=True)
        if not _numbers_explained(read.numbers, declared.strengths, named.brands):
            return _Stated(conflict=True)
        strengths = declared.strengths
        if declared.words:
            pairs = _pair(declared, strengths, ingredients)
            return _Stated(by_ingredient=pairs) if pairs else _Stated(missing=STRENGTH_PARTS)
        brand_rows = ()
    if brand_rows:
        return _Stated(brand_rows=brand_rows)
    if not strengths:
        return _bare(read.numbers, ingredients)
    if read.numbers and declared is None and not _numbers_explained(read.numbers, strengths, named.brands):
        return _Stated(conflict=True)
    if len(ingredients) == 1:
        if len(strengths) > 1:
            return _Stated(conflict=True)
        return _Stated(by_ingredient={next(iter(ingredients)): strengths[0]})
    if len(strengths) == 1:
        return _Stated(total=strengths[0].amount, missing=STRENGTH_PARTS) if strengths[0].kind == "mg" else _Stated(missing=STRENGTH_PARTS)
    if len(strengths) != len(ingredients):
        return _Stated(missing=STRENGTH_PARTS)
    pairs = _pair(read, strengths, ingredients, printed_together=declared is None)
    if pairs:
        return _Stated(by_ingredient=pairs)
    # A brand name does not say which strength belongs to which ingredient; the row must have exactly these.
    return _Stated(unordered=tuple(sorted(strengths))) if named.brands else _Stated(missing=STRENGTH_PARTS)


def _brand_rows(read: MedicineName, named: _Named) -> Tuple[ReferenceRow, ...]:
    """The row a listed brand stands for ("Augmentin 625"), when its number is the only strength printed."""
    printed = set(read.numbers) | {s.amount for s in read.strengths if s.kind == "mg"}
    if len(printed) != 1 or any(s.kind != "mg" for s in read.strengths):
        return ()
    return tuple({b.row.key: b.row for b in named.brands if b.number in printed}.values())


def _bare(numbers: Sequence[Fraction], ingredients: FrozenSet[str]) -> _Stated:
    if len(set(numbers)) != 1:
        return _Stated(missing=STRENGTH)
    if len(ingredients) > 1:
        return _Stated(total=numbers[0], missing=STRENGTH_PARTS)
    return _Stated(by_ingredient={next(iter(ingredients)): Strength(numbers[0], "mg")}, missing=STRENGTH_UNIT)


def _strength_agrees(stated: _Stated, row: ReferenceRow) -> Optional[bool]:
    if stated.brand_rows:
        return any(row.key == b.key for b in stated.brand_rows)
    if not row.strengths:
        return False if (stated.by_ingredient or stated.unordered or stated.total is not None) else None
    if stated.by_ingredient is not None:
        return any(stated.by_ingredient == dict(zip(row.ingredients, strengths)) for strengths in row.all_strengths)
    if stated.unordered:
        return any(stated.unordered == tuple(sorted(strengths)) for strengths in row.all_strengths)
    if stated.total is not None:
        return all(s.kind == "mg" for s in row.strengths) and sum(s.amount for s in row.strengths) == stated.total
    return None


def _same_kind(stated: _Stated, row: ReferenceRow) -> bool:
    """Whether the row gives its strength in the way it was stated: mg, or mg per ml, or IU."""
    return not stated.by_ingredient or {s.kind for s in row.strengths} == {s.kind for s in stated.by_ingredient.values()}


# --- which form ------------------------------------------------------------------------------


def _form_agrees(stated: FrozenSet[str], row: ReferenceRow) -> Optional[bool]:
    if not stated or not row.forms:
        return None
    if any(f in row.forms or FORM_PARENT.get(f) in row.forms for f in stated):
        return True if len(stated) == 1 else None  # "tablet/capsule" does not say which
    if any(FORM_PARENT.get(f) in stated for f in row.forms):
        return None  # "drops", where the list says "eye drops"
    return False


def _release_agrees(stated: FrozenSet[str], row: ReferenceRow, others: Sequence[ReferenceRow]) -> Optional[bool]:
    if stated:
        return len(stated) == 1 and bool(stated & row.releases or (MODIFIED in row.releases and stated <= MODIFIED_COVERS))
    if row.forms & SOLID_ORAL or any(r.releases != {PLAIN} for r in others):
        return None
    return True


def _join_statement(from_name: FrozenSet[str], declared: Optional[str]) -> Tuple[FrozenSet[str], bool]:
    """(what is stated, whether the name and the declaration contradict each other)."""
    if declared is None:
        return from_name, False
    if not from_name or declared in from_name or FORM_PARENT.get(declared) in from_name:
        return frozenset({declared}), False
    if any(FORM_PARENT.get(f) == declared for f in from_name) and len(from_name) == 1:
        return from_name, False
    return from_name, True


def _with_the_list_s_words(read: MedicineName, table: ReferenceTable) -> MedicineName:
    """"Aciclovir" is the "acyclovir" of the list."""
    order = tuple(table.same_words.get(o, o) if isinstance(o, str) and o not in table.by_word else o for o in read.order)
    return read._replace(order=order, words=tuple(dict.fromkeys(o for o in order if isinstance(o, str))))


# --- together --------------------------------------------------------------------------------


def match_medicine(
    name: str, *, strength: Optional[str] = None, form: Optional[str] = None, release: Optional[str] = None,
    table: Optional[ReferenceTable] = None,
) -> MedicineMatch:
    """`form` and `release` are values of `FORMS` and `RELEASE_FORMS`; both may also be read from the name."""
    if form is not None and form not in FORMS:
        raise ValueError("unknown dosage form")
    if release is not None and release not in RELEASE_FORMS:
        raise ValueError("unknown release form")
    table = table or current_table()
    read = _with_the_list_s_words(read_medicine_name(name), table)
    if read.unreadable:
        return MedicineMatch(problem=UNREADABLE, name=read)
    if not read.words:
        return MedicineMatch(problem=NOT_LISTED, name=read)

    named, suggestion = _name(read.words, table), None
    if named.unknown:
        fixed = {w: None if w in SALT_WORDS else _spelled_like(w, table) for w in named.unknown}
        if all(fixed.values()):
            order = tuple(fixed.get(o, o) if isinstance(o, str) else o for o in read.order)
            corrected = read._replace(order=order, words=tuple(dict.fromkeys(o for o in order if isinstance(o, str))))
            again = _name(corrected.words, table)
            if not again.unknown:
                named, read = again, corrected
                suggestion = " ".join(corrected.words)
        elif SALT_WORDS & set(named.unknown):  # "metformine hydrochloride": the salt is read once the medicine is known
            misspelled = {w: f for w, f in fixed.items() if w not in SALT_WORDS}
            if misspelled and all(misspelled.values()):
                corrected = _with_the_list_s_words(read_medicine_name(_replace_words(name, misspelled)), table)
                again = _name(corrected.words, table)
                if not again.unknown and corrected.salts:
                    named, read, suggestion = again, corrected, " ".join(corrected.words)
    if named.unknown:
        # "Losartan potassium" is no reason to show potassium chloride.
        telling = [w for w in read.words if w not in SALT_WORDS] or read.words
        near = _unique(r for w in telling for r in table.by_word.get(w, ()))
        of_no_known_salt = named.ingredients and set(named.unknown) <= SALT_WORDS
        if all(w in table.by_word for w in named.unknown) and not of_no_known_salt:
            return MedicineMatch(problem=NAME_INCOMPLETE, word=named.unknown[0], differs=("name",), near_rows=near, name=read)
        known = bool(near or named.ingredients or named.brands)
        return MedicineMatch(problem=UNKNOWN_WORD if known else NOT_LISTED, word=named.unknown[0] if known else None,
                             differs=("name",) if known else (), near_rows=near, name=read)

    rows = table.by_ingredients.get(named.ingredients, [])
    if not rows:
        near = _unique(r for r in table.rows if named.ingredients & set(r.ingredients)) if len(named.ingredients) else ()
        return MedicineMatch(problem=INGREDIENTS_DIFFER, differs=("name",), near_rows=near, name=read)
    result = _match_facts(read, strength, form, release, named, rows, table)
    if suggestion and not result.problem:
        result = result._replace(row=None, missing=(SPELLING, *result.missing), suggestion=suggestion,
                                 candidates=result.candidates or ((result.row,) if result.row else ()))
    return result._replace(by_brand=bool(named.brands), name=read)


def _match_facts(read: MedicineName, strength: Optional[str], form: Optional[str], release: Optional[str],
                 named: _Named, rows: Sequence[ReferenceRow], table: ReferenceTable) -> MedicineMatch:
    if not any(r.comparable for r in rows):
        return MedicineMatch(problem=ROW_UNREAD, near_rows=_unique(rows))
    declared = _with_the_list_s_words(read_medicine_name(strength), table) if strength and strength.strip() else None
    stated = _state_strength(read, declared, named)
    forms, form_conflict = _join_statement(read.forms, form)
    if form_conflict or stated.conflict or len(read.releases) > 1:
        return MedicineMatch(problem=FACTS_CONFLICT, near_rows=_unique(rows))
    if release is not None and read.releases and read.releases != {release}:
        return MedicineMatch(problem=FACTS_CONFLICT, near_rows=_unique(rows))
    releases = frozenset({release}) if release is not None else read.releases

    in_form = [r for r in rows if _form_agrees(forms, r) is not False]
    checks = [
        (r, {"strength": _strength_agrees(stated, r), "form": _form_agrees(forms, r), "release": _release_agrees(releases, r, in_form)})
        for r in rows
    ]
    fits = [(r, c) for r, c in checks if False not in c.values()]
    if not fits and stated.missing in (STRENGTH_UNIT, STRENGTH_PARTS):
        return MedicineMatch(missing=(stated.missing,), near_rows=_unique(rows))  # "50" may be mg or mcg
    if not fits:
        if stated.brand_rows:  # a brand stands for its own row, so only that row can be the near one
            checks = [(r, c) for r, c in checks if c["strength"]]
        fewest = min(sum(v is False for v in c.values()) for _, c in checks)
        nearest = [(r, c) for r, c in checks if sum(v is False for v in c.values()) == fewest]
        differs = {part for _, c in nearest for part, agrees in c.items() if agrees is False}
        same_but_strength = [r for r, c in checks if c["form"] is not False and c["release"] is not False]
        if stated.by_ingredient and same_but_strength and not any(
            {s.kind for s in r.strengths} & {s.kind for s in stated.by_ingredient.values()} for r in same_but_strength
        ):
            return MedicineMatch(problem=STRENGTH_KIND, differs=("strength",), near_rows=_unique(same_but_strength))
        return MedicineMatch(
            problem=FACTS_DIFFER, candidates=tuple(r for r, _ in nearest), differs=tuple(p for p in ("strength", "form", "release") if p in differs),
            near_rows=_unique(sorted((r for r, _ in nearest), key=lambda r: not _same_kind(stated, r)) + list(rows)),
        )

    candidates = tuple(r for r, _ in fits)
    missing = [stated.missing] if stated.missing else []
    if any(c["form"] is None for _, c in fits):
        missing.append(FORM)
    if any(c["release"] is None for _, c in fits) or (read.once_daily and release is None):
        missing.append(RELEASE)
    if missing:
        return MedicineMatch(missing=tuple(missing), candidates=candidates, near_rows=candidates[:MAX_ROWS_SHOWN])
    if any(r.pack_condition for r in candidates):
        return MedicineMatch(problem=PACK_CONDITION, near_rows=_unique(candidates))
    if len({(r.price, r.unit) for r in candidates}) > 1 or not all(r.comparable for r in candidates):
        return MedicineMatch(problem=SEVERAL_ROWS if len(candidates) > 1 else ROW_UNREAD, near_rows=_unique(candidates))
    if PLAIN not in releases:
        kinds = table.special_kinds(candidates[0])
        if kinds:
            return MedicineMatch(problem=SEVERAL_KINDS, near_rows=_unique(candidates + kinds))
    return MedicineMatch(row=candidates[0], candidates=candidates)


def _unique(rows) -> Tuple[ReferenceRow, ...]:
    return tuple({r.key: r for r in rows}.values())[:MAX_ROWS_SHOWN]
