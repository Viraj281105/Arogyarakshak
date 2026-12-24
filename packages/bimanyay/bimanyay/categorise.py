"""
Suggest a denial category from the insurer's stated reason (week plan task 2.4).

A suggestion, never a decision: the person confirms or changes it on the form. The reading uses the
shared Kadi reason lexicon (English, Hindi, Marathi; the Hindi and Marathi lists are unreviewed), so
the wording lives in one place.

Honesty rules enforced here:
  * one supported category matched      -> ``suggested``;
  * two or more supported categories    -> ``unclear`` with the candidates, never a guess between them;
  * nothing supported matched           -> ``none``.
A reason the rules can name but BimaNyay has no category for is reported in ``unsupported_kind`` and is never offered as
a category. There is none today; the field stays because the API returns it.
"""

from typing import Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field

from kadi.denial_letter.reason import reason_kinds

# Reason kind (Kadi lexicon) -> BimaNyay denial category accepted by ClaimDenialInput.
CATEGORY_FOR_KIND: Dict[str, str] = {
    "pre_existing": "PED_NON_DISCLOSURE",
    "room_rent": "ROOM_RENT_CAPPING",
    "investigation_only": "INVESTIGATION_ONLY",
    "late_intimation": "DELAYED_INTIMATION",
    "exclusion": "EXCLUSION_CLAUSE",
    "not_medically_necessary": "NOT_MEDICALLY_NECESSARY",
    "waiting_period": "WAITING_PERIOD",
    "missing_documents": "MISSING_DOCUMENTS",
    "non_payable_items": "NON_PAYABLE_ITEMS",
    "reasonable_charges": "REASONABLE_CHARGES",
    "cashless_refused": "CASHLESS_REFUSED",
    "policy_limit": "SUB_LIMIT_OR_COPAY",
}
# Recognised but not yet a category.
UNSUPPORTED_KINDS: Tuple[str, ...] = ()


class CategorySuggestion(BaseModel):
    state: Literal["suggested", "unclear", "none"]
    category: Optional[str] = None
    candidates: List[str] = Field(default_factory=list)
    unsupported_kind: Optional[str] = None


def suggest_category(reason_text: str) -> CategorySuggestion:
    kinds = reason_kinds(reason_text or "")
    matched = sorted(
        (k for k in kinds if k in CATEGORY_FOR_KIND), key=lambda k: (-kinds[k], list(CATEGORY_FOR_KIND).index(k))
    )
    unsupported = next((k for k in UNSUPPORTED_KINDS if k in kinds), None)
    if len(matched) == 1:
        return CategorySuggestion(state="suggested", category=CATEGORY_FOR_KIND[matched[0]], unsupported_kind=unsupported)
    if len(matched) > 1:
        return CategorySuggestion(
            state="unclear", candidates=[CATEGORY_FOR_KIND[k] for k in matched], unsupported_kind=unsupported
        )
    return CategorySuggestion(state="none", unsupported_kind=unsupported)
