"""P4: the finished sheet is read back, and every value must be found again in its own box with nothing cut off."""

import random

import pytest

from daavisetu import sheet_readback
from daavisetu.generator import ClaimData, generate_preauth_pdf
from daavisetu.sheet_readback import SheetCheckFailed, checked_sheet, sheet_problems

PLAIN = dict(policy_number="POL/12-34", patient_name="Asha Rao", hospital_name="City Care Hospital", diagnosis="Hb < 5 & fever",
             treatment_plan="Appendectomy", estimated_cost=45030.5)


def _data(**changes):
    return ClaimData(**{**PLAIN, **changes})


def _problems(printed, expected):
    return {(p.field, p.reason) for p in sheet_problems(generate_preauth_pdf("CLAIM-1", printed), expected)}


@pytest.mark.parametrize("changes", [
    {},
    {"patient_name": "सुनीता विष्णु देशमुख", "hospital_name": "दीनानाथ मंगेशकर रुग्णालय, पुणे"},
    {"diagnosis": "पित्ताशयातील खडे आणि तीव्र दाह (K80.0) Hb < 5", "treatment_plan": "Laparoscopic Cholecystectomy शस्त्रक्रिया"},
    {"diagnosis": "तीव्र अपेंडिसाइटिस, क्षयरोग, ज्ञात नहीं; श्वसन र्‍हास", "patient_name": "श्रीकृष्ण ॲडव्होकेट ळकार"},
    {"policy_number": "P" * 60},
    {"treatment_plan": "Laparoscopic cholecystectomy under general anaesthesia. " * 10},
    {"diagnosis": "तीव्र पित्ताशय दाह और पथरी " * 20},
    {"patient_name": "<b>bold</b> & <unclosed"},
    {"diagnosis": "Creatinine ≥ 2.0 → dialysis"},
    {"estimated_cost": 999999999.99},
    {"estimated_cost": 200000, "sum_insured": 100000},
])
def test_what_was_entered_reads_back(changes):
    assert checked_sheet("CLAIM-1", _data(**changes)).startswith(b"%PDF")


def test_random_hindi_and_marathi_words_read_back():
    letters, signs = "कखगघचछजझटठडढणतथदधनपफबभमयरलवशषसहळ", ["", "ा", "ि", "ी", "ु", "ू", "े", "ै", "ो", "ौ", "ं", "ः"]
    rng = random.Random(4)

    def word():
        return "".join(rng.choice(letters) + ("्" + rng.choice(letters) if rng.random() < 0.3 else "") + rng.choice(signs) for _ in range(rng.randint(2, 6)))

    for _ in range(40):
        data = _data(patient_name=" ".join(word() for _ in range(3)), diagnosis=" ".join(word() for _ in range(12)))
        assert sheet_problems(generate_preauth_pdf("C", data), data) == [], data


@pytest.mark.parametrize("field, printed, entered", [
    ("policy_number", "POL/12-3", "POL/12-34"),
    ("patient_name", "Asha", "Asha Rao"),
    ("diagnosis", "तीव्र दाह", "तीव्र दाह नाही"),
    ("estimated_cost", 45030, 45030.5),
])
def test_a_value_that_is_not_the_one_entered_is_named(field, printed, entered):
    assert _problems(_data(**{field: printed}), _data(**{field: entered})) == {(field, "not_found")}


def test_two_values_in_each_others_boxes_are_both_named():
    swapped = _data(patient_name=PLAIN["hospital_name"], hospital_name=PLAIN["patient_name"])
    assert _problems(swapped, _data()) == {("patient_name", "not_found"), ("hospital_name", "not_found")}


@pytest.mark.parametrize("text", ["தமிழ்", "Asha 😀", "Asha\x07Rao", "আশা"])
def test_letters_the_sheet_cannot_print_are_refused_by_field(text):
    with pytest.raises(SheetCheckFailed) as failed:
        checked_sheet("CLAIM-1", _data(patient_name=text))
    assert [(p.field, p.reason) for p in failed.value.problems] == [("patient_name", "cannot_be_printed")]
    assert text not in str(failed.value), "the message names the field, never its value"


def test_a_value_longer_than_a_page_is_refused_by_field():
    with pytest.raises(SheetCheckFailed) as failed:
        checked_sheet("CLAIM-1", _data(treatment_plan="word " * 3000))
    assert [(p.field, p.reason) for p in failed.value.problems] == [("treatment_plan", "too_long")]


def test_an_amount_that_the_sheet_would_round_is_refused():
    with pytest.raises(SheetCheckFailed) as failed:
        checked_sheet("CLAIM-1", _data(estimated_cost=45030.567))
    assert [p.field for p in failed.value.problems] == ["estimated_cost"]


def test_text_that_runs_out_of_its_box_is_cut_off(monkeypatch):
    """The words are all in the file, but the last ones are drawn over the next box."""
    from daavisetu import generator

    real = generator.Text

    def one_line(text, style, *args, **kwargs):
        if style.name == "CellVal":
            style.splitLongWords = 0
        return real(text, style, *args, **kwargs)

    monkeypatch.setattr(generator, "Text", one_line)
    assert ("policy_number", "cut_off") in _problems(_data(policy_number="P" * 60), _data(policy_number="P" * 60))


@pytest.mark.parametrize("name, lost", [
    ("सुनीता देशमुख", " देशमुख"),
    ("सीता शिंदे", "ं"),  # this mark takes no width of its own
])
def test_letters_missing_from_the_drawing_are_found_though_the_hidden_text_is_whole(monkeypatch, name, lost):
    """Hindi text carries a hidden copy for copying and reading aloud. The check must look at what is drawn."""
    from kadi import pdf_text

    real = pdf_text.Text.__init__

    def drops_letters(self, text, *args, **kwargs):
        real(self, text.replace(lost, ""), *args, **kwargs)
        if self.words:
            self.words = text.split()

    data = _data(patient_name=name)
    monkeypatch.setattr(pdf_text.Text, "__init__", drops_letters)
    assert _problems(data, data) == {("patient_name", "not_found")}


def test_boxes_left_for_the_hospital_say_so_and_read_back():
    import fitz

    data = _data(diagnosis="", treatment_plan="", estimated_cost=None)
    text = " ".join(fitz.open(stream=checked_sheet("CLAIM-1", data), filetype="pdf")[0].get_text().split())
    assert text.count("To be filled in by the hospital") == 3
    assert "complete and truthful" not in text, "the patient cannot declare a sheet complete that is not"


@pytest.mark.parametrize("field", ["patient_name", "policy_number", "hospital_name"])
def test_a_detail_only_the_person_knows_is_never_left_for_the_hospital(field):
    with pytest.raises(SheetCheckFailed) as failed:
        checked_sheet("CLAIM-1", _data(**{field: " "}))
    assert [p.field for p in failed.value.problems] == [field]


def test_a_file_that_is_no_sheet_fails_every_field():
    assert {p.field for p in sheet_problems(b"%PDF-1.4 broken", _data())} == set(sheet_readback.LABELS)
