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
from typing import Any, Callable, Dict, List, Optional, Tuple

from bimanyay import catalogue, letter_facts
from bimanyay.dated_rules import (
    CLAIMS_2024,
    DELAY_2017,
    MORATORIUM_60_MONTHS,
    SETTLEMENT_2024,
    WAITING_36_MONTHS,
    WAITING_WORDING_2019,
    DatedRule,
    RuleStatus,
    status,
)
from bimanyay.models import ClaimDenialInput, DenialOutcome, RegulatoryViolation

# The moratorium of paragraph 13: 60 months of continuous coverage.
MORATORIUM_YEARS = 5.0
# The longest waiting period for a disease: 36 months.
LONGEST_WAITING_YEARS = 3.0
CASHLESS_REFUSED = "CASHLESS_REFUSED"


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


@dataclass(frozen=True)
class _Letter:
    """The decision to contest, with what every rule asks of it worked out once."""

    data: ClaimDenialInput
    category: str
    letter_date: Optional[date]
    settlement: RuleStatus  # the 2024 circular on settling claims
    late_or_papers: RuleStatus  # the 2024 rule on late claims and missing papers
    amounts_disagree: bool

    @property
    def is_claim(self) -> bool:
        return self.category != CASHLESS_REFUSED  # paragraph 17 is about claims; a cashless request is not one yet (ADR-046)

    @property
    def asks_2024(self) -> bool:
        # A question is a request, so one about the 2024 circular is left out only when the letter is known to be older.
        return self.settlement != "not_yet"

    @property
    def refused_in_full(self) -> bool:
        # "Rejected or closed" is not "reduced", so a rule about it gives a ground only when nothing was paid (ADR-058).
        return self.data.denied_or_deducted_amount >= self.data.claimed_amount and not self.data.paid_amount


@dataclass
class _Answer:
    """What the rules found so far, by key. The words are added at the end."""

    grounds: List[Tuple[str, Dict[str, Any]]] = field(default_factory=list)
    needed: List[str] = field(default_factory=list)
    questions: List[str] = field(default_factory=list)
    figures: Dict[str, str] = field(default_factory=dict)

    def ground(self, key: str, **values: Any) -> None:
        self.grounds.append((key, values))

    def need_once(self, *keys: str) -> None:
        self.needed += [key for key in keys if key not in self.needed]


_Rule = Callable[[_Letter, _Answer], None]


# --- One rule for each type of decision ---------------------------------------------------------------------------------
def _asks(*needed: str, question: Optional[str] = None) -> _Rule:
    """A type without a ground: the rule only says what to find out."""

    def rule(letter: _Letter, answer: _Answer) -> None:
        answer.needed += needed
        if question:
            answer.questions.append(question)

    return rule


def _non_disclosure(letter: _Letter, answer: _Answer) -> None:
    years, fraud = letter.data.policy_age_years, letter.data.fraud_alleged
    if years < MORATORIUM_YEARS:
        answer.needed.append("coverage_unknown" if years <= 0 else "pre_existing")
        return
    if fraud is not False:
        answer.needed.append("fraud")
    moratorium = status(MORATORIUM_60_MONTHS, letter.letter_date)
    if moratorium == "unknown_date":
        answer.needed.append("letter_date")
    elif moratorium != "in_force":
        answer.needed.append("older_moratorium")
    elif fraud is False:
        answer.ground("moratorium", policy_age_years=years)
        answer.needed.append("moratorium_limits")


def _delay(letter: _Letter, answer: _Answer) -> None:
    answer.needed.append("delay")
    if letter.refused_in_full and letter.late_or_papers == "in_force":
        answer.ground("late_claim")
        answer.needed.append("other_reason")
    elif letter.refused_in_full and letter.late_or_papers == "unknown_date":
        answer.needed.append("letter_date")
    if letter.late_or_papers != "not_yet":
        answer.questions.append("late_or_papers")
    elif status(DELAY_2017, letter.letter_date) == "in_force":
        answer.questions.append("delay_guidance")
    if letter.asks_2024:
        answer.questions.append("documents")


def _waiting(letter: _Letter, answer: _Answer) -> None:
    found, missing = _waiting_period(letter.data, letter.letter_date)
    for key in found:
        answer.ground(key, policy_age_years=letter.data.policy_age_years)
    answer.needed += missing
    answer.questions.append("waiting_terms")


def _missing_documents(letter: _Letter, answer: _Answer) -> None:
    from_hospital = letter.data.missing_papers_from_hospital
    if from_hospital and letter.settlement == "in_force":
        answer.ground("hospital_papers")
        answer.needed.append("papers_limits")
    else:
        answer.needed.append("papers_which")
        if (from_hospital or letter.refused_in_full) and letter.settlement == "unknown_date":
            answer.needed.append("letter_date")
    if letter.refused_in_full and letter.late_or_papers == "in_force":
        answer.ground("missing_papers")
        answer.need_once("papers_limits", "other_reason")
    answer.questions.append("papers_list")
    if letter.late_or_papers != "not_yet":
        answer.questions.append("late_or_papers")
    if letter.asks_2024:
        answer.questions.append("documents")


def _sub_limit_or_copay(letter: _Letter, answer: _Answer) -> None:
    ground, missing, answer.figures = _policy_limit(letter.data, letter.settlement)
    if not ground:
        answer.needed += missing
    elif not letter.amounts_disagree:  # the ground is a sum over the same amounts
        answer.ground(ground, **answer.figures)
        answer.needed += missing
    answer.questions.append("limit_working")


def _cashless_refused(letter: _Letter, answer: _Answer) -> None:
    answer.needed += ["repay_answer" if letter.data.repayment_claim_sent else "repay_claim", "cashless_network"]
    answer.questions = ["cashless_reason", "cashless_repay"] + (["cashless_times"] if letter.asks_2024 else [])


# These types are known by a word in the name, and the first that fits counts; the others by the whole name.
_RULE_BY_WORD: Tuple[Tuple[str, _Rule], ...] = (
    ("INVESTIGATION", _asks("investigation")),
    ("ROOM_RENT", _asks("room_rent")),
    # No ground is stated: no official source on medical necessity has been read (ADR-033). The rule asks for the
    # insurer's clinical basis, and the clinical-review trigger routes the dispute to a named clinician.
    ("NECESSAR", _asks("medical_necessity", question="necessity_basis")),
    # The rules cannot read the exclusion's wording or judge whether it describes the treatment, so they never
    # report "no ground" here: they ask for the clause and how it applies.
    ("EXCLUSION", _asks("exclusion", question="exclusion_text")),
    ("DELAY", _delay),
)
_RULE_BY_NAME: Dict[str, _Rule] = {
    "WAITING_PERIOD": _waiting,
    "MISSING_DOCUMENTS": _missing_documents,
    # No ground: no list of non-payable items that is still in force was read (ADR-045).
    "NON_PAYABLE_ITEMS": _asks("non_payable", question="non_payable_list"),
    # No ground: IRDAI's definition was in a circular replaced in 2024, and no newer one was found (ADR-046).
    "REASONABLE_CHARGES": _asks("charges_compared", "charges_agreed", question="charges_basis"),
    "SUB_LIMIT_OR_COPAY": _sub_limit_or_copay,
    CASHLESS_REFUSED: _cashless_refused,
}


def _rule_for(category: str) -> Optional[_Rule]:
    """The rule that speaks to this type of decision. None when no rule here does."""
    if is_non_disclosure(category):
        return _non_disclosure
    by_word = next((rule for word, rule in _RULE_BY_WORD if word in category), None)
    return by_word or _RULE_BY_NAME.get(category)


def _policy_terms(letter: _Letter, answer: _Answer, covered: bool) -> None:
    """Paragraph 17(b) applies to any repudiation or partial disallowance since the circular."""
    named = letter_facts.names_policy_terms(letter.data)
    if letter.is_claim and named is False:
        if letter.settlement == "in_force":
            answer.ground("unnamed_terms")
        elif letter.settlement == "unknown_date":
            answer.need_once("letter_date")
        else:
            answer.needed.append("policy_terms")
    if letter.is_claim and named is not True:
        answer.questions.append("terms" if letter.asks_2024 else "terms_before_2024")
    if named is None and not covered:
        answer.needed.append("policy_terms")


def _in_words(answer: _Answer, language: str) -> Finding:
    if answer.grounds:
        outcome: DenialOutcome = "GROUNDS_FOUND"
        summary = " ".join(catalogue.grounds(key, language, **values) for key, values in answer.grounds)
    elif answer.needed:
        outcome = "NEEDS_MORE_INFORMATION"
        summary = catalogue.grounds("needs_information", language)
    else:
        outcome = "NO_GROUNDS_FOUND"
        summary = catalogue.grounds("none_found", language)
    violations = tuple(key for key, _ in answer.grounds)
    return Finding(
        outcome=outcome,
        grounds=summary,
        violations=[RegulatoryViolation(**catalogue.violation(key, language)) for key in violations],
        information_needed=[catalogue.information(key, language, **answer.figures) for key in answer.needed],
        questions_for_insurer=[catalogue.question(key, language) for key in answer.questions],
        violation_keys=violations,
        needed_keys=tuple(answer.needed),
    )


def audit_claim_denial(input_data: ClaimDenialInput, language: str = "en") -> Finding:
    """Evaluates a claim repudiation or deduction.

    ``language`` ("en", "hi", "mr"; anything else is English) only selects wording; the outcome
    never depends on it. Hindi/Marathi wording is NEEDS NATIVE-SPEAKER QA.
    """
    category = category_key(input_data.denial_category)
    letter_date = date.fromisoformat(input_data.insurer_letter_date) if input_data.insurer_letter_date else None
    letter = _Letter(
        data=input_data,
        category=category,
        letter_date=letter_date,
        settlement=status(SETTLEMENT_2024, letter_date),
        late_or_papers=status(CLAIMS_2024, letter_date),
        amounts_disagree=category != CASHLESS_REFUSED and letter_facts.amounts_disagree(input_data),
    )
    answer = _Answer(questions=["committee"] if letter.asks_2024 else [])
    if letter.amounts_disagree:
        answer.needed.append("amounts_disagree")
    other_types = letter_facts.types_the_reason_names(input_data, category)
    if other_types:
        answer.needed.append("reason_type")

    rule = _rule_for(category)
    if rule:
        rule(letter, answer)
    _policy_terms(letter, answer, covered=rule is not None)

    if letter.amounts_disagree:
        amounts = {"claimed": input_data.claimed_amount, "denied": input_data.denied_or_deducted_amount, "paid": input_data.paid_amount or 0.0}
        answer.figures = {**answer.figures, **{name: f"{value:,.2f}" for name, value in amounts.items()}}
    if other_types:
        answer.figures = {**answer.figures, "types": catalogue.type_names(other_types, language)}
    return _in_words(answer, language)
