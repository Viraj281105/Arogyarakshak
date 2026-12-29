"""
A dispute after the first complaint: the one next step, its letter and papers, and the Ombudsman's conditions (plan item I6, ADR-076).

The step follows from what the person said the insurer answered and from the calendar. When a fact is missing that decides the
step, the step is to give that fact.
"""

from datetime import date, timedelta
from typing import List, Optional, Tuple

from bimanyay import catalogue, evidence
from bimanyay.clause_auditor import audit_claim_denial, category_key
from bimanyay.dispute_letters import follow_up, is_new_reason, newest_facts, ombudsman_statement, portal_text
from bimanyay.dispute_models import (
    DisputeInput, DisputeLetter, DisputePlan, DisputeQuestion, DisputeStep, NewReason, OmbudsmanCheck, PaperItem, StepKind, reason_changed,
)
from bimanyay.dispute_wording import HOW_TO_GET, ON_MEANS, PAPERS, STEPS, WHOEVER_ISSUED, WHY, say
from bimanyay.drafter import draft_gro_appeal_letter
from bimanyay.letter_facts import types_the_reason_names
from bimanyay.models import GrievanceTrackerResponse
from bimanyay.ombudsman_check import check_ombudsman
from bimanyay.ombudsman_offices import office_for
from bimanyay.tracker import GRO_DAYS, calculate_grievance_timeline, india_today

_AT_THE_OMBUDSMAN = ("ANSWER_QUESTIONS", "SEND_REPAYMENT_CLAIM", "OMBUDSMAN", "OMBUDSMAN_LATE")
_TIER = {"BIMA_BHAROSA": "LEVEL_2_BIMA_BHAROSA", **{step: "LEVEL_3_OMBUDSMAN" for step in _AT_THE_OMBUDSMAN}}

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


def papers_for(step: StepKind, data: DisputeInput, language: str = "en") -> List[PaperItem]:
    """What goes with this step, in the order to put it in. `held` is only what the person said."""
    answered = data.answer != "NOTHING_YET"
    of_type = evidence.items_for(newest_facts(data).denial_category)
    mine = [("my_complaint", "you"), ("proof_sent", "you")]
    answer = [("insurer_answer", "you")] if answered else []
    if step == "SEND_COMPLAINT":
        pairs = of_type
    elif step == "WAIT_FOR_INSURER":
        pairs = mine
    elif step == "BIMA_BHAROSA":
        pairs = [("letter", "you"), *mine, ("policy", "insurer")]
    elif step == "SEND_PAPERS":
        pairs = [*answer, *(of_type if not data.papers_asked_for else [])]
    elif step == "ANSWER_NEW_REASON":
        pairs = [*answer, ("my_complaint", "you"), *of_type]
    elif step in ("CHECK_PAYMENT", "OTHER_CASE_RUNNING"):
        pairs = answer
    else:
        first = evidence.items_for(data.earlier.denial_category) if is_new_reason(data) else []
        pairs = [("letter", "you"), *mine, *answer, *of_type, *first]

    lang = catalogue.normalise_language(language)
    held = set(data.papers_held)
    papers = [
        PaperItem(
            key=key, what=PAPERS[key][lang] if key in PAPERS else evidence.item_text(key, lang), from_whom=evidence.WHO[who][lang],
            how_to_get=say(HOW_TO_GET, who, lang), held=key in held,
        )
        for key, who in dict.fromkeys(pairs)
    ]
    if step == "SEND_PAPERS":
        papers += [
            PaperItem(key=f"asked:{name}", what=name, from_whom=WHOEVER_ISSUED[lang], how_to_get=say(HOW_TO_GET, "named_by_insurer", lang), held=f"asked:{name}" in held)
            for name in data.papers_asked_for
        ]
    return papers


def _letter(step: StepKind, data: DisputeInput, papers: List[PaperItem], back: Optional[str], today: date, language: str) -> Optional[DisputeLetter]:
    if step == "SEND_COMPLAINT":
        facts = newest_facts(data)
        return DisputeLetter(kind="COMPLAINT", text=draft_gro_appeal_letter(facts, audit_claim_denial(facts, language=language), language=language))
    if step == "BIMA_BHAROSA":
        return DisputeLetter(kind="BIMA_BHAROSA", text=portal_text(data, today, language))
    if step in ("SEND_PAPERS", "ANSWER_NEW_REASON") and back:
        return DisputeLetter(kind="INSURER_REPLY", text=back)
    if step in ("OMBUDSMAN", "OMBUDSMAN_LATE"):
        return DisputeLetter(kind="OMBUDSMAN_STATEMENT", text=ombudsman_statement(data, papers, today, step == "OMBUDSMAN_LATE", language))
    return None


def _new_reason(data: DisputeInput, language: str) -> Optional[NewReason]:
    if data.answer not in ("REFUSED", "PART_PAID") or data.new_reason is False or not reason_changed(data.earlier, data.now):
        return None
    types = types_the_reason_names(data.now, category_key(data.now.denial_category))
    return NewReason(first=data.earlier.denial_reason_raw, now=data.now.denial_reason_raw, looks_like=[catalogue.type_names([one], language) for one in types])


def timeline_for(data: DisputeInput, step: StepKind, today: date, language: str = "en") -> Optional[GrievanceTrackerResponse]:
    """The deadlines of the tracker, counted from the insurer's answer once there is one that refuses."""
    if data.complaint_sent_on is None or step in ("CHECK_PAYMENT", "OTHER_CASE_RUNNING"):
        return None
    refused = data.answer in ("REFUSED", "PART_PAID")
    return calculate_grievance_timeline(
        insurer_name=data.now.insurer_name, date_initiated=data.complaint_sent_on, claim_number=newest_facts(data).claim_number or data.earlier.claim_number,
        current_tier=_TIER.get(step, "LEVEL_1_GRO"), insurer_reply_date=data.answer_on if refused else data.earlier.insurer_letter_date,
        language=language, today=today,
    )


def plan_dispute(data: DisputeInput, language: str = "en", today: Optional[date] = None) -> DisputePlan:
    today = today or india_today()
    check = check_ombudsman(data, today, language)
    step, on, on_means = _next(data, check, today)
    papers = papers_for(step, data, language)
    # Nothing to answer before the complaint, after full payment or beside another case; a reason not yet settled comes first.
    can_write = data.complaint_sent_on is not None and step not in ("CHECK_PAYMENT", "OTHER_CASE_RUNNING", "SAY_IF_REASON_IS_NEW", "WAIT_FOR_INSURER")
    back = follow_up(data, papers, language) if can_write else None
    return DisputePlan(
        step=DisputeStep(
            kind=step, title=say(STEPS, step, language), why=say(WHY, step, language),
            on=on, on_means=say(ON_MEANS, on_means, language) if on and on_means else None,
        ),
        questions=_questions(step, data, check),
        letter=_letter(step, data, papers, back.letter if back else None, today, language),
        new_reason=_new_reason(data, language),
        follow_up=back,
        papers=papers,
        ombudsman=check,
        office=office_for(data.state, language),
        timeline=timeline_for(data, step, today, language),
    )
