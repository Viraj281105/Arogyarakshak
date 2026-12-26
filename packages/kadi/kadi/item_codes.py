"""Finds the code a hospital prints beside an item: "SR1040  Serum Urea", or a tax code as in "Dolo 650  3004".

A code on its own cannot be told from a name: "CA125" is a test and "LB012" is not. So the table decides. Either its heading
names a code column, or several lines have a code in the same place. When in doubt the code stays in the name.

A code in front is only found here. The line is read with it, and it is taken off the name afterwards (`without_code`), so
that a charge cannot be lost with its code. Amounts are never touched.
"""

import re
from typing import Dict, List, NamedTuple, Optional, Sequence, Set, Tuple

_GAP_RE = re.compile(r"(\s{2,}|\t)")
_CODE_HEADING_RE = re.compile(r"\b(?:code|hsn|sac|cpt|(?:item|service|tariff|charge) ?(?:no|id)\b\.?)(?![a-z])", re.IGNORECASE)
_TAX_HEADING_RE = re.compile(r"\b(?:hsn|sac)\b", re.IGNORECASE)
_NOT_A_CODE_COLUMN_RE = re.compile(r"\b(?:icd|diagnosis|discharge|bar|pin|patient|bill)\b", re.IGNORECASE)
_NAME_HEADING_RE = re.compile(
    r"\b(?:description|particular|item|service|name|product|brand|medicine|drug|investigation|test|treatment|procedure|detail)s?\b", re.IGNORECASE)
_FIGURE_HEADING_RE = re.compile(r"\b(?:amount|amt|rate|price|mrp|total|charges?|value|qty|quantity|units?)\b", re.IGNORECASE)
# "Medicines are billed at MRP, other charges as per tariff" is a note.
_SENTENCE_RE = re.compile(r"\b(?:is|are|be|was|the|include[sd]?|including|inclusive|all|other|as|billed|charged|printed|of|for)\b", re.IGNORECASE)
_FULL_HEADING_RE = re.compile(r"\b(?:qty|quantity)\b.*\b(?:amount|amt|total|value)\b\W*(?:rs|inr)?\W*$", re.IGNORECASE)
_LONGEST_HEADING = 300

_SERIAL_RE = re.compile(r"\d{1,3}[.)]?")
_DATE_RE = re.compile(r"\d{1,4}[./\-]\w{1,3}[./\-]\d{2,4}")
_STRICT_CODE_RE = re.compile(r"[A-Z]{1,6}[\-/.]?\d{3,8}(?:[\-/.]?[A-Z])?|\d{4,8}")
_CERTAIN_CODE_RE = re.compile(r"[A-Z]{1,6}(?:[\-/.]\d{3,8}|\d{4,8})[A-Z]?|\d{4,8}")
_TAX_CODE_RE = re.compile(r"\d{4}|\d{6}|\d{8}")
_FIGURE_RE = re.compile(r"[₹\d][\d,.]*(?:/-)?")
_WORD_RE = re.compile(r"[A-Za-z\u0900-\u097F]{2,}")
_LONG_WORD_RE = re.compile(r"[^\W\d_]{4,}")
_UNIT_RE = re.compile(r"(?:ml|mg|mcg|gm?|kg|iu|units?|cc|ltr?|kcal|calorie)\b", re.IGNORECASE)
# What is left of "DOLO650 Tab" or "DOLO650 Strip of 15" without its first word does not name anything.
_NO_NAME = {"tab", "tabs", "tablet", "tablets", "cap", "caps", "capsule", "inj", "injection", "syp", "syr", "syrup", "strip", "vial", "pack", "of", "ml", "mg", "gm", "rs", "inr"}
# Tests, fluids and rooms whose own name looks like a code: CA125, CD4, NS500, BED1201.
_NOT_CODES = {"ca", "cd", "il", "ck", "hb", "ft", "vit", "ns", "rl", "dns", "bed", "room", "ward", "icu", "covid", "spo", "hba", "h"}
_LONGEST_CODE = 14
_LEAST_ROWS = 3  # with a code in the same place, when no heading says so
_LONGEST_LINE = 1000


class _Row(NamedTuple):
    cells: List[str]
    gaps: List[str]


class _Heading(NamedTuple):
    width: int  # 0 when its columns are not apart
    front: Optional[int]  # the code column before the name
    behind: Set[int]  # code columns behind the name
    tax: bool = False  # the column in front holds tax codes, which are numbers


class _Front(NamedTuple):
    code: str
    own_cell: bool
    at: int


def is_column_heading(line: str) -> bool:
    """False for a line with figures and for a sentence, which may name a rate and an amount too."""
    if len(line) > _LONGEST_HEADING or any(c.isdigit() for c in line):
        return False
    return len(_GAP_RE.findall(line.strip())) >= 2 or not _SENTENCE_RE.search(line) or bool(_FULL_HEADING_RE.search(line))


def _heading(line: str) -> Optional[_Heading]:
    """What a row of column headings says about codes. None when the line is no such row."""
    line = line.strip()
    if not line or not is_column_heading(line):
        return None
    cells = _GAP_RE.split(line)[::2]
    codes = {i for i, cell in enumerate(cells) if _CODE_HEADING_RE.search(cell) and not _NOT_A_CODE_COLUMN_RE.search(cell)}
    if len(cells) == 1:
        # A section title such as "INVESTIGATION CHARGES" has two of these words.
        names, figures = list(_NAME_HEADING_RE.finditer(line)), _FIGURE_HEADING_RE.findall(line)
        if not names or not figures or len(names) + len(figures) < 3:
            return None
        code = _CODE_HEADING_RE.search(line) if codes else None
        return _Heading(0, 0 if code and names[-1].start() > code.end() else None, set())
    names = [i for i, cell in enumerate(cells) if i not in codes and _NAME_HEADING_RE.search(cell)]
    if not names or not any(_FIGURE_HEADING_RE.search(cell) for i, cell in enumerate(cells) if i not in names):
        return None
    before = [i for i in codes if i < names[0]]
    front = max(before) if before else None
    return _Heading(len(cells), front, {i for i in codes if i > names[0]}, front is not None and bool(_TAX_HEADING_RE.search(cells[front])))


def _row(line: str) -> Optional[_Row]:
    """A line that ends in a figure, by its columns."""
    if not line.strip() or len(line) > _LONGEST_LINE:
        return None
    parts = _GAP_RE.split(line.rstrip())
    if not parts[0]:
        parts = parts[2:]
    return _Row(parts[::2], parts[1::2]) if _FIGURE_RE.fullmatch(parts[-1].split(" ")[-1]) else None


def _names_something(text: str) -> bool:
    return not _UNIT_RE.match(text) and any(word.lower() not in _NO_NAME for word in _WORD_RE.findall(text))


def _in_front(row: _Row, serials: int) -> Optional[_Front]:
    """What stands where a code would, when a name follows it. ``serials``: how many numbers and dates may come before."""
    at = 0
    while at < min(serials, len(row.cells) - 1) and (_SERIAL_RE.fullmatch(row.cells[at]) or _DATE_RE.fullmatch(row.cells[at])):
        at += 1
    cell = row.cells[at].strip()
    # The last cell is the amount, so the name is never there.
    if at + 2 < len(row.cells) and len(cell) <= _LONGEST_CODE and _names_something(row.cells[at + 1]) and (" " not in cell or not _LONG_WORD_RE.search(cell)):
        return _Front(cell, True, at)
    token, _, rest = cell.partition(" ")
    if at == 0 and (_SERIAL_RE.fullmatch(token) or _DATE_RE.fullmatch(token)):
        token, _, rest = rest.strip().partition(" ")
    return _Front(token, False, at) if len(token) <= _LONGEST_CODE and _names_something(rest.strip()) else None


def _letters(code: str) -> str:
    return re.match(r"[A-Za-z]*", code).group().lower()


def _digits(code: str) -> int:
    return sum(c.isdigit() for c in code)


def _marks(code: str) -> str:
    return re.sub(r"[^\-/.&+]", "", code)


def _is_code(front: _Front, alike: Dict[str, Set[str]], under_heading: bool, tax: bool = False) -> bool:
    """``alike``: the different codes of the document by their first two letters. ``tax``: the column holds tax codes."""
    code, own_cell, _ = front
    if not _digits(code) or (_letters(code) in _NOT_CODES and _digits(code) < 4) or _letters(code) in {"bed", "room", "ward", "icu"}:
        return False
    if tax:
        return code.isdigit() and own_cell or bool(_TAX_CODE_RE.fullmatch(code))
    others = alike.get(code[:2].upper(), set())
    if len(others) >= _LEAST_ROWS and len(code) >= 4 and _marks(code) in {_marks(other) for other in others - {code}}:
        return True  # it begins like the other codes, and may be misread: "SRIOS4"
    if not under_heading:
        # "DOLO-650" has the form of a code too.
        return bool(_CERTAIN_CODE_RE.fullmatch(code)) and not re.fullmatch(r"[A-Z]+\W\d{3}", code)
    return (own_cell and code.isdigit()) or bool(_STRICT_CODE_RE.fullmatch(code))


def _codes_behind(row: _Row, heading: _Heading, known: Set[str]) -> List[int]:
    """The cells behind the name that hold a tax or item code. In a row that lost a cell only a code that the document has
    elsewhere counts, or one of eight digits: any other number may be the rate."""
    if len(row.cells) == heading.width:
        return [i for i in heading.behind if 0 < i < len(row.cells) - 1 and (
            _TAX_CODE_RE.fullmatch(row.cells[i]) or (_STRICT_CODE_RE.fullmatch(row.cells[i]) and row.cells[i][0].isalpha()))]
    return [i for i in range(1, len(row.cells) - 1) if row.cells[i] in known or re.fullmatch(r"\d{8}", row.cells[i])][:1]


def find_item_codes(lines: Sequence[str]) -> List[Tuple[str, str]]:
    """For every line ``(the line without a code behind the name, the code in front of the name or "")``."""
    tables: List[Optional[_Heading]] = []
    table = None
    for line in lines:
        table = _heading(line) or table
        tables.append(table)
    rows = [None if line and _heading(line) else _row(line) for line in lines]
    # Without a heading, a number and a date may stand before the code.
    fronts = [row and _in_front(row, 2 if t is None or t.front is None else t.front) for row, t in zip(rows, tables)]

    found = [front for front in fronts if front]
    alike: Dict[str, Set[str]] = {}
    for f in found:
        if _digits(f.code) >= 3 and f.code[0].isalpha() and _letters(f.code) not in _NOT_CODES:
            alike.setdefault(f.code[:2].upper(), set()).add(f.code)
    certain = sum(_is_code(front, alike, False) for front in found)
    many = certain >= _LEAST_ROWS and certain * 2 >= len(found)
    known = {row.cells[i] for row, t in zip(rows, tables) if row and t and t.behind and len(row.cells) == t.width for i in _codes_behind(row, t, set())}

    out: List[Tuple[str, str]] = []
    for line, row, front, table in zip(lines, rows, fronts, tables):
        code = ""
        if front and table and table.front is not None:
            code = front.code if _is_code(front, alike, True, table.tax) else ""
        elif front and many and _is_code(front, alike, False):
            # Under a heading that names no code column the codes must stand in a column and begin alike.
            code = front.code if table is None or (front.own_cell and len(alike.get(front.code[:2].upper(), ())) >= _LEAST_ROWS) else ""
        if row and table and table.behind:
            cells, gaps = list(row.cells), list(row.gaps)
            for i in sorted(_codes_behind(row, table, known), reverse=True):
                del cells[i], gaps[i]
            if len(cells) != len(row.cells):
                line = "".join(part for pair in zip(cells, [*gaps, ""]) for part in pair)
        out.append((line, code))
    return out


def without_code(name: str, code: str) -> str:
    """The name of a line without the code in front of it. A date before the code stays, a serial number goes with the code.
    The name is left alone when nothing would be left of it."""
    if not code:
        return name
    match = re.match(rf"(?P<date>(?:\d{{1,3}}[.)]? )?{_DATE_RE.pattern} )?(?:\d{{1,3}}[.)]? )??{re.escape(' '.join(code.split()))}[ :\-]+", name)
    rest = name[match.end():] if match else ""
    return (match.group("date") or "") + rest if match and _WORD_RE.search(rest) else name
