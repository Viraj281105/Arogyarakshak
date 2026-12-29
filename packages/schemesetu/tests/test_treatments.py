"""Looking for a treatment in the list of the Maharashtra order of 4 November 2025 (S4, ADR-073)."""

import json
import time
from pathlib import Path

import pytest

from schemesetu.treatments import LIST, MAX_ENTRIES, _rows_with_all, load_treatments, search_treatments

DATA = Path(__file__).resolve().parents[1] / "schemesetu" / "data"


def _offered(text):
    return [entry.number for entry in search_treatments(text).entries]


def _names(text):
    return [f"{e.package} | {e.procedure}" for e in search_treatments(text).entries]


# --- the list -----------------------------------------------------------------

def test_the_list_is_the_whole_annexure():
    rows = load_treatments()
    assert [row.number for row in rows] == list(range(1, 2400))
    assert all(row.speciality and row.package and row.procedure for row in rows)
    assert [row.page for row in rows] == sorted(row.page for row in rows)
    assert (rows[0].page, rows[-1].page) == (5, 179)
    assert LIST.count == 2399 and LIST.order_date == "2025-11-04"


@pytest.mark.parametrize("number, speciality, package, procedure, page, government_only", [
    # Read from the page images, not from the file under test.
    (189, "General Medicine, Gastroenterology", "Acute necrotizing severe pancreatitis", "Acute necrotizing severe pancreatitis", 20, False),
    (280, "General Medicine, Pediatric Medical Management,Endocrinology", "Diabetic ketoacidosis", "Diabetic ketoacidosis", 30, False),
    (838, "Orthopedics", "External fixation of Fracture", "Small bone", 94, False),  # the row goes on on the next page
    (1239, "General Surgery", "PancreaticoDuodenectomy (Whipple's)", "PancreaticoDuodenectomy (Whipple's)", 112, False),
    (1249, "General Surgery", "Hernia - Ventral", "Epigastric", 112, True),
    (1669, "Pediatric Surgery", "OPEN KIDNEY BIOPSY", "Kiidney biopsy", 134, False),  # the order's own spelling
    (2074, "General Surgery", "Scrotal Hematoma", "Evacuation of Scrotal Hematoma", 158, True),
    (2340, "ENT", "Supraglottic/Saccular/Subglottic Cyst Excision", "Supraglottic/Saccular/Subglottic Cyst Excision", 175, False),
])
def test_rows_are_as_printed(number, speciality, package, procedure, page, government_only):
    assert tuple(load_treatments()[number - 1]) == (number, speciality, package, procedure, page, government_only)


def test_every_word_of_the_word_list_leads_somewhere():
    words = json.loads((DATA / "treatment_words.json").read_text(encoding="utf-8"))
    assert words["clinically_reviewed"] is False
    nowhere = [key for key in words["words"] if not search_treatments(key).entries]
    assert nowhere == []
    dead = [(key, searched) for key, found in words["words"].items() for searched in found if not _rows_with_all(searched)]
    assert dead == []


# --- everyday words in three languages ------------------------------------------

@pytest.mark.parametrize("typed, wanted", [
    ("cataract", "Cataract surgery"), ("Cataract operation for my mother", "Cataract surgery"), ("मोतियाबिंद का ऑपरेशन", "Cataract surgery"),
    ("मोतीबिंदूची शस्त्रक्रिया", "Cataract surgery"), ("angioplasty", "PTCA"), ("अँजिओप्लास्टी", "PTCA"), ("एंजियोप्लास्टी", "PTCA"),
    ("knee replacement", "Total Knee Replacement"), ("गुडघा बदलणे", "Total Knee Replacement"), ("घुटने का प्रत्यारोपण", "Total Knee Replacement"),
    ("appendix", "Appendicectomy"), ("appendectomy", "Appendicectomy"), ("typhoid", "Enteric fever"), ("piles", "Haemorroidectomy"), ("मूळव्याध", "Haemorroidectomy"),
    ("hydrocele", "Operation for Hydrocele"), ("C-section", "Caesarean Delivery"), ("सिझेरियन प्रसूती", "Caesarean Delivery"), ("dialysis", "Haemodialysis"),
    ("gall bladder stone", "Cholecystectomy"), ("snake bite", "Snake bite"), ("साप चावला", "Snake bite"), ("डेंग्यू", "Dengue fever"), ("cataract sugery", "Cataract surgery"),
    ("catarct", "Cataract surgery"), ("hemodialysis", "Haemodialysis"), ("haemodialysis", "Haemodialysis"),
])
def test_everyday_words_find_the_entry(typed, wanted):
    assert any(name.startswith(wanted) for name in _names(typed)), _names(typed)


def test_the_answer_says_how_the_words_were_read_and_what_was_not_found():
    found = search_treatments("मोतियाबिंद qwertyuiop")
    assert [(r.typed, r.searched) for r in found.read_as] == [("मोतियाबिंद", ["cataract"])]
    assert found.not_found == ["qwertyuiop"]


def test_words_are_shown_back_as_they_were_typed():
    assert search_treatments("छाती में पानी").not_found == ["छाती", "पानी"]
    assert [r.typed for r in search_treatments("Piles").read_as] == ["piles"]
    assert search_treatments("burns").read_as == []


def test_a_spelling_that_was_guessed_is_shown():
    assert [(r.typed, r.searched) for r in search_treatments("catarct").read_as] == [("catarct", ["cataract"])]


def test_few_entries_and_the_number_of_the_rest():
    found = search_treatments("hernia")
    assert len(found.entries) == MAX_ENTRIES and found.more > 0


@pytest.mark.parametrize("typed", ["", "   ", "surgery", "ऑपरेशन", "?!", "qwertyuiop", "123", "the and of", "भारत"])
def test_nothing_is_offered_for_words_that_say_nothing(typed):
    found = search_treatments(typed)
    assert found.entries == [] and found.more == 0


def test_every_word_that_was_understood_counts():
    # "knee" alone would also give amputation and dislocation: both words have to pull the right rows to the top.
    assert "Total Knee Replacement" in _names("knee replacement")[0]
    assert all("Dialysis" in name or "ialysis" in name for name in _names("peritoneal dialysis")[:1])


@pytest.mark.parametrize("typed, every", [("knee replacement", True), ("umbilical hernia", True), ("heart transplant", False), ("hair transplant", False), ("knee pain", False)])
def test_it_says_when_the_entries_have_only_some_of_the_words(typed, every):
    # The order has no heart transplant. The transplants it has are offered, and the person is told that they are something else.
    assert search_treatments(typed).all_words is every


def test_entries_with_all_words_leave_out_the_rest():
    assert all("mbilical" in name and "Hernia" in name for name in _names("umbilical hernia"))


def test_a_result_never_says_covered():
    dumped = search_treatments("cataract").model_dump_json().lower()
    assert "covered" not in dumped and "eligible" not in dumped and "approved" not in dumped


@pytest.mark.parametrize("text", [
    "a" * 40_000, "knee " * 8_000, "गुडघा " * 6_000, "((((((" * 6_000, "१२३ " * 10_000, "zxcvbnm asdfgh qwerty " * 1_800, "‍" * 40_000,
])
def test_odd_and_long_text_is_quick(text):
    load_treatments()
    search_treatments("warm up")
    start = time.perf_counter()
    search_treatments(text)
    assert time.perf_counter() - start < 1.0
