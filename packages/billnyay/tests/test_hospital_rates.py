"""Which CGHS rate applies for the hospital's city, accreditation and ward (ADR-044)."""

import json

import pytest

from billnyay import full_list
from billnyay.hospital import (
    ACCREDITATIONS, OTHER_PLACE, OTHER_PLACE_TIER_II, WARDS, Hospital, entry_at, from_answers, is_known_place, other_cities, rate_version,
)

KNEE, CBC, ICU, CONSULTATION = "OR089", "LB012", "CC001", "CN002"


def at(code, **answers):
    return entry_at(full_list.entry_for(code), from_answers(answers))


def rate(code, **answers):
    return at(code, **answers)["benchmark_rate"]


# --- the data -----------------------------------------------------------------
def test_the_smaller_city_lists_have_every_row_and_follow_the_documents_own_rule():
    rows = full_list.load_rows()
    for tier, share in (("II", 0.9), ("III", 0.8)):
        lists = other_cities()[tier]
        assert [r.code for r in rows] == list(lists)
        for row in rows:
            for column in ("non_nabh", "nabh", "super_speciality"):
                here, big = getattr(lists[row.code], column), getattr(row, column)
                assert here == big or abs(here - share * big) <= 1, (tier, row.code, column)


@pytest.mark.parametrize("tier, code, rates, page", [
    # Compared by eye with the page image on 2026-12-23.
    ("II", "AG056", (37868, 44550, 51233), 177), ("II", "OG004", (40545, 47700, 47700), 183),
    ("III", "LB217", (3812, 4485, 4485), 224), ("III", "OG024", (9112, 10720, 10720), 287),
])
def test_rows_read_by_eye_are_there(tier, code, rates, page):
    row = other_cities()[tier][code]
    assert (row.non_nabh, row.nabh, row.super_speciality) == rates and row.page == page


def test_the_named_cities_are_whole_words_in_one_group():
    cities = other_cities()["cities"]
    assert len(cities["I"]) == 8 and len(cities["II"]) == 88 and not set(cities["I"]) & set(cities["II"])
    assert "Pune" in cities["I"] and {"Nashik", "Thiruvananthapuram", "Vasai-Virar", "Chandigarh"} <= set(cities["II"])
    assert all(" " not in name and name[0].isupper() for names in cities.values() for name in names)


# --- the city and the accreditation ---------------------------------------------
@pytest.mark.parametrize("city, tier", [
    ("Pune", "I"), ("Nashik", "II"), (OTHER_PLACE_TIER_II, "II"), (OTHER_PLACE, "III"), (None, "I"), ("Atlantis", "I"),
])
def test_the_city_decides_the_group(city, tier):
    assert from_answers({"city": city}).tier == tier


def test_an_unknown_place_or_answer_counts_as_not_answered():
    assert from_answers({"city": "Atlantis", "accreditation": "GOLD", "ward": 3}) == Hospital()
    assert is_known_place("Nashik") and is_known_place(OTHER_PLACE) and not is_known_place("nashik ") and not is_known_place("")


def test_city_and_accreditation_pick_the_printed_rate_and_its_page():
    assert rate(KNEE) == 152000
    assert rate(KNEE, city="Nashik") == 136800
    assert rate(KNEE, city="Nashik", accreditation="NOT_ACCREDITED") == other_cities()["II"][KNEE].non_nabh
    assert rate(KNEE, city=OTHER_PLACE, accreditation="SUPER_SPECIALITY") == other_cities()["III"][KNEE].super_speciality
    assert at(KNEE, city="Nashik")["source"]["page"] == other_cities()["II"][KNEE].page


def test_with_no_answers_every_rate_is_the_one_used_until_now():
    for row in full_list.load_rows():
        assert entry_at(full_list.entry_for(row.code), Hospital()) == full_list.entry_for(row.code)


def test_the_shared_table_is_never_changed_in_place():
    entry = full_list.entry_for(KNEE)
    before = json.dumps(entry, sort_keys=True)
    entry_at(entry, from_answers({"city": "Nashik", "ward": "PRIVATE"}))
    assert json.dumps(entry, sort_keys=True) == before


def test_a_row_without_a_code_has_one_figure_in_the_document():
    room = {"name": "Private ward, per day", "benchmark_rate": 4500.0, "bundled": False, "billing_unit": "per_day"}
    got = entry_at(room, from_answers({"city": OTHER_PLACE, "accreditation": "NOT_ACCREDITED", "ward": "PRIVATE"}))
    assert got["benchmark_rate"] == 4500 and got["rate_is_for"].startswith("every city")


# --- the ward -------------------------------------------------------------------
def test_a_private_ward_adds_5_percent_to_a_package():
    entry = at(KNEE, ward="PRIVATE")
    assert entry["benchmark_rate"] == 159600 and "5%" in entry["ward_note"]
    assert rate(KNEE, city="Nashik", ward="PRIVATE") == 143640


@pytest.mark.parametrize("ward", ["GENERAL", "SEMI_PRIVATE", "NO_ADMISSION"])
def test_no_other_ward_changes_the_figure(ward):
    """5% less for a general ward has exceptions the list does not label, so taking it off could invent an overcharge."""
    entry = at(KNEE, ward=ward)
    assert entry["benchmark_rate"] == 152000 and "ward_note" not in entry


@pytest.mark.parametrize("code", [CBC, ICU, CONSULTATION, "RT001", "BC002", "CI001"])
def test_tests_radiotherapy_icu_and_consultations_are_the_same_in_every_ward(code):
    assert rate(code, ward="PRIVATE") == rate(code)


def test_the_text_says_what_the_rate_is_for():
    assert at(KNEE, city="Nashik", accreditation="NOT_ACCREDITED", ward="PRIVATE")["rate_is_for"] == (
        "Tier II city, hospital without NABH accreditation, private ward"
    )
    assert at(CBC, ward="PRIVATE")["rate_is_for"] == "Tier I city, NABH-accredited hospital, any ward"
    general = at(KNEE, ward="GENERAL")["rate_is_for"]
    assert general.startswith("Tier I city, NABH-accredited hospital, semi-private ward") and "5% less for a general ward" in general


def test_the_version_names_the_rates_that_were_used():
    base = "CGHS-2025-10-13-NABH-TIER1"
    assert rate_version(base, Hospital()) == base
    assert rate_version(base, from_answers({"city": "Nashik", "accreditation": "NOT_ACCREDITED"})) == "CGHS-2025-10-13-NON-NABH-TIER2"
    assert rate_version(None, Hospital()) is None


def test_every_answer_the_apps_offer_is_known():
    assert set(ACCREDITATIONS) == {"NABH", "NOT_ACCREDITED", "SUPER_SPECIALITY"}
    assert set(WARDS) == {"GENERAL", "SEMI_PRIVATE", "PRIVATE", "NO_ADMISSION"}
