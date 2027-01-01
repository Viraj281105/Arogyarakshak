"""
Looking for a treatment in the list of the Maharashtra order of 4 November 2025 (plan item S4, ADR-073).

A person types a treatment in English, Hindi or Marathi and gets the closest entries as printed, to choose from. A result is a
search, not an answer: nothing here says that a treatment is covered. The everyday words are in `data/treatment_words.json`,
written by the team and not reviewed, so the result also shows how each word was read. Nothing typed is stored or logged.
"""

import difflib
import json
import math
import re
import unicodedata
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Dict, FrozenSet, List, NamedTuple, Optional, Set, Tuple

from pydantic import BaseModel, Field

from schemesetu.source_pages import as_of
from schemesetu.thresholds import MJPJAY_ORDER_2025, PageWarning

_DATA = Path(__file__).resolve().parent / "data"
MAX_ENTRIES = 8
MAX_TEXT = 200
_MAX_WORDS = 12
_LONGEST_PHRASE = 4
_MIN_SHARE = 0.25  # of the meaning of the words that were understood, when no entry has all of them
_LATER_WORD = 0.95  # the second and later words of the word list are less usual
_ONLY_THE_START = 0.9  # "transplant" for "transplantation"
_GUESSED_SPELLING = 0.8

_TOKEN = re.compile("[a-z0-9]+|[\u0900-\u0963\u0966-\u097f]+")
# Nukta, chandrabindu, and the long vowel signs that are often typed short.
_FOLDED = {ord("\u093c"): None, ord("\u0901"): "\u0902", ord("\u0940"): "\u093f", ord("\u0942"): "\u0941"}
_JOINERS = {ord("\u200c"): None, ord("\u200d"): None}
# One spelling for British, American and the order's own forms.
_SPELLINGS = ((re.compile("ae|oe"), "e"), (re.compile("isation$"), "ization"), (re.compile("our$"), "or"), (re.compile("ies$"), "y"))


class Treatment(NamedTuple):
    number: int
    speciality: str
    package: str
    procedure: str
    page: int
    government_only: bool


class TreatmentEntry(BaseModel):
    number: int = Field(..., description="Serial number in Annexure 1 of the order")
    speciality: str
    package: str = Field(..., description="Package name as printed")
    procedure: str = Field(..., description="Procedure name as printed")
    page: int = Field(..., description="Page of the PDF of the order")
    government_only: bool = Field(..., description="Annexure 2 of the order keeps this treatment for government hospitals")


class TreatmentList(BaseModel):
    """Which list was searched. The order names no day on which it starts to apply."""

    order_date: str
    document: str
    link: str
    count: int
    page_warning: Optional[PageWarning] = Field(None, description="As in Citation: the page of the order changed, is gone, or was not looked at for long")
    last_looked_on: Optional[str] = None


class ReadAs(BaseModel):
    typed: str
    searched: List[str] = Field(..., description="The words of the list that were looked for instead")


class TreatmentSearch(BaseModel):
    entries: List[TreatmentEntry] = Field(..., description="Closest entries, for the person to choose from. None of them is an answer")
    more: int = Field(..., description="How many other entries also fit")
    read_as: List[ReadAs]
    all_words: bool = Field(..., description="Every entry has all the words that were typed. False: they have only some of them")
    not_found: List[str] = Field(..., description="Typed words that no entry has")
    searched_list: TreatmentList


class _Meaning(NamedTuple):
    """One thing the person asked for, and how well each row says it (1 is best)."""

    typed: str
    searched: Tuple[str, ...]
    rows: Dict[int, float]


def _read(name: str) -> dict:
    return json.loads((_DATA / name).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_treatments() -> Tuple[Treatment, ...]:
    return tuple(Treatment(*row) for row in _read("mjpjay_treatments.json")["rows"])


def _treatment_list() -> TreatmentList:
    head = _read("mjpjay_treatments.json")
    return TreatmentList(order_date=head["date"], document=head["document"], link=head["link"], count=len(head["rows"]))


LIST = _treatment_list()


def _one_spelling(word: str) -> str:
    for pattern, usual in _SPELLINGS:
        word = pattern.sub(usual, word)
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "is", "us")) else word


def _typed_words(text: str) -> List[Tuple[str, str]]:
    """Each word as it was typed, and in the one spelling used for looking."""
    typed = _TOKEN.findall(unicodedata.normalize("NFKC", text).translate(_JOINERS).casefold())
    return [(w, _one_spelling(w.translate(_FOLDED))) for w in typed]


def _words(text: str) -> List[str]:
    return [word for _, word in _typed_words(text)]


class _Index(NamedTuple):
    rows_with: Dict[str, FrozenSet[int]]
    length: Dict[int, int]
    phrases: Dict[Tuple[str, ...], Tuple[str, ...]]
    fillers: FrozenSet[str]
    beginnings: Dict[str, Tuple[Tuple[str, ...], ...]]  # Hindi and Marathi phrases by the first two letters of their first word


@lru_cache(maxsize=1)
def _index() -> _Index:
    rows_with: Dict[str, Set[int]] = {}
    length: Dict[int, int] = {}
    for row in load_treatments():
        words = _words(f"{row.package} {row.procedure}")
        length[row.number] = len(words)
        for word in words:
            rows_with.setdefault(word, set()).add(row.number)
    everyday = _read("treatment_words.json")
    fillers = frozenset(w for filler in everyday["fillers"] for w in _words(filler))
    # The small words inside a phrase are left out here as they are in what the person types.
    phrases = {tuple(w for w in _words(key) if w not in fillers): tuple(value) for key, value in everyday["words"].items()}
    beginnings: Dict[str, List[Tuple[str, ...]]] = {}
    for phrase in phrases:
        if not phrase[0].isascii():
            beginnings.setdefault(phrase[0][:2], []).append(phrase)
    return _Index(
        {word: frozenset(rows) for word, rows in rows_with.items()}, length, phrases,
        fillers,
        {start: tuple(sorted(found, key=lambda p: (len(p), len("".join(p))), reverse=True)) for start, found in beginnings.items()},
    )


def _is_filler(word: str) -> bool:
    fillers = _index().fillers
    return word in fillers or (not word.isascii() and any(len(f) > 3 and word.startswith(f) for f in fillers))


def _phrase_at(words: List[str], start: int) -> Tuple[str, ...]:
    """The longest everyday phrase that begins here. Hindi and Marathi words may carry an ending."""
    index = _index()
    for size in range(min(_LONGEST_PHRASE, len(words) - start), 0, -1):
        exact = tuple(words[start:start + size])
        if exact in index.phrases:
            return exact
    for phrase in index.beginnings.get(words[start][:2], ()):
        here = words[start:start + len(phrase)]
        if len(here) == len(phrase) and all(w.startswith(p) for w, p in zip(here, phrase)):
            return phrase
    return ()


def _rows_with_all(phrase: str) -> FrozenSet[int]:
    return frozenset.intersection(*(_index().rows_with.get(w, frozenset()) for w in _words(phrase)))


def _everyday(typed: str, phrase: Tuple[str, ...]) -> _Meaning:
    searched = _index().phrases[phrase]
    rows: Dict[int, float] = {}
    for place, words in enumerate(searched):
        for number in _rows_with_all(words):
            rows.setdefault(number, 1.0 if place == 0 else _LATER_WORD)
    return _Meaning(typed, searched, rows)


def _plain(typed: str, word: str) -> _Meaning:
    """A word of the list itself, the beginning of one, or a near spelling of one."""
    rows_with = _index().rows_with
    if word in rows_with:
        return _Meaning(typed, (typed,), dict.fromkeys(rows_with[word], 1.0))
    if not word.isascii() or len(word) < 5:
        return _Meaning(typed, (), {})
    longer = [w for w in rows_with if w.startswith(word)]
    near = longer or difflib.get_close_matches(word[:30], rows_with, n=2, cutoff=0.84)
    quality = _ONLY_THE_START if longer else _GUESSED_SPELLING
    return _Meaning(typed, tuple(near[:3]), {number: quality for w in near for number in rows_with[w]})


def _meanings(text: str) -> List[_Meaning]:
    pairs = [(typed, word) for typed, word in _typed_words(text[:MAX_TEXT]) if len(word) < 40 and not word.isdigit()][:_MAX_WORDS]
    # The small words between are left out, so "घुटने का प्रत्यारोपण" is one phrase. A phrase may begin with one ("मुंह").
    kept = [(typed, word) for typed, word in pairs if not _is_filler(word) or _phrase_at([word], 0)]
    words = [word for _, word in kept]
    found: Dict[str, _Meaning] = {}
    start = 0
    while start < len(kept):
        phrase = _phrase_at(words, start)
        end = start + (len(phrase) or 1)
        typed = " ".join(t for t, _ in kept[start:end])
        if typed not in found:
            found[typed] = _everyday(typed, phrase) if phrase else _plain(typed, words[start])
        start = end
    return list(found.values())


def search_treatments(text: str, today: Optional[date] = None) -> TreatmentSearch:
    """The closest entries as printed. Never raises, and never says that anything is covered."""
    meanings = _meanings(text)
    understood = [m for m in meanings if m.rows]
    total = len(load_treatments())
    with_all = frozenset.intersection(*(frozenset(m.rows) for m in understood)) if understood else frozenset()
    weights = [math.log(1 + total / len(m.rows)) for m in understood]
    shares: Dict[int, float] = {}
    for meaning, weight in zip(understood, weights):
        for number, quality in meaning.rows.items():
            shares[number] = shares.get(number, 0.0) + quality * weight / sum(weights)
    fitting = [n for n, share in shares.items() if (n in with_all if with_all else share >= _MIN_SHARE)]
    # A short name that says what was asked comes before a long one that mentions it.
    fitting.sort(key=lambda n: (-round(shares[n], 2), _index().length[n], n))
    rows = load_treatments()
    return TreatmentSearch(
        entries=[TreatmentEntry(**rows[number - 1]._asdict()) for number in fitting[:MAX_ENTRIES]],
        more=max(0, len(fitting) - MAX_ENTRIES),
        read_as=[ReadAs(typed=m.typed, searched=list(m.searched)) for m in understood if m.searched != (m.typed,)],
        all_words=bool(with_all) and len(understood) == len(meanings),
        not_found=[m.typed for m in meanings if not m.rows],
        searched_list=LIST.model_copy(update=as_of(MJPJAY_ORDER_2025, today or date.today()).model_dump(include={"page_warning", "last_looked_on"})),
    )
