"""
DaaviSetu — Universal Claim Form Data Mapping.

A single JSON Schema describing the canonical pre-authorization/claim fields DaaviSetu
collects (hospital, policy details, procedure, cost), annotated with the physical form
section each field renders into on the pre-authorisation
information sheet — the actual document `daavisetu.generator.generate_preauth_pdf`
produces today.

"Universal" means one internal schema that every output format (the information-sheet PDF
today; any other insurer form layout added later) maps from, so a client never has to
hardcode DaaviSetu's field names to know what a claim form needs. It is not a claim
that this already covers every insurer's proprietary form — ArogyaRakshak has no
verified source for those. All fields of the standard cashless form (IRDAI circular of
27 May 2019) are in `daavisetu.standard_form`.
"""

from typing import Any, Dict, List

# Physical field labels, exactly as printed on the information-sheet PDF
# (packages/daavisetu/daavisetu/generator.py). This is the single source of truth for
# those labels — the PDF generator imports them from here rather than duplicating the
# strings, so the schema and the rendered form cannot drift apart.
# The words and their order are those of the standard cashless form (daavisetu.standard_form, ADR-074).
FORM_SECTIONS: Dict[str, str] = {
    "hospital_name": "Name of Hospital:",
    "patient_name": "Name of the Patient:",
    "policy_number": "Policy number/Name of Corporate:",
    "diagnosis": "Provisional diagnosis:",
    "treatment_plan": "Proposed line of treatment:",
    "estimated_cost": "Sum Total expected cost of hospitalization",
}

# Printed in a box the person left for the hospital on purpose. Never printed for a value that is only missing.
LEFT_FOR_HOSPITAL_TEXT = "To be filled in by the hospital"

# Groups fields the way a claim is actually assembled: who is claiming, under what
# policy, where/for what clinical reason, and at what cost. `sum_insured` (#84) has no
# field on the sheet, which does not carry the policy limit — so it is
# grouped under "policy" without an `x-form-section` entry.
FORM_GROUPS: Dict[str, List[str]] = {
    "patient": ["patient_name"],
    "policy": ["policy_number", "sum_insured"],
    "hospital_and_procedure": ["hospital_name", "diagnosis", "treatment_plan"],
    "cost": ["estimated_cost"],
}


def get_claim_form_json_schema() -> Dict[str, Any]:
    """Returns DaaviSetu's `ClaimData` JSON Schema, annotated with form metadata.

    Each property gains `x-form-section` (the label it renders into, where
    one exists) and `x-form-group`. A client can build an intake form or map to a
    different document layout from this alone, without hardcoding field names.

    Imports `ClaimData` lazily to avoid a circular import: `generator.py` imports
    `FORM_SECTIONS` from this module at load time.
    """
    from daavisetu.generator import ClaimData

    schema = ClaimData.model_json_schema()
    group_of = {
        field: group for group, fields in FORM_GROUPS.items() for field in fields
    }
    for field_name, prop in schema.get("properties", {}).items():
        if field_name in FORM_SECTIONS:
            prop["x-form-section"] = FORM_SECTIONS[field_name]
        if field_name in group_of:
            prop["x-form-group"] = group_of[field_name]
    schema["x-form-groups"] = list(FORM_GROUPS.keys())
    return schema
