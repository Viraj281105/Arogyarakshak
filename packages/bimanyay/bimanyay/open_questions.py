"""
Which facts to ask the person for next (ADR-060).

A question is asked only when an answer to it can still change the result. That is not a second copy of the rules: every
possible set of answers is run through the rules themselves, and a fact is asked for when changing only that fact changes the
provisions found, or sends the person to another rule. The order is the order to ask in.
"""

from datetime import date
from itertools import product
from typing import Any, Dict, FrozenSet, List

from bimanyay import letter_facts
from bimanyay.clause_auditor import audit_claim_denial, category_key, is_non_disclosure
from bimanyay.models import ClaimDenialInput, OpenQuestion

_YES_NO = (True, False)
# Every rule in use only ever begins to apply, so an old letter and one of today stand for all dates (a test checks this).
_LONG_AGO = "2010-01-01"
# Facts that add no provision but tell the person to use other rules.
_OTHER_WAY = frozenset({"repay_answer", "condition_not_declared"})


def _unknown(data: ClaimDenialInput, category: str) -> Dict[str, tuple]:
    """The facts the rules for this type use and the person has not given, with answers that stand for all others."""
    found: Dict[str, tuple] = {}
    if data.insurer_letter_date is None:
        found["insurer_letter_date"] = (_LONG_AGO, date.today().isoformat())
    if data.policy_age_years <= 0 and (category == "WAITING_PERIOD" or is_non_disclosure(category)):
        found["policy_age_years"] = (0.5, 10.0)
    if category == "WAITING_PERIOD":
        clause = letter_facts.waiting_period_in_clause(data)
        if data.waiting_period_kind is None or clause not in (None, data.waiting_period_kind):
            found["waiting_period_kind"] = ("INITIAL", "SPECIFIC_DISEASE", "PRE_EXISTING")
        found["treatment_after_accident"] = _YES_NO
        found["condition_declared"] = _YES_NO
    elif category == "MISSING_DOCUMENTS":
        found["missing_papers_from_hospital"] = _YES_NO
    elif category == "SUB_LIMIT_OR_COPAY":
        found["policy_limit_kind"] = ("SUB_LIMIT", "CO_PAYMENT")
        # Almost nothing, all of a co-payment, and the whole claim: the smallest and the largest deduction for both kinds.
        found["policy_limit_value"] = (0.01, 100.0, data.claimed_amount)
        found["limit_is_only_reason"] = _YES_NO
    elif category == "CASHLESS_REFUSED":
        found["repayment_claim_sent"] = _YES_NO
    elif is_non_disclosure(category):
        found["fraud_alleged"] = _YES_NO
    if letter_facts.names_policy_terms(data) is None:
        found["policy_clause_cited"] = _YES_NO
    reopened = {"policy_age_years", "waiting_period_kind"}
    return {key: answers for key, answers in found.items() if key in reopened or getattr(data, key) is None}


def _can_be_asked(key: str, unknown: Dict[str, tuple]) -> bool:
    """Some questions make no sense before another one is answered, and the forms do not show them until then."""
    if key in ("treatment_after_accident", "condition_declared"):
        return "waiting_period_kind" not in unknown
    if key == "policy_limit_value":
        return "policy_limit_kind" not in unknown
    if key == "limit_is_only_reason":
        return "policy_limit_kind" not in unknown and "policy_limit_value" not in unknown
    return True


def open_questions(data: ClaimDenialInput) -> List[OpenQuestion]:
    """The questions still worth asking, first one first. Empty when no answer can change the result."""
    category = category_key(data.denial_category)
    questions: List[OpenQuestion] = []
    others = letter_facts.types_the_reason_names(data, category)
    if others:
        questions.append(OpenQuestion(key="denial_category", types=[category, *others]))

    unknown = _unknown(data, category)
    keys = list(unknown)
    # The reason never adds or removes a ground (ADR-059), and reading a long one for every set of answers would be slow.
    plain = data.model_copy(update={"denial_reason_raw": ""})
    results: Dict[tuple, FrozenSet[str]] = {}
    for answers in product(*unknown.values()):
        finding = audit_claim_denial(plain.model_copy(update=dict(zip(keys, answers))))
        results[answers] = frozenset(finding.violation_keys) | (_OTHER_WAY & set(finding.needed_keys))

    for i, key in enumerate(keys):
        by_the_rest: Dict[Any, FrozenSet[str]] = {}
        matters = any(by_the_rest.setdefault(a[:i] + a[i + 1:], result) != result for a, result in results.items())
        if matters and _can_be_asked(key, unknown):
            questions.append(OpenQuestion(key=key))
    return questions
