"""
SchemeSetu — Eligibility Reasoning Agent (#21).

Produces an explainable, step-by-step reasoning trace for a PMJAY/MJPJAY eligibility
determination, walking a structured criteria index instead of returning an opaque verdict.

Architectural note: this is NOT retrieval-augmented generation over a vector index.
ArogyaRakshak has no vector search — no embeddings are computed and no similarity
search runs anywhere in this codebase (see `docs/architecture/components.md`, marked "planned — not implemented").
The "index" here is a small, explicit Python structure covering the same PMJAY/MJPJAY
criteria `schemesetu.agent.check_eligibility` already applies — a lookup table, not a
learned representation — so this agent can be explainable without pretending a
retrieval system exists where none does.
"""

from typing import List, Optional
from pydantic import BaseModel, Field

from schemesetu.agent import EligibilityRequest, SchemeResult, ThreeWay, check_eligibility
from schemesetu.places import place_of
from schemesetu.thresholds import MJPJAY, PMJAY, format_inr


class ReasoningStep(BaseModel):
    criterion: str
    scheme: str
    threshold_or_rule: str
    applicant_value: str
    determinative: bool = Field(..., description="Whether this criterion can decide the verdict.")
    satisfied: Optional[bool] = Field(
        ...,
        description="None when the criterion is non-determinative or its input is not collected.",
    )


class EligibilityReasoning(BaseModel):
    scheme_results: List[SchemeResult]
    reasoning_trace: List[ReasoningStep]
    criteria_considered: List[str] = Field(
        ..., description="Determinative criteria this trace actually checked."
    )
    non_determinative_factors: List[str] = Field(
        ..., description="Inputs shown in the trace that cannot change a verdict."
    )
    criteria_not_considered: List[str] = Field(
        ...,
        description="Same disclosure as SchemeResult — factors this reasoning agent "
        "does not check, so the trace above is not mistaken for exhaustive.",
    )


def _is_maharashtra(req: EligibilityRequest) -> Optional[bool]:
    place = place_of(req.location_state)
    return None if place is None else place == "MAHARASHTRA"


def _income(req: EligibilityRequest) -> str:
    return f"Rs {format_inr(req.income)}"


def _answer(value: Optional[bool]) -> str:
    return "not answered" if value is None else ("Yes" if value else "No")


_KNOWN = {"yes": True, "no": False}


def _three_way(value: Optional[ThreeWay], not_asked: str) -> str:
    return {"yes": "Yes", "no": "No", "not_sure": "Not sure"}.get(value or "", not_asked)


_NO_INCOME_CEILING = "No income ceiling in the cited official criteria; recorded, not used to decide"

# The structured criteria index this agent reasons over — the same rules
# schemesetu.agent.check_eligibility applies, made explicit and inspectable here
# instead of staying buried inside branching logic. `check` returns None when the
# criterion cannot be evaluated from the intake.
_CRITERIA_INDEX: List[dict] = [
    {
        "scheme": PMJAY.scheme_name,
        "criterion": "beneficiary_identification",
        "rule": PMJAY.official_basis,
        "determinative": True,
        "value": lambda req: _three_way(req.on_pmjay_list, "not collected"),
        "check": lambda req: _KNOWN.get(req.on_pmjay_list),
        "applies": lambda req: True,
    },
    {
        "scheme": PMJAY.scheme_name,
        "criterion": "family_member_aged_70_or_above",
        "rule": "A family member aged 70 or above is eligible irrespective of income",
        "determinative": True,
        "value": lambda req: _answer(req.has_member_aged_70_or_above),
        "check": lambda req: req.has_member_aged_70_or_above,
        "applies": lambda req: True,
    },
    {
        "scheme": PMJAY.scheme_name,
        "criterion": "asha_anganwadi_family",
        "rule": "ASHA, Anganwadi Worker and Anganwadi Helper families are covered",
        "determinative": True,
        "value": lambda req: _answer(req.is_asha_or_anganwadi_family),
        "check": lambda req: req.is_asha_or_anganwadi_family,
        "applies": lambda req: True,
    },
    {
        "scheme": PMJAY.scheme_name,
        "criterion": "antyodaya_ration_card",
        "rule": "In Maharashtra, families of the Antyodaya food scheme are covered (order of 28 July 2023, page 3)",
        "determinative": True,
        "value": lambda req: _three_way(req.antyodaya_ration_card, "not asked"),
        "check": lambda req: _KNOWN.get(req.antyodaya_ration_card),
        "applies": lambda req: req.antyodaya_ration_card is not None and _is_maharashtra(req) is not False,
    },
    {
        "scheme": PMJAY.scheme_name,
        "criterion": "annual_income",
        "rule": _NO_INCOME_CEILING,
        "determinative": False,
        "value": _income,
        "check": lambda req: None,
        "applies": lambda req: True,
    },
    {
        "scheme": MJPJAY.scheme_name,
        "criterion": "state_of_residence",
        "rule": f"Resident of Maharashtra. {MJPJAY.official_basis}",
        "determinative": True,
        "value": lambda req: req.location_state,
        "check": _is_maharashtra,
        "applies": lambda req: True,
    },
    {
        "scheme": MJPJAY.scheme_name,
        "criterion": "maharashtra_ration_card",
        "rule": "Every family in the state with a ration card of any colour; without one, a domicile certificate or a certificate from the tahsildar",
        "determinative": True,
        "value": lambda req: _three_way(req.maharashtra_ration_card, "not asked"),
        "check": lambda req: _KNOWN.get(req.maharashtra_ration_card),
        "applies": lambda req: True,
    },
    {
        "scheme": MJPJAY.scheme_name,
        "criterion": "maharashtra_special_group",
        "rule": "People in some institutions, journalists and registered construction workers, wherever they live (order of 28 July 2023, page 3)",
        "determinative": True,
        "value": lambda req: _three_way(req.maharashtra_special_group, "not asked"),
        "check": lambda req: _KNOWN.get(req.maharashtra_special_group),
        "applies": lambda req: req.maharashtra_special_group is not None,
    },
    {
        "scheme": MJPJAY.scheme_name,
        "criterion": "annual_income",
        "rule": _NO_INCOME_CEILING,
        "determinative": False,
        "value": _income,
        "check": lambda req: None,
        "applies": lambda req: True,
    },
]


def reason_about_eligibility(request: EligibilityRequest) -> EligibilityReasoning:
    """Runs the same eligibility rules as `check_eligibility`, and additionally
    returns a step-by-step trace of which criteria were checked, against what
    rule, and whether the applicant satisfied each one."""
    scheme_results = check_eligibility(request)

    trace: List[ReasoningStep] = [
        ReasoningStep(
            criterion=entry["criterion"],
            scheme=entry["scheme"],
            threshold_or_rule=entry["rule"],
            applicant_value=entry["value"](request),
            determinative=entry["determinative"],
            satisfied=entry["check"](request),
        )
        for entry in _CRITERIA_INDEX
        if entry["applies"](request)
    ]

    return EligibilityReasoning(
        scheme_results=scheme_results,
        reasoning_trace=trace,
        criteria_considered=list(
            dict.fromkeys(s.criterion for s in trace if s.determinative and s.satisfied is not None)
        ),
        non_determinative_factors=list(dict.fromkeys(s.criterion for s in trace if not s.determinative)),
        criteria_not_considered=list(
            dict.fromkeys(c for r in scheme_results for c in r.criteria_not_evaluated)
        ),
    )
