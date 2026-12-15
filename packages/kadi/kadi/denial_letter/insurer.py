"""
Rule-based reading of the insurer's name from the letterhead (ADR-038).

The name is the first short line among the opening lines that carries an insurance word (insurance,
assurance, bima/vima, Devanagari transliterations). It is returned exactly as written, with the line as its
own quote. Nothing is guessed: a line with a colon (a "Policy No:" row), a greeting, or a sentence is skipped,
and when the opening lines hold two different candidate names the field is ``unclear`` rather than a pick.
"""

import re
from typing import List

from kadi.denial_letter.models import LetterFact

_OPENING_LINES = 8
_MAX_WORDS = 12
_MAX_CHARS = 100

_INSURANCE_WORD = re.compile(
    r"(insurance|assurance|assure\b|इंश्योरेंस|इन्शुरन्स|इन्श्युरन्स|बीमा|विमा|एश्योरेंस|अश्युरन्स|अॅश्युरन्स|assuran)",
    re.IGNORECASE,
)
_NOT_A_NAME = re.compile(
    r"(^re\s*:|^subject|^विषय|^dear\b|^प्रिय|^माननीय|^regards|^sincerely|^भवदीय|^आपला|^आपके|^your\b|registered office"
    r"|^for\s|[:：]|\d{3,}|@|https?://)",
    re.IGNORECASE,
)
_GAP = re.compile(r"\s{3,}")


def _candidates(lines: List[str]) -> List[str]:
    found: List[str] = []
    for line in lines[:_OPENING_LINES]:
        text = _GAP.split(line.strip())[0].strip(" -_*|")
        if not text or len(text) > _MAX_CHARS or len(text.split()) > _MAX_WORDS:
            continue
        if _NOT_A_NAME.search(text) or text.endswith((".", "।")) and len(text.split()) > 8:
            continue
        if _INSURANCE_WORD.search(text) and text not in found:
            found.append(text)
    return found


def read_insurer_name(letter_text: str) -> LetterFact:
    lines = [ln for ln in (letter_text or "").splitlines() if ln.strip()]
    names = _candidates(lines)
    if not names:
        return LetterFact.not_found()
    distinct = {" ".join(n.split()).casefold() for n in names}
    if len(distinct) > 1:
        return LetterFact.unclear(names[:3])
    return LetterFact.found(names[0], names[0])
