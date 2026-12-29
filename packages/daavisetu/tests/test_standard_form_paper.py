"""P1: the paper with the fields of the official form. Only the family's own answers are on it; everything else stays empty."""

import random
import time
from datetime import date

import pymupdf
import pytest

from daavisetu import standard_form_pdf as paper
from daavisetu.standard_form import FAMILY_FIELDS, FIELD, FIELDS, FROM_SHEET, SOURCE
from daavisetu.standard_form_answers import MAX_ANSWER_CHARS, AnswersRefused, checked_answers, propose_answers
from daavisetu.standard_form_pdf import checked_standard_form, form_problems

TODAY = date(2026, 12, 29)
SHEET = {"hospital_name": "City Care Hospital", "patient_name": "Asha Rao", "policy_number": "POL/12-34"}
ANSWERS = {
    "tpa_or_insurer": "Synthetic Health TPA", "toll_free_phone": "1800 000 000", "gender": "Third Gender", "age": "44/3", "date_of_birth": "1982-09-05",
    "contact_number": "90000 00001", "relative_contact_number": "90000 00002", "insured_card_id": "CARD-9", "employee_id": "E-7",
    "other_insurance": "Yes", "other_insurance_company": "Other Synthetic Insurer", "other_insurance_details": "Policy X-1, group cover",
    "family_physician": "Yes", "family_physician_name": "Dr. Example", "family_physician_contact": "90000 00003",
    "patient_address": "12, Sample Road, Pune 411001", "occupation": "Teacher",
}


def _words(answers):
    return {**SHEET, **checked_answers(answers, TODAY)}


def _text(pdf):
    return " ".join(" ".join(page.get_text() for page in pymupdf.open(stream=pdf, filetype="pdf")).split())


def _refused(answers):
    with pytest.raises(AnswersRefused) as refused:
        checked_answers(answers, TODAY)
    return [(p.field, p.reason) for p in refused.value.problems]


def test_every_family_field_reaches_the_paper():
    assert set(ANSWERS) | set(FROM_SHEET) == set(FAMILY_FIELDS)
    text = _text(checked_standard_form("CLAIM-1", _words(ANSWERS)))
    for words in ("Synthetic Health TPA", "44 years 3 months", "05/09/1982", "[ ] Male [ ] Female [X] Third Gender", "[X] Yes [ ] No", "POL/12-34"):
        assert words in text


def test_without_answers_every_box_is_empty():
    text = _text(checked_standard_form("CLAIM-1", {}))
    assert "[X]" not in text and "[x]" not in text
    assert all(f.label in text for f in FIELDS)


def test_the_order_on_the_paper_is_the_order_of_the_form():
    words = _text(checked_standard_form("CLAIM-1", {})).split()
    places = [words.index(f.ref) for f in FIELDS]
    assert places == sorted(places)


def test_the_paper_says_what_it_is_and_what_is_not_known():
    pdf = pymupdf.open(stream=checked_standard_form("CLAIM-1", {}), filetype="pdf")
    text = " ".join(pdf[0].get_text().split())
    assert SOURCE.circular in text and "still in force" in text
    assert all("This is not an IRDAI or insurer form." in " ".join(page.get_text().split()) for page in pdf)
    assert not any(page.get_images() for page in pdf)
    assert "Do not sign this sheet." in _text(checked_standard_form("CLAIM-1", {}))


@pytest.mark.parametrize("field", [f.id for f in FIELDS if f.who != "family"])
def test_nobody_can_answer_for_the_doctor_the_hospital_or_a_declaration(field):
    assert _refused({field: "Yes"}) == [(field, "not_yours_to_fill")]
    with pytest.raises(AnswersRefused):
        checked_standard_form("CLAIM-1", {field: "Yes"})


@pytest.mark.parametrize("answers, problem", [
    ({"diagnosis": "Fever"}, ("diagnosis", "not_on_the_form")),
    ({"patient_name": "Someone else"}, ("patient_name", "taken_from_your_sheet")),
    ({"gender": "male"}, ("gender", "not_an_option")),
    ({"other_insurance": "true"}, ("other_insurance", "not_an_option")),
    ({"date_of_birth": "05/09/1982"}, ("date_of_birth", "not_a_date")),
    ({"date_of_birth": "2026-02-30"}, ("date_of_birth", "not_a_date")),
    ({"date_of_birth": "2026-12-30"}, ("date_of_birth", "not_a_date")),
    ({"date_of_birth": "0082-09-05"}, ("date_of_birth", "not_a_date")),
    ({"date_of_birth": "19820905"}, ("date_of_birth", "not_a_date")),
    ({"age": "about 44"}, ("age", "not_an_age")),
    ({"age": "44/12"}, ("age", "not_an_age")),
    ({"age": "-4"}, ("age", "not_an_age")),
    ({"age": "440"}, ("age", "not_an_age")),
    ({"age": "24", "date_of_birth": "1982-09-05"}, ("age", "age_and_birth_date_differ")),
    ({"other_insurance": "No", "other_insurance_company": "X"}, ("other_insurance_company", "only_after_yes")),
    ({"family_physician": "No", "family_physician_name": "Dr. X"}, ("family_physician_name", "only_after_yes")),
    ({"occupation": "x" * (MAX_ANSWER_CHARS + 1)}, ("occupation", "too_long")),
    ({"occupation": "தமிழ்"}, ("occupation", "cannot_be_printed")),
    ({"occupation": "a\x07b"}, ("occupation", "cannot_be_printed")),
])
def test_an_answer_that_does_not_fit_is_refused_by_field(answers, problem):
    assert _refused(answers) == [problem]


def test_a_refusal_never_repeats_what_was_written():
    with pytest.raises(AnswersRefused) as refused:
        checked_answers({"date_of_birth": "SECRET"}, TODAY)
    assert "SECRET" not in str(refused.value)


def test_a_blank_answer_is_no_answer():
    assert checked_answers({"other_insurance": "  ", "age": "", "occupation": "\n"}, TODAY) == {}
    # Details without the yes or no: the question stays open on the paper.
    assert checked_answers({"other_insurance_company": "X"}, TODAY) == {"other_insurance_company": "X"}


@pytest.mark.parametrize("age, words", [("0/2", "0 years 2 months"), ("44", "44 years"), ("44 / 3", "44 years 3 months"), ("४४", "44 years")])
def test_an_age_is_printed_with_its_units(age, words):
    assert checked_answers({"age": age}, TODAY) == {"age": words}


@pytest.mark.parametrize("answers", [
    {"patient_address": "फ्लॅट १२, सदाशिव पेठ, पुणे ४११०३०", "occupation": "शिक्षिका"},
    {"patient_address": "W" * MAX_ANSWER_CHARS, "other_insurance_details": "तीव्र पित्ताशय दाह " * 15},
    {"occupation": "2.O", "patient_address": "2.O", "employee_id": "2.J"},  # the same words as printed letters of the form
    {"occupation": "Hospital", "insured_card_id": "<b>x</b> & <y"},
    {"occupation": "[X] Yes"},
])
def test_awkward_answers_read_back(answers):
    assert checked_standard_form("CLAIM-1", _words(answers)).startswith(b"%PDF")


def test_random_answers_read_back():
    rng = random.Random(7)
    parts = ["Flat", "12/B,", "A&B", "<x", "M.G.", "Road", "(old)", "सदाशिव", "पेठ,", "क्षयरोग", "र्‍हास", "श्रीकृष्ण", "नाही.", "पुणे-४११०३०"]
    for _ in range(25):
        answers = {n: " ".join(rng.choice(parts) for _ in range(rng.randint(1, 9))) for n in ANSWERS if FIELD[n].kind == "text"}
        words = _words(answers)
        assert form_problems(paper._draw("C", words), words) == [], words


def test_a_vowel_sign_that_belongs_to_no_letter_is_refused_not_misprinted():
    with pytest.raises(AnswersRefused):
        checked_standard_form("CLAIM-1", _words({"contact_number": "bश ,9 Za/1ु/ु खXख चaिकंYो .Z&.c त& क&क-Ya9&,/9ग/ित,िचचabक.ख-शX91cb Z"}))


def test_a_wrong_missing_or_added_value_is_found():
    good = _words(ANSWERS)
    pdf = checked_standard_form("CLAIM-1", good)
    assert form_problems(pdf, {**good, "occupation": "Teache"}) == ["occupation"]
    assert form_problems(pdf, {**good, "other_insurance": "No"}) == ["other_insurance"]
    assert form_problems(pdf, {n: w for n, w in good.items() if n != "employee_id"}) == ["employee_id"], "an empty box must be empty"
    assert len(form_problems(b"%PDF-1.4 broken", good)) == len(FIELDS)


def test_something_printed_in_a_hospital_box_is_found(monkeypatch):
    real = paper.printed_words
    draws = iter([True] * len(FIELDS))

    def fills_in(field, answer):
        return "0" if field.id == "total_cost" and next(draws, False) else real(field, answer)

    monkeypatch.setattr(paper, "printed_words", fills_in)
    pdf = paper._draw("CLAIM-1", {})
    monkeypatch.setattr(paper, "printed_words", real)
    assert form_problems(pdf, {}) == ["total_cost"]


def test_a_dropped_field_is_found(monkeypatch):
    monkeypatch.setattr(paper, "FIELDS", tuple(f for f in FIELDS if f.id != "fir_number"))
    pdf = paper._draw("CLAIM-1", {})
    monkeypatch.setattr(paper, "FIELDS", FIELDS)
    assert form_problems(pdf, {}) == ["fir_number"]


def test_odd_text_is_refused_fast():
    started = time.perf_counter()
    for text in ("1/" * 20_000, "1 " * 20_000, "9" * 40_000):
        for field in ("age", "date_of_birth", "occupation"):
            assert _refused({field: text}) == [(field, "too_long")]
    assert time.perf_counter() - started < 1


def test_only_the_insurer_is_proposed_and_never_filled_in():
    facts = {"insurer_name": " Synthetic Insurer ", "diagnosis": "Fever", "sum_insured": "500000", "hospital_name": "City"}
    assert {n: [(p.value, p.source) for p in found] for n, found in propose_answers(facts).items()} == {
        "tpa_or_insurer": [("Synthetic Insurer", "case_fact")]}
    assert propose_answers({"insurer_name": "[REDACTED] Insurance"}) == {} == propose_answers({})
