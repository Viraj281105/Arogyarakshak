"""The clause a letter cites, taken apart: "Section C, Clause 3.1(b) (Room rent)" -> part c, number 3.1, sub-clause b, title "Room rent"."""

import re
from dataclasses import dataclass
from typing import List, Optional, Tuple

from kadi.denial_letter.clause import CLAUSE
from kadi.denial_letter.fields import normalise_digits
from kadi.policy_document.titles import title_words
from kadi.policy_document.words import CODE, LABEL, PART_LABEL, PART_NAME, part_key

MAX_REFERENCE_CHARS = 300

_SUB = r"\([ \t]*([A-Za-z0-9\u0900-\u097F]{1,4})[ \t]*\)"
_SUBS = r"(?:[ \t]?\([ \t]*[A-Za-z0-9\u0900-\u097F]{1,4}[ \t]*\))*"
_NUMBER = rf"(?P<number>(?:[A-Z]{{1,2}}[.\-]?)?\d{{1,3}}(?:[.\-]\d{{1,3}})*(?:[A-Za-z](?![A-Za-z]))?(?:\.[A-Za-z]{{1,4}}(?![A-Za-z]))*)(?P<subs>{_SUBS})"
_PART_FIRST = re.compile(rf"^{PART_LABEL}[ \t]+(?P<part>{PART_NAME}|\d{{1,3}}(?![\d.(]))[ \t]*(?:[,:\-–][ \t]*|$)", re.IGNORECASE)
_PART_AND_SUBS = re.compile(rf"^{PART_LABEL}[ \t]+(?P<part>{PART_NAME})(?P<subs>{_SUBS})[ \t]*$", re.IGNORECASE)
_NUMBERED = re.compile(_NUMBER, re.IGNORECASE)
_BARE = re.compile(rf"^{_NUMBER}[ \t]*(?:$|[(\-–:])", re.IGNORECASE)
_IN_BRACKETS = re.compile(r"\(([^()]{5,100})\)")
_AFTER_DASH = re.compile(r"^[ \t]*[\-–:][ \t]*((?-i:[A-Z]|[\u0904-\u0939])[^().\"“”:;]{3,80})")
_NOT_A_NAME = re.compile(r"(?:page|pg|p\.|see|refer|copy|enclosed|attached|as per|पृष्ठ|पान|देखें|पाहा)(?![A-Za-z])", re.IGNORECASE)
_AND_ANOTHER = re.compile(r"^[ \t]*(?:to|and|or|&|,|/|-|–|और|या|से|व|आणि|किंवा|ते)[ \t]*(?:[^\W\d_]+[ \t]+)?\d{1,3}\.\d", re.IGNORECASE)


@dataclass(frozen=True)
class ClauseReference:
    number: Optional[str] = None
    subs: Tuple[str, ...] = ()
    title: Optional[str] = None
    code: Optional[str] = None
    part: Optional[str] = None


def _subs(text: str) -> Tuple[str, ...]:
    return tuple(s.casefold() for s in re.findall(_SUB, text))


def _split_number(number: str, subs: str) -> Tuple[str, Tuple[str, ...]]:
    """``"4.1.b"`` -> ("4.1", ("b",)); a letter in front stays with the number ("D.2.1")."""
    pieces = re.findall(r"\d+|[A-Za-z]+", number.casefold())
    last = max(k for k, p in enumerate(pieces) if p.isdigit())
    return ".".join(pieces[: last + 1]), (*pieces[last + 1:], *_subs(subs))


def _title(text: str, after: int) -> Optional[str]:
    match = _IN_BRACKETS.search(text, after) or _AFTER_DASH.match(text[after:])
    title = match.group(1).strip() if match else ""
    return title if title_words(title) and not CODE.search(title) and not _NOT_A_NAME.match(title) else None


def parse_reference(written: str) -> Optional[ClauseReference]:
    """None when the words name no clause, or name more than one."""
    text = re.sub(r"\s+", " ", normalise_digits(written[:MAX_REFERENCE_CHARS])).strip()
    codes = sorted({m.group(1).lstrip("0") for m in CODE.finditer(text)} - {""})
    if len(codes) > 1:
        return None
    code = codes[0] if codes else None

    found: List[ClauseReference] = []
    for match in CLAUSE.finditer(text):
        if CODE.search(match.group()):
            continue
        if _AND_ANOTHER.match(text[match.end():]) or re.search(r"\.\d+-\d+\.\d", match.group()):
            return None
        rest, part = match.group(), None
        whole = _PART_AND_SUBS.match(rest)
        if whole:
            found.append(ClauseReference(subs=_subs(whole["subs"]), title=_title(text, match.end()), code=code, part=part_key(whole["part"])))
            continue
        first = _PART_FIRST.match(rest)
        if first and first.end() < len(rest):
            part, rest = part_key(first["part"]), rest[first.end():]
        rest = re.sub(rf"^{LABEL}", "", rest, flags=re.IGNORECASE)
        number = _NUMBERED.search(rest)
        if number:
            plain, subs = _split_number(number["number"], number["subs"])
            found.append(ClauseReference(plain, subs, _title(text, match.end() - len(rest) + number.end()), code, part))
    if len({(f.number, f.subs, f.part) for f in found}) > 1:
        return None
    if found:
        return found[0]
    return _without_a_label(text, code)


def _without_a_label(text: str, code: Optional[str]) -> Optional[ClauseReference]:
    if code:
        return ClauseReference(code=code, title=_title(text, 0))
    whole = _PART_FIRST.match(text)
    if whole:
        return ClauseReference(part=part_key(whole["part"]), title=_title(text, whole.end() - 1))
    bare = _BARE.match(text)
    if bare:
        number, subs = _split_number(bare["number"], bare["subs"])
        return ClauseReference(number, subs, _title(text, bare.end("subs")))
    title = _title(text, 0) or text
    return ClauseReference(title=title) if title_words(title) and not re.search(r"\d", title) else None
