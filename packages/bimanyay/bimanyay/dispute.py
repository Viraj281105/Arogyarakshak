"""
A dispute after the first complaint: the one next step, its letter and papers, and the Ombudsman's conditions (plan item I6, ADR-076).

The step follows from what the person said the insurer answered and from the calendar. When a fact is missing that decides the
step, the step is to give that fact.
"""

from datetime import date, timedelta
from typing import List, Optional, Tuple

from bimanyay import catalogue
from bimanyay.clause_auditor import audit_claim_denial, category_key
from bimanyay.dispute_letters import follow_up, newest_facts, ombudsman_statement, portal_text
from bimanyay.dispute_models import (
    DisputeInput, DisputeLetter, DisputePlan, DisputeQuestion, DisputeStep, NewReason, OmbudsmanCheck, PaperItem, StepKind, reason_changed,
)
from bimanyay.dispute_papers import papers_for
from bimanyay.dispute_wording import ON_MEANS, STEPS, WHY, say
from bimanyay.drafter import draft_gro_appeal_letter
from bimanyay.follow_up import FollowUpResult
from bimanyay.hearing_notes import hearing_notes
from bimanyay.letter_facts import types_the_reason_names
from bimanyay.ombudsman_check import check_ombudsman
from bimanyay.ombudsman_offices import office_for
from bimanyay.tracker import GRO_DAYS, india_today

_AT_THE_OMBUDSMAN = ("ANSWER_NEW_REASON", "ANSWER_QUESTIONS", "SEND_REPAYMENT_CLAIM", "OMBUDSMAN", "OMBUDSMAN_LATE")

Dated = Tuple[StepKind, Optional[str], Optional[str]]  # the step, its date, what the date is


def _ombudsman_step(check: OmbudsmanCheck) -> Dated:
    if any(c.key == "kind" and c.state == "not_met" for c in check.conditions):
        return "SEND_REPAYMENT_CLAIM", check.file_by, "file_by"
    if check.verdict == "NEEDS_ANSWERS":
        return "ANSWER_QUESTIONS", check.file_by, "file_by"
    if check.verdict == "LATE":
        return "OMBUDSMAN_LATE", check.file_by, "year_ended"
    return "OMBUDSMAN", check.file_by, "file_by"


def _next(data: DisputeInput, check: OmbudsmanCheck, today: date) -> Dated:
    if data.answer == "PAID":
        return "CHECK_PAYMENT", None, None
    if data.court_case:
        return "OTHER_CASE_RUNNING", None, None
    if data.complaint_sent_on is None:
        return "SEND_COMPLAINT", None, None
    if data.answer == "ASKED_FOR_PAPERS":
        return "SEND_PAPERS", data.papers_wanted_by, "papers_wanted_by"
    if data.answer == "NOTHING_YET":
        due = date.fromisoformat(data.complaint_sent_on) + timedelta(days=GRO_DAYS)
        if today <= due:
            return "WAIT_FOR_INSURER", due.isoformat(), "answer_due"
        if check.opens_on:
            return "BIMA_BHAROSA", check.opens_on, "ombudsman_opens"
        return _ombudsman_step(check)
    if data.new_reason is None and reason_changed(data.earlier, data.now):
        return "SAY_IF_REASON_IS_NEW", check.file_by, "file_by"
    late = check.file_by is not None and today.isoformat() > check.file_by
    if data.new_reason and not late:
        return "ANSWER_NEW_REASON", check.file_by, "file_by"
    return _ombudsman_step(check)


def _questions(step: StepKind, data: DisputeInput, check: OmbudsmanCheck) -> List[DisputeQuestion]:
    found: List[DisputeQuestion] = []
    if step == "SEND_COMPLAINT":
        found.append("complaint_sent_on")
    if step == "SAY_IF_REASON_IS_NEW":
        found.append("new_reason")
    if step in _AT_THE_OMBUDSMAN:
        unknown = {c.key for c in check.conditions if c.state == "unknown"}
        if "kind" in unknown:
            found.append("repayment_claim_sent")
        if "court" in unknown:
            found.append("court_case")
        if data.state is None:
            found.append("state")
    return found


def _letters(step: StepKind, data: DisputeInput, papers: List[PaperItem], back: Optional[FollowUpResult], statement: bool, today: date, language: str) -> List[DisputeLetter]:
    """The step's own letter first. The statement follows as soon as the Ombudsman could take the case, also beside a reply to a new reason."""
    if step == "SEND_COMPLAINT":
        facts = newest_facts(data)
        return [DisputeLetter(kind="COMPLAINT", text=draft_gro_appeal_letter(facts, audit_claim_denial(facts, language=language), language=language))]
    reply = [DisputeLetter(kind="INSURER_REPLY", text=back.letter)] if back else []
    if step == "BIMA_BHAROSA":
        return [DisputeLetter(kind="BIMA_BHAROSA", text=portal_text(data, today, language)), *reply]
    if not statement:
        return reply
    late = step == "OMBUDSMAN_LATE"
    to_the_office = DisputeLetter(kind="OMBUDSMAN_STATEMENT", text=ombudsman_statement(data, papers_for("OMBUDSMAN", data, language), today, late, language))
    return [*reply, to_the_office] if step == "ANSWER_NEW_REASON" else [to_the_office, *reply]


def _new_reason(data: DisputeInput, language: str) -> Optional[NewReason]:
    if data.answer not in ("REFUSED", "PART_PAID") or data.new_reason is False or not reason_changed(data.earlier, data.now):
        return None
    types = types_the_reason_names(data.now, category_key(data.now.denial_category))
    return NewReason(first=data.earlier.denial_reason_raw, now=data.now.denial_reason_raw, looks_like=[catalogue.type_names([one], language) for one in types])


def plan_dispute(data: DisputeInput, language: str = "en", today: Optional[date] = None) -> DisputePlan:
    today = today or india_today()
    check = check_ombudsman(data, today, language)
    step, on, on_means = _next(data, check, today)
    papers = papers_for(step, data, language)
    # Nothing to answer before the complaint, after full payment or beside another case; a reason not yet settled comes first.
    can_write = data.complaint_sent_on is not None and step not in ("CHECK_PAYMENT", "OTHER_CASE_RUNNING", "SAY_IF_REASON_IS_NEW", "WAIT_FOR_INSURER")
    back = follow_up(data, papers, language) if can_write else None
    can_file = check.verdict in ("CONDITIONS_MET", "LATE") and step != "SAY_IF_REASON_IS_NEW"
    return DisputePlan(
        step=DisputeStep(
            kind=step, title=say(STEPS, step, language), why=say(WHY, step, language),
            on=on, on_means=say(ON_MEANS, on_means, language) if on and on_means else None,
        ),
        questions=_questions(step, data, check),
        letters=_letters(step, data, papers, back, can_file, today, language),
        new_reason=_new_reason(data, language),
        changes=back.changes if back else [],
        no_longer_relied_on=back.no_longer_relied_on if back else [],
        papers=papers,
        ombudsman=check,
        office=office_for(data.state, language),
        hearing=hearing_notes(data, language, today) if can_file else None,
    )
