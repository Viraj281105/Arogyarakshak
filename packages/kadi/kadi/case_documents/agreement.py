"""
Where a paper and the case do not say the same (ADR-077).

It names the two values and stops there. A difference has many honest reasons: another policy year, a second stay, a hospital that writes
its name in two ways. The case does not hold the patient's name (ADR-041), so the person has to compare that name.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from kadi.case_documents.models import DocumentReading, FieldName
from kadi.claim_facts import FactKey

DisagreementKind = Literal[
    "differs_from_case", "ends_before_it_starts", "stay_outside_policy_period", "letter_before_policy_period", "letter_before_admission", "outside_the_stay"]


class Disagreement(BaseModel):
    kind: DisagreementKind
    field: FieldName
    document_value: str
    other_value: str = Field(..., description="What the case holds, or for ends_before_it_starts the other date of the paper.")


@dataclass(frozen=True)
class CaseRecord:
    """The confirmed facts of the case."""

    facts: Dict[str, str] = field(default_factory=dict, repr=False)

    def get(self, key: FactKey) -> Optional[str]:
        return self.facts.get(key.value)


_EMPTY_WORDS = frozenset(
    "the of and ltd limited pvt private co company corporation fictional m s dr hospital hospitals insurance general health assurance "
    "लिमिटेड लि कंपनी कम्पनी अस्पताल रुग्णालय हॉस्पिटल बीमा विमा".split())


def _words(name: str) -> List[str]:
    return re.findall(r"[^\W\d_](?:[^\W\d_]|[\u0900-\u097F])*|[0-9]+", name.casefold())


def _devanagari(name: str) -> bool:
    return bool(re.search(r"[\u0900-\u097F]", name))


def same_name(one: str, other: str) -> Optional[bool]:
    """Whether two names can be the same place or company. None when they are in two scripts and cannot be compared."""
    if _devanagari(one) != _devanagari(other):
        return None
    a, b = set(_words(one)), set(_words(other))
    if a == b:
        return True
    a, b = a - _EMPTY_WORDS, b - _EMPTY_WORDS
    return bool(a and b) and (a <= b or b <= a)


def _same_number(one: str, other: str) -> bool:
    return re.sub(r"[\W_]", "", one).casefold() == re.sub(r"[\W_]", "", other).casefold()


def _agrees(name: str, document: str, case: str) -> Optional[bool]:
    if name in ("insurer_name", "hospital_name"):
        return same_name(document, case)
    if name in ("sum_insured", "continuous_cover_years"):
        return float(document) == float(case)
    if name == "policy_number":
        return _same_number(document, case)
    return " ".join(document.split()).casefold() == " ".join(case.split()).casefold()


def _date(reading: DocumentReading, name: str) -> Optional[str]:
    return next((f.fact.value for f in reading.fields if f.name == name), None)


def disagreements(reading: DocumentReading, case: Optional[CaseRecord] = None) -> List[Disagreement]:
    """The paper against itself and, when there is one, against the case. Only values that were read for certain are compared."""
    out: List[Disagreement] = []

    def add(kind: DisagreementKind, name: str, document: str, other: str) -> None:
        out.append(Disagreement(kind=kind, field=name, document_value=document, other_value=other))

    came, left = _date(reading, "admission_date"), _date(reading, "discharge_date")
    start, end = _date(reading, "period_start"), _date(reading, "period_end")
    if came and left and left < came:
        add("ends_before_it_starts", "discharge_date", left, came)
    if case is None:
        return out
    for item in reading.fields:
        held = case.get(item.fact_key) if item.fact_key else None
        if held and item.fact.value and _agrees(item.name, item.fact.value, held) is False:
            add("differs_from_case", item.name, item.fact.value, held)
    # Two dates of one stay or policy come from one paper: this one, or the one confirmed before.
    stay_from, stay_to = case.get(FactKey.ADMISSION_DATE), case.get(FactKey.DISCHARGE_DATE)
    cover_from, cover_to = case.get(FactKey.POLICY_START), case.get(FactKey.POLICY_END)
    letter, written = case.get(FactKey.LETTER_DATE), _date(reading, "prescription_date")
    if stay_from and start and end and not start <= stay_from <= end:
        add("stay_outside_policy_period", "period_start", f"{start} / {end}", stay_from)
    if came and cover_from and cover_to and not cover_from <= came <= cover_to:
        add("stay_outside_policy_period", "admission_date", came, f"{cover_from} / {cover_to}")
    if letter and start and letter < start:
        add("letter_before_policy_period", "period_start", start, letter)
    if letter and came and letter < came:
        add("letter_before_admission", "admission_date", came, letter)
    if written and stay_from and stay_to and not stay_from <= written <= stay_to:
        add("outside_the_stay", "prescription_date", written, f"{stay_from} / {stay_to}")
    return out
