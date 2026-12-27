"""
BimaNyay Clause Auditor.

Says whether the facts given support a ground to contest a claim decision, using only provisions
read from the regulator's own publications (ADR-033). Three outcomes: grounds found, more
information needed, or no ground found by these rules. It never estimates the chance of success.
The rules have NOT been reviewed by an insurance-law practitioner. A rule is used only for a letter it was in
force for; without the letter's date no ground that depends on it is claimed (ADR-042).
"""

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional, Tuple

from bimanyay import catalogue, letter_facts
from bimanyay.dated_rules import (
    CLAIMS_2024,
    DELAY_2017,
    MORATORIUM_60_MONTHS,
    SETTLEMENT_2024,
    WAITING_36_MONTHS,
    WAITING_WORDING_2019,
    DatedRule,
    status,
)
from bimanyay.models import ClaimDenialInput, DenialOutcome, RegulatoryViolation

# The moratorium of paragraph 13: 60 months of continuous coverage.
MORATORIUM_YEARS = 5.0
# The longest waiting period for a disease: 36 months.
LONGEST_WAITING_YEARS = 3.0


@dataclass
class Finding:
    outcome: DenialOutcome
    grounds: str
    violations: List[RegulatoryViolation] = field(default_factory=list)
    information_needed: List[str] = field(default_factory=list)
    questions_for_insurer: List[str] = field(default_factory=list)
    # The same facts by name, for code: the texts above change with the language.
    violation_keys: Tuple[str, ...] = ()
    needed_keys: Tuple[str, ...] = ()


def _waiting_period(data: ClaimDenialInput, letter_date: Optional[date]) -> Tuple[List[str], List[str]]:
    """(grounds, facts to find out) when the letter relies on a waiting period. With a ground, only its limits are asked."""
    in_clause = letter_facts.waiting_period_in_clause(data)
    kind, years, accident = data.waiting_period_kind or in_clause, data.policy_age_years, data.treatment_after_accident
    if kind is None:
        return [], ["waiting_kind"]
    if in_clause not in (None, kind):
        return [], ["waiting_clause_differs"]
    grounds: List[str] = []
    limits: List[str] = []
    missing: List[str] = []

    def rest_on(rule: DatedRule, ground: str, limit: str, older: str) -> None:
        in_force = status(rule, letter_date)
        if in_force == "in_force":
            grounds.append(ground)
            limits.append(limit)
        else:
            missing.append("letter_date" if in_force == "unknown_date" else older)

    if kind != "PRE_EXISTING":
        if accident is None:
            missing.append("accident")
        elif accident:
            ground = "waiting_accident_initial" if kind == "INITIAL" else "waiting_accident_disease"
            rest_on(WAITING_WORDING_2019, ground, "accident_record", "older_waiting_wording")
    if kind == "INITIAL":
        if years > 1:
            rest_on(WAITING_WORDING_2019, "waiting_initial_over", "waiting_initial_limits", "older_waiting_wording")
        else:
            missing.append("waiting_initial")
    elif kind == "PRE_EXISTING" and data.condition_declared is False:
        missing.append("condition_not_declared")
    elif years <= 0:
        missing.append("coverage_unknown")
    elif years < LONGEST_WAITING_YEARS:
        missing.append("waiting_running")
    elif kind == "PRE_EXISTING" and data.condition_declared is None:
        missing.append("condition_declared")
    else:
        ground = "waiting_cap_declared" if kind == "PRE_EXISTING" else "waiting_cap_disease"
        rest_on(WAITING_36_MONTHS, ground, "waiting_limits", "older_waiting")
    return grounds, list(dict.fromkeys(limits if grounds else missing))


def category_key(category: str) -> str:
    """"pre-existing disease" and "PRE_EXISTING" are the same category (audit 2026-12-11, RT-02)."""
    return re.sub(r"[\s\-]+", "_", category.strip().upper())


def is_non_disclosure(category: str) -> bool:
    return "PED" in category or "PRE_EXISTING" in category or "NON_DISCLOSURE" in category


def _largest_deduction(data: ClaimDenialInput) -> Optional[float]:
    """The most this limit alone can take off the claim, or None when the limit is not known. The insurer applies it to
    what it accepts, which is never more than what was claimed, so the true figure can only be lower."""
    kind, value = data.policy_limit_kind, data.policy_limit_value
    if kind is None or not value or (kind == "CO_PAYMENT" and value > 100):
        return None
    if kind == "CO_PAYMENT":
        return data.claimed_amount * value / 100
    return max(0.0, data.claimed_amount - value)


def _policy_limit(data: ClaimDenialInput, settlement: str) -> Tuple[Optional[str], List[str], Dict[str, str]]:
    """(ground, facts to find out, figures for both) when the letter relies on a sub-limit or co-payment."""
    most = _largest_deduction(data)
    if most is None:
        return None, ["limit_terms"], {}
    beyond = data.denied_or_deducted_amount - most
    if beyond < 1:  # less than a rupee is rounding
        return None, ["limit_fits"], {}
    money = {"claimed": data.claimed_amount, "denied": data.denied_or_deducted_amount, "most": most, "beyond": beyond}
    figures = {name: f"{value:,.2f}" for name, value in money.items()}
    is_copay = data.policy_limit_kind == "CO_PAYMENT"
    figures["limit"] = f"{data.policy_limit_value:g}" if is_copay else f"{data.policy_limit_value:,.2f}"
    if data.limit_is_only_reason and settlement == "in_force":
        return "beyond_co_payment" if is_copay else "beyond_sub_limit", ["limit_checks"], figures
    needed = ["limit_beyond"]
    if data.limit_is_only_reason is None:
        needed.append("limit_only")
    elif not data.limit_is_only_reason:
        needed.append("limit_other_reasons")
    elif settlement == "unknown_date":
        needed.append("letter_date")
    return None, needed, figures


def audit_claim_denial(input_data: ClaimDenialInput, language: str = "en") -> Finding:
    """Evaluates a claim repudiation or deduction.

    ``language`` ("en", "hi", "mr"; anything else is English) only selects wording; the outcome
    never depends on it. Hindi/Marathi wording is NEEDS NATIVE-SPEAKER QA.
    """
    category = category_key(input_data.denial_category)
    grounds: List[str] = []
    violations: List[str] = []
    needed: List[str] = []
    letter_date = date.fromisoformat(input_data.insurer_letter_date) if input_data.insurer_letter_date else None
    settlement = status(SETTLEMENT_2024, letter_date)
    # A question is a request, so one about the 2024 circular is left out only when the letter is known to be older.
    asks_2024 = settlement != "not_yet"
    questions = ["committee"] if asks_2024 else []
    # "Rejected or closed" is not "reduced", so this rule gives a ground only when nothing was paid (ADR-058).
    late_or_papers = status(CLAIMS_2024, letter_date)
    refused_in_full = input_data.denied_or_deducted_amount >= input_data.claimed_amount and not input_data.paid_amount
    covered = False  # whether any rule here speaks to this category
    is_claim = category != "CASHLESS_REFUSED"  # paragraph 17 is about claims; a cashless request is not one yet (ADR-046)
    figures: Dict[str, str] = {}
    disagree = is_claim and letter_facts.amounts_disagree(input_data)
    terms_named = letter_facts.names_policy_terms(input_data)
    if disagree:
        needed.append("amounts_disagree")
    other_types = letter_facts.types_the_reason_names(input_data, category)
    if other_types:
        needed.append("reason_type")

    if is_non_disclosure(category):
        covered = True
        if input_data.policy_age_years <= 0:
            needed.append("coverage_unknown")
        elif input_data.policy_age_years < MORATORIUM_YEARS:
            needed.append("pre_existing")
        else:
            moratorium = status(MORATORIUM_60_MONTHS, letter_date)
            if input_data.fraud_alleged is not False:
                needed.append("fraud")
            if moratorium == "unknown_date":
                needed.append("letter_date")
            elif moratorium != "in_force":
                needed.append("older_moratorium")
            elif input_data.fraud_alleged is False:
                grounds.append(catalogue.grounds("moratorium", language, policy_age_years=input_data.policy_age_years))
                violations.append("moratorium")
                needed.append("moratorium_limits")
    elif "INVESTIGATION" in category:
        covered = True
        needed.append("investigation")
    elif "ROOM_RENT" in category:
        covered = True
        needed.append("room_rent")
    elif "NECESSAR" in category:
        # No ground is stated: no official source on medical necessity has been read (ADR-033). The rules ask for the
        # insurer's clinical basis, and the clinical-review trigger routes the dispute to a named clinician.
        covered = True
        needed.append("medical_necessity")
        questions.append("necessity_basis")
    elif "EXCLUSION" in category:
        # The rules cannot read the exclusion's wording or judge whether it describes the treatment, so they never
        # report "no ground" here: they ask for the clause and how it applies.
        covered = True
        needed.append("exclusion")
        questions.append("exclusion_text")
    elif "DELAY" in category:
        covered = True
        needed.append("delay")
        if refused_in_full and late_or_papers == "in_force":
            grounds.append(catalogue.grounds("late_claim", language))
            violations.append("late_claim")
            needed.append("other_reason")
        elif refused_in_full and late_or_papers == "unknown_date":
            needed.append("letter_date")
        if late_or_papers != "not_yet":
            questions.append("late_or_papers")
        elif status(DELAY_2017, letter_date) == "in_force":
            questions.append("delay_guidance")
        if asks_2024:
            questions.append("documents")

    elif category == "WAITING_PERIOD":
        covered = True
        found, missing = _waiting_period(input_data, letter_date)
        grounds.extend(catalogue.grounds(key, language, policy_age_years=input_data.policy_age_years) for key in found)
        violations.extend(found)
        needed.extend(missing)
        questions.append("waiting_terms")
    elif category == "MISSING_DOCUMENTS":
        covered = True
        if input_data.missing_papers_from_hospital and settlement == "in_force":
            grounds.append(catalogue.grounds("hospital_papers", language))
            violations.append("hospital_papers")
            needed.append("papers_limits")
        else:
            needed.append("papers_which")
            if (input_data.missing_papers_from_hospital or refused_in_full) and settlement == "unknown_date":
                needed.append("letter_date")
        if refused_in_full and late_or_papers == "in_force":
            grounds.append(catalogue.grounds("missing_papers", language))
            violations.append("missing_papers")
            needed += [key for key in ("papers_limits", "other_reason") if key not in needed]
        questions.append("papers_list")
        if late_or_papers != "not_yet":
            questions.append("late_or_papers")
        if asks_2024:
            questions.append("documents")
    elif category == "NON_PAYABLE_ITEMS":
        # No ground: no list of non-payable items that is still in force was read (ADR-045).
        covered = True
        needed.append("non_payable")
        questions.append("non_payable_list")
    elif category == "REASONABLE_CHARGES":
        # No ground: IRDAI's definition was in a circular replaced in 2024, and no newer one was found (ADR-046).
        covered = True
        needed += ["charges_compared", "charges_agreed"]
        questions.append("charges_basis")
    elif category == "SUB_LIMIT_OR_COPAY":
        covered = True
        ground, missing, figures = _policy_limit(input_data, settlement)
        if ground and not disagree:  # the ground is a sum over the same amounts
            grounds.append(catalogue.grounds(ground, language, **figures))
            violations.append(ground)
        if not (ground and disagree):
            needed += missing
        questions.append("limit_working")
    elif not is_claim:
        covered = True
        needed += ["repay_answer" if input_data.repayment_claim_sent else "repay_claim", "cashless_network"]
        questions = ["cashless_reason", "cashless_repay"] + (["cashless_times"] if asks_2024 else [])

    # Paragraph 17(b) applies to any repudiation or partial disallowance since the circular.
    if is_claim and terms_named is False:
        if settlement == "in_force":
            grounds.append(catalogue.grounds("unnamed_terms", language))
            violations.append("unnamed_terms")
        elif settlement == "unknown_date":
            if "letter_date" not in needed:
                needed.append("letter_date")
        else:
            needed.append("policy_terms")
    if is_claim and terms_named is not True:
        questions.append("terms" if asks_2024 else "terms_before_2024")
    if terms_named is None and not covered:
        needed.append("policy_terms")

    if disagree:
        amounts = {"claimed": input_data.claimed_amount, "denied": input_data.denied_or_deducted_amount, "paid": input_data.paid_amount or 0.0}
        figures = {**figures, **{name: f"{value:,.2f}" for name, value in amounts.items()}}
    if other_types:
        figures = {**figures, "types": catalogue.type_names(other_types, language)}

    if grounds:
        outcome: DenialOutcome = "GROUNDS_FOUND"
        summary = " ".join(grounds)
    elif needed:
        outcome = "NEEDS_MORE_INFORMATION"
        summary = catalogue.grounds("needs_information", language)
    else:
        outcome = "NO_GROUNDS_FOUND"
        summary = catalogue.grounds("none_found", language)

    return Finding(
        outcome=outcome,
        grounds=summary,
        violations=[RegulatoryViolation(**catalogue.violation(key, language)) for key in violations],
        information_needed=[catalogue.information(key, language, **figures) for key in needed],
        questions_for_insurer=[catalogue.question(key, language) for key in questions],
        violation_keys=tuple(violations),
        needed_keys=tuple(needed),
    )
