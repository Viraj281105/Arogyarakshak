"""
What the person's own policy may not pay for a planned stay: warnings before admission (plan item P5, ADR-083).

The person confirmed each value on their policy schedule. This module compares it with what they plan and names what stands out. Every
finding carries the words of the policy it rests on, so one without words cannot be made. It returns keys and figures; the apps have the
sentences. It never says that the insurer will pay, and what was not compared is listed in ``not_checked``.
"""

import calendar
import re
from datetime import date, timedelta
from typing import Dict, List, Literal, Optional, Sequence, Tuple

from pydantic import BaseModel, Field, model_validator

from kadi.case_documents import PrintedLimit, printed_co_payment, printed_room_limit, printed_treatment_limit, printed_wait
from kadi.denial_letter.models import quote_appears_in

Topic = Literal[
    "policy_period", "sum_insured", "room", "co_payment", "treatment_limit", "waiting_initial", "waiting_specific", "waiting_pre_existing"]
TOPICS: Tuple[Topic, ...] = (
    "policy_period", "sum_insured", "room", "co_payment", "treatment_limit", "waiting_initial", "waiting_specific", "waiting_pre_existing")
WordsOf = Literal[
    "period_start", "period_end", "first_inception_date", "continuous_cover_years", "sum_insured", "room_rent_limit", "co_payment",
    "waiting_initial", "waiting_specific", "waiting_pre_existing", "sub_limit"]
_AS_PRINTED = frozenset({"room_rent_limit", "co_payment", "waiting_initial", "waiting_specific", "waiting_pre_existing", "sub_limit"})
Outcome = Literal["warning", "check", "fits"]
_ORDER: Dict[str, int] = {"warning": 0, "check": 1, "fits": 2}
Because = Literal[
    "OUTSIDE_PERIOD", "INSIDE_PERIOD", "ADMISSION_DAY_NOT_KNOWN",
    "ABOVE_SUM_INSURED", "WITHIN_SUM_INSURED", "WITHIN_IF_NOTHING_CLAIMED", "COST_NOT_KNOWN",
    "ABOVE_ROOM_LIMIT", "WITHIN_ROOM_LIMIT", "ROOM_CHARGE_NOT_KNOWN", "ROOM_TYPE", "NO_ROOM_LIMIT",
    "YOU_PAY_A_SHARE", "SHARE_SOMETIMES", "NO_SHARE",
    "ABOVE_TREATMENT_LIMIT", "WITHIN_TREATMENT_LIMIT",
    "WAIT_RUNS", "WAIT_OVER", "NO_WAIT", "WAIT_NOT_FOR_THIS", "WAIT_IF_LISTED", "WAIT_IF_HAD_BEFORE", "WAIT_NOT_AFTER_ACCIDENT", "WAIT_LONGER_THAN_RULES",
    "COVER_START_NOT_KNOWN", "EARLIER_COVER_MAY_COUNT",
    "NEEDS_SUM_INSURED", "NOT_UNDERSTOOD"]
PlanKey = Literal[
    "admission_date", "estimated_cost", "already_claimed", "room_charge_per_day", "insured_since", "after_accident", "on_the_list", "had_before"]

# IRDAI (Insurance Products) Regulations, 2024, Schedule III, clauses 1.7 and 7: the longest wait for listed and for earlier diseases.
# Older products had until 30 September 2024 to change.
_LONGEST_WAIT_MONTHS = 36
_LONGEST_WAIT_SINCE = date(2024, 10, 1)


class PolicyWords(BaseModel):
    """One confirmed value of the policy, with the words it was read from."""

    field: WordsOf
    value: str = Field(..., min_length=1, max_length=400, description="A date as YYYY-MM-DD, a sum as plain digits, a limit as printed.")
    quote: str = Field(..., min_length=1, max_length=2000)
    page: Optional[int] = Field(None, ge=1)

    @model_validator(mode="after")
    def _the_words_carry_the_value(self) -> "PolicyWords":
        if self.field in _AS_PRINTED:
            if not quote_appears_in(self.value, self.quote):
                raise ValueError("the value is not in the quoted words")
        elif self.field in ("sum_insured", "continuous_cover_years"):
            most = 100 if self.field == "continuous_cover_years" else 1_000_000_000
            if not re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{1,2})?", self.value) or float(self.value) > most:
                raise ValueError("the number is not in plain digits, or too large")
        else:
            _day(self.value)
        return self


class PlannedStay(BaseModel):
    """What the person plans or knows. Null means not known, and is never filled in."""

    admission_date: Optional[date] = Field(None, ge=date(2000, 1, 1), le=date(2100, 1, 1))
    estimated_cost: Optional[float] = Field(None, ge=0, le=1_000_000_000, allow_inf_nan=False)
    already_claimed: Optional[float] = Field(None, ge=0, le=1_000_000_000, allow_inf_nan=False, description="Paid from this policy in this policy year. 0 means nothing.")
    room_charge_per_day: Optional[float] = Field(None, ge=0, le=100_000_000, allow_inf_nan=False)
    days: Optional[float] = Field(None, gt=0, le=366, allow_inf_nan=False)
    insured_since: Optional[date] = Field(None, ge=date(1950, 1, 1), le=date(2100, 1, 1), description="Insured without a gap since this day, with any insurer.")
    after_accident: Optional[bool] = None
    on_the_list: Optional[bool] = Field(None, description="The treatment is on the policy's list of diseases with a waiting period.")
    had_before: Optional[bool] = Field(None, description="The illness was known or treated before the first policy began.")


class Figures(BaseModel):
    """The figures of the sentence. Sums are rupees."""

    limit: Optional[float] = None
    charge: Optional[float] = Field(None, description="The estimate, or the room's price for a day.")
    difference: Optional[float] = None
    total: Optional[float] = Field(None, description="Room: the difference for all days. Co-payment: the share of the estimate.")
    percent: Optional[float] = Field(None, description="Co-payment: the share to pay. Room: the limit as a percentage of the price.")
    until: Optional[date] = Field(None, description="The first day after the waiting period, or the last day of the policy.")
    since: Optional[date] = Field(None, description="The day the waiting period is counted from, or the first day of the policy.")
    per_day_assumed: bool = Field(False, description="The words do not say that the room limit is for a day.")
    each: bool = Field(False, description="The limit is for one eye, knee or session.")


class Finding(BaseModel):
    topic: Topic
    outcome: Outcome = Field(..., description="warning: the policy may not pay all of it. check: one step is open. fits: nothing stands out here. Never a promise to pay.")
    because: Because
    words: List[PolicyWords] = Field(..., min_length=1, description="The words of the policy this rests on.")
    figures: Figures = Figures()
    needs: List[PlanKey] = Field([], description="Answers that would settle it.")


class CoverageCheck(BaseModel):
    findings: List[Finding]
    not_checked: List[Topic] = Field(..., description="Nothing about these was confirmed on the policy, so nothing was compared.")


def _day(text: str) -> date:
    if len(text) != 10:
        raise ValueError("a date is written as YYYY-MM-DD")
    day = date.fromisoformat(text)
    if not 1950 <= day.year <= 2100:
        raise ValueError("the year is not that of a policy")
    return day


def months_later(day: date, months: int) -> date:
    """The same day of a later month, or its last day when that month is shorter."""
    year, month = divmod(day.year * 12 + day.month - 1 + months, 12)
    return date(year, month + 1, min(day.day, calendar.monthrange(year, month + 1)[1]))


class _Policy:
    """The confirmed words by field."""

    def __init__(self, confirmed: Sequence[PolicyWords]):
        self.by_field: Dict[str, PolicyWords] = {}
        self.treatment_limits: List[PolicyWords] = []
        for words in confirmed:
            if words.field == "sub_limit":
                self.treatment_limits.append(words)
            elif words.field in self.by_field:
                raise ValueError(f"{words.field} was given twice")
            else:
                self.by_field[words.field] = words

    def get(self, *fields: str) -> List[PolicyWords]:
        return [self.by_field[f] for f in fields if f in self.by_field]

    def day(self, field: str) -> Optional[date]:
        return _day(self.by_field[field].value) if field in self.by_field else None

    def number(self, field: str) -> Optional[float]:
        return float(self.by_field[field].value) if field in self.by_field else None


def _period(policy: _Policy, plan: PlannedStay) -> List[Finding]:
    start, end, day = policy.day("period_start"), policy.day("period_end"), plan.admission_date
    words = policy.get("period_start", "period_end")
    if not (start and end):
        return []
    figures = Figures(since=start, until=end)
    if day is None:
        return [Finding(topic="policy_period", outcome="check", because="ADMISSION_DAY_NOT_KNOWN", words=words, figures=figures, needs=["admission_date"])]
    inside = start <= day <= end
    return [Finding(
        topic="policy_period", outcome="fits" if inside else "warning", because="INSIDE_PERIOD" if inside else "OUTSIDE_PERIOD", words=words, figures=figures)]


def _left_of_the_sum(policy: _Policy, plan: PlannedStay) -> Optional[float]:
    whole = policy.number("sum_insured")
    return None if whole is None else max(0.0, whole - (plan.already_claimed or 0))


def _sum_insured(policy: _Policy, plan: PlannedStay) -> List[Finding]:
    left, cost, words = _left_of_the_sum(policy, plan), plan.estimated_cost, policy.get("sum_insured")
    if left is None:
        return []

    def said(outcome: Outcome, because: Because, *needs: PlanKey, difference: Optional[float] = None) -> List[Finding]:
        figures = Figures(limit=left, charge=cost, difference=difference)
        return [Finding(topic="sum_insured", outcome=outcome, because=because, words=words, figures=figures, needs=list(needs))]

    if cost is None:
        return said("check", "COST_NOT_KNOWN", "estimated_cost")
    if cost > left:
        return said("warning", "ABOVE_SUM_INSURED", difference=round(cost - left, 2))
    if plan.already_claimed is None:
        return said("check", "WITHIN_IF_NOTHING_CLAIMED", "already_claimed")
    return said("fits", "WITHIN_SUM_INSURED")


def _in_rupees(limit: PrintedLimit, policy: _Policy) -> Optional[float]:
    """None when it is a share of a sum insured that was not confirmed."""
    if limit.percent is None:
        return limit.amount
    whole = policy.number("sum_insured")
    if whole is None:
        return None
    share = round(whole * limit.percent / 100, 2)
    return share if limit.amount is None else min(share, limit.amount)


def _room(policy: _Policy, plan: PlannedStay) -> List[Finding]:
    printed = policy.by_field.get("room_rent_limit")
    if not printed:
        return []
    limit, words = printed_room_limit(printed.value, printed.quote), [printed]
    if limit.percent is not None:
        words += policy.get("sum_insured")

    def said(outcome: Outcome, because: Because, *needs: PlanKey, **figures: Optional[float]) -> List[Finding]:
        assumed = limit.reading in ("amount", "percent") and not limit.per_day
        return [Finding(topic="room", outcome=outcome, because=because, words=words, figures=Figures(per_day_assumed=assumed, **figures), needs=list(needs))]

    if limit.reading == "none":
        return said("fits", "NO_ROOM_LIMIT")
    if limit.reading == "room_type":
        return said("check", "ROOM_TYPE")
    if limit.reading == "unread":
        return said("check", "NOT_UNDERSTOOD")
    most, charge = _in_rupees(limit, policy), plan.room_charge_per_day
    if most is None:
        return said("check", "NEEDS_SUM_INSURED")
    if charge is None:
        return said("check", "ROOM_CHARGE_NOT_KNOWN", "room_charge_per_day", limit=most)
    if charge <= most:
        return said("fits", "WITHIN_ROOM_LIMIT", limit=most, charge=charge)
    over = round(charge - most, 2)
    return said(
        "warning", "ABOVE_ROOM_LIMIT", limit=most, charge=charge, difference=over, total=round(over * plan.days, 2) if plan.days else None,
        percent=round(most / charge * 100, 1))


def _co_payment(policy: _Policy, plan: PlannedStay) -> List[Finding]:
    printed = policy.by_field.get("co_payment")
    if not printed:
        return []
    share = printed_co_payment(printed.value)
    if share.reading != "percent":
        none = share.reading == "none"
        return [Finding(topic="co_payment", outcome="fits" if none else "check", because="NO_SHARE" if none else "NOT_UNDERSTOOD", words=[printed])]
    cost, left = plan.estimated_cost, _left_of_the_sum(policy, plan)
    # Above the sum insured the order of the two cuts matters, and policies differ on it.
    known = cost is not None and (left is None or cost <= left)
    figures = Figures(percent=share.percent, charge=cost, total=round(cost * share.percent / 100, 2) if known else None)
    return [Finding(
        topic="co_payment", outcome="check" if share.sometimes else "warning", because="SHARE_SOMETIMES" if share.sometimes else "YOU_PAY_A_SHARE",
        words=[printed], figures=figures)]


def _treatment_limit(policy: _Policy, plan: PlannedStay, printed: PolicyWords) -> Finding:
    limit, cost = printed_treatment_limit(printed.value), plan.estimated_cost
    words = [printed, *(policy.get("sum_insured") if limit.percent is not None else [])]

    def said(outcome: Outcome, because: Because, *needs: PlanKey, **figures: Optional[float]) -> Finding:
        return Finding(topic="treatment_limit", outcome=outcome, because=because, words=words, figures=Figures(each=limit.each, **figures), needs=list(needs))

    if limit.reading == "unread":
        return said("check", "NOT_UNDERSTOOD")
    most = _in_rupees(limit, policy)
    if most is None:
        return said("check", "NEEDS_SUM_INSURED")
    if cost is None:
        return said("check", "COST_NOT_KNOWN", "estimated_cost", limit=most)
    if cost > most:
        return said("warning", "ABOVE_TREATMENT_LIMIT", limit=most, charge=cost, difference=round(cost - most, 2))
    return said("fits", "WITHIN_TREATMENT_LIMIT", limit=most, charge=cost)


def _start_of_cover(policy: _Policy, plan: PlannedStay) -> Tuple[Optional[date], bool, List[PolicyWords]]:
    """(the latest day cover can have begun, whether that is the day itself, the policy's words for it)."""
    first = policy.day("first_inception_date")
    if first:
        return first, True, policy.get("first_inception_date")
    if plan.insured_since:
        return plan.insured_since, True, []
    start, years = policy.day("period_start"), policy.number("continuous_cover_years")
    if start and years is not None:
        return months_later(start, -int(years * 12)), False, policy.get("period_start", "continuous_cover_years")
    return start, False, policy.get("period_start")


def _waiting(topic: Topic, policy: _Policy, plan: PlannedStay) -> List[Finding]:
    printed = policy.by_field.get(topic)
    if not printed:
        return []
    wait, day = printed_wait(printed.value), plan.admission_date
    start, is_the_start, start_words = _start_of_cover(policy, plan)

    def after(begin: date) -> date:
        return begin + timedelta(days=wait.days) if wait.days is not None else months_later(begin, wait.months or 0)

    until = after(start) if start and wait.reading == "time" else None

    def said(outcome: Outcome, because: Because, *needs: PlanKey) -> List[Finding]:
        dated = until is not None
        return [Finding(
            topic=topic, outcome=outcome, because=because, words=[printed, *(start_words if dated else [])],
            figures=Figures(until=until, since=start if dated else None), needs=list(needs))]

    if wait.reading != "time":
        return said("fits", "NO_WAIT") if wait.reading == "none" else said("check", "NOT_UNDERSTOOD")
    concerns: Optional[bool] = {"waiting_specific": plan.on_the_list, "waiting_pre_existing": plan.had_before}.get(topic, True)
    if concerns is False:
        return said("fits", "WAIT_NOT_FOR_THIS")
    if day is None:
        return said("check", "ADMISSION_DAY_NOT_KNOWN", "admission_date")
    if until and day >= until:
        return said("fits", "WAIT_OVER")
    if not is_the_start:
        return said("check", "COVER_START_NOT_KNOWN", "insured_since")
    if plan.insured_since and start and plan.insured_since < start and day >= after(plan.insured_since):
        return said("check", "EARLIER_COVER_MAY_COUNT")
    # IRDAI's standard wording leaves accidents out of these two (codes Excl02 and Excl03), but not out of the one for earlier illnesses.
    accident_counts = topic != "waiting_pre_existing"
    if accident_counts and plan.after_accident:
        return said("check", "WAIT_NOT_AFTER_ACCIDENT")
    policy_began = policy.day("period_start")
    longer = topic != "waiting_initial" and (wait.months or 0) > _LONGEST_WAIT_MONTHS and policy_began is not None and policy_began >= _LONGEST_WAIT_SINCE
    if longer and start and day >= months_later(start, _LONGEST_WAIT_MONTHS):
        open_question: List[PlanKey] = [] if concerns else ["on_the_list" if topic == "waiting_specific" else "had_before"]
        return said("check", "WAIT_LONGER_THAN_RULES", *open_question)
    ask: List[PlanKey] = ["after_accident"] if accident_counts and plan.after_accident is None else []
    if concerns is None:
        return said("check", "WAIT_IF_LISTED", "on_the_list", *ask) if topic == "waiting_specific" else said("check", "WAIT_IF_HAD_BEFORE", "had_before")
    return said("warning", "WAIT_RUNS", *ask)


def check_coverage(confirmed: Sequence[PolicyWords], plan: PlannedStay) -> CoverageCheck:
    """Compares the confirmed words of the policy with the planned stay. Warnings come first."""
    policy = _Policy(confirmed)
    found = [*_period(policy, plan), *_sum_insured(policy, plan), *_room(policy, plan), *_co_payment(policy, plan)]
    found += [_treatment_limit(policy, plan, printed) for printed in policy.treatment_limits]
    for topic in ("waiting_initial", "waiting_specific", "waiting_pre_existing"):
        found += _waiting(topic, policy, plan)
    seen = {f.topic for f in found}
    return CoverageCheck(findings=sorted(found, key=lambda f: _ORDER[f.outcome]), not_checked=[t for t in TOPICS if t not in seen])
