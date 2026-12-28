"""
DaaviSetu: what the case can propose for the information sheet, and how far the sheet is (P2, ADR-069).

A proposal is never a value. It waits for the person's yes; until then the field counts as open and the sheet cannot be
made. What the person typed or said yes to is the value.
"""

import math
from typing import Dict, List, Literal, Mapping, Optional, Sequence, get_args

from pydantic import BaseModel, Field

from daavisetu.readiness import CaseEvidence

SheetFieldName = Literal["patient_name", "policy_number", "hospital_name", "diagnosis", "treatment_plan", "estimated_cost"]
HospitalField = Literal["diagnosis", "treatment_plan", "estimated_cost"]
SHEET_FIELDS: Sequence[SheetFieldName] = get_args(SheetFieldName)
# What the hospital states on a cashless request (see readiness.BASELINE_SOURCE): the diagnosis, the treatment, the cost.
HOSPITAL_FIELDS: Sequence[HospitalField] = get_args(HospitalField)

MAX_PROPOSALS = 5
_MAX_CHARS = 300
_HIDDEN = "[REDACTED"  # what masking leaves in place of a name
# Sheet field -> the confirmed fact of the case, and the kind of detail read from a document. A patient's name is in neither.
_FACT_OF = {"policy_number": "policy_number", "hospital_name": "hospital_name", "diagnosis": "diagnosis"}
_ENTITY_OF = {"hospital_name": "hospital", "diagnosis": "diagnosis", "treatment_plan": "procedure"}


class Proposal(BaseModel):
    value: str
    source: Literal["case_fact", "document", "bill_total"] = Field(
        ..., description="case_fact: confirmed for this case before. document: read from an uploaded document. "
        "bill_total: the sum of the lines read from the bill."
    )
    document: Optional[str] = Field(None, description="Which document, when the case recorded it.")


class FieldProgress(BaseModel):
    field: SheetFieldName
    state: Literal["filled", "waiting", "missing", "left_for_hospital"]
    who_fills: Literal["you", "hospital"]
    value: Optional[str] = Field(None, description="Only a value the person typed or said yes to.")
    proposals: List[Proposal] = Field(default_factory=list)


class SheetProgress(BaseModel):
    fields: List[FieldProgress]
    filled: int
    waiting: int
    missing: int
    ready: bool = Field(..., description="Every field is filled in or left for the hospital on purpose.")


def _same(value: str) -> str:
    return " ".join(value.split()).casefold()


def _usable(value: Optional[str]) -> bool:
    return bool(value and value.strip()) and len(value) <= _MAX_CHARS and _HIDDEN not in value


def _bill_total(total: float) -> Optional[str]:
    if not math.isfinite(total) or total <= 0:
        return None
    text = f"{total:.2f}".rstrip("0").rstrip(".")
    return text if text != "0" else None


def propose(case_facts: Mapping[str, str], evidence: CaseEvidence) -> Dict[str, List[Proposal]]:
    """What the case holds for each field: facts confirmed before come first, then what the documents say.
    Different values are all listed, because only the person can say which one is right."""
    found: Dict[str, List[Proposal]] = {}

    def add(field: str, proposal: Proposal) -> None:
        listed = found.setdefault(field, [])
        if len(listed) < MAX_PROPOSALS and _same(proposal.value) not in {_same(p.value) for p in listed}:
            listed.append(proposal)

    for field, fact in _FACT_OF.items():
        value = case_facts.get(fact)
        if _usable(value):
            add(field, Proposal(value=value.strip(), source="case_fact"))
    for field, kind in _ENTITY_OF.items():
        for entity in evidence.entities.get(kind, []):
            value = entity.get("value")
            if _usable(value):
                add(field, Proposal(value=value.strip(), source="document", document=entity.get("source_file")))
    total = _bill_total(evidence.case_total)
    if total:
        add("estimated_cost", Proposal(value=total, source="bill_total"))
    return found


def sheet_progress(
    entered: Mapping[str, Optional[str]],
    proposals: Mapping[str, Sequence[Proposal]],
    left_for_hospital: Sequence[str] = (),
) -> SheetProgress:
    fields: List[FieldProgress] = []
    for name in SHEET_FIELDS:
        value = (entered.get(name) or "").strip()
        waiting = list(proposals.get(name, ()))
        if value:
            state = "filled"
        elif name in HOSPITAL_FIELDS and name in left_for_hospital:
            state = "left_for_hospital"
        else:
            state = "waiting" if waiting else "missing"
        fields.append(FieldProgress(
            field=name, state=state, who_fills="hospital" if name in HOSPITAL_FIELDS else "you",
            value=value or None, proposals=waiting,
        ))
    count = {s: sum(f.state == s for f in fields) for s in ("filled", "waiting", "missing")}
    return SheetProgress(fields=fields, ready=not count["waiting"] and not count["missing"], **count)
