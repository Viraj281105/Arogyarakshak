"""
BillNyay: finding a bill line in the full CGHS Tier I list (1,998 rows, scripts/import_cghs_rates.py).

Used after the hand-picked table (billnyay.matching). One rule keeps it safe: a rate is set without asking only when every
meaningful word of the line is accounted for by exactly one row. Everything else is offered to the person as a choice, or
not matched. A word that is not understood ("tube", "copy", "surgeon fee") therefore stops the automatic rate.

The wording table (data/cghs_aliases.json) is engineering-written and not clinically reviewed.
"""

import json
import math
import os
import re
from collections import defaultdict
from functools import lru_cache
from typing import Any, Dict, FrozenSet, List, NamedTuple, Optional, Tuple

_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
LIST_PATH = os.path.join(_DATA, "cghs_full_tier1.json")
ALIASES_PATH = os.path.join(_DATA, "cghs_aliases.json")
MAX_OFFERED = 8
_RARE_ENOUGH = 3.0  # a single word must be this rare in the list before rows are offered for it
_MIN_COVERED = 0.5  # share of the line's meaning a row must cover to be offered

_TOKEN = re.compile(r"[a-z0-9]+")
_OTHER_SCRIPT = re.compile("[\u0900-\u097f]")
_COUNT = re.compile(
    r"\b(?:qty|quantity|nos?)\.?\s*[:=-]?\s*\d+\b|\b[x\u00d7]\s*\d+\b|\b\d+\s*(?:units?|days?|visits?|sessions?|sittings?|hours?|hrs?|bottles?|nos?|films?)\b"
)
_NEGLIGIBLE = frozenset("charge fee test investigation for of and the a an serum level estimation assay analysis view study done in session sitting surgery procedure".split())
_TEST_WORDS = re.compile(r"\b(?:serum|sr|s|level|levels|test|tests|assay|estimation|titre|plasma|investigation)\b", re.I)
# On a bill these are more often the medicine than the blood test, unless the line says it is a test.
_ALSO_MEDICINES = frozenset(
    "insulin lithium cortisol albumin progesterone testosterone calcium potassium sodium magnesium iron bicarbonate folic acid folate vitamin vit b12 d d3 "
    "phenytoin dilantin carbamazepine valproic phenobarbitone cyclosporine tacrolimus erythropoietin calcitonin hormone growth immunoglobulin g fibrinogen".split()
)
# Things that are sold or used, not services. The list has no rate for them.
_NOT_A_SERVICE = frozenset(
    "copy report drop injection inj tablet tab capsule cap syrup vial ampoule amp infusion solution cream ointment agent medium media dye kit strip bag mask "
    "electrode brace belt implant battery balloon tube set syringe needle glove gown lens cannula brush pad".split()
)
# Words about the stay or the staff. A row that shares only these with a line says nothing about it.
_GENERAL = frozenset(
    "blood urine room rent bed ward doctor surgeon assistant nursing staff operation theatre ot anaesthesia anaesthetist consumable material medicine drug pharmacy "
    "hospital patient admission registration procedure surgery package cost with without contrast both per one two single day session hour unit scan".split()
)
_CONTRAST = re.compile(r"contrast", re.I)
_ACRONYM = re.compile(r"[A-Z][A-Za-z0-9-]{1,8}")
_UNITS = (
    ("per_session", r"per session|per sitting"), ("per_day", r"per day"), ("per_hour", r"per hour"), ("per_unit", r"per unit"),
    ("per_eye", r"per eye"), ("per_tooth", r"per (?:missing/ ?extracted )?tooth"), ("per_quadrant", r"per quadrant"), ("per_arch", r"per arch"),
    ("per_site", r"per site"), ("per_fraction", r"per fraction"),
)
# Groups whose rows are all billed one way even where the name does not say so.
_GROUP_UNITS = {"CN": "per_visit", "PT": "per_session", "BC": "per_unit"}
_CODE_UNITS = {"CC001": "per_day", "NU120": "per_session", "NU122": "per_session", "NU123": "per_session", "NU124": "per_session", "NU125": "per_session"}


class Row(NamedTuple):
    code: str
    name: str
    non_nabh: int
    nabh: int
    super_speciality: int
    speciality: str
    page: int


class Match(NamedTuple):
    code: Optional[str]
    candidates: Tuple[Row, ...] = ()


@lru_cache(maxsize=1)
def load_rows() -> Tuple[Row, ...]:
    with open(LIST_PATH, encoding="utf-8") as f:
        return tuple(Row(*row) for row in json.load(f)["rows"])


@lru_cache(maxsize=1)
def _wording() -> Dict[str, Any]:
    with open(ALIASES_PATH, encoding="utf-8") as f:
        return json.load(f)


def _words(text: str) -> List[str]:
    """The words of a line in one spelling: 'Lap. Hemorrhoidectomies' and 'laparoscopic haemorrhoidectomy' come out alike."""
    text = _COUNT.sub(" ", text.lower().replace("%", " "))
    text = re.sub(r"\b([a-z])\.(?=[a-z]\b)", r"\1", text)  # c.b.c -> cbc
    out: List[str] = []
    for index, token in enumerate(_TOKEN.findall(text)):
        if len(token) > 3 and token.endswith("s") and not token.endswith(("ss", "is", "us")):
            token = token[:-1]
        token = re.sub(r"isation$", "ization", token)
        token = re.sub(r"^hem(?=[ao])", "haem", token)
        if token in ("s", "sr") and index == 0:
            token = "serum"
        out += _wording()["words"].get(token, token).split()
    return out


def _meaning(text: str) -> Tuple[str, ...]:
    """The words that matter, in no order but with repeats: "plain + contrast" is not the same scan as "plain"."""
    return tuple(sorted(w for w in _words(text) if w not in _NEGLIGIBLE))


def _bare(name: str) -> str:
    return " ".join(re.sub(r"\([^)]*\)", " ", name).split())


def _fragments(name: str) -> List[str]:
    """Pieces of an official name: an abbreviation in brackets, each side of a slash. They are only ever offered. Read one by
    one on 2026-12-22, some mean something else on a bill: "PMMA IOL" is a lens, "POP" is a plaster, "TB" is not a PCR."""
    if _CONTRAST.search(name):
        return []  # "MRI Neck" alone would lose the part that sets the price
    bare = _bare(name)
    names = [a for a in re.findall(r"\(([^)]*)\)", name) if _ACRONYM.fullmatch(a)]
    names += [part for part in re.split(r"\s/\s?|\s?/\s", bare) if len(_meaning(part)) > 1]
    return names


@lru_cache(maxsize=1)
def _index() -> Tuple[Dict[Tuple[str, ...], Tuple[str, ...]], Dict[Tuple[str, ...], List[str]], Dict[str, FrozenSet[str]], Dict[str, float]]:
    exact: Dict[Tuple[str, ...], List[str]] = defaultdict(list)
    pieces: Dict[Tuple[str, ...], List[str]] = defaultdict(list)
    for row in load_rows():
        for table, names in ((exact, (row.name, _bare(row.name))), (pieces, _fragments(row.name))):
            for name in names:
                meaning = _meaning(name)
                if meaning and row.code not in table[meaning]:
                    table[meaning].append(row.code)
    # A phrase in the wording table is a decision about that phrase, so it replaces what the names alone gave.
    for phrase, codes in _wording()["aliases"].items():
        exact[_meaning(phrase)] = list(codes)
    content = {row.code: frozenset(_meaning(row.name)) for row in load_rows()}
    seen: Dict[str, int] = defaultdict(int)
    for words in content.values():
        for word in words:
            seen[word] += 1
    rarity = {word: math.log(len(content) / n) for word, n in seen.items()}
    return {k: tuple(v) for k, v in exact.items()}, dict(pieces), content, rarity


def find(line: str) -> Match:
    """The one row this line names, or rows to offer, or neither."""
    if not line or _OTHER_SCRIPT.search(line):
        return Match(None)  # Hindi or Marathi words may change what was billed, and this cannot read them
    meaning = _meaning(line)
    if not meaning or not any(re.search("[a-z]", w) for w in meaning):
        return Match(None)
    exact, pieces, content, rarity = _index()
    rows = {row.code: row for row in load_rows()}
    codes = exact.get(meaning, ())
    medicine = set(meaning) <= _ALSO_MEDICINES and not _TEST_WORDS.search(line)
    if len(codes) == 1 and not medicine:
        return Match(codes[0])
    if codes:
        return Match(None, tuple(rows[c] for c in codes[:MAX_OFFERED]))

    if _NOT_A_SERVICE.intersection(meaning):
        return Match(None)
    if 0 < len(pieces.get(meaning, ())) <= MAX_OFFERED:
        return Match(None, tuple(rows[c] for c in pieces[meaning]))
    unknown = max(rarity.values())
    said = frozenset(meaning)
    whole = sum(rarity.get(w, unknown) for w in said)
    scored = []
    for code, words in content.items():
        shared = said & words
        if not shared - _GENERAL:
            continue
        covered = sum(rarity[w] for w in shared) / whole
        if covered >= _MIN_COVERED:
            scored.append((-covered, -len(shared) / len(words), code))
    # One common word ("room", "scan") is not enough to suggest anything.
    if not scored or (len(said) == 1 and rarity.get(meaning[0], 0) < _RARE_ENOUGH):
        return Match(None)
    scored.sort()
    # "MRI" alone fits sixty rows equally well. Eight of them would look like an answer.
    if sum(s[0] == scored[0][0] for s in scored) > MAX_OFFERED:
        return Match(None)
    return Match(None, tuple(rows[code] for _, _, code in scored[:MAX_OFFERED]))


def _unit(row: Row) -> str:
    if row.code in _CODE_UNITS:
        return _CODE_UNITS[row.code]
    for unit, words in _UNITS:
        if re.search(words, row.name, re.I):
            return unit
    return _GROUP_UNITS.get(row.code[:2], "per_service")


def entry_for(code: str) -> Optional[Dict[str, Any]]:
    """The row in the shape of the hand-picked table, so the audit and its explanation treat both alike."""
    row = next((r for r in load_rows() if r.code == code), None)
    if row is None:
        return None
    entry: Dict[str, Any] = {
        "name": row.name, "benchmark_rate": float(row.nabh), "category": row.speciality, "bundled": False,
        "billing_unit": _unit(row), "code": row.code, "source": {"code": row.code, "page": row.page},
    }
    left_out = re.search(r"\(?\s*(exclu(?:ding|sive)[^()]*(?:\([^)]*\)[^()]*)?)", row.name, re.I)
    if left_out:
        entry["excludes_note"] = f"The CGHS name says: {left_out.group(1).strip()}"
    return entry
