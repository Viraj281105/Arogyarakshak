"""
Where the clauses of a policy start: numbered clauses ("7.1", "Clause 4"), sections ("Section C"), items ("(b)", "12)") and headings
that carry one of IRDAI's exclusion codes.

A number at the start of a line is a clause only if it can be a heading there. It is not one when the line before ends in "subject to
clause", when an amount or a unit follows ("2.5 lakh"), or in the table of contents.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional, Set, Tuple

from kadi.policy_document.pages import Line
from kadi.policy_document.words import (
    CODE, CONTENTS, ENDS_AN_ITEM, FIRST_WORD, LABEL, LEADS_TO_REFERENCE, NOT_A_TITLE, PART_LABEL, PART_NAME, AMOUNT_WORDS, part_key,
)

_LOOKED_AT = 200  # characters of a line
_LONGEST_HEADING = 100
_CAPITALS = re.compile(r"[A-Z][A-Z ,&/()'’\-]{5,78}[A-Z)]")
_BULLET = r"^[•*\-–][ \t]*|^"
_NUMBER = re.compile(
    rf"(?:{_BULLET})(?P<label>{LABEL}(?:[ \t]*(?:No\.?|Number|क्रमांक|क्र\.?|संख्या|सं\.?|नं\.?))?[ \t]*[:：]?[ \t]*)?"
    r"(?P<number>(?:(?-i:[A-Z])[.\-]?)?\d{1,3}(?:\.\d{1,3}){0,5})(?![\d%])(?!\.\d)(?P<close>[.:]?|(?<=\.\d)\)|(?<=\.\d\d)\))(?=[ \t]|$|[\-–:]|(?<=\.)(?-i:[A-Z][a-z]|[\u0904-\u0939]))", re.IGNORECASE)
_PART = re.compile(rf"^(?P<label>{PART_LABEL})[ \t]*[\-–]?[ \t]*(?P<name>{PART_NAME})", re.IGNORECASE)
_ITEM = re.compile(r"^(?:[•*][ \t]*)?(?:\([ \t]*(?P<both>\d{1,3}|[A-Za-z]{1,5}|[\u0900-\u097F]{1,3})[ \t]*\)|(?P<one>\d{1,3}|[A-Za-z]{1,4}|[\u0900-\u097F]{1,3})\)|(?P<dot>[a-z]|[ivx]{1,5})\.(?=[ \t]))")
_PAGE_BEHIND = re.compile(r"(?:\.[ \t]?){3,}[ \t]*\d{0,3}$|…+[ \t]*\d{0,3}$|_{3,}[ \t]*\d{0,3}$")
_NUMBER_BEHIND = re.compile(r"[ \t]\d{1,3}$")
_TITLE_ENDS = re.compile(r"[:।](?![ \t]*(?:Code|Excl))|[ \t][\-–—][ \t](?!Code|Excl)|\.(?=[ \t]|$)|[ \t]{2,}|[ \t]means(?![A-Za-z])")
_TITLE_GOES_ON = re.compile(r"(?<![A-Za-z])(?:of|and|or|to|for|in|the|by|on|with|from)$|[&,\-–]$|(?<![\u0900-\u097F])(?:और|का|की|के|व|आणि|या|चा|ची|चे|च्या)$", re.IGNORECASE)
_SENTENCE_ENDS = re.compile(r"[.;:।!?][\"”')\]]*$")
_TO_ANOTHER_CLAUSE = re.compile(r"(?<![A-Za-z])(?:under|see|per|also|refer|and|or|in|by|of|to|with|for|is|not|than|from|the)[ \t]+(?:code[ \t:\-–]*)?[(\[]?$", re.IGNORECASE)
# "General conditions" on a line of its own is a heading; "subject to the conditions" is not.
_GROUP_NAME = re.compile(r"(?!.*(?<![A-Za-z])(?:under|in|of|to|the|see|per|by|with|and|or)[ \t])(?:[^\W\d_]+[ \t]+){0,3}(?:exclusions|conditions|sections|clauses)", re.IGNORECASE)


@dataclass(frozen=True)
class Marker:
    """The start of a clause, a section or an item. ``at`` is the index of its line."""

    kind: Literal["number", "part", "item", "code", "capitals"]
    at: int
    key: Tuple[str, ...]
    start: int  # in the page's text
    style: str = ""
    heading: Tuple[int, int] = (0, 0)  # in the page's text
    title: Optional[str] = field(default=None, repr=False)
    code: Optional[str] = None

    @property
    def whole_number(self) -> bool:
        return self.kind == "number" and len(self.key) == 1 and self.key[0].isdigit()


def _page_numbers_rise(lines: List[Line], run: List[int]) -> List[int]:
    """The run of entries that end in a number, when it reads like page numbers. A table of limits does not."""
    numbers = [int(lines[i].text.rsplit(None, 1)[-1]) for i in run]
    return run if len(run) >= 4 and numbers == sorted(numbers) else []


def _contents(lines: List[Line]) -> Set[int]:
    """Lines of the table of contents."""
    found = {i for i, line in enumerate(lines) if _PAGE_BEHIND.search(line.text[-60:])}
    # "7.1 Disclosure of" / "information ....... 4": the entry started a line earlier.
    found |= {i - 1 for i in found if i and not _NUMBER.match(lines[i].text[:_LOOKED_AT]) and _NUMBER.match(lines[i - 1].text[:_LOOKED_AT])}
    run: List[int] = []
    for i, line in enumerate(lines):
        text = line.text[:_LOOKED_AT]
        if (_NUMBER.match(text) or _PART.match(text)) and _NUMBER_BEHIND.search(line.text[-20:]) and FIRST_WORD.search(text):
            run.append(i)
            continue
        found.update(_page_numbers_rise(lines, run))
        run = []
    found.update(_page_numbers_rise(lines, run))
    for i, line in enumerate(lines):
        if CONTENTS.match(line.text[:60]):
            seen: Set[str] = set()
            for k in range(i + 1, len(lines)):
                entry = _NUMBER.match(lines[k].text[:_LOOKED_AT]) or _PART.match(lines[k].text[:_LOOKED_AT])
                name = entry.group().casefold().strip(" .:") if entry else ""
                if not entry and k not in found and not _NUMBER_BEHIND.search(lines[k].text[-20:]) or name in seen:
                    break
                found.add(k)
                seen.update({name} - {""})
    return found


def _title(lines: List[Line], at: int, after: int) -> Tuple[int, Optional[str]]:
    """(where the heading ends in the page's text, the title) for the words from ``after`` on, counted from the line's start."""
    line = lines[at]
    rest = line.text[after:]
    skip = len(rest) - len(rest.lstrip(" \t.:-–—)"))
    rest, begin = rest[skip:], line.start + after + skip
    following = lines[at + 1] if at + 1 < len(lines) and lines[at + 1].page == line.page else None
    if not rest:
        if following is None or not following.text[0].isalpha():
            return line.start + after, None
        rest, begin, following = following.text, following.start, None
    cut = _TITLE_ENDS.search(rest[:_LONGEST_HEADING + 1])
    if cut and cut.start():
        return begin + cut.start(), rest[: cut.start()]
    if len(rest) > _LONGEST_HEADING:
        end = rest.rfind(" ", 0, _LONGEST_HEADING)
        return begin + (end if end > 0 else _LONGEST_HEADING), None
    open_bracket = rest.count("(") > rest.count(")")
    if following and len(rest) + len(following.text) <= _LONGEST_HEADING and (open_bracket or _TITLE_GOES_ON.search(rest) or _is_a_code_line(following.text)):
        if not _NUMBER.match(following.text) and not _ITEM.match(following.text):
            cut = _TITLE_ENDS.search(following.text)
            end = cut.start() if cut and cut.start() else len(following.text)
            return following.start + end, f"{rest} {following.text[:end]}"
    return begin + len(rest), rest


def _is_a_code_line(text: str) -> bool:
    match = CODE.search(text[:_LONGEST_HEADING])
    return bool(match) and not text[match.end():].strip(" )]:.-") and not _TO_ANOTHER_CLAUSE.search(text[: match.start()]) and not re.match(r"[a-z]", text)


def _breaks_a_reference(before: Optional[Line], is_marker: bool) -> bool:
    """Whether the line before ends in the middle of "subject to clause ..."."""
    if before is None or is_marker and re.search(r"(?:exclusions?|conditions?|sections?|clauses?|अपवर्जन|वगळणूक|शर्त)$", before.text[-20:], re.IGNORECASE):
        return False
    if len(before.text) < 60 and _GROUP_NAME.fullmatch(before.text):
        return False
    return bool(LEADS_TO_REFERENCE.search(before.text[-40:])) and not ENDS_AN_ITEM.search(before.text[-20:])


def _starts_a_clause(line: Line, before: Optional[Line], follows_a_marker: bool, match: "re.Match[str]", next_text: str) -> bool:
    text, labelled = line.text[:_LOOKED_AT], bool(match["label"])
    if _breaks_a_reference(before, follows_a_marker):
        return False
    rest = text[match.end():].lstrip(" \t.:-–—)")
    if not rest:
        rest = next_text
    word = FIRST_WORD.match(rest.lstrip("\"'“‘(["))
    if not word:
        return False
    name, whole = word.group().casefold(), match["number"].isdigit()
    # "2.2 Day care" is a heading; "2.5 days" and "30 Days" are not.
    if name in AMOUNT_WORDS or name in NOT_A_TITLE and (not word.group()[0].isupper() or whole and not match["close"]):
        return False
    if whole and not labelled and not match["close"]:
        # "4 Exclusions" is a heading; "30 Beds are needed in ..." is not.
        if len(rest) > 60 or _SENTENCE_ENDS.search(rest) or not word.group()[0].isupper() or len(match["number"]) > 2:
            return False
    if word.group()[0].islower():
        return not labelled and (before is None or follows_a_marker or bool(_SENTENCE_ENDS.search(before.text)))
    return True


def read_markers(lines: List[Line]) -> List[Marker]:
    contents = _contents(lines)
    markers: List[Marker] = []
    last_marker = last_heading_line = -2
    for i, line in enumerate(lines):
        if i in contents:
            continue
        text = line.text[:_LOOKED_AT]
        before = lines[i - 1] if i and i - 1 not in contents else None
        next_text = lines[i + 1].text if i + 1 < len(lines) else ""
        marker = None
        part, number, item = _PART.match(text), _NUMBER.match(text), _ITEM.match(text)
        if part:
            rest = text[part.end():].lstrip(" \t.:-–—)")
            if (not rest or not rest[0].islower() and not rest[0].isdigit()) and not _breaks_a_reference(before, last_marker == i - 1):
                word = FIRST_WORD.match(rest)
                if not word or word.group().casefold() not in NOT_A_TITLE:
                    end, title = _title(lines, i, part.end())
                    marker = Marker("part", i, (part_key(part["name"]),), line.start, part["label"].casefold(), (line.start, end), title)
        elif number and _starts_a_clause(line, before, last_marker == i - 1, number, next_text):
            end, title = _title(lines, i, number.end())
            key = tuple(re.findall(r"\d+|[a-z]", number["number"].casefold()))
            start = line.start + number.start("label" if number["label"] else "number")
            code = CODE.search(text, number.end(), 150)
            named = code.group(1).lstrip("0") if code and not _TO_ANOTHER_CLAUSE.search(text[: code.start()]) else None
            if named is None and title:
                code = CODE.search(title)
                named = code.group(1).lstrip("0") if code else None
            marker = Marker("number", i, key, start, "", (start, end), title, named)
        elif item:
            group = "both" if item["both"] else "one" if item["one"] else "dot"
            begin = line.start + (text.index("(") if group == "both" else item.start(group))
            end, title = _title(lines, i, item.end())
            marker = Marker("item", i, (item[group].casefold(),), begin, {"both": "()", "one": ")", "dot": "."}[group], (begin, end), title)
        elif last_heading_line != i and _is_a_code_line(text) and not _breaks_a_reference(before, last_marker == i - 1):
            end = line.start + len(text)
            found = CODE.search(text)
            code_number = found.group(1).lstrip("0") if found else ""
            title = CODE.sub("", text).strip(" -–:()[]") or None
            marker = Marker("code", i, (code_number,), line.start, "", (line.start, end), title, code_number)
        elif _CAPITALS.fullmatch(line.text) and last_heading_line != i and not (before and last_marker == i - 1 and before.text.isupper()):
            marker = Marker("capitals", i, ("",), line.start, "", (line.start, line.end))
        if marker:
            markers.append(marker)
            last_marker = i
            if marker.heading[1] > line.end:
                last_heading_line = i + 1
    return markers


def out_of_order(markers: List[Marker], lines: List[Line]) -> Set[int]:
    """Pages where the clause numbers jump back twice or more: two columns were read line by line in turn."""
    back: Dict[int, int] = {}
    last: Dict[int, Tuple[int, ...]] = {}
    for m in markers:
        if m.kind == "number" and len(m.key) > 1 and all(k.isdigit() for k in m.key):
            page, key = lines[m.at].page, tuple(map(int, m.key))
            if key < last.get(page, ()):
                back[page] = back.get(page, 0) + 1
            last[page] = key
    return {page for page, count in back.items() if count >= 2}
