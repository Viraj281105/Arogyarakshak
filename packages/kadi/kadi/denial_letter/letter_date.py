"""
The date the letter itself carries (ADR-038; forms widened in plan item K3).

A letter holds many dates: admission, discharge, the claim, a policy's start. So a date counts only when nothing else
claims it: a bare label ("Date:", "दिनांक", "दि.") at the start of a line or cell, a label that names the letter ("Letter
date", "पत्र की तिथि"), or a date standing alone near the top, or under the signature. A date inside a sentence, or beside any
other word ("Payment date"), is never the letter's date.
"""

import re
from datetime import date
from typing import Dict, List, Optional, Tuple

from kadi.denial_letter.models import MAX_QUOTE_CHARS, LetterFact

_OCR_DIGITS = str.maketrans({"O": "0", "o": "0", "l": "1", "I": "1"})


def repair_digits(token: str) -> Optional[str]:
    """Fix O/l/I inside a token that already has a real digit; otherwise refuse."""
    if not re.search(r"[0-9]", token):
        return None
    return token.translate(_OCR_DIGITS)


_MONTHS: Dict[str, int] = {}
for _n, _names in enumerate(
    [
        ["january", "jan", "जनवरी", "जानेवारी", "जाने"],
        ["february", "feb", "फ़रवरी", "फरवरी", "फेब्रुवारी", "फेब्रु"],
        ["march", "mar", "मार्च"],
        ["april", "apr", "अप्रैल", "एप्रिल"],
        ["may", "मई", "मे"],
        ["june", "jun", "जून"],
        ["july", "jul", "जुलाई", "जुलै"],
        ["august", "aug", "अगस्त", "ऑगस्ट"],
        ["september", "sept", "sep", "सितंबर", "सितम्बर", "सप्टेंबर", "सप्टेम्बर", "सप्टें", "सितं"],
        ["october", "oct", "अक्टूबर", "ऑक्टोबर", "ऑक्टो", "अक्टू"],
        ["november", "nov", "नवंबर", "नवम्बर", "नोव्हेंबर", "नोव्हेम्बर", "नोव्हें", "नव"],
        ["december", "dec", "दिसंबर", "दिसम्बर", "डिसेंबर", "डिसेम्बर", "डिसें", "दिस"],
    ],
    start=1,
):
    for _name in _names:
        _MONTHS[_name] = _n
_MONTH_RE = "|".join(sorted((re.escape(k) for k in _MONTHS), key=len, reverse=True))
_D = r"[0-9OolI]"
_DAY = rf"({_D}{{1,2}})(?:st|nd|rd|th)?"
_YEAR = rf"({_D}{{4}})"
_DATE_PATTERNS = [
    ("dmy_name", re.compile(rf"{_DAY}(?:\s+(?:of\s+)?|[ \t]*[\-/.][ \t]*)({_MONTH_RE})\.?[,\-/]?\s*{_YEAR}(?![0-9])", re.IGNORECASE)),
    ("mdy_name", re.compile(rf"({_MONTH_RE})\.?\s+{_DAY},?\s+{_YEAR}(?![0-9])", re.IGNORECASE)),
    # A photographed "07.06.2026" can lose its first dot ("07 06.2026"); a space is taken as that dot only when
    # the second separator is a real one.
    ("dmy_num", re.compile(rf"({_D}{{1,2}})(?:[ \t]*[./\-][ \t]*|[ \t]+)({_D}{{1,2}})[ \t]*[./\-][ \t]*{_YEAR}(?![0-9])")),
    # ... or the second one ("25-08 2026"); two bare spaces are not a date.
    ("dmy_num", re.compile(rf"({_D}{{1,2}})[ \t]*[./\-][ \t]*({_D}{{1,2}})[ \t]+{_YEAR}(?![0-9])")),
    ("ymd_num", re.compile(rf"{_YEAR}-({_D}{{2}})-({_D}{{2}})(?![0-9])")),
]
# "14/11/26", read only straight after a label of the letter's date.
_SHORT_YEAR = re.compile(rf"([0-9]{{1,2}})[./\-]([0-9]{{1,2}}|{_MONTH_RE})[./\-]([0-9]{{2}})(?![0-9./\-])", re.IGNORECASE)


def _to_int(token: str) -> Optional[int]:
    repaired = repair_digits(token)
    return int(repaired) if repaired is not None else None


def date_at(text: str, pos: int) -> Optional[Tuple[str, int]]:
    """A date starting exactly at ``pos``: (ISO string, end offset)."""
    for kind, pattern in _DATE_PATTERNS:
        m = pattern.match(text, pos)
        if not m:
            continue
        g = m.groups()
        try:
            if kind == "dmy_name":
                d, mo, y = _to_int(g[0]), _MONTHS[g[1].lower()], _to_int(g[2])
            elif kind == "mdy_name":
                mo, d, y = _MONTHS[g[0].lower()], _to_int(g[1]), _to_int(g[2])
            elif kind == "dmy_num":
                d, mo, y = _to_int(g[0]), _to_int(g[1]), _to_int(g[2])
            else:
                y, mo, d = _to_int(g[0]), _to_int(g[1]), _to_int(g[2])
            if d is None or mo is None or y is None or not 1990 <= y <= 2100:
                continue
            return date(y, mo, d).isoformat(), m.end()
        except (KeyError, ValueError):
            continue
    return None


def _short_year_date_at(text: str, pos: int) -> Optional[Tuple[str, int]]:
    m = _SHORT_YEAR.match(text, pos)
    if not m:
        return None
    try:
        month = _MONTHS.get(m.group(2).lower()) or int(m.group(2))
        return date(2000 + int(m.group(3)), month, int(m.group(1))).isoformat(), m.end()
    except ValueError:
        return None


_LETTER_WORDS_EN = r"letter|notice|advice|dispatch|issue|communication"
_LABEL = re.compile(
    rf"(?<![A-Za-z])(?:Date\s+of\s+(?:this\s+)?(?:{_LETTER_WORDS_EN})|Date(?:[ \t]*(?:&|and)[ \t]*Time(?=[ \t]*[:：]))?|Dated|Dtd?|Sent(?:[ \t]+on)?|Issued(?:[ \t]+on)?)(?![A-Za-z])\.?"
    r"|(?<![\u0900-\u097F])(?:दिनां?ँ?क|तारीख|तारिख|तिथि|दि(?=[.०॰]))(?![\u0900-\u0902\u0904-\u097F])[.०॰]?",
    re.IGNORECASE,
)
_AFTER_LABEL = re.compile(r"[ \t]*(?P<mark>[:：ः\-–.|]*)[ \t]*(?:the[ \t]+)?", re.IGNORECASE)
_WEEKDAY = re.compile(
    r"(?:(?:Mon|Tues?|Wed(?:nes)?|Thu(?:rs)?|Fri|Sat(?:ur)?|Sun)(?:day)?\.?|(?:सोम|मंगळ|मंगल|बुध|गुरु|गुरू|शुक्र|शनि|रवि)(?:वार)?)[ \t]*,?[ \t]*",
    re.IGNORECASE,
)
# What may stand before the label in its cell when the label names the letter: "Letter date", "पत्र की तिथि".
_NAMES_THE_LETTER = re.compile(
    rf"(?:this\s+)?(?:{_LETTER_WORDS_EN})(?:'s)?"
    r"|सूचना(?:\s+की)?|सूचनेच[ीा]|(?:सूचना\s*)?पत्र(?:ाचा|ाची|\s+(?:की|का))?"
    r"|(?:(?:पत्र|विवरण|सूचना)\s+)?(?:जारी|निर्गम(?:न|ित)?|प्रेषण)(?:\s+(?:करने|होने|केल्याचा|केल्याची))?(?:\s+(?:की|का))?",
    re.IGNORECASE,
)
_CELL_BREAK = re.compile(r"\n|[ \t]{2,}|\t|\|")
# A value ends just before the label ("Ref: EX/77 Date:"), or a sentence does.
_VALUE_BEFORE = re.compile(r"(?:^|\s)\S*[0-9]\S*$|[:：]\s*\S*[^\s,]$|[.।]$")
_CLEAR_AFTER = re.compile(
    r"[ \t]*(?:[.,;)\]।]*[ \t]*(?:\n|$|\|)|[ \t]{2,}|\t|,?[ \t]*(?:at[ \t]+)?[0-9]{1,2}[:.][0-9]{2}(?![0-9])|[,;]?[ \t]*[^\W\d_][^:：\n]{0,24}[:：])"
)
_RANGE_AFTER = re.compile(r"[ \t]*(?:से|ते|to|till|until|[\-–])[ \t]*[0-9A-Za-z\u0900-\u097F]", re.IGNORECASE)
_WORD = r"[^\W\d_][\w\u0900-\u097F.]*"
# "Pune, 12 November 2026": a place of one to three words, a comma, then the date alone.
_PLACE = re.compile(rf"(?:{_WORD}[ \t]+){{0,2}}{_WORD}[ \t]*,[ \t]*")
_PLACE_AFTER = re.compile(rf",[ \t]*{_WORD}(?:[ \t]+{_WORD})?")
_LINES_AT_THE_TOP = 12
_LINES_AT_THE_END = 6
_WRAPPED_LINE_CHARS = 45


def _cell_before(text: str, start: int) -> str:
    """What stands before ``start`` in the same line and cell (at most the last 80 characters)."""
    before = text[max(0, start - 80) : start]
    stripped = before.rstrip(" \t") if before.rstrip(" \t").endswith((":", "：")) else before
    breaks = list(_CELL_BREAK.finditer(stripped))
    return stripped[breaks[-1].end() :].strip(" \t-*•#(") if breaks else stripped.strip(" \t-*•#(")


def _runs_on_from_the_line_above(text: str, start: int) -> bool:
    line = text.rfind("\n", 0, start) + 1
    if line == 0 or text[line:start].strip():
        return False
    above = text[text.rfind("\n", 0, line - 1) + 1 : line - 1].strip()
    return len(above) >= _WRAPPED_LINE_CHARS and not above.endswith((".", "।", ":", "!"))


def _starts_with_a_place(text: str, start: int) -> bool:
    """Only a place stands before the label in the whole line ("पुणे, दि. ..."), not "Paid by : NEFT, dated ..."."""
    line = text.rfind("\n", 0, start) + 1
    return bool(_PLACE.fullmatch(text[max(line, start - 80) : start].lstrip()))


def _labelled(text: str) -> List[Tuple[str, int, int]]:
    """(ISO date, start, end) for each label that is the letter's own."""
    found = []
    for m in _LABEL.finditer(text):
        after = _AFTER_LABEL.match(text, m.end())
        pos = after.end()
        weekday = _WEEKDAY.match(text, pos)
        pos = weekday.end() if weekday else pos
        hit = date_at(text, pos) or _short_year_date_at(text, pos)
        if not hit:
            continue
        marked = bool(re.search(r"[:：ः|]", after.group("mark")))
        before = _cell_before(text, m.start())
        names_letter = bool(_NAMES_THE_LETTER.fullmatch(before))
        if before and not (names_letter or _VALUE_BEFORE.search(before) or _starts_with_a_place(text, m.start())):
            continue
        if _RANGE_AFTER.match(text, hit[1]):
            continue
        if not marked and (not _CLEAR_AFTER.match(text, hit[1]) or _runs_on_from_the_line_above(text, m.start())):
            continue
        start = m.start() - (m.start() - text.rfind(before, 0, m.start())) if names_letter else m.start()
        found.append((hit[0], start, hit[1]))
    return found


def _alone_on_a_line(text: str, lines: List[Tuple[int, str]]) -> List[Tuple[str, int, int]]:
    found = []
    for offset, line in lines:
        cells = re.split(r"[ \t]{3,}", line.rstrip())
        start = offset + len(line.rstrip()) - len(cells[-1].lstrip())  # the last cell: the date may stand at the right edge
        end = offset + len(line.rstrip().rstrip("."))
        for lead in (None, _PLACE, _WEEKDAY):
            m = lead.match(text, start) if lead else None
            hit = date_at(text, m.end() if m else start)
            if hit and (hit[1] >= end - 1 or _PLACE_AFTER.fullmatch(text, hit[1], end)):
                found.append((hit[0], start, hit[1]))
                break
    return found


def letter_date(text: str, original: str) -> LetterFact:
    """The date the letter is written; ``text`` is the digit-normalised twin of ``original``."""
    hits = _labelled(text)
    if not hits:
        lines, offset = [], 0
        for line in text.split("\n"):
            if line.strip():
                lines.append((offset, line))
            offset += len(line) + 1
        hits = _alone_on_a_line(text, lines[:_LINES_AT_THE_TOP]) or _alone_on_a_line(text, lines[_LINES_AT_THE_TOP:][-_LINES_AT_THE_END:])
    seen: Dict[str, str] = {}
    for value, start, end in hits:
        seen.setdefault(value, original[start:end].strip()[:MAX_QUOTE_CHARS])
    if not seen:
        return LetterFact.not_found()
    if len(seen) > 1:
        return LetterFact.unclear(list(seen))
    return LetterFact.found(*next(iter(seen.items())))
