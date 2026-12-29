"""
The words of the one-page hearing sheet (plan item I6, ADR-076): only facts the person checked, and a rule only when the audit
found one. No promise and no advice. The app shows the page and the browser prints it, so nothing is written to a file here.
"""

from datetime import date
from typing import List

from bimanyay import catalogue
from bimanyay.clause_auditor import Finding, audit_claim_denial, category_key
from bimanyay.dispute_letters import history, is_new_reason, newest_facts
from bimanyay.dispute_models import DisputeInput, HearingNotes, HearingSection
from bimanyay.dispute_papers import papers_for
from bimanyay.dispute_wording import say
from bimanyay.hearing_wording import BY_TYPE, COMMON, HEADINGS, LINES, NEW_REASON, SILENT

MAX_REASON = 420  # characters of a quoted reason on the page; the mark says that there is more


def _quoted(reason: str, language: str) -> str:
    text = " ".join(reason.split())
    return text if len(text) <= MAX_REASON else text[:MAX_REASON].rsplit(" ", 1)[0] + "…" + say(LINES, "shortened", language)


def _rules(finding: Finding) -> List[str]:
    return [f"{v.clause_reference}, {v.statute_or_circular}" for v in finding.violations] if finding.outcome == "GROUNDS_FOUND" else []


def _answer(data: DisputeInput, language: str) -> List[str]:
    finding = audit_claim_denial(newest_facts(data), language=language)
    rules = _rules(finding)
    lines = [finding.grounds, *(say(LINES, "rule", language, rule=rule) for rule in rules)] if rules else [say(LINES, "no_ground", language)]
    if is_new_reason(data):
        first = audit_claim_denial(data.earlier, language=language)
        lines += [say(LINES, "earlier_answer", language, rule=rule) for rule in _rules(first) if rule not in rules]
    return lines


def _questions(data: DisputeInput, language: str) -> List[str]:
    lang = catalogue.normalise_language(language)
    asked = [COMMON["when"][lang]]
    asked.append(SILENT[lang] if data.answer == "NOTHING_YET" else COMMON["disagree"][lang])
    if is_new_reason(data):
        asked.append(NEW_REASON[lang])
    types = [data.earlier.denial_category, newest_facts(data).denial_category] if is_new_reason(data) else [newest_facts(data).denial_category]
    asked += [BY_TYPE[t][lang] for t in dict.fromkeys(category_key(one) for one in types) if t in BY_TYPE]
    return asked + [COMMON["amount"][lang], COMMON["elsewhere"][lang]]


def hearing_notes(data: DisputeInput, language: str, today: date) -> HearingNotes:
    facts = newest_facts(data)

    case = [say(LINES, "insurer", language, insurer=facts.insurer_name, policy=facts.policy_number)]
    claim = facts.claim_number or data.earlier.claim_number
    if claim:
        case.append(say(LINES, "claim", language, claim=claim))
    case.append(say(LINES, "treatment", language, diagnosis=facts.diagnosis))

    money = [say(LINES, "claimed", language, amount=f"{facts.claimed_amount:,.2f}")]
    if facts.paid_amount is not None:
        money.append(say(LINES, "paid", language, amount=f"{facts.paid_amount:,.2f}"))
    money.append(say(LINES, "disputed", language, amount=f"{facts.denied_or_deducted_amount:,.2f}"))

    if is_new_reason(data):
        reasons = [
            say(LINES, "first_reason", language, reason=_quoted(data.earlier.denial_reason_raw, language)),
            say(LINES, "new_reason", language, reason=_quoted(facts.denial_reason_raw, language)),
        ]
    else:
        reasons = [say(LINES, "one_reason", language, reason=_quoted(facts.denial_reason_raw, language))]
    if facts.policy_clause_text:
        reasons.append(catalogue.clause_line(facts.policy_clause_text, language))

    papers = papers_for("OMBUDSMAN", data, language)
    held = [p.what for p in papers if p.held]
    missing = [p.what for p in papers if not p.held]
    paper_lines = [f"{n}. {what}" for n, what in enumerate(held, 1)] or [say(HEADINGS, "no_papers", language)]
    if missing:
        paper_lines.append(say(HEADINGS, "missing", language, papers="; ".join(missing)))

    def section(key: str, lines: List[str]) -> HearingSection:
        return HearingSection(heading=say(HEADINGS, key, language), lines=lines)

    return HearingNotes(
        title=say(HEADINGS, "title", language),
        about=say(HEADINGS, "about", language, today=today.isoformat()),
        sections=[
            section("case", [" ".join(case)]),
            section("happened", [f"- {line}" for line in history(data, today, language)]),
            section("money", [" | ".join(money)]),
            section("reason", reasons),
            section("answer", _answer(data, language)),
            section("papers", paper_lines),
            section("questions", [f"{n}. {q}" for n, q in enumerate(_questions(data, language), 1)]),
        ],
        footer=say(HEADINGS, "hearing", language),
    )
