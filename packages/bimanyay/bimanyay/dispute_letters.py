"""
The letters of a dispute that already has a history (plan item I6). They are the drafts of `bimanyay.drafter` and
`bimanyay.follow_up` with what happened since, from what the person said and nothing else.
"""

from datetime import date
from typing import List, Sequence

from bimanyay import catalogue
from bimanyay.clause_auditor import audit_claim_denial
from bimanyay.dispute_models import DisputeInput, PaperItem
from bimanyay.dispute_wording import HISTORY, STATEMENT, say
from bimanyay.drafter import draft_bimabharosa_summary, draft_ombudsman_statement
from bimanyay.follow_up import FollowUpInput, FollowUpResult, ReplyKind, draft_follow_up


def newest_facts(data: DisputeInput):
    """The newest facts. Its date may be missing; the first letter's date still shows which rules had begun."""
    now = data.now if data.answer != "NOTHING_YET" else data.earlier
    return now if now.insurer_letter_date else now.model_copy(update={"insurer_letter_date": data.earlier.insurer_letter_date})


def is_new_reason(data: DisputeInput) -> bool:
    return data.answer in ("REFUSED", "PART_PAID") and data.new_reason is True


def history(data: DisputeInput, today: date, language: str) -> List[str]:
    """What happened, in date order, only from dates the person gave."""
    dated = []
    if data.earlier.insurer_letter_date:
        dated.append((data.earlier.insurer_letter_date, say(HISTORY, "first_letter", language, day=data.earlier.insurer_letter_date)))
    if data.complaint_sent_on:
        dated.append((data.complaint_sent_on, say(HISTORY, "complained", language, sent=data.complaint_sent_on)))
    if data.answer != "NOTHING_YET" and data.answer_on:
        key = f"{data.answer}_NEW" if is_new_reason(data) else data.answer
        dated.append((data.answer_on, say(HISTORY, key, language, on=data.answer_on)))
    lines = [text for _, text in sorted(dated, key=lambda one: one[0])]
    if data.answer == "NOTHING_YET" and data.complaint_sent_on:
        lines.append(say(HISTORY, "NOTHING_YET", language, today=today.isoformat()))
    return lines


def follow_up(data: DisputeInput, papers: Sequence[PaperItem], language: str) -> FollowUpResult:
    """The letter back to the insurer."""
    kinds: dict[str, ReplyKind] = {"NOTHING_YET": "NO_REPLY", "ASKED_FOR_PAPERS": "ASKED_FOR_PAPERS", "PART_PAID": "PART_PAID"}
    kind = kinds.get(data.answer, "NEW_REASON" if is_new_reason(data) else "REJECTED_AGAIN")
    asked = data.answer == "ASKED_FOR_PAPERS"
    return draft_follow_up(
        FollowUpInput(
            earlier=data.earlier,
            now=data.now if data.answer != "NOTHING_YET" else data.earlier,
            reply_kind=kind,
            first_appeal_date=data.complaint_sent_on,
            reply_date=data.answer_on,
            papers_enclosed=[p.what for p in papers if p.held] if asked else [],
            papers_to_follow=[p.what for p in papers if not p.held] if asked else [],
        ),
        language=language,
    )


def portal_text(data: DisputeInput, today: date, language: str) -> str:
    """For Bima Bharosa, with the day of the complaint to the insurer."""
    facts = newest_facts(data)
    happened = " ".join(history(data, today, language)[-2:])
    return draft_bimabharosa_summary(facts, audit_claim_denial(facts, language=language), language=language, happened=happened)


def ombudsman_statement(data: DisputeInput, papers: Sequence[PaperItem], today: date, late: bool, language: str) -> str:
    """The statement of facts, with what rule 14(2) asks for: the facts, the insurer's office, the papers and the relief."""
    facts = newest_facts(data)
    finding = audit_claim_denial(facts, language=language)
    parts = [draft_ombudsman_statement(facts, finding, language=language).rstrip("\n")]
    reasons = [say(STATEMENT, "first_reason", language, reason=data.earlier.denial_reason_raw)]
    if is_new_reason(data):
        reasons.append(say(STATEMENT, "new_reason", language, reason=data.now.denial_reason_raw))
        used = {v.clause_reference for v in finding.violations}
        first = audit_claim_denial(data.earlier, language=language).violations
        reasons += [
            say(STATEMENT, "first_ground", language, rule=f"{v.clause_reference} ({v.statute_or_circular}): {v.violation_summary}")
            for v in first if v.clause_reference not in used
        ]
    elif data.answer != "NOTHING_YET":
        reasons = [f'"{facts.denial_reason_raw}"']
    if facts.policy_clause_text:
        reasons.append(catalogue.clause_line(facts.policy_clause_text, language))
    parts.append(say(STATEMENT, "reasons", language) + "\n" + "\n".join(reasons))
    parts.append(say(STATEMENT, "history", language) + "\n" + "\n".join(f"- {line}" for line in history(data, today, language)))
    parts.append(say(STATEMENT, "places", language))
    if data.court_case is False:
        parts.append(say(STATEMENT, "no_court", language))
    if late:
        parts.append(say(STATEMENT, "late", language))
    held = [p.what for p in papers if p.held]
    if held:
        parts.append(say(STATEMENT, "enclosed", language) + "\n" + "\n".join(f"{n}. {what}" for n, what in enumerate(held, 1)))
    parts.append(say(STATEMENT, "sign", language))
    return "\n\n".join(parts) + "\n"
