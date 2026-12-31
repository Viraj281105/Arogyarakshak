"""What the printed words of a policy's limits say in figures (plan item P5, ADR-083). Every policy here is invented."""

import pytest

from kadi.case_documents import printed_co_payment, printed_room_limit, printed_treatment_limit, printed_wait


def _of(limit):
    return limit.reading, limit.percent, limit.amount


@pytest.mark.parametrize("words, expected", [
    ("Up to Rs. 6,000 per day", ("amount", None, 6000)),
    ("Rs.4,000 per day", ("amount", None, 4000)),
    ("5,000 per day", ("amount", None, 5000)),
    ("दररोज रु. ३,०००", ("amount", None, 3000)),
    ("प्रतिदिन रु. 3,000", ("amount", None, 3000)),
    ("1% of Sum Insured per day", ("percent", 1, None)),
    ("1% of base SI", ("percent", 1, None)),
    ("बीमा राशि का 1% प्रतिदिन", ("percent", 1, None)),
    ("दररोज विमा रकमेच्या 1%", ("percent", 1, None)),
    ("2% of the sum insured, maximum Rs. 5,000 per day", ("percent", 2, 5000)),
    ("1% of SI or Rs. 5,000 per day, whichever is lower", ("percent", 1, 5000)),
    ("Normal Rs. 4000/day, ICU Rs. 8000/day", ("amount", None, 4000)),
    ("2% of SI for normal, 4% of SI for ICU per day", ("percent", 2, None)),
    ("No limit", ("none", None, None)),
    ("कोई सीमा नहीं", ("none", None, None)),
    ("At actuals", ("none", None, None)),
    ("Single private A/C room", ("room_type", None, None)),
    ("At actuals, up to single private room", ("room_type", None, None)),
    ("Any room except suite", ("room_type", None, None)),
])
def test_a_room_limit_in_figures(words, expected):
    assert _of(printed_room_limit(words)) == expected


@pytest.mark.parametrize("words", [
    "1% of SI or Rs. 5,000 per day, whichever is higher",  # the larger one counts
    "1% of SI or Rs. 5,000 per day",  # which of the two is not said
    "1% per day",  # of what?
    "ICU 2% of Sum Insured per day",  # says nothing about the ordinary room
    "Rs. 3,000 per day in Zone A, Rs. 2,000 per day in Zone B",
    "Rs. 3,000 per day, 1% of SI per day in metro cities, 2% of SI elsewhere",
    "Minimum Rs. 3,000 per day",
    "Nil", "Not applicable", "As per plan", "Rs. 40 per day",
])
def test_a_room_limit_that_can_mean_two_things_is_not_put_into_figures(words):
    assert _of(printed_room_limit(words)) == ("unread", None, None)


def test_it_says_when_the_words_do_not_say_per_day():
    assert printed_room_limit("1% of base SI").per_day is False
    assert printed_room_limit("1% of SI", "Room Rent per day : 1% of SI").per_day is True
    assert printed_room_limit("Rs. 4000/day").per_day is True


@pytest.mark.parametrize("words, reading, percent, sometimes", [
    ("20%", "percent", 20, False), ("१०%", "percent", 10, False), ("12.5 per cent", "percent", 12.5, False),
    ("10% on every claim", "percent", 10, False), ("5% of each and every claim", "percent", 5, False), ("10% OF ADMISSIBLE CLAIM", "percent", 10, False),
    ("20% for insured persons above 60 years", "percent", 20, True), ("10% for parents only", "percent", 10, True), ("20% in non-network hospitals", "percent", 20, True),
    ("60 वर्ष से अधिक आयु पर 20%", "percent", 20, True),
    ("Nil", "none", None, False), ("No", "none", None, False), ("0%", "none", None, False), ("Not applicable", "none", None, False),
    ("लागू नहीं", "none", None, False), ("लागू नाही", "none", None, False),
    ("10% in Zone A, 20% in Zone B", "unread", None, False), ("No co-payment below 60 years", "unread", None, False), ("120%", "unread", None, False),
])
def test_a_co_payment_in_figures(words, reading, percent, sometimes):
    got = printed_co_payment(words)
    assert (got.reading, got.percent, got.sometimes) == (reading, percent, sometimes)


@pytest.mark.parametrize("words, days, months", [
    ("30 days", 30, None), ("30 days (not applicable for renewal)", 30, None), ("३० दिवस", 30, None), ("30 दिन", 30, None),
    ("24 months", None, 24), ("36 माह", None, 36), ("२४ महिने", None, 24), ("48 months from first inception", None, 48),
    ("2 years", None, 24), ("1 year", None, 12), ("4 वर्ष", None, 48), ("3 yrs", None, 36),
])
def test_a_waiting_period_in_figures(words, days, months):
    got = printed_wait(words)
    assert (got.reading, got.days, got.months) == ("time", days, months)


@pytest.mark.parametrize("words, reading", [
    ("Nil", "none"), ("Covered from day one", "none"), ("Covered from day 1", "none"), ("Waived", "none"), ("No waiting period", "none"), ("लागू नहीं", "none"),
    ("Waived on renewal", "unread"), ("12 months for hernia, 24 months for cataract", "unread"), ("As per policy wording", "unread"), ("Waived after 24 months", "unread"),
])
def test_no_waiting_period_only_when_the_words_say_just_that(words, reading):
    got = printed_wait(words)
    assert (got.reading, got.days, got.months) == (reading, None, None)


@pytest.mark.parametrize("words, expected, each", [
    ("Rs. 60,000", ("amount", None, 60000), False),
    ("Rs. 40,000 per eye", ("amount", None, 40000), True),
    ("25% of SI or Rs. 40,000 per eye, whichever is lower", ("percent", 25, 40000), True),
    ("10% of Sum Insured", ("percent", 10, None), False),
    ("Rs. 50,000 for normal and C-section", ("amount", None, 50000), False),
    ("Rs. 35,000 for normal, Rs. 50,000 for C-section", ("unread", None, None), False),
    ("Not covered", ("unread", None, None), False),
])
def test_a_limit_for_one_treatment_in_figures(words, expected, each):
    got = printed_treatment_limit(words)
    assert (_of(got), got.each) == (expected, each)


@pytest.mark.parametrize("words", [
    "Rs. 6,000 for metro cities and 4000 for others", "1% of the sum insured per day, max 1 lakh", "Rs. 5,000 for 5 days",
    "Zone 1: Rs. 5,000 per day"])
def test_a_number_that_is_left_over_makes_a_limit_unread(words):
    assert printed_room_limit(words).reading == "unread"
    assert printed_treatment_limit(words).reading == "unread"


def test_a_treatment_limit_for_a_day_is_not_taken_as_one_for_the_stay():
    assert printed_treatment_limit("Rs. 500 per day").reading == "unread"


@pytest.mark.parametrize("words", ["No sub-limit on room rent", "No limit on the room charges", "No capping for room"])
def test_no_limit_on_the_room_is_no_room_type(words):
    assert printed_room_limit(words).reading == "none"


@pytest.mark.parametrize("words", ["12 months remaining", "36 months, already completed", "Balance 6 months", "24 months served", "6 months left"])
def test_a_wait_that_is_partly_served_is_not_counted_from_the_start(words):
    assert printed_wait(words).reading == "unread"
