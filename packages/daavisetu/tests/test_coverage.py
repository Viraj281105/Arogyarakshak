"""Warnings about the limits of the person's own policy, before admission (plan item P5, ADR-083). Every policy here is invented."""

import random
from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from daavisetu.coverage import TOPICS, PlannedStay, PolicyWords, check_coverage, months_later

LABEL = {
    "period_start": "Policy Period", "period_end": "Policy Period", "first_inception_date": "First Inception", "continuous_cover_years": "Years of cover",
    "sum_insured": "Sum Insured", "room_rent_limit": "Room Rent", "co_payment": "Co-payment", "waiting_initial": "Initial Waiting Period",
    "waiting_specific": "Specific Disease Waiting Period", "waiting_pre_existing": "PED Waiting Period", "sub_limit": "Cataract",
}


def words(field, value, **more):
    return PolicyWords(**{"field": field, "value": value, "quote": f"{LABEL[field]} : {value}", "page": 2, **more})


def check(plan=None, **policy):
    return check_coverage([words(field, value) for field, value in policy.items()], PlannedStay(**(plan or {})))


def one(topic, plan=None, **policy):
    found = [f for f in check(plan, **policy).findings if f.topic == topic]
    assert len(found) == 1, found
    return found[0]


def said(finding):
    return finding.outcome, finding.because


# ---- every warning quotes the policy

def test_a_finding_without_words_of_the_policy_cannot_be_made():
    from daavisetu.coverage import Finding

    with pytest.raises(ValidationError):
        Finding(topic="room", outcome="warning", because="ABOVE_ROOM_LIMIT", words=[])


def test_the_value_must_stand_in_the_quoted_words():
    with pytest.raises(ValidationError):
        PolicyWords(field="co_payment", value="50%", quote="Co-payment : 10%")
    with pytest.raises(ValidationError):
        PolicyWords(field="room_rent_limit", value="", quote="Room Rent")
    with pytest.raises(ValidationError):
        PolicyWords(field="sum_insured", value="five lakh", quote="Sum Insured : five lakh")


@pytest.mark.parametrize("field, value", [
    ("sum_insured", "5000000000"), ("sum_insured", "٥٠٠٠٠٠"), ("continuous_cover_years", "2000"), ("period_start", "0001-01-01"), ("period_start", "2026-4-1"),
    ("first_inception_date", "20260401"), ("period_end", "2026-02-30"),
])
def test_a_value_that_would_break_the_sums_is_refused(field, value):
    with pytest.raises(ValidationError):
        words(field, value)


def test_the_longest_values_still_give_an_answer():
    plan = {"admission_date": date(2100, 1, 1), "insured_since": date(2100, 1, 1), "had_before": True}
    assert said(one("waiting_pre_existing", plan, waiting_pre_existing="999 years")) == ("warning", "WAIT_RUNS")
    assert check({"admission_date": date(2026, 5, 1)}, waiting_initial="999 days", continuous_cover_years="100", period_start="1950-01-01")


def test_one_value_for_each_thing_but_several_treatment_limits():
    with pytest.raises(ValueError):
        check_coverage([words("co_payment", "10%"), words("co_payment", "20%")], PlannedStay())
    two = check_coverage([words("sub_limit", "Rs. 40,000"), words("sub_limit", "Rs. 60,000")], PlannedStay(estimated_cost=50000))
    assert [said(f)[1] for f in two.findings] == ["ABOVE_TREATMENT_LIMIT", "WITHIN_TREATMENT_LIMIT"]


def test_nothing_confirmed_means_nothing_checked_and_that_is_said():
    empty = check()
    assert empty.findings == [] and empty.not_checked == list(TOPICS)
    assert "room" not in check(room_rent_limit="No limit").not_checked


def test_random_policies_always_quote_what_they_were_given():
    rng = random.Random(83)
    choices = {
        "period_start": ["2026-04-01"], "period_end": ["2027-03-31"], "first_inception_date": ["2024-04-01", "2026-04-01"], "continuous_cover_years": ["0", "3"],
        "sum_insured": ["300000", "500000"], "room_rent_limit": ["1% of Sum Insured per day", "Rs. 4,000 per day", "Single private room", "No limit", "As agreed"],
        "co_payment": ["Nil", "10%", "20% above 60 years", "10% / 20%"], "waiting_initial": ["30 days", "Waived on renewal"],
        "waiting_specific": ["24 months", "Nil"], "waiting_pre_existing": ["3 years", "See wording"], "sub_limit": ["Rs. 40,000 per eye", "10% of Sum Insured"],
    }
    order = {"warning": 0, "check": 1, "fits": 2}
    for _ in range(2000):
        given = [words(f, rng.choice(v)) for f, v in choices.items() if rng.random() < 0.7]
        plan = PlannedStay(
            estimated_cost=rng.choice([None, 0, 90000, 700000]), room_charge_per_day=rng.choice([None, 3000, 8000]), days=rng.choice([None, 4]),
            already_claimed=rng.choice([None, 0, 250000]), admission_date=rng.choice([None, date(2026, 4, 10), date(2027, 1, 5), date(2028, 1, 1)]),
            insured_since=rng.choice([None, date(2020, 1, 1)]), after_accident=rng.choice([None, True, False]),
            on_the_list=rng.choice([None, True, False]), had_before=rng.choice([None, True, False]))
        got = check_coverage(given, plan)
        assert all(f.words and all(w in given for w in f.words) for f in got.findings)
        assert [order[f.outcome] for f in got.findings] == sorted(order[f.outcome] for f in got.findings)
        assert set(got.not_checked) | {f.topic for f in got.findings} == set(TOPICS)
        assert not set(got.not_checked) & {f.topic for f in got.findings}
        for f in got.findings:
            answered = {k for k, v in plan.model_dump().items() if v is not None}
            assert not set(f.needs) & answered, (f, plan)


# ---- the policy period and the sum insured

PERIOD = {"period_start": "2026-04-01", "period_end": "2027-03-31"}


@pytest.mark.parametrize("day, expected", [
    (date(2026, 3, 31), ("warning", "OUTSIDE_PERIOD")), (date(2026, 4, 1), ("fits", "INSIDE_PERIOD")),
    (date(2027, 3, 31), ("fits", "INSIDE_PERIOD")), (date(2027, 4, 1), ("warning", "OUTSIDE_PERIOD")), (None, ("check", "ADMISSION_DAY_NOT_KNOWN")),
])
def test_the_admission_and_the_policy_period(day, expected):
    assert said(one("policy_period", {"admission_date": day}, **PERIOD)) == expected


def test_the_estimate_against_what_is_left_of_the_sum_insured():
    above = one("sum_insured", {"estimated_cost": 450000, "already_claimed": 100000}, sum_insured="500000")
    assert said(above) == ("warning", "ABOVE_SUM_INSURED")
    assert (above.figures.limit, above.figures.difference) == (400000, 50000)
    assert said(one("sum_insured", {"estimated_cost": 400000, "already_claimed": 100000}, sum_insured="500000")) == ("fits", "WITHIN_SUM_INSURED")
    unsure = one("sum_insured", {"estimated_cost": 400000}, sum_insured="500000")
    assert said(unsure) == ("check", "WITHIN_IF_NOTHING_CLAIMED") and unsure.needs == ["already_claimed"]
    assert one("sum_insured", {"estimated_cost": 10, "already_claimed": 900000}, sum_insured="500000").figures.limit == 0
    assert one("sum_insured", {}, sum_insured="500000").needs == ["estimated_cost"]


# ---- the room

def test_a_dearer_room_names_the_difference_and_the_share():
    room = one("room", {"room_charge_per_day": 8000, "days": 4}, room_rent_limit="1% of Sum Insured per day", sum_insured="500000")
    assert said(room) == ("warning", "ABOVE_ROOM_LIMIT")
    f = room.figures
    assert (f.limit, f.charge, f.difference, f.total, f.percent) == (5000, 8000, 3000, 12000, 62.5)
    assert [w.field for w in room.words] == ["room_rent_limit", "sum_insured"]


@pytest.mark.parametrize("plan, policy, expected", [
    ({"room_charge_per_day": 4000}, {"room_rent_limit": "Rs. 4,000 per day"}, ("fits", "WITHIN_ROOM_LIMIT")),
    ({"room_charge_per_day": 6000}, {"room_rent_limit": "2% of SI, maximum Rs. 5,000 per day", "sum_insured": "500000"}, ("warning", "ABOVE_ROOM_LIMIT")),
    ({}, {"room_rent_limit": "Rs. 4,000 per day"}, ("check", "ROOM_CHARGE_NOT_KNOWN")),
    ({"room_charge_per_day": 6000}, {"room_rent_limit": "1% of SI per day"}, ("check", "NEEDS_SUM_INSURED")),
    ({"room_charge_per_day": 6000}, {"room_rent_limit": "Single private room"}, ("check", "ROOM_TYPE")),
    ({"room_charge_per_day": 6000}, {"room_rent_limit": "No limit"}, ("fits", "NO_ROOM_LIMIT")),
    ({"room_charge_per_day": 6000}, {"room_rent_limit": "As agreed"}, ("check", "NOT_UNDERSTOOD")),
])
def test_the_room_against_its_limit(plan, policy, expected):
    assert said(one("room", plan, **policy)) == expected


def test_it_says_when_per_day_was_taken_for_granted():
    assert one("room", {}, room_rent_limit="1% of SI", sum_insured="500000").figures.per_day_assumed is True
    assert one("room", {}, room_rent_limit="Rs. 4,000 per day").figures.per_day_assumed is False


# ---- the share to pay, and a limit for the treatment

def test_the_share_of_a_co_payment():
    share = one("co_payment", {"estimated_cost": 80000}, co_payment="10%")
    assert said(share) == ("warning", "YOU_PAY_A_SHARE") and (share.figures.percent, share.figures.total) == (10, 8000)
    assert said(one("co_payment", {}, co_payment="20% for insured persons above 60 years")) == ("check", "SHARE_SOMETIMES")
    assert said(one("co_payment", {}, co_payment="Nil")) == ("fits", "NO_SHARE")
    assert said(one("co_payment", {}, co_payment="10% / 20%")) == ("check", "NOT_UNDERSTOOD")


def test_no_share_in_rupees_when_the_estimate_is_above_the_sum_insured():
    assert one("co_payment", {"estimated_cost": 800000}, co_payment="10%", sum_insured="500000").figures.total is None


def test_a_limit_for_the_treatment():
    low = one("treatment_limit", {"estimated_cost": 55000}, sub_limit="Rs. 40,000 per eye")
    assert said(low) == ("warning", "ABOVE_TREATMENT_LIMIT") and (low.figures.difference, low.figures.each) == (15000, True)
    assert said(one("treatment_limit", {"estimated_cost": 55000}, sub_limit="10% of SI")) == ("check", "NEEDS_SUM_INSURED")
    assert one("treatment_limit", {"estimated_cost": 55000}, sub_limit="10% of SI", sum_insured="500000").figures.limit == 50000
    assert said(one("treatment_limit", {}, sub_limit="Rs. 40,000")) == ("check", "COST_NOT_KNOWN")
    assert said(one("treatment_limit", {"estimated_cost": 5}, sub_limit="As agreed")) == ("check", "NOT_UNDERSTOOD")


# ---- waiting periods

FIRST = {"first_inception_date": "2025-04-01"}


@pytest.mark.parametrize("day, expected", [(date(2027, 3, 31), ("warning", "WAIT_RUNS")), (date(2027, 4, 1), ("fits", "WAIT_OVER"))])
def test_a_waiting_period_runs_up_to_its_last_day(day, expected):
    found = one("waiting_specific", {"admission_date": day, "on_the_list": True, "after_accident": False}, waiting_specific="24 months", **FIRST)
    assert said(found) == expected and found.figures.until == date(2027, 4, 1)
    assert [w.field for w in found.words] == ["waiting_specific", "first_inception_date"]


@pytest.mark.parametrize("topic, plan, expected, needs", [
    ("waiting_specific", {"on_the_list": None}, ("check", "WAIT_IF_LISTED"), ["on_the_list", "after_accident"]),
    ("waiting_specific", {"on_the_list": False}, ("fits", "WAIT_NOT_FOR_THIS"), []),
    ("waiting_specific", {"on_the_list": True}, ("warning", "WAIT_RUNS"), ["after_accident"]),
    ("waiting_specific", {"on_the_list": True, "after_accident": True}, ("check", "WAIT_NOT_AFTER_ACCIDENT"), []),
    ("waiting_pre_existing", {"had_before": None}, ("check", "WAIT_IF_HAD_BEFORE"), ["had_before"]),
    ("waiting_pre_existing", {"had_before": True}, ("warning", "WAIT_RUNS"), []),
    ("waiting_pre_existing", {"had_before": True, "after_accident": True}, ("warning", "WAIT_RUNS"), []),
    ("waiting_pre_existing", {"had_before": False}, ("fits", "WAIT_NOT_FOR_THIS"), []),
    ("waiting_initial", {"after_accident": False}, ("warning", "WAIT_RUNS"), []),
])
def test_whom_a_running_waiting_period_concerns(topic, plan, expected, needs):
    text = "30 days" if topic == "waiting_initial" else "36 months"
    found = one(topic, {"admission_date": date(2025, 4, 20), **plan}, **{topic: text}, **FIRST)
    assert (said(found), found.needs) == (expected, needs)


def test_without_a_known_start_nothing_is_called_running():
    plan = {"admission_date": date(2026, 9, 1), "had_before": True}
    unknown = one("waiting_pre_existing", plan, waiting_pre_existing="36 months", **PERIOD)
    assert said(unknown) == ("check", "COVER_START_NOT_KNOWN") and unknown.needs == ["insured_since"]
    assert unknown.figures.until == date(2029, 4, 1)  # at the latest, if this is the first policy
    # Even a first policy has done its 30 days by then, whenever cover began.
    assert said(one("waiting_initial", plan, waiting_initial="30 days", **PERIOD)) == ("fits", "WAIT_OVER")
    assert said(one("waiting_pre_existing", {**plan, "insured_since": date(2020, 1, 1)}, waiting_pre_existing="36 months", **PERIOD)) == ("fits", "WAIT_OVER")
    assert said(one("waiting_pre_existing", {**plan, "insured_since": date(2025, 1, 1)}, waiting_pre_existing="36 months", **PERIOD)) == ("warning", "WAIT_RUNS")
    years = one("waiting_pre_existing", plan, waiting_pre_existing="36 months", continuous_cover_years="3", **PERIOD)
    assert said(years) == ("fits", "WAIT_OVER") and "continuous_cover_years" in [w.field for w in years.words]


def test_an_earlier_policy_elsewhere_may_count():
    plan = {"admission_date": date(2026, 9, 1), "had_before": True, "insured_since": date(2018, 1, 1)}
    found = one("waiting_pre_existing", plan, waiting_pre_existing="36 months", first_inception_date="2026-04-01")
    assert said(found) == ("check", "EARLIER_COVER_MAY_COUNT")


@pytest.mark.parametrize("text, expected", [("Nil", ("fits", "NO_WAIT")), ("Covered from day one", ("fits", "NO_WAIT")), ("As per wording", ("check", "NOT_UNDERSTOOD"))])
def test_no_waiting_period_or_one_we_cannot_read(text, expected):
    assert said(one("waiting_pre_existing", {"had_before": True}, waiting_pre_existing=text)) == expected


def test_months_are_calendar_months():
    assert months_later(date(2024, 1, 31), 1) == date(2024, 2, 29)
    assert months_later(date(2025, 11, 30), 3) == date(2026, 2, 28)
    assert months_later(date(2024, 2, 29), 12) == date(2025, 2, 28)
    for n in range(0, 800, 7):
        day = date(2023, 1, 1) + timedelta(days=n)
        assert months_later(day, 24).year == day.year + 2


# ---- IRDAI's 2024 regulations allow at most 36 months (Schedule III, clauses 1.7 and 7)

LONG = {"first_inception_date": "2024-01-01", "period_start": "2026-10-01"}


@pytest.mark.parametrize("day, expected", [
    (date(2026, 12, 31), ("warning", "WAIT_RUNS")), (date(2027, 1, 1), ("check", "WAIT_LONGER_THAN_RULES")),
    (date(2027, 12, 31), ("check", "WAIT_LONGER_THAN_RULES")), (date(2028, 1, 1), ("fits", "WAIT_OVER"))])
@pytest.mark.parametrize("topic, answer", [("waiting_specific", "on_the_list"), ("waiting_pre_existing", "had_before")])
def test_a_wait_of_48_months_is_questioned_after_36(topic, answer, day, expected):
    plan = {"admission_date": day, answer: True, "after_accident": False}
    assert said(one(topic, plan, **{topic: "48 months"}, **LONG)) == expected


def test_the_36_months_are_only_used_for_a_policy_begun_after_the_change():
    plan = {"admission_date": date(2024, 9, 20), "had_before": True}
    old = one("waiting_pre_existing", plan, waiting_pre_existing="48 months", first_inception_date="2021-01-01", period_start="2023-10-01")
    assert said(old) == ("warning", "WAIT_RUNS")
    not_known = one("waiting_pre_existing", plan, waiting_pre_existing="48 months", first_inception_date="2021-01-01")
    assert said(not_known) == ("warning", "WAIT_RUNS")


def test_a_long_wait_still_asks_what_it_needs():
    found = one("waiting_pre_existing", {"admission_date": date(2027, 6, 1)}, waiting_pre_existing="4 years", **LONG)
    assert (found.because, found.needs) == ("WAIT_LONGER_THAN_RULES", ["had_before"])
