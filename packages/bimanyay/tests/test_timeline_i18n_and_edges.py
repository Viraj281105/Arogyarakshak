"""Week plan 5.4 (timeline wording in Hindi and Marathi) and 5.7 (deadline edge cases)."""

import re
from datetime import date, datetime, timedelta, timezone

import pytest

from bimanyay.timeline_i18n import TEXT, t
from bimanyay.tracker import calculate_grievance_timeline as timeline, india_today

# User-supplied text is Devanagari so any Latin word left in a hi/mr event is system-written.
INSURER = "सिंथेटिक बीमा"
# Acronyms, the portal address and the letters of cited rule numbers: 14(3)(a), 14(3)(b), 17(3)(ii), G.S.R. 828(E).
ALLOWED_LATIN = {"irdai", "gro", "g", "s", "r", "e", "a", "b", "ii", "bimabharosa", "gov", "in"}
LATIN = re.compile(r"[A-Za-z][A-Za-z0-9]*")


def texts(response):
    for ev in response.timeline_events:
        yield ev.title
        yield ev.instructions
        yield ev.explanation.headline
        yield ev.explanation.trust.label
        yield ev.explanation.trust.detail
        for u in ev.explanation.undetermined:
            yield u.reason


def tl(language="en", start="2026-12-01", **kw):
    return timeline(INSURER, start, current_tier="LEVEL_1_GRO", language=language, today=date(2026, 12, 14), **kw)


# ---- 5.4 ---------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("language", ["hi", "mr"])
@pytest.mark.parametrize("reply", [None, "2026-11-04"])
@pytest.mark.parametrize("start", ["2026-12-01", "not a date"])
def test_no_english_sentence_is_left_in_the_timeline(language, reply, start):
    for text in texts(tl(language, start=start, insurer_reply_date=reply)):
        left = [w for w in LATIN.findall(text) if w.lower() not in ALLOWED_LATIN and not w.isdigit()]
        assert left == [], (language, text, left)


@pytest.mark.parametrize("language", ["hi", "mr"])
def test_titles_and_instructions_differ_from_english_and_dates_stay_iso(language):
    en, other = tl("en"), tl(language)
    for a, b in zip(en.timeline_events, other.timeline_events):
        assert a.title != b.title and a.instructions != b.instructions
        assert a.deadline_date == b.deadline_date and a.status == b.status
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", b.deadline_date)
    assert INSURER in other.timeline_events[0].title


def test_english_is_unchanged_and_an_unknown_language_is_english():
    en = tl("en")
    assert en.timeline_events[0].title.startswith("Tier 1: Insurer GRO Representation")
    assert [e.instructions for e in tl("fr").timeline_events] == [e.instructions for e in en.timeline_events]


def test_every_entry_exists_in_all_three_languages_with_the_same_placeholders():
    for key, row in TEXT.items():
        assert set(row) == {"en", "hi", "mr"}, key
        fields = {lang: set(re.findall(r"{(\w+)}", s)) for lang, s in row.items()}
        assert fields["hi"] == fields["en"] == fields["mr"], key
    assert "{" not in t("title_omb", "hi")


# ---- 5.7 ---------------------------------------------------------------------------------------------------------

def test_a_leap_year_inside_the_period_makes_the_year_limit_one_day_earlier_not_later():
    # 365 days from 2027-03-01 is 2028-02-29, a day before the calendar anniversary. The code counts 365 days (as
    # documented, REG-01) and errs towards the earlier date; the practitioner review sheet asks whether that is right.
    ev = timeline("X", "2027-03-01", today=date(2027, 3, 2)).timeline_events[2]
    assert ev.deadline_date == "2028-02-29"


def test_the_short_windows_cross_a_leap_day_and_month_ends_correctly():
    r = timeline("X", "2028-02-15", today=date(2028, 2, 16))
    assert [e.deadline_date for e in r.timeline_events[:2]] == ["2028-02-29", "2028-03-15"]
    r = timeline("X", "2026-12-31", today=date(2027, 1, 1))
    assert [e.deadline_date for e in r.timeline_events[:2]] == ["2027-01-14", "2027-01-29"]
    r = timeline("X", "2027-01-31", today=date(2027, 2, 1))
    assert r.timeline_events[0].deadline_date == "2027-02-14"


def test_the_deadline_day_itself_is_still_active_and_the_next_day_is_overdue():
    on = timeline("X", "2026-12-01", today=date(2026, 12, 15)).timeline_events[0]
    after = timeline("X", "2026-12-01", today=date(2026, 12, 16)).timeline_events[0]
    assert on.deadline_date == "2026-12-15" and on.status == "ACTIVE"
    assert after.status == "OVERDUE"


def test_today_is_the_date_in_india_not_the_servers():
    assert india_today() == datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    # 20:00 UTC on 13 December is 01:30 on 14 December in India.
    assert datetime(2026, 12, 13, 20, 0, tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=5, minutes=30))).date() == date(2026, 12, 14)


def test_an_unreadable_start_date_falls_back_to_todays_date_and_says_so():
    r = timeline("X", "31/12/2026", today=date(2026, 12, 14))
    assert r.date_initiated == "2026-12-14"
    assert any("could not be read" in u.reason for u in r.timeline_events[0].explanation.undetermined)


def test_an_insurer_reply_before_the_start_date_sets_the_year_limit_from_the_reply():
    r = timeline("X", "2026-12-10", insurer_reply_date="2026-06-01", today=date(2026, 12, 14))
    omb = r.timeline_events[2]
    assert omb.deadline_date == "2027-06-01"
    assert "after the insurer's reply of 2026-06-01" in omb.explanation.headline
    assert "your real deadline is earlier" not in omb.instructions
    # the short windows still count from the start date
    assert r.timeline_events[0].deadline_date == "2026-12-24"


def test_an_unreadable_reply_date_is_ignored_and_the_warning_stays():
    r = timeline("X", "2026-12-10", insurer_reply_date="yesterday", today=date(2026, 12, 14))
    assert r.timeline_events[2].deadline_date == "2027-12-10"
    assert "your real deadline is earlier" in r.timeline_events[2].instructions


def test_a_year_limit_that_has_run_out_is_overdue_at_any_stage():
    r = timeline("X", "2025-01-01", current_tier="LEVEL_2_BIMA_BHAROSA", today=date(2026, 12, 14))
    assert r.timeline_events[2].status == "OVERDUE"
