"""
What was read from a policy schedule, a discharge summary or a printed prescription (ADR-077).

A value is a ``LetterFact`` as for the rejection letter: found with the exact words it came from, unclear with the readings to choose
from, or not found. Lines (sub-limits, medicines) are kept as printed. A line of a prescription that could not be read is an
``unread`` line: it is shown to the person and never left out. The person says which document it is; the reader does not guess it.
"""

from enum import Enum
from typing import Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field, model_validator

from kadi.claim_facts import FactKey
from kadi.denial_letter.models import FactState, LetterFact


class DocumentType(str, Enum):
    POLICY_SCHEDULE = "policy_schedule"
    DISCHARGE_SUMMARY = "discharge_summary"
    PRESCRIPTION = "prescription"


FieldName = Literal[
    "insurer_name", "policy_number", "period_start", "period_end", "first_inception_date", "continuous_cover_years", "sum_insured",
    "room_rent_limit", "co_payment", "waiting_initial", "waiting_specific", "waiting_pre_existing",
    "hospital_name", "admission_date", "discharge_date", "diagnosis", "procedure", "treating_doctor",
    "prescription_date", "prescriber",
]
FieldKind = Literal["text", "date", "amount", "years"]

FIELDS: Dict[DocumentType, Tuple[FieldName, ...]] = {
    DocumentType.POLICY_SCHEDULE: (
        "insurer_name", "policy_number", "period_start", "period_end", "first_inception_date", "continuous_cover_years", "sum_insured",
        "room_rent_limit", "co_payment", "waiting_initial", "waiting_specific", "waiting_pre_existing"),
    DocumentType.DISCHARGE_SUMMARY: ("hospital_name", "admission_date", "discharge_date", "diagnosis", "procedure", "treating_doctor"),
    DocumentType.PRESCRIPTION: ("prescription_date", "prescriber"),
}
KINDS: Dict[FieldName, FieldKind] = {
    "period_start": "date", "period_end": "date", "first_inception_date": "date", "admission_date": "date", "discharge_date": "date",
    "prescription_date": "date", "sum_insured": "amount", "continuous_cover_years": "years",
}
# Where a confirmed value is kept with the case. The other values have no place in the claim record yet.
FACT_KEYS: Dict[FieldName, FactKey] = {
    "insurer_name": FactKey.INSURER_NAME, "policy_number": FactKey.POLICY_NUMBER, "sum_insured": FactKey.SUM_INSURED,
    "continuous_cover_years": FactKey.POLICY_AGE_YEARS, "hospital_name": FactKey.HOSPITAL_NAME, "diagnosis": FactKey.DIAGNOSIS,
    "period_start": FactKey.POLICY_START, "period_end": FactKey.POLICY_END, "admission_date": FactKey.ADMISSION_DATE, "discharge_date": FactKey.DISCHARGE_DATE,
}


class DocumentField(BaseModel):
    name: FieldName
    kind: FieldKind = "text"
    fact: LetterFact
    page: Optional[int] = Field(None, description="Page of the file the words stand on, counted from 1. Null when there are no pages.")
    fact_key: Optional[FactKey] = Field(None, description="Where a confirmed value is kept with the case. Null: the case has no place for it.")


class PrintedLine(BaseModel):
    """One line of a list. ``text`` is the line as printed; the parts are slices of it, and null when the line does not print them."""

    kind: Literal["sub_limit", "medicine", "unread"]
    text: str
    name: Optional[str] = None
    limit: Optional[str] = Field(None, description="For a sub-limit: the limit as printed.")
    strength: Optional[str] = None
    form: Optional[str] = None
    dose: Optional[str] = Field(None, description="For a medicine: the instruction as printed. It is not explained.")
    page: Optional[int] = None

    @model_validator(mode="after")
    def _parts_fit_the_kind(self) -> "PrintedLine":
        if not self.text.strip():
            raise ValueError("a line has words")
        if self.kind == "unread" and any((self.name, self.limit, self.strength, self.form, self.dose)):
            raise ValueError("an unread line has no parts")
        if self.kind == "medicine" and not self.name:
            raise ValueError("a medicine has a name")
        return self


class DocumentReading(BaseModel):
    """Every field of the document type is there, found or not, so that nothing can go missing without a word."""

    document_type: DocumentType
    fields: List[DocumentField]
    lines: List[PrintedLine] = []
    more_lines: int = Field(0, description="Lines beyond the limit that are not listed.")

    def fact(self, name: str) -> LetterFact:
        return next(f.fact for f in self.fields if f.name == name)

    def count(self, state: FactState) -> int:
        return sum(f.fact.state is state for f in self.fields)
