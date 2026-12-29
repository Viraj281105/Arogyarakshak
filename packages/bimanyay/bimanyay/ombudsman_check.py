"""
Whether the Insurance Ombudsman can take the case, by the conditions the Rules state and nothing else (plan item I6).

Read in the text as amended to 9 November 2023 (data/legal_sources/README.md): rule 14(3)(a) complaint to the insurer first, and its
refusal or one month of silence; 14(3)(b) one year; 14(4) a late complaint; 14(5) no court, consumer forum or arbitrator; 13(1)(b)
refused claims; 17(3)(ii) the largest award. An unknown fact gives a question. The Ombudsman's office decides, not this module.
"""

import calendar
from datetime import date, timedelta
from typing import List, NamedTuple, Optional

from bimanyay.clause_auditor import category_key
from bimanyay.dispute_models import ConditionState, DisputeInput, OmbudsmanCheck, OmbudsmanCondition, Verdict
from bimanyay.dispute_letters import newest_facts
from bimanyay.dispute_wording import CONDITIONS, SAFER, SUMMARY, say
from bimanyay.tracker import OMBUDSMAN_SOURCE, OMBUDSMAN_YEAR_DAYS

MAX_AWARD = 5_000_000  # rule 17(3)(ii), as amended by G.S.R. 828(E)


def one_month_after(day: date) -> date:
    """The same day of the next month, or its last day when it is shorter."""
    year, month = (day.year + 1, 1) if day.month == 12 else (day.year, day.month + 1)
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


class Clock(NamedTuple):
    opens_on: Optional[date]  # the first day after one month of silence
    file_by: Optional[date]
    safer_by: Optional[date]
    counted_from: Optional[str]  # what `safer_by` is counted from


def _day(text: Optional[str]) -> Optional[date]:
    return date.fromisoformat(text) if text else None


def clock(data: DisputeInput) -> Clock:
    sent, answered, first_letter = _day(data.complaint_sent_on), _day(data.answer_on), _day(data.earlier.insurer_letter_date)
    if sent is None:
        return Clock(None, None, None, None)
    year = timedelta(days=OMBUDSMAN_YEAR_DAYS)
    silence = one_month_after(sent)
    decided = data.answer in ("REFUSED", "PART_PAID")
    file_by = (answered if decided and answered else silence) + year
    others = [(first_letter + year, "first_letter")] if first_letter else []
    if not decided:
        others.append((sent + year, "complaint"))
    safer = min(others, default=None)
    if safer is None or safer[0] >= file_by:
        return Clock(silence + timedelta(days=1), file_by, None, None)
    return Clock(silence + timedelta(days=1), file_by, *safer)


def _verdict(conditions: List[OmbudsmanCondition], paid: bool) -> Verdict:
    state = {c.key: c.state for c in conditions}
    if state["court"] == "not_met":
        return "CANNOT"
    if paid:
        return "NOTHING_LEFT"
    if any(state[key] == "not_met" for key in ("answer", "kind")):
        return "NOT_YET"
    if "unknown" in state.values():
        return "NEEDS_ANSWERS"
    return "LATE" if state.get("year") == "not_met" else "CONDITIONS_MET"


def check_ombudsman(data: DisputeInput, today: date, language: str = "en") -> OmbudsmanCheck:
    times = clock(data)
    facts = newest_facts(data)
    denied = facts.denied_or_deducted_amount
    conditions: List[OmbudsmanCondition] = []

    def add(key: str, state: ConditionState, text: str, rule: str, **params: object) -> None:
        conditions.append(OmbudsmanCondition(key=key, state=state, text=say(CONDITIONS, text, language, **params), rule=rule))

    if data.complaint_sent_on:
        add("complaint", "met", "complaint_met", "14(3)(a)", sent=data.complaint_sent_on)
    else:
        add("complaint", "unknown", "complaint_unknown", "14(3)(a)")

    if data.answer in ("REFUSED", "PART_PAID"):
        add("answer", "met", "answer_met", "14(3)(a)(i), (iii)", on=data.answer_on)
    elif data.answer == "PAID":
        add("answer", "note", "answer_paid_note", "14(3)(a)(iii)")
    elif data.answer == "ASKED_FOR_PAPERS":
        add("answer", "not_met", "answer_papers_not_met", "14(3)(a)(ii)")
    elif times.opens_on is None:
        add("answer", "not_met", "answer_none_not_met", "14(3)(a)")
    elif today < times.opens_on:
        add("answer", "not_met", "answer_not_met", "14(3)(a)(ii)", opens=times.opens_on.isoformat())
    else:
        add("answer", "met", "answer_silent_met", "14(3)(a)(ii)")

    if times.file_by and data.answer != "PAID":
        late = today > times.file_by
        add("year", "not_met" if late else "met", "year_not_met" if late else "year_met", "14(3)(b), 14(4)" if late else "14(3)(b)",
            by=times.file_by.isoformat())

    court: ConditionState = "unknown" if data.court_case is None else "not_met" if data.court_case else "met"
    add("court", court, f"court_{court}", "14(5)")

    if category_key(facts.denial_category) != "CASHLESS_REFUSED" or facts.repayment_claim_sent:
        add("kind", "met", "kind_met", "13(1)(b)")
    elif facts.repayment_claim_sent is None:
        add("kind", "unknown", "kind_unknown", "13(1)(b)")
    else:
        add("kind", "not_met", "kind_note", "13(1)(b)")

    if data.answer != "PAID":
        above = denied > MAX_AWARD
        add("amount", "note" if above else "met", "amount_note" if above else "amount_met", "17(3)(ii)", denied=f"{denied:,.2f}")

    verdict = _verdict(conditions, data.answer == "PAID")
    waiting = verdict == "NOT_YET" and data.answer == "NOTHING_YET" and times.opens_on is not None and today < times.opens_on
    dated = verdict not in ("CANNOT", "NOTHING_LEFT")
    note = None
    if dated and times.safer_by and times.counted_from:
        note = " ".join([
            say(SAFER, times.counted_from, language, day=times.safer_by.isoformat()),
            say(SAFER, "past" if today > times.safer_by else "ahead", language),
        ])
    return OmbudsmanCheck(
        verdict=verdict,
        summary=say(SUMMARY, verdict, language),
        conditions=conditions,
        opens_on=times.opens_on.isoformat() if waiting and times.opens_on else None,
        file_by=times.file_by.isoformat() if dated and times.file_by else None,
        safer_by=times.safer_by.isoformat() if note and times.safer_by else None,
        safer_note=note,
        source=OMBUDSMAN_SOURCE,
    )
