"""
DawaCheck: splitting a medicine as printed into separate facts.

"Tab. Amoxicillin 500mg + Clavulanic Acid 125mg (strip of 10)" gives the name words, the two
strengths in their printed order, the form (tablet) and nothing about the release form. Every
word is accounted for: what is neither a strength, a form, a quantity nor a known neutral word
stays in `words`, so the matcher can refuse a product it does not fully understand.
"""

import re
import unicodedata
from fractions import Fraction
from typing import FrozenSet, List, NamedTuple, Tuple, Union

from dawacheck.medicine_words import (
    COUNT_AFTER_X_RE,
    FORM_PARENT,
    FORM_PATTERNS,
    NEUTRAL_WORDS,
    ONCE_DAILY,
    OPTIONAL_WORD,
    RELEASE_PATTERNS,
    SAME_INGREDIENT,
    SCHEDULE_RE,
    SOLD_BY_WEIGHT,
    WATER_FOR_INJECTION,
)
from dawacheck.price_basis import QUANTITY_PATTERNS
from dawacheck.salt_names import read_past_salts
from dawacheck.strength import NUMBER, STRENGTH_RE, Strength, finish, number, one_way_of_writing, printed_strength

# No medicine name on a bill is longer; a longer text is a paragraph, not a name.
MAX_LENGTH = 300

_VOLUME_RE = re.compile(rf"(?<![\d.,])({NUMBER})\s{{0,3}}ml(?![a-z])")
_MARK = "§"  # stands where a strength was printed, so its place among the names is kept
# Left where a count or a schedule was removed, so the words on its two sides are never read together:
# without it "500 strip of 3 tablets" becomes "500 tablets", a count, and the strength is lost.
_CUT = " ; "
# "Crocin Plus" is another product than Crocin; "Paracetamol plus Caffeine" is two ingredients. Kept as a
# word, and accepted by the matcher only between two ingredients.
PLUS = "plus"
_TOKEN_RE = re.compile(rf"{_MARK}\d+|\d+(?:\.\d+)?(?![^\W_])|[^\W_]+|\+")
_LETTERS_THEN_NUMBER_RE = re.compile(r"([^\W\d_]{3,})(\d{2,4})")


class MedicineName(NamedTuple):
    words: Tuple[str, ...] = ()
    # Name words and strengths in printed order; a strength is the index into `strengths`.
    order: Tuple[Union[str, int], ...] = ()
    strengths: Tuple[Strength, ...] = ()
    numbers: Tuple[Fraction, ...] = ()  # numbers printed without a unit ("Dolo 650")
    forms: FrozenSet[str] = frozenset()
    releases: FrozenSet[str] = frozenset()
    volumes_ml: FrozenSet[Fraction] = frozenset()  # "60 ml": the size of the pack
    weights_g: FrozenSet[Fraction] = frozenset()  # "15 g" on a tube of cream
    once_daily: bool = False
    unreadable: bool = False
    salts: Tuple[str, ...] = ()  # "hydrochloride", read past after "metformin"


def _take(patterns, text: str) -> Tuple[str, FrozenSet[str]]:
    found = set()
    for pattern, meaning in patterns:
        text, count = pattern.subn(" ", text)
        if count:
            found.add(meaning)
    return text, frozenset(found)


def specific_forms(forms: FrozenSet[str]) -> FrozenSet[str]:
    """Drops what a more exact word already says: "Inhalation (MDI)" is a metered dose inhaler."""
    kept = set(forms) - {FORM_PARENT.get(f, "") for f in forms}
    if "injection" in kept:
        kept -= {"powder", "solution", "liquid"}  # "powder for injection", "10 ml vial"
    return frozenset(kept)


def _joins(tokens: List[str], position: int) -> bool:
    """"+" joins two names or two strengths; at the end of a name ("Crocin+ 650 mg") it is part of the name."""
    before, after = tokens[position - 1:position], tokens[position + 1:]
    if not before or not after:
        return False
    if after[0][0].isalpha():
        return True
    both_numbers = not before[0][0].isalpha() and not after[0][0].isalpha()
    return both_numbers or any(t[0].isalpha() and t not in NEUTRAL_WORDS for t in after)


def read_medicine_name(text: str) -> MedicineName:
    if len(text or "") > MAX_LENGTH:
        return MedicineName(unreadable=True)
    rest = unicodedata.normalize("NFKC", text or "").lower().replace(_MARK, " ").replace("×", "x")
    rest = WATER_FOR_INJECTION[0].sub(WATER_FOR_INJECTION[1], one_way_of_writing(rest))
    printed: List = []
    bad_strength = False

    def keep_strength(match: "re.Match[str]") -> str:
        nonlocal bad_strength
        strength = printed_strength(match)
        if strength is None:
            bad_strength = True
            return " "
        printed.append(strength)
        return f" {_MARK}{len(printed) - 1} "

    rest = STRENGTH_RE.sub(keep_strength, rest)
    volumes = frozenset(number(m) for m in _VOLUME_RE.findall(rest))
    rest = _VOLUME_RE.sub(_CUT, rest)
    rest = SCHEDULE_RE.sub(_CUT, rest)
    for pattern in QUANTITY_PATTERNS:
        rest = pattern.sub(_CUT, rest)
    rest = COUNT_AFTER_X_RE.sub(_CUT, rest)
    rest, salts = read_past_salts(rest)
    for pattern, name in SAME_INGREDIENT:
        rest = pattern.sub(name, rest)
    rest, releases = _take(RELEASE_PATTERNS, rest)
    rest, forms = _take(FORM_PATTERNS, rest)
    forms = specific_forms(forms)

    # "Cream 0.1% 20 g": beside a percentage, or on something sold by weight, grams are the size of the tube.
    by_weight = bool(forms & SOLD_BY_WEIGHT) and len(printed) > 1 or any(p.kind == "%" for p in printed)
    weights = {i: p.amount / 1000 for i, p in enumerate(printed) if by_weight and p.in_grams}
    kept = [i for i in range(len(printed)) if i not in weights]
    place = {old: new for new, old in enumerate(kept)}

    order: List[Union[str, int]] = []
    numbers: List[Fraction] = []
    once_daily = False
    tokens: List[str] = []
    for token in _TOKEN_RE.findall(rest):
        joined = _LETTERS_THEN_NUMBER_RE.fullmatch(token)
        tokens.extend(joined.groups() if joined else (token,))
    for position, token in enumerate(tokens):
        if token.startswith(_MARK):
            if int(token[1:]) in place:
                order.append(place[int(token[1:])])
        elif token[0].isdigit() and re.fullmatch(r"\d+(?:\.\d+)?", token):
            if len(token) <= 9:
                numbers.append(Fraction(token))
            else:
                bad_strength = True
        elif token == ONCE_DAILY:
            once_daily = True
        elif token == "+":
            if not _joins(tokens, position):
                order.append(PLUS)
        elif token == PLUS:
            order.append(PLUS)
        elif token != OPTIONAL_WORD and token not in NEUTRAL_WORDS:
            order.append(token)

    words = tuple(dict.fromkeys(o for o in order if isinstance(o, str)))
    return MedicineName(
        words=words, order=tuple(order), strengths=finish([printed[i] for i in kept]), numbers=tuple(numbers),
        forms=forms, releases=releases, volumes_ml=volumes, weights_g=frozenset(weights.values()),
        once_daily=once_daily, unreadable=bad_strength, salts=salts,
    )


def strengths_only(text: str) -> str:
    """The strengths in a free text such as "500 mg twice daily", without the dosing words."""
    if len(text or "") > MAX_LENGTH:
        return ""
    found = STRENGTH_RE.finditer(one_way_of_writing(unicodedata.normalize("NFKC", text or "").lower()))
    return " + ".join(m.group(0) for m in found)
