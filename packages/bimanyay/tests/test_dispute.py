"""Plan item I6: one case goes from the rejection letter to the Ombudsman statement, one step at a time (ADR-076)."""

import re
from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from bimanyay import dispute_wording, evidence, hearing_wording
from bimanyay.dispute import plan_dispute
from bimanyay.dispute_models import DisputeInput
from bimanyay.dispute_papers import papers_for

TODAY = date(2026, 12, 29)
BASE = dict(
    policy_number="SYN-100", insurer_name="Synthetic Insurer", policy_age_years=6, claimed_amount=100000,
    denied_or_deducted_amount=60000, denial_category="PED_NON_DISCLOSURE", denial_reason_raw="Pre-existing disease not disclosed.",
    diagnosis="synthetic condition", fraud_alleged=False, policy_clause_cited=True, claim_number="CLM-1", insurer_letter_date="2026-10-04",
)
NEW = {"denial_category": "WAITING_PERIOD", "denial_reason_raw": "The disease falls in the waiting period.", "insurer_letter_date": "2026-11-20"}


def case(now=None, **kw):
    return DisputeInput(earlier=BASE, now={**BASE, **(now or {})}, **kw)


def plan(now=None, language="en", today=TODAY, **kw):
    return plan_dispute(case(now, **kw), language, today)


REFUSED = dict(complaint_sent_on="2026-10-10", answer="REFUSED", answer_on="2026-11-20")
SILENT = dict(complaint_sent_on="2026-10-10")


def kinds(result):
    return [letter.kind for letter in result.letters]


def text_of(result, kind):
    return next(letter.text for letter in result.letters if letter.kind == kind)


def test_one_case_goes_from_the_letter_to_the_ombudsman_statement():
    first = plan()
    assert (first.step.kind, kinds(first), first.questions) == ("SEND_COMPLAINT", ["COMPLAINT"], ["complaint_sent_on"])
    waiting = plan(today=date(2026, 10, 20), **SILENT)
    assert (waiting.step.kind, waiting.step.on, waiting.letters) == ("WAIT_FOR_INSURER", "2026-10-24", [])
    portal = plan(today=date(2026, 10, 25), **SILENT)
    assert (portal.step.kind, portal.step.on) == ("BIMA_BHAROSA", "2026-11-11")
    assert kinds(portal)[0] == "BIMA_BHAROSA" and "2026-10-10" in text_of(portal, "BIMA_BHAROSA")
    asked = plan(**REFUSED)
    assert (asked.step.kind, asked.questions) == ("ANSWER_QUESTIONS", ["court_case", "state"])
    assert "OMBUDSMAN_STATEMENT" not in kinds(asked) and asked.hearing is None
    ready = plan(**REFUSED, court_case=False, state="Goa")
    assert (ready.step.kind, ready.step.on, ready.questions) == ("OMBUDSMAN", "2027-11-20", [])
    assert kinds(ready) == ["OMBUDSMAN_STATEMENT", "INSURER_REPLY"]
    assert ready.office.offices[0].centre == "Pune" and ready.hearing


def test_the_last_day_of_the_fourteen_still_belongs_to_the_insurer():
    assert plan(today=date(2026, 10, 24), **SILENT).step.kind == "WAIT_FOR_INSURER"
    assert plan(today=date(2026, 10, 25), **SILENT).step.kind == "BIMA_BHAROSA"


def test_silence_for_more_than_one_month_opens_the_ombudsman():
    assert plan(today=date(2026, 11, 10), **SILENT, court_case=False).step.kind == "BIMA_BHAROSA"
    opened = plan(today=date(2026, 11, 11), **SILENT, court_case=False)
    assert opened.step.kind == "OMBUDSMAN"
    assert "no answer up to 2026-11-11" in text_of(opened, "OMBUDSMAN_STATEMENT")


def test_a_changed_reason_is_asked_about_before_any_letter_uses_it():
    result = plan(NEW, **REFUSED, court_case=False)
    assert (result.step.kind, result.questions, result.letters, result.hearing) == ("SAY_IF_REASON_IS_NEW", ["new_reason"], [], None)
    assert result.new_reason and result.new_reason.first != result.new_reason.now


def test_a_new_reason_is_answered_first_and_never_blocks_the_ombudsman():
    result = plan(NEW, **REFUSED, new_reason=True, court_case=False, state="Goa")
    assert result.step.kind == "ANSWER_NEW_REASON"
    assert kinds(result) == ["INSURER_REPLY", "OMBUDSMAN_STATEMENT"]
    statement = text_of(result, "OMBUDSMAN_STATEMENT")
    assert "not disclosed" in statement and "waiting period" in statement and "a new reason" in statement
    assert result.hearing


def test_a_new_reason_also_asks_what_the_ombudsman_path_still_needs():
    result = plan(NEW, **REFUSED, new_reason=True)
    assert result.questions == ["court_case", "state"] and kinds(result) == ["INSURER_REPLY"]


def test_other_words_for_the_same_reason_do_not_count_as_new_when_the_person_says_so():
    result = plan({"denial_reason_raw": "Non-disclosure of an earlier disease."}, **REFUSED, new_reason=False, court_case=False)
    assert result.step.kind == "OMBUDSMAN" and result.new_reason is None
    assert "a new reason" not in text_of(result, "OMBUDSMAN_STATEMENT")


def test_a_request_for_papers_gets_a_reply_that_encloses_only_what_the_person_has():
    result = plan(
        complaint_sent_on="2026-10-10", answer="ASKED_FOR_PAPERS", answer_on="2026-11-20", papers_asked_for=["Discharge summary", "Indoor case papers"],
        papers_wanted_by="2027-01-05", papers_held=["asked:Discharge summary"],
    )
    assert (result.step.kind, result.step.on, kinds(result)) == ("SEND_PAPERS", "2027-01-05", ["INSURER_REPLY"])
    held = {p.what: p.held for p in result.papers}
    assert held["Discharge summary"] is True and held["Indoor case papers"] is False
    reply = text_of(result, "INSURER_REPLY")
    assert reply.index("Discharge summary") < reply.index("Indoor case papers")
    assert result.ombudsman.verdict == "NOT_YET"


def test_full_payment_and_another_case_end_the_path_without_a_letter():
    paid = plan({"denied_or_deducted_amount": 0}, complaint_sent_on="2026-10-10", answer="PAID", answer_on="2026-11-20")
    assert (paid.step.kind, paid.ombudsman.verdict, paid.letters, paid.hearing) == ("CHECK_PAYMENT", "NOTHING_LEFT", [], None)
    court = plan(**REFUSED, court_case=True)
    assert (court.step.kind, court.ombudsman.verdict, court.letters, court.hearing) == ("OTHER_CASE_RUNNING", "CANNOT", [], None)


def test_a_late_complaint_leaves_room_for_the_reason_and_says_it_may_be_refused():
    late = plan(today=date(2027, 11, 21), **REFUSED, court_case=False)
    assert (late.step.kind, late.ombudsman.verdict) == ("OMBUDSMAN_LATE", "LATE")
    assert "[WHY THE COMPLAINT IS LATE]" in text_of(late, "OMBUDSMAN_STATEMENT")
    assert "may refuse" in late.ombudsman.summary
    assert "[WHY" not in text_of(plan(today=date(2027, 11, 20), **REFUSED, court_case=False), "OMBUDSMAN_STATEMENT")


def test_the_statement_has_what_rule_14_2_asks_for_and_lists_only_papers_held():
    statement = text_of(plan(**REFUSED, court_case=False, papers_held=["my_complaint"]), "OMBUDSMAN_STATEMENT")
    for wanted in ("[YOUR ADDRESS]", "[BRANCH OR OFFICE OF THE INSURER]", "SYN-100", "CLM-1", "2026-10-10", "2026-11-20", "Papers enclosed", "[SIGNATURE]"):
        assert wanted in statement, wanted
    assert "A copy of the complaint" in statement and "Proof of the day" not in statement
    numbers = [int(n) for n in re.findall(r"^(\d+)\. ", statement.split("Papers enclosed")[0], re.M)]
    assert numbers == list(range(1, len(numbers) + 1)), numbers


def test_cashless_refused_needs_a_claim_for_repayment_first():
    cashless = {"denial_category": "CASHLESS_REFUSED"}
    def run(sent):
        both = {**BASE, **cashless, "repayment_claim_sent": sent}
        return plan_dispute(DisputeInput(earlier=both, now=both, **REFUSED, court_case=False), "en", TODAY)
    assert run(None).questions[0] == "repayment_claim_sent"
    assert run(False).step.kind == "SEND_REPAYMENT_CLAIM"
    assert run(True).step.kind == "OMBUDSMAN"


@pytest.mark.parametrize("change, words", [
    (dict(answer="REFUSED"), "date you sent your complaint"),
    (dict(answer="REFUSED", complaint_sent_on="2026-10-10"), "date you received"),
    (dict(answer="REFUSED", complaint_sent_on="2026-10-10", answer_on="2026-10-01"), "cannot be older"),
    (dict(answer_on="2026-10-10"), "Say what the answer was"),
    (dict(complaint_sent_on=(date.today() + timedelta(days=3)).isoformat()), "in the future"),
    (dict(complaint_sent_on="10-10-2026"), "real calendar date"),
    (dict(**REFUSED, new_reason=True), "Type the insurer's new reason"),
    (dict(state="Bombay"), "Input should be"),
    (dict(papers_asked_for=["x" * 201]), "200 characters"),
])
def test_facts_that_do_not_fit_together_are_refused(change, words):
    with pytest.raises(ValidationError, match=words):
        case(**change)


def test_another_policy_is_never_mixed_in():
    with pytest.raises(ValidationError, match="same policy and insurer"):
        case({"policy_number": "SYN-999"})


SITUATIONS = [
    ({}, {}, TODAY), ({}, SILENT, date(2026, 10, 12)), ({}, SILENT, date(2026, 10, 26)), ({}, {**SILENT, "court_case": False}, TODAY),
    (NEW, {**REFUSED, "new_reason": True, "court_case": False, "state": "Maharashtra"}, TODAY), (NEW, REFUSED, TODAY),
    ({}, {**REFUSED, "court_case": False}, date(2027, 12, 1)), ({}, {**REFUSED, "court_case": True}, TODAY),
    ({"denied_or_deducted_amount": 0}, {**REFUSED, "answer": "PAID"}, TODAY),
    ({"denied_or_deducted_amount": 20000}, {**REFUSED, "answer": "PART_PAID", "court_case": False}, TODAY),
    ({}, {**REFUSED, "answer": "ASKED_FOR_PAPERS", "papers_asked_for": ["Bill"]}, TODAY),
]


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
@pytest.mark.parametrize("now, facts, today", SITUATIONS)
def test_no_situation_promises_an_outcome_or_leaves_a_gap_in_the_text(now, facts, today, language):
    shown = plan(now, language, today, **facts).model_dump_json()
    assert not re.search(r"\{\w+\}", shown), "an unfilled placeholder"
    assert not re.search(r"(?i)will win|you will get|guarantee|chance of success|success rate|\d+ ?% (chance|likely)", shown)


def test_the_language_changes_the_words_and_nothing_else():
    english, hindi = (plan(**REFUSED, court_case=False, state="Goa", language=lang) for lang in ("en", "hi"))
    assert english.step.title != hindi.step.title
    assert (english.step.kind, english.step.on, kinds(english), english.office.offices) == (hindi.step.kind, hindi.step.on, kinds(hindi), hindi.office.offices)


def test_every_text_has_three_languages_with_the_same_blanks():
    def tables(module):
        for name, table in vars(module).items():
            if name.isupper() and isinstance(table, dict):
                rows = table.items() if all(isinstance(v, dict) for v in table.values()) else [(name, table)]
                yield from ((f"{name}.{key}", row) for key, row in rows)
    for where, row in [*tables(dispute_wording), *tables(hearing_wording)]:
        assert set(row) == {"en", "hi", "mr"}, where
        blanks = [sorted(re.findall(r"\{(\w+)\}", row[lang])) for lang in ("en", "hi", "mr")]
        assert blanks[0] == blanks[1] == blanks[2], where


def test_the_statement_keeps_the_ground_that_answers_the_first_reason():
    statement = text_of(plan(NEW, **REFUSED, new_reason=True, court_case=False), "OMBUDSMAN_STATEMENT")
    assert "To the first reason: Chapter I, paragraph 13" in statement
    assert "To the first reason" not in text_of(plan(**REFUSED, court_case=False), "OMBUDSMAN_STATEMENT")


def test_the_papers_are_named_so_that_the_person_can_sign_the_list():
    for item in evidence.CATEGORIES:
        for paper in papers_for("OMBUDSMAN", case({"denial_category": item}, **REFUSED), "en"):
            assert not re.search(r"\b(you|your)\b", paper.what), paper.what
