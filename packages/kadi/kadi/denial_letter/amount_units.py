"""
The unit after a figure: "Rs. 6.75 lakh", "रु. ४ लाख २५ हजार", "₹1.2 crore".

A figure whose unit is ignored is a badly wrong amount (6.75 for 675000), so ``apply_unit`` either works out the whole
amount or refuses it. It never falls back to the bare figure once something that looks like a unit follows.
"""

import re
from decimal import Decimal
from typing import Optional, Tuple

from kadi.denial_letter.number_words import is_number_word

_NOT_DEVANAGARI = r"(?![\u0900-\u097F])"
# Marathi joins the case ending to the unit ("लाखांचा"). The ending is left for the caller: it says which amount this is.
_INFLECTION = rf"(?:ां|ा)?(?=(?:चा|ची|चे|च्या)?{_NOT_DEVANAGARI})"
# Nukta letters come either as one character or as letter plus nukta.
_UNIT_RES = tuple(
    (re.compile(pattern, re.IGNORECASE), value)
    for pattern, value in (
        (r"thousand(?![A-Za-z])", 1_000),
        (r"la(?:kh|c)s?(?![A-Za-z])", 100_000),
        (r"crores?(?![A-Za-z])", 10_000_000),
        (r"ह(?:ज\u093C?|\u095B)ार" + _INFLECTION, 1_000),
        (r"लाख" + _INFLECTION, 100_000),
        (r"करो(?:ड\u093C?|\u095C)" + _INFLECTION, 10_000_000),
        (r"कोटी" + _INFLECTION, 10_000_000),
    )
)
# Looks like a unit but is not one this module can apply.
_OTHER_UNIT = re.compile(
    rf"(?:hundred|million|billion)s?(?![A-Za-z])|(?:सौ|शे|शंभर){_NOT_DEVANAGARI}|ह(?:ज\u093C?|\u095B)ार|लाख|करो(?:ड|\u095C)|कोटी",
    re.IGNORECASE,
)
# "6.75 L", "1.2 Cr", "85 K": only beside a small figure, where a bare reading cannot be the amount meant.
_ABBREVIATION = re.compile(r"[ \t]*(?:Cr|L|K|M)(?![A-Za-z])", re.IGNORECASE)
_GAP = re.compile(r"[ \t]*\n?[ \t]*")
_FIGURE = re.compile(r"[ \t]*([0-9]+(?:\.[0-9]+)?)")
_AND = re.compile(r"[ \t]*(?:(?:and|व|और|आणि)[ \t]+)?", re.IGNORECASE)
_COMMA = re.compile(r"[ \t]*,[ \t]*")
_RANGE = re.compile(r"[ \t]*(?:[-–—]|(?:to|or|से|या|ते|किंवा)(?=[ \t]))[ \t]*[0-9]+(?:\.[0-9]+)?", re.IGNORECASE)
_WORD = re.compile(r"[A-Za-z]+|[\u0900-\u097F]+")
_ENGLISH_NUMBER = re.compile(
    r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|(?:thir|four|fif|six|seven|eigh|nine)teen"
    r"|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)",
    re.IGNORECASE,
)

# For the figure pattern in ``fields``: a unit may be written straight after the digits ("6.75lakh").
UNIT_AHEAD = r"(?=(?:thousand|la(?:kh|c)s?|crores?)(?![A-Za-z]))"


def _unit_at(text: str, pos: int) -> Optional[Tuple[int, int]]:
    """(multiplier, end offset) of the unit starting after ``pos``, across at most one line break."""
    start = _GAP.match(text, pos).end()
    for pattern, value in _UNIT_RES:
        m = pattern.match(text, start)
        if m:
            return value, m.end()
    return None


def _is_number_word_at(text: str, pos: int) -> bool:
    m = _WORD.match(text, pos)
    return bool(m and (_ENGLISH_NUMBER.fullmatch(m.group(0)) or is_number_word(m.group(0))))


def _is_range(text: str, pos: int) -> bool:
    """ "4-5 lakh", "4 ते 5 लाख": two figures sharing a unit are not one amount."""
    m = _RANGE.match(text, pos)
    return bool(m and _unit_at(text, m.end()))


def apply_unit(text: str, end: int, value: str, figure: str) -> Optional[Tuple[str, int]]:
    """The amount with the unit that follows it, and where it ends.

    ``value`` is the canonical figure that ends at ``end`` in ``text``, ``figure`` the same as written. Returns them
    unchanged when no unit follows, and None when one does but the amount cannot be worked out for certain.
    """
    small = "," not in figure and Decimal(value) < 1000
    if _is_range(text, end):
        return None
    unit = _unit_at(text, end)
    if unit is None:
        unknown = _OTHER_UNIT.match(text, _GAP.match(text, end).end()) or (small and _ABBREVIATION.match(text, end))
        return None if unknown else (value, end)
    if not small:
        return None  # "1,25,000 lakh"
    scale, end = unit
    total = Decimal(value) * scale
    while True:  # "4 lakh 25 thousand", "4 lakh, 25 thousand"
        following = _AND.match(text, end).end()
        comma = _COMMA.match(text, end)
        if comma:
            # After a comma only a figure with its own unit carries the amount on; "10 lakh, 3 days" does not.
            part_match = _FIGURE.match(text, comma.end())
            if part_match is None or _unit_at(text, part_match.end()) is None:
                break
            following = comma.end()
        if _is_range(text, end) or _is_number_word_at(text, following):
            return None
        figure_match = _FIGURE.match(text, following)
        if figure_match is None:
            break
        unit = _unit_at(text, figure_match.end())
        if unit is None or unit[0] >= scale:
            return None  # "4 lakh 25", "4 thousand 2 lakh"
        part = Decimal(figure_match.group(1)) * unit[0]
        if part >= scale:
            return None
        total += part
        scale, end = unit
    if total != total.to_integral_value():
        return None
    return str(int(total)), end
