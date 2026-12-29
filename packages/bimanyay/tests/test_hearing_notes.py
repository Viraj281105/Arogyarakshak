"""Plan item I6: notes for a hearing hold only facts the person checked, and a rule only when the audit found one."""

from bimanyay import evidence
from bimanyay.hearing_notes import MAX_REASON, hearing_notes
from bimanyay.hearing_wording import BY_TYPE
from test_dispute import NEW, REFUSED, SILENT, TODAY, case


def notes(now=None, language="en", **kw):
    return hearing_notes(case(now, **kw), language, TODAY)


def lines(n, heading):
    return next(s.lines for s in n.sections if s.heading == heading)


def test_the_page_has_the_case_in_date_order_and_the_papers_held_and_missing():
    n = notes(**REFUSED, papers_held=["my_complaint"])
    happened = lines(n, "What happened")
    assert [d for line in happened for d in ("2026-10-04", "2026-10-10", "2026-11-20") if d in line] == ["2026-10-04", "2026-10-10", "2026-11-20"]
    papers = lines(n, "My papers, in this order")
    assert papers[0].startswith("1. A copy of the complaint") and papers[-1].startswith("Not there yet:")


def test_a_rule_is_named_only_when_the_audit_found_a_ground():
    assert any(line.startswith("Rule:") for line in lines(notes(**REFUSED), "My answer"))
    without = lines(notes({"fraud_alleged": True}, **REFUSED), "My answer")
    assert without == [without[0]] and without[0].startswith("Our rules found no ground")


def test_both_reasons_stand_beside_each_other_when_there_is_a_new_one():
    n = notes(NEW, **REFUSED, new_reason=True)
    reasons = lines(n, "The insurer's reason")
    assert reasons[0].startswith("First letter:") and reasons[1].startswith("New reason")
    assert len(n.sections[-1].lines) > len(notes(**REFUSED).sections[-1].lines)


def test_a_long_reason_is_shortened_and_marked():
    long = notes({"denial_reason_raw": "word " * 400}, **REFUSED, new_reason=False)
    quoted = lines(long, "The insurer's reason")[0]
    assert len(quoted) < MAX_REASON + 60 and "the rest is in the letter" in quoted


def test_silence_has_its_own_question_and_the_page_says_it_is_no_advice():
    n = notes(**SILENT)
    assert n.sections[-1].lines != notes(**REFUSED).sections[-1].lines
    assert "not legal advice" in n.about and "not an official one" in n.sections[-1].heading and "15(4)" in n.footer


def test_every_type_of_rejection_has_a_question():
    assert set(BY_TYPE) == set(evidence.CATEGORIES)
