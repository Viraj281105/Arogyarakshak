"""
The shared claim record: which facts it may hold and what each must look like (ADR-041).

A fact enters only when the person confirmed it or typed it. Two facts are the insurer's own words
(the stated reason and the cited clause), so only those may carry a quote. Free text is masked of
direct identifiers; masking finds most names, not every one. The patient's name is not a fact here.
"""

import re
from datetime import date
from decimal import Decimal, InvalidOperation
from enum import Enum
from typing import Optional

from kadi.privacy.redaction import redact_pii


class FactKey(str, Enum):
    INSURER_NAME = "insurer_name"
    POLICY_NUMBER = "policy_number"
    CLAIM_NUMBER = "claim_number"
    LETTER_DATE = "letter_date"
    CLAIMED_AMOUNT = "claimed_amount"
    PAID_AMOUNT = "paid_amount"
    DENIED_AMOUNT = "denied_amount"
    STATED_REASON = "stated_reason"
    CLAUSE_CITED = "clause_cited"
    DENIAL_CATEGORY = "denial_category"
    DIAGNOSIS = "diagnosis"
    HOSPITAL_NAME = "hospital_name"
    SUM_INSURED = "sum_insured"
    POLICY_AGE_YEARS = "policy_age_years"
    HOSPITAL_CITY = "hospital_city"
    HOSPITAL_ACCREDITATION = "hospital_accreditation"
    WARD_TYPE = "ward_type"
    WAITING_PERIOD_KIND = "waiting_period_kind"
    TREATMENT_AFTER_ACCIDENT = "treatment_after_accident"
    CONDITION_DECLARED = "condition_declared"
    MISSING_PAPERS_FROM_HOSPITAL = "missing_papers_from_hospital"
    POLICY_LIMIT_KIND = "policy_limit_kind"
    POLICY_LIMIT_VALUE = "policy_limit_value"
    LIMIT_IS_ONLY_REASON = "limit_is_only_reason"
    REPAYMENT_CLAIM_SENT = "repayment_claim_sent"
    ADMISSION_DATE = "admission_date"
    DISCHARGE_DATE = "discharge_date"
    POLICY_START = "policy_start"
    POLICY_END = "policy_end"
    COMPLAINT_SENT_ON = "complaint_sent_on"  # the first complaint to the insurer (ADR-084)
    HOME_STATE = "home_state"  # the state or union territory the person lives in (ADR-084)


class FactSource(str, Enum):
    TYPED = "typed"
    INSURER_LETTER = "insurer_letter"  # read from the rejection letter and confirmed by the person
    POLICY_SCHEDULE = "policy_schedule"  # these two likewise (ADR-077)
    DISCHARGE_SUMMARY = "discharge_summary"


class DenialCategory(str, Enum):
    """The rejection types the BimaNyay form offers."""

    PED_NON_DISCLOSURE = "PED_NON_DISCLOSURE"
    ROOM_RENT_CAPPING = "ROOM_RENT_CAPPING"
    INVESTIGATION_ONLY = "INVESTIGATION_ONLY"
    DELAYED_INTIMATION = "DELAYED_INTIMATION"
    EXCLUSION_CLAUSE = "EXCLUSION_CLAUSE"
    NOT_MEDICALLY_NECESSARY = "NOT_MEDICALLY_NECESSARY"
    WAITING_PERIOD = "WAITING_PERIOD"
    MISSING_DOCUMENTS = "MISSING_DOCUMENTS"
    NON_PAYABLE_ITEMS = "NON_PAYABLE_ITEMS"
    REASONABLE_CHARGES = "REASONABLE_CHARGES"
    CASHLESS_REFUSED = "CASHLESS_REFUSED"
    SUB_LIMIT_OR_COPAY = "SUB_LIMIT_OR_COPAY"
    OTHER = "OTHER"


class HospitalAccreditation(str, Enum):
    """The hospital types with their own CGHS rates (ADR-044)."""

    NABH = "NABH"
    NOT_ACCREDITED = "NOT_ACCREDITED"
    SUPER_SPECIALITY = "SUPER_SPECIALITY"


class WardType(str, Enum):
    GENERAL = "GENERAL"
    SEMI_PRIVATE = "SEMI_PRIVATE"
    PRIVATE = "PRIVATE"
    NO_ADMISSION = "NO_ADMISSION"


class WaitingPeriodKind(str, Enum):
    """The three waiting periods a policy may have, each with its own rules (ADR-045)."""

    INITIAL = "INITIAL"
    SPECIFIC_DISEASE = "SPECIFIC_DISEASE"
    PRE_EXISTING = "PRE_EXISTING"


class PolicyLimitKind(str, Enum):
    """A sub-limit is an amount in rupees, a co-payment a percentage (ADR-046)."""

    SUB_LIMIT = "SUB_LIMIT"
    CO_PAYMENT = "CO_PAYMENT"


class YesNo(str, Enum):
    """"Not sure" is not a fact, so it is not stored."""

    YES = "YES"
    NO = "NO"


MAX_VALUE_CHARS = 4000
_MAX_CHARS = {FactKey.POLICY_NUMBER: 60, FactKey.CLAIM_NUMBER: 60, FactKey.HOSPITAL_CITY: 60, FactKey.HOME_STATE: 60, FactKey.STATED_REASON: MAX_VALUE_CHARS}
_DEFAULT_MAX_CHARS = 300
_UPPER_LIMIT = {
    FactKey.CLAIMED_AMOUNT: 1_000_000_000,
    FactKey.PAID_AMOUNT: 1_000_000_000,
    FactKey.DENIED_AMOUNT: 1_000_000_000,
    FactKey.SUM_INSURED: 1_000_000_000,
    FactKey.POLICY_AGE_YEARS: 100,
    FactKey.POLICY_LIMIT_VALUE: 1_000_000_000,
}
_QUOTED = frozenset({FactKey.STATED_REASON, FactKey.CLAUSE_CITED})
_PAST_DATES = {
    FactKey.LETTER_DATE: "The date of the insurer's letter cannot be in the future.",
    FactKey.COMPLAINT_SENT_ON: "The day you sent the complaint cannot be in the future.",
}
_DATES = frozenset({FactKey.ADMISSION_DATE, FactKey.DISCHARGE_DATE, FactKey.POLICY_START, FactKey.POLICY_END})
_MASKED = _QUOTED | {FactKey.DIAGNOSIS}
_CODES = {
    FactKey.DENIAL_CATEGORY: (DenialCategory, "This is not a known type of rejection."),
    FactKey.HOSPITAL_ACCREDITATION: (HospitalAccreditation, "This is not a known type of hospital."),
    FactKey.WARD_TYPE: (WardType, "This is not a known type of ward."),
    FactKey.WAITING_PERIOD_KIND: (WaitingPeriodKind, "This is not a known type of waiting period."),
    FactKey.TREATMENT_AFTER_ACCIDENT: (YesNo, "Answer yes or no."),
    FactKey.CONDITION_DECLARED: (YesNo, "Answer yes or no."),
    FactKey.MISSING_PAPERS_FROM_HOSPITAL: (YesNo, "Answer yes or no."),
    FactKey.POLICY_LIMIT_KIND: (PolicyLimitKind, "This is not a known type of policy limit."),
    FactKey.LIMIT_IS_ONLY_REASON: (YesNo, "Answer yes or no."),
    FactKey.REPAYMENT_CLAIM_SENT: (YesNo, "Answer yes or no."),
}
_NUMBER = re.compile(r"\d{1,12}(?:\.\d{1,2})?", re.ASCII)
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)


class FactError(ValueError):
    """The value cannot be stored. The message never repeats the value."""


def _number(key: FactKey, text: str) -> str:
    if not _NUMBER.fullmatch(text):
        raise FactError("Enter a number of 0 or more, with at most two decimals and no commas.")
    try:
        number = Decimal(text)
    except InvalidOperation:  # pragma: no cover - the pattern above already excludes this
        raise FactError("Enter a number.") from None
    if number > _UPPER_LIMIT[key]:
        raise FactError(f"The number cannot be more than {_UPPER_LIMIT[key]}.")
    plain = format(number, "f")
    return plain.rstrip("0").rstrip(".") if "." in plain else plain


def _past_date(key: FactKey, text: str, today: date) -> str:
    try:
        parsed = date.fromisoformat(text) if _ISO_DATE.fullmatch(text) else None
    except ValueError:
        parsed = None
    if parsed is None:
        raise FactError("Use a real calendar date in the form YYYY-MM-DD.")
    if parsed > today:
        raise FactError(_PAST_DATES[key])
    return text


def _any_date(text: str) -> str:
    """A day of the stay or of the policy. A planned stay and the end of a policy may lie ahead."""
    try:
        parsed = date.fromisoformat(text) if _ISO_DATE.fullmatch(text) else None
    except ValueError:
        parsed = None
    if parsed is None or not 1950 <= parsed.year <= 2099:
        raise FactError("Use a real calendar date in the form YYYY-MM-DD.")
    return text


def clean_value(key: FactKey, raw: str, today: date) -> str:
    """The value as it is stored, or FactError. Nothing is shortened: a cut value would be a wrong one."""
    text = raw.strip()
    if not text:
        raise FactError("The value is empty.")
    if key in _UPPER_LIMIT:
        return _number(key, text)
    if key in _PAST_DATES:
        return _past_date(key, text, today)
    if key in _DATES:
        return _any_date(text)
    if key in _CODES:
        known, problem = _CODES[key]
        if text not in known.__members__:
            raise FactError(problem)
        return text
    if len(text) > _MAX_CHARS.get(key, _DEFAULT_MAX_CHARS):
        raise FactError("The text is too long.")
    return redact_pii(text) if key in _MASKED else text


def clean_quote(key: FactKey, source: FactSource, quote: Optional[str], value: str) -> Optional[str]:
    """The letter's own words for a fact that may carry them. None when they add nothing to the value."""
    text = (quote or "").strip()
    if not text:
        return None
    if key not in _QUOTED:
        raise FactError("A quote is kept only for the insurer's reason and the cited clause.")
    if source is not FactSource.INSURER_LETTER:
        raise FactError("A quote must come from the insurer's letter.")
    if len(text) > MAX_VALUE_CHARS:
        raise FactError("The quote is too long.")
    masked = redact_pii(text)
    return None if masked == value else masked
