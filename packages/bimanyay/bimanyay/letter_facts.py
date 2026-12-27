"""
What the letter's own facts tell the rules, once the person confirmed them (ADR-059): the amount paid, the clause and the
stated reason. Each can stop a ground or ask a question. None of them creates a ground by itself.
"""

import re
from typing import Dict, List, Optional

from bimanyay.categorise import suggest_category
from bimanyay.models import ClaimDenialInput, WaitingPeriodKind

# Codes of IRDAI/HLT/REG/CIR/177/09/2019, Chapter III.
WAITING_CODE: Dict[str, WaitingPeriodKind] = {"1": "PRE_EXISTING", "2": "SPECIFIC_DISEASE", "3": "INITIAL"}
_CODE = re.compile(r"(?<![A-Za-z])Excl[ \t\-]*0([1-3])(?!\d)", re.IGNORECASE)


def names_policy_terms(data: ClaimDenialInput) -> Optional[bool]:
    """A clause that was confirmed settles it, whatever else was answered."""
    return True if data.policy_clause_text else data.policy_clause_cited


def waiting_period_in_clause(data: ClaimDenialInput) -> Optional[WaitingPeriodKind]:
    """The waiting period a standard code names. None for any other clause, or when it names more than one."""
    codes = set(_CODE.findall(data.policy_clause_text or ""))
    return WAITING_CODE[codes.pop()] if len(codes) == 1 else None


def amounts_disagree(data: ClaimDenialInput) -> bool:
    """Paid and refused do not make up the claim. Less than a rupee is rounding; an unknown paid amount proves nothing."""
    return data.paid_amount is not None and abs(data.claimed_amount - data.paid_amount - data.denied_or_deducted_amount) >= 1


def types_the_reason_names(data: ClaimDenialInput, chosen: str) -> List[str]:
    """The types the insurer's words point to, only when the chosen one is not among them. A suggestion to check, never a finding."""
    suggestion = suggest_category(data.denial_reason_raw)
    named = [suggestion.category] if suggestion.category else suggestion.candidates
    return [] if chosen in named else named
