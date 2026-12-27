"""
Rule-based reading of the identifying facts in a rejection letter (ADR-038, week plan task 2.1):
policy number, claim number, letter date, and the claimed, paid and denied amounts.

Everything here is deterministic text matching. It returns ``LetterFact`` objects:

  * ``found``     only when a label or amount-context rule matched, with the exact quote;
  * ``unclear``   when the letter gives two or more different readings for one fact;
  * ``not_found`` otherwise. A fact is never derived (the denied amount is not
    "claimed minus paid"), and an amount written in Hindi or Marathi words is read only
    when every word is in the number-word table (``number_words``); one unknown word and it is ``not_found``.

Devanagari digits are matched as ASCII digits (the mapping is one character to one
character, so quote offsets are those of the original text); the fact value is
canonical (ISO date, plain-digit amount) and the quote is the letter's own words.
Common OCR confusions (``O`` for ``0``, ``l`` or ``I`` for ``1``) are repaired only
inside tokens that already contain a real digit.
"""

import re
from typing import List, Tuple

from kadi.denial_letter.amounts import _AMOUNT_RE, amounts, canonical_amount, parse_english_amount_words
from kadi.denial_letter.letter_date import letter_date
from kadi.denial_letter.models import DenialLetterFacts, LetterFact, fact_from, quote_from

__all__ = ["_AMOUNT_RE", "canonical_amount", "normalise_digits", "parse_english_amount_words", "read_fields"]

_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def normalise_digits(text: str) -> str:
    """Devanagari digits to ASCII, one character for one character (offsets are kept)."""
    return text.translate(_DEVANAGARI_DIGITS)


# --------------------------------------------------------------------------- identifiers

_POLICY_LABEL = re.compile(
    r"(?<![A-Za-z])Policy\s*(?P<kind>(?:Number|N[o0O](?![A-Za-z])\.?|Ref(?:erence)?\.?(?:\s*N[o0O](?![A-Za-z])\.?)?))?"
    r"|पॉलिसी\s*(?P<kind_hi>(?:क़?|क़)(?:्र|र)?मा[ंँ]?क|क्र\.?|नं?बर|सं?ख्या|नं\.?|न0|सं\.?)?"
    r"|विमा\s*पत्र\s*(?P<kind_hi2>(?:क़?|क़)(?:्र|र)?मा[ंँ]?क|क्र\.?|नं?बर|सं?ख्या)",
    re.IGNORECASE,
)
_CLAIM_LABEL = re.compile(
    r"(?<![A-Za-z])C[l1iI]a[l1iI]m\s*(?P<kind>(?:Number|N[o0O](?![A-Za-z])\.?|Ref(?:erence)?\.?(?:\s*N[o0O](?![A-Za-z])\.?)?))?"
    r"|(?:दावा|क्लेम)\s*(?P<kind_hi>(?:क़?|क़)(?:्र|र)?मा[ंँ]?क|क्र\.?|नं?बर|सं?ख्या|नं\.?|न0|सं\.?)",
    re.IGNORECASE,
)
_ID_TOKEN = re.compile(r"^[A-Z0-9/\-]+$")


def _identifier(text: str, original: str, label: "re.Pattern[str]") -> LetterFact:
    found: List[Tuple[str, str]] = []
    for m in label.finditer(text):
        explicit = any(v for k, v in m.groupdict().items() if k.startswith("kind") and v)
        pos = m.end()
        sep = re.match(r"[ \t]*([:：\-–.]?)[ \t]*", text[pos:])
        colon = bool(sep and sep.group(1) == ":")
        value_start = pos + (sep.end() if sep else 0)
        line_end = text.find("\n", value_start)
        rest = text[value_start : line_end if line_end >= 0 else len(text)].strip()
        if not rest or not (explicit or colon or len(rest.split()[0]) >= 6):
            continue
        tokens = rest.split()
        # Whole rest of line when it is made only of uppercase / digit parts ("SBH 2025 00 45213").
        if len(tokens) > 1 and len(rest) <= 40 and all(_ID_TOKEN.match(t.rstrip(".,;")) for t in tokens):
            value = rest.rstrip(".,;")
        else:
            value = tokens[0].rstrip(".,;)।")
        if not re.search(r"[0-9]", value) or len(value) < 3:
            continue
        if not explicit and not colon and not re.search(r"[A-Za-z/\-]", value):
            continue
        # Without "Number" or a colon, only something shaped like an identifier counts: a word with a single
        # digit in it ("Of4icer" for "Officer") is a misread word, not a policy number.
        if not explicit and not colon and len(re.findall(r"[0-9]", value)) < 4:
            continue
        end = value_start + rest.find(value) + len(value)
        original_value = original[value_start + rest.find(value) : end]
        found.append((original_value, quote_from(original, m.start(), end)))
    return fact_from(found)


# --------------------------------------------------------------------------- entry point


def read_fields(letter_text: str) -> DenialLetterFacts:
    """Read the six identifying and money facts. The reason and clause (task 2.2) are left ``not_found``."""
    text = normalise_digits(letter_text)
    facts = DenialLetterFacts(
        policy_number=_identifier(text, letter_text, _POLICY_LABEL),
        claim_number=_identifier(text, letter_text, _CLAIM_LABEL),
        letter_date=letter_date(text, letter_text),
        **amounts(text, letter_text),
    )
    return facts
