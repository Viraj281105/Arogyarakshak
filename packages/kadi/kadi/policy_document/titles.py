"""Whether two clause titles name the same thing."""

import re
from typing import FrozenSet, Literal, Optional

_WORD = re.compile(r"[^\W\d_](?:[^\W\d_]|[\u0900-\u097F])*")
_EMPTY = frozenset(
    "of the and a an to for in on or its by any with under your our this that as per see refer clause clauses section exclusion exclusions excl condition code "
    "policy no number terms का की के और या व आणि किंवा से में खंड खण्ड धारा कलम शर्त अट क्रमांक अपवर्जन वगळणूक पॉलिसी".split()
)
_LONGEST_TITLE = 10  # words; more than this is a sentence

Agreement = Literal["same", "close", "different", "other_script"]


def title_words(title: str) -> FrozenSet[str]:
    words = (w.casefold() for w in _WORD.findall(title[:300]))
    return frozenset(w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words if len(w) > 1 and w not in _EMPTY)


def _devanagari(title: str) -> bool:
    return bool(re.search(r"[\u0900-\u097F]", title))


def compare_titles(cited: str, printed: Optional[str]) -> Optional[Agreement]:
    """None when the policy prints no title to compare with. "close": one has every word of the other."""
    if not printed or len(printed.split()) > _LONGEST_TITLE or not title_words(printed):
        return None
    if _devanagari(cited) != _devanagari(printed):
        return "other_script"
    a, b = title_words(cited), title_words(printed)
    if a == b:
        return "same"
    return "close" if a <= b or b <= a else "different"


def is_that_title(cited: str, printed: Optional[str]) -> bool:
    """Strict enough to find a clause by its title alone: one shared word is not enough unless it is the whole title."""
    agreement = compare_titles(cited, printed)
    return agreement == "same" or (agreement == "close" and len(title_words(cited) & title_words(printed or "")) >= 2)
