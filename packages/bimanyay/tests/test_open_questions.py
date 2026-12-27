"""Only the facts that can still change the result are asked, one after the other (ADR-060)."""

from datetime import date
from itertools import product

import pytest

from bimanyay import analyze_insurance_denial, audit_claim_denial
from bimanyay.dated_rules import RULES
from bimanyay.models import ClaimDenialInput
from bimanyay.open_questions import open_questions

FOUND, MORE = "GROUNDS_FOUND", "NEEDS_MORE_INFORMATION"
CATEGORIES = [
    "PED_NON_DISCLOSURE", "WAITING_PERIOD", "ROOM_RENT_CAPPING", "NON_PAYABLE_ITEMS", "MISSING_DOCUMENTS", "DELAYED_INTIMATION",
    "INVESTIGATION_ONLY", "NOT_MEDICALLY_NECESSARY", "EXCLUSION_CLAUSE", "SUB_LIMIT_OR_COPAY", "REASONABLE_CHARGES", "CASHLESS_REFUSED",
    "OTHER",
]
# Every answer a person can give, apart from "not sure".
ANSWERS = {
    "insurer_letter_date": ["2010-01-01", "2026-11-04"],
    "policy_age_years": [0.5, 2.0, 4.0, 10.0],
    "waiting_period_kind": ["INITIAL", "SPECIFIC_DISEASE", "PRE_EXISTING"],
    "treatment_after_accident": [True, False],
    "condition_declared": [True, False],
    "missing_papers_from_hospital": [True, False],
    "policy_limit_kind": ["SUB_LIMIT", "CO_PAYMENT"],
    "policy_limit_value": [10.0, 40000.0, 100000.0],
    "limit_is_only_reason": [True, False],
    "repayment_claim_sent": [True, False],
    "fraud_alleged": [True, False],
    "policy_clause_cited": [True, False],
}


def facts(category, **kw):
    base = dict(
        policy_number="SYN-1", insurer_name="Synthetic Insurer", policy_age_years=6.0, claimed_amount=100000.0,
        denied_or_deducted_amount=100000.0, denial_category=category, denial_reason_raw="Synthetic reason", diagnosis="Fever")
    return ClaimDenialInput(**{**base, **kw})


def keys(data):
    return [q.key for q in open_questions(data)]


def provisions(data):
    return {v.clause_reference + v.violation_summary for v in audit_claim_denial(data).violations}


# ---- one example for each kind of fact

def test_non_disclosure_asks_the_date_then_fraud_then_the_policy_terms():
    assert keys(facts("PED_NON_DISCLOSURE")) == ["insurer_letter_date", "fraud_alleged", "policy_clause_cited"]


def test_nothing_is_asked_when_every_answer_leads_to_the_same_result():
    known = dict(insurer_letter_date="2026-11-04", policy_clause_cited=True)
    assert keys(facts("PED_NON_DISCLOSURE", policy_age_years=2.0, **known)) == []  # under 60 months fraud decides nothing
    assert keys(facts("ROOM_RENT_CAPPING", **known)) == []
    assert keys(facts("DELAYED_INTIMATION", policy_clause_cited=True, denied_or_deducted_amount=5000.0)) == []  # a part deduction


def test_the_date_is_not_asked_once_no_dated_rule_can_apply():
    assert keys(facts("PED_NON_DISCLOSURE", fraud_alleged=True, policy_clause_cited=True)) == []


def test_an_old_letter_needs_no_answer_that_only_a_newer_rule_uses():
    assert keys(facts("PED_NON_DISCLOSURE", insurer_letter_date="2015-01-01")) == []


def test_a_waiting_period_asks_its_kind_first_and_then_what_belongs_to_it():
    known = dict(insurer_letter_date="2026-11-04", policy_clause_cited=True)
    assert keys(facts("WAITING_PERIOD", **known)) == ["waiting_period_kind"]
    assert keys(facts("WAITING_PERIOD", waiting_period_kind="PRE_EXISTING", **known)) == ["condition_declared"]
    assert keys(facts("WAITING_PERIOD", waiting_period_kind="SPECIFIC_DISEASE", policy_age_years=1.0, **known)) == ["treatment_after_accident"]


def test_a_disease_that_was_not_declared_is_worth_asking_even_when_the_wait_is_running():
    data = facts("WAITING_PERIOD", waiting_period_kind="PRE_EXISTING", policy_age_years=1.0, insurer_letter_date="2026-11-04", policy_clause_cited=True)
    assert keys(data) == ["condition_declared"]  # "no" sends the person to another type of rejection


def test_a_clause_about_another_waiting_period_reopens_the_kind():
    data = facts("WAITING_PERIOD", waiting_period_kind="INITIAL", policy_clause_text="Code Excl02", insurer_letter_date="2026-11-04")
    assert keys(data) == ["waiting_period_kind"]


def test_a_limit_is_asked_in_steps_that_make_sense():
    known = dict(insurer_letter_date="2026-11-04", policy_clause_cited=True)
    assert keys(facts("SUB_LIMIT_OR_COPAY", **known)) == ["policy_limit_kind"]
    assert keys(facts("SUB_LIMIT_OR_COPAY", policy_limit_kind="SUB_LIMIT", **known)) == ["policy_limit_value"]
    assert keys(facts("SUB_LIMIT_OR_COPAY", policy_limit_kind="SUB_LIMIT", policy_limit_value=40000, **known)) == ["limit_is_only_reason"]
    fits = facts("SUB_LIMIT_OR_COPAY", policy_limit_kind="SUB_LIMIT", policy_limit_value=40000, denied_or_deducted_amount=60000.0, **known)
    assert keys(fits) == []


def test_zero_years_of_cover_is_asked_again_only_where_the_years_count():
    known = dict(policy_age_years=0.0, insurer_letter_date="2026-11-04", policy_clause_cited=True)
    assert keys(facts("PED_NON_DISCLOSURE", fraud_alleged=False, **known)) == ["policy_age_years"]
    assert keys(facts("ROOM_RENT_CAPPING", **known)) == []


def test_a_refused_cashless_request_asks_whether_a_claim_was_sent():
    assert keys(facts("CASHLESS_REFUSED")) == ["repayment_claim_sent"]


def test_a_reason_that_reads_like_another_type_is_settled_first():
    data = facts("ROOM_RENT_CAPPING", denial_reason_raw="Claim documents were not submitted within the time limit.")
    first = open_questions(data)[0]
    assert first.key == "denial_category" and first.types[0] == "ROOM_RENT_CAPPING" and len(first.types) > 1
    assert "types" in first.model_dump() and all(q.types == [] for q in open_questions(data)[1:])


# ---- the promise, for every type and every combination of known and unknown facts

def situations():
    yes_no_unknown = [None, True, False]
    for category in CATEGORIES:
        specific = {
            "WAITING_PERIOD": [
                dict(waiting_period_kind=k, treatment_after_accident=a, condition_declared=d, policy_age_years=y)
                for k, a, d, y in product([None, "INITIAL", "SPECIFIC_DISEASE", "PRE_EXISTING"], yes_no_unknown, yes_no_unknown, [0.0, 0.5, 4.0])],
            "SUB_LIMIT_OR_COPAY": [
                dict(policy_limit_kind=k, policy_limit_value=v, limit_is_only_reason=o)
                for k, v, o in product([None, "SUB_LIMIT", "CO_PAYMENT"], [None, 10.0, 100000.0], yes_no_unknown)],
            "MISSING_DOCUMENTS": [dict(missing_papers_from_hospital=h) for h in yes_no_unknown],
            "CASHLESS_REFUSED": [dict(repayment_claim_sent=r) for r in yes_no_unknown],
            "PED_NON_DISCLOSURE": [dict(fraud_alleged=f, policy_age_years=y) for f, y in product(yes_no_unknown, [0.0, 2.0, 6.0])],
        }.get(category, [{}])
        for extra, day, terms, denied in product(specific, [None, "2010-01-01", "2024-06-15", "2026-11-04"], yes_no_unknown, [30000.0, 100000.0]):
            yield facts(category, insurer_letter_date=day, policy_clause_cited=terms, denied_or_deducted_amount=denied, **extra)


ALL = list(situations())


def test_an_open_question_is_never_already_answered():
    for data in ALL:
        for q in open_questions(data):
            value = getattr(data, q.key)
            assert value is None or (q.key == "policy_age_years" and value == 0), (q.key, data)


def test_more_information_ends_in_a_question_or_in_something_to_find_out():
    for data in ALL:
        result = audit_claim_denial(data)
        if result.outcome == MORE:
            assert open_questions(data) or result.information_needed
        if result.outcome == "NO_GROUNDS_FOUND":
            assert open_questions(data) == []


def ends(category):
    """Every place the person can end up by answering what is asked, in any way. Fails if it does not come to an end."""
    todo, seen, found = [(data, 0) for data in ALL if data.denial_category == category], set(), {}
    while todo:
        now, steps = todo.pop()
        mark = now.model_dump_json()
        if mark in seen:
            continue
        seen.add(mark)
        assert steps <= 8, "the questions do not end"
        asked = open_questions(now)
        if not asked:
            found[mark] = now
            continue
        todo += [(now.model_copy(update={asked[0].key: value}), steps + 1) for value in ANSWERS[asked[0].key]]
    return list(found.values())


@pytest.mark.parametrize("category", CATEGORIES)
def test_answering_what_is_asked_misses_no_ground(category):
    """When nothing more is asked, no answer to a fact still unknown adds or removes a ground."""
    finished = ends(category)
    assert finished
    for end in finished:
        unknown = [k for k in ANSWERS if getattr(end, k) is None]
        before = provisions(end)
        for key in unknown:
            for value in ANSWERS[key]:
                assert provisions(end.model_copy(update={key: value})) == before, (key, value, end)
        # Two at a time as well: some grounds need two facts.
        for one, two in ((a, b) for i, a in enumerate(unknown) for b in unknown[i + 1:]):
            for x, y in product(ANSWERS[one], ANSWERS[two]):
                assert provisions(end.model_copy(update={one: x, two: y})) == before, (one, x, two, y, end)


def test_the_two_dates_that_are_tried_stand_for_every_date():
    """If a rule is replaced one day, trying only an old date and today is no longer enough: this test says so."""
    turning = sorted({d for r in RULES for d in (r.in_force_from, r.existing_products_by, r.superseded_on) if d})
    days = [date(2010, 1, 1), *turning, date.today()]
    for data in ALL:
        if data.insurer_letter_date is None:
            on = [provisions(data.model_copy(update={"insurer_letter_date": d.isoformat()})) for d in days]
            assert all(earlier <= later for earlier, later in zip(on, on[1:])), data


# ---- in the response

@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_the_result_carries_the_questions_in_every_language(language):
    result = analyze_insurance_denial(facts("PED_NON_DISCLOSURE"), language=language)
    assert [q.key for q in result.open_questions] == ["insurer_letter_date", "fraud_alleged", "policy_clause_cited"]


def test_a_long_reason_does_not_make_the_questions_slow():
    from time import perf_counter

    data = facts("WAITING_PERIOD", policy_age_years=0.0, denial_reason_raw="the waiting period applies " * 700)
    audit_claim_denial(data)
    start = perf_counter()
    audit_claim_denial(data)
    once = perf_counter() - start
    start = perf_counter()
    open_questions(data)
    assert perf_counter() - start < 0.5 + 3 * once
