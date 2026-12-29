"""
SchemeSetu Package.

Government scheme eligibility verification.
"""

from .agent import check_eligibility, EligibilityRequest, SchemeResult
from .reasoning_agent import reason_about_eligibility, EligibilityReasoning, ReasoningStep
from .trend_estimator import project_future_eligibility, EligibilityTrendResult, IncomeDataPoint
from .transition_adviser import advise_transition, TransitionAdvice
from .dialect_normalizer import normalize_state_name, NormalizedState
from .household import HouseholdAnswers, HouseholdCheck, check_household

__all__ = [
    "check_eligibility",
    "EligibilityRequest",
    "SchemeResult",
    "reason_about_eligibility",
    "EligibilityReasoning",
    "ReasoningStep",
    "project_future_eligibility",
    "EligibilityTrendResult",
    "IncomeDataPoint",
    "advise_transition",
    "TransitionAdvice",
    "normalize_state_name",
    "NormalizedState",
    "HouseholdAnswers",
    "HouseholdCheck",
    "check_household",
]

