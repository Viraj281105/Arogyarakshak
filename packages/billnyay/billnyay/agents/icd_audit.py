"""
BillNyay — ICD-10 / Procedure Consistency Auditor (#64).

Flags hospital bills where the billed procedure looks clinically inconsistent with the
diagnosis's ICD-10 code — a common indicator of miscoding or upcoding worth a human
second look, not a fraud determination.

The ICD-10-to-expected-procedure table below is a small, curated subset covering common
inpatient scenarios, not the full ~70,000-code ICD-10-CM set. Absence of a code from
this table is reported honestly as "not checked", never as "consistent" or "fine" —
the same pattern DawaCheck's NPPA reference table and BillNyay's CGHS rate table use
for the same reason: a curated subset cannot license the same certainty
a complete reference would.
"""

import re
from typing import List, Optional

from pydantic import BaseModel, Field

# ICD-10 code prefix (letter + 2 digits, e.g. "K35") -> keywords a clinically
# consistent procedure should contain (case-insensitive substring match).
_ICD10_PROCEDURE_INDEX = {
    "K35": {
        "diagnosis_label": "Acute appendicitis",
        "expected_procedure_keywords": ["appendectomy"],
    },
    "K80": {
        "diagnosis_label": "Cholelithiasis (gallstones)",
        "expected_procedure_keywords": ["cholecystectomy"],
    },
    "I21": {
        "diagnosis_label": "Acute myocardial infarction",
        "expected_procedure_keywords": ["angioplasty", "bypass", "pci", "stent", "cabg"],
    },
    "S72": {
        "diagnosis_label": "Fracture of femur",
        "expected_procedure_keywords": ["fixation", "replacement", "arthroplasty", "orif"],
    },
    "N18": {
        "diagnosis_label": "Chronic kidney disease",
        "expected_procedure_keywords": ["dialysis", "transplant"],
    },
    "O82": {
        "diagnosis_label": "Delivery by caesarean section",
        "expected_procedure_keywords": ["caesarean", "cesarean", "c-section", "c section"],
    },
}

# Other names of the same operations on Indian bills. Only names, never a different operation: which operations fit a
# diagnosis is for a clinician to say (docs/validation/clinician-review).
_FULL_NAMES = (
    (re.compile(r"appendicectomy"), "appendectomy"),
    (re.compile(r"\b(?:lap|laparoscopic|open)[\s.]*chole\b"), "cholecystectomy"),
    (re.compile(r"\bl\.?s\.?c\.?s\b"), "caesarean section"),
    (re.compile(r"\bptca\b"), "coronary angioplasty"),
)


def names_operation(procedure: str, keywords: List[str]) -> bool:
    """True when a bill line names one of the operations in ``keywords``, by its full or its usual short name."""
    text = (procedure or "").lower()
    text = " ".join([text, *(name for pattern, name in _FULL_NAMES if pattern.search(text))])
    return any(k in text for k in keywords)


_ICD10_CODE_RE = re.compile(r"\b([A-TV-Z][0-9]{2})(?:\.[0-9A-Z]{1,4})?\b")

# Identity of the table above, cited by anything that relies on it (e.g. the clinical
# plausibility assessment). It is a project-curated subset, and says so.
ICD_REFERENCE_SOURCE = {
    "name": "ArogyaRakshak curated ICD-10 to expected-procedure keyword subset",
    "type": "PROJECT_CURATED_REFERENCE",
    "version": f"billnyay icd_audit ({len(_ICD10_PROCEDURE_INDEX)} codes)",
    "note": (
        "A small table maintained by this project, not a published clinical guideline and "
        "not the full ICD-10-CM code set. A code missing from it is 'not checked', never 'fine'."
    ),
}


def get_reference_entry(code: str) -> Optional[dict]:
    """The curated entry for an ICD-10 3-character code, or None if not covered."""
    entry = _ICD10_PROCEDURE_INDEX.get((code or "").upper())
    return dict(entry) if entry else None


def extract_icd10_code(diagnosis_text: str) -> Optional[str]:
    return _extract_icd10_code(diagnosis_text)


class ICDProcedureAuditItem(BaseModel):
    icd10_code: Optional[str] = None
    diagnosis_text: str
    procedures_billed: List[str]
    status: str = Field(
        ...,
        description=(
            '"consistent" (a billed procedure matches the code\'s expected keywords and none '
            "is one the table expects only for a different diagnosis), "
            '"mixed" (a billed procedure matches, but another is one the table expects for a '
            "different diagnosis that is not documented here — see conflicting_procedures; "
            "worth a human review), "
            '"mismatched" (a code was found and referenced, and at least one procedure '
            "was billed, but none matches — worth a human review), "
            '"no_procedure_billed" (a code was found and referenced, but no procedure '
            'was billed at all — nothing to check consistency against), '
            '"code_not_found" (no ICD-10 code could be parsed from the diagnosis text), '
            'or "code_not_in_reference" (a code was found but this curated table does '
            "not cover it — NOT evidence of a mismatch)."
        ),
    )
    reference_entry_count: int
    conflicting_procedures: List[str] = Field(
        default_factory=list,
        description=(
            "Billed procedures the curated table expects for a different diagnosis, not for "
            "this code. Non-empty only when status is \"mixed\"."
        ),
    )


def _conflicting_procedures(code: str, procedures_billed: List[str]) -> List[str]:
    """Procedures that match another reference entry's keywords but not this code's."""
    own = _ICD10_PROCEDURE_INDEX[code]["expected_procedure_keywords"]
    others = [
        keyword
        for other_code, entry in _ICD10_PROCEDURE_INDEX.items()
        if other_code != code
        for keyword in entry["expected_procedure_keywords"]
    ]
    return [
        p for p in procedures_billed
        if not names_operation(p, own) and names_operation(p, others)
    ]


def _extract_icd10_code(diagnosis_text: str) -> Optional[str]:
    match = _ICD10_CODE_RE.search(diagnosis_text or "")
    return match.group(1).upper() if match else None


def reference_codes() -> List[str]:
    """Every ICD-10 code prefix the curated table covers."""
    return list(_ICD10_PROCEDURE_INDEX)


def audit_icd_procedure_consistency(
    diagnosis_text: str, procedures_billed: List[str]
) -> ICDProcedureAuditItem:
    """Checks whether any billed procedure is clinically consistent with the ICD-10
    code parsed from `diagnosis_text`, against the curated reference table above."""
    code = _extract_icd10_code(diagnosis_text)
    entry_count = len(_ICD10_PROCEDURE_INDEX)

    if code is None:
        return ICDProcedureAuditItem(
            icd10_code=None,
            diagnosis_text=diagnosis_text,
            procedures_billed=procedures_billed,
            status="code_not_found",
            reference_entry_count=entry_count,
        )

    reference = _ICD10_PROCEDURE_INDEX.get(code)
    if reference is None:
        return ICDProcedureAuditItem(
            icd10_code=code,
            diagnosis_text=diagnosis_text,
            procedures_billed=procedures_billed,
            status="code_not_in_reference",
            reference_entry_count=entry_count,
        )

    if not procedures_billed:
        return ICDProcedureAuditItem(
            icd10_code=code,
            diagnosis_text=diagnosis_text,
            procedures_billed=procedures_billed,
            status="no_procedure_billed",
            reference_entry_count=entry_count,
        )

    keywords = reference["expected_procedure_keywords"]
    any_match = any(names_operation(p, keywords) for p in procedures_billed)
    # One matching procedure must not vouch for the rest of the bill (audit 2026-12-11,
    # CHIEF-01): a procedure the table expects for a different, undocumented diagnosis
    # makes the result "mixed", never "consistent".
    conflicting = _conflicting_procedures(code, procedures_billed) if any_match else []
    if not any_match:
        status = "mismatched"
    elif conflicting:
        status = "mixed"
    else:
        status = "consistent"

    return ICDProcedureAuditItem(
        icd10_code=code,
        diagnosis_text=diagnosis_text,
        procedures_billed=procedures_billed,
        status=status,
        reference_entry_count=entry_count,
        conflicting_procedures=conflicting,
    )
