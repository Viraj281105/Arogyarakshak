"""
SchemeSetu — Scheme-to-Scheme Transition Adviser (#71).

Generates a transition checklist when a patient's estimated eligibility changes between
PMJAY (national) and MJPJAY (Maharashtra state) — e.g. relocating into/out of
Maharashtra. A move across the state's border is reported even when the answers are not enough
to decide either side of it: "no change" would be wrong (ADR-073). Income changes alone never produce a transition: neither scheme defines an
income ceiling in the cited official criteria. Built entirely on the same eligibility
rules `schemesetu.agent.check_eligibility` already evaluates; it adds no new
eligibility criteria of its own; the checklist items are standard scheme-transfer
housekeeping steps (address/ration-card update, network-hospital check), not
scheme-specific legal advice.
"""

from typing import Dict, List
from pydantic import BaseModel

from schemesetu.agent import EligibilityRequest, check_eligibility
from schemesetu.places import place_of
from schemesetu.thresholds import MJPJAY, PMJAY

_PMJAY = PMJAY.scheme_name
_MJPJAY = MJPJAY.scheme_name


class TransitionAdvice(BaseModel):
    from_schemes: str
    to_schemes: str
    transition_detected: bool
    checklist: List[str]
    note: str


def _verdicts(request: EligibilityRequest) -> Dict[str, str]:
    return {r.scheme_name: r.estimated_eligibility for r in check_eligibility(request)}


def _label(verdicts: Dict[str, str]) -> str:
    said = {"eligible": "", "ambiguous": " (not certain)"}
    return "; ".join(sorted(name + said[verdict] for name, verdict in verdicts.items() if verdict in said)) or "None"


def advise_transition(previous: EligibilityRequest, current: EligibilityRequest) -> TransitionAdvice:
    """Compares the two intakes and produces a checklist only when a verdict changed or the family crossed the state's border."""
    before, after = _verdicts(previous), _verdicts(current)
    gained = {name for name in after if after[name] == "eligible" != before[name]}
    lost = {name for name in before if before[name] == "eligible" and after[name] == "ineligible"}
    unsure = {name for name in before if before[name] == "eligible" and after[name] == "ambiguous"}
    places = (place_of(previous.location_state), place_of(current.location_state))
    moved_out, moved_in = places == ("MAHARASHTRA", "ELSEWHERE"), places == ("ELSEWHERE", "MAHARASHTRA")
    from_label, to_label = _label(before), _label(after)

    if before == after and not moved_out and not moved_in:
        return TransitionAdvice(
            from_schemes=from_label,
            to_schemes=to_label,
            transition_detected=False,
            checklist=[],
            note="No change in estimated scheme eligibility between the two intakes.",
        )

    checklist: List[str] = []
    if moved_out or _MJPJAY in lost | unsure or _PMJAY in gained:
        checklist.extend(
            [
                "Update your address proof and ration card details with the relevant state authority.",
                "Retain your previous scheme's health card/records — hospitals may request continuity-of-care history.",
                "Re-verify eligibility at the nearest empanelled hospital's Ayushman/Arogya Mitra desk before your next admission.",
            ]
        )
    if moved_in or _PMJAY in lost | unsure or _MJPJAY in gained:
        checklist.extend(
            [
                "Show the Arogyamitra at an MJPJAY network hospital your ration card, or without one a domicile certificate, and a photo identity card.",
                "Confirm your hospital is an MJPJAY network hospital before admission.",
            ]
        )
    if not checklist:
        checklist.append(
            "Eligibility has changed — consult the nearest empanelled hospital's help desk before your next claim."
        )

    return TransitionAdvice(
        from_schemes=from_label,
        to_schemes=to_label,
        transition_detected=True,
        checklist=checklist,
        note=" ".join(
            [
                f"Gained eligibility: {', '.join(sorted(gained)) or 'none'}.",
                f"Lost eligibility: {', '.join(sorted(lost)) or 'none'}.",
                *([f"No longer certain: {', '.join(sorted(unsure))}."] if unsure else []),
                *(["You moved out of Maharashtra, and MJPJAY is for families in that state."] if moved_out else []),
                *(["You moved into Maharashtra, where MJPJAY covers families with a ration card or a domicile certificate."] if moved_in else []),
            ]
        ),
    )
