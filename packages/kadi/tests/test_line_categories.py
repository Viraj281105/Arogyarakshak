"""Which kind of charge a bill line is, from its own words. A line the words do not settle is left unsorted."""

import pytest

from kadi.line_categories import LineCategory, categorise_line

C = LineCategory
EXPECTED = {
    C.ROOM: ["Room Rent (Private Ward) 3 days", "ICU Charges 2 days", "Bed charges", "Nursing Charges", "Ward Stay", "Diet charges", "NICU per day",
             "Semi Private Room", "Attendant bed"],
    C.DOCTOR: ["Doctor Consultation", "Super Speciality Consultation 4 visits", "ICU consultation (Qty 3)", "Physician visit", "Dr. Visit Charges", "RMO charges",
               "Surgeon visit", "OPD Consultation"],
    C.TREATMENT: ["Laparoscopic Appendectomy", "Appendectomy Package", "Operation Theatre Charges", "OT Charges", "Surgeon's Fee", "Anaesthesia Charges",
                  "Haemodialysis", "Physiotherapy session", "Dressing", "Blood Transfusion", "Total Knee Replacement", "Pacemaker implantation",
                  "Coronary Angioplasty with stent", "Chemotherapy", "Suture removal", "Catheterisation"],
    C.TESTS: ["Complete Blood Count", "CBC", "X Ray Chest", "MRI Brain Without Contrast", "Ultrasound Whole Abdomen", "2D Echo", "Blood Sugar", "LFT", "ECG",
              "Vitamin D test", "Laboratory Charges", "Histopathology", "HbA1c", "CT Scan Head", "Urine Routine", "Investigations", "Blood glucose monitoring"],
    C.MEDICINES: ["Paracetamol IV", "Tab Dolo 650", "Pharmacy", "Medicines", "Inj Ceftriaxone 1gm", "Drugs", "Anaesthesia drugs", "IV fluids", "Normal Saline 500 ml",
                  "Pharmacy Charges"],
    C.SUPPLIES: ["PPE Kit", "Surgical Gloves", "Disposable Syringe 5 ml", "OT Consumables", "IV Cannula", "Cotton roll", "Syringe pump 2 days", "Oxygen charges",
                 "Ventilator charges", "Surgical disposables", "Nebuliser mask"],
    C.IMPLANTS: ["Knee implant", "Drug eluting stent", "Intraocular lens", "Hernia mesh", "Orthopaedic plate and screws", "Pacemaker"],
    C.FEES: ["Registration Charges", "Medical Records Processing Fee", "Admission Charges", "Ambulance", "Service charge", "Discharge summary charges",
             "Documentation charges", "Biomedical waste charges"],
}


@pytest.mark.parametrize("category, name", [(c, n) for c, names in EXPECTED.items() for n in names])
def test_common_bill_lines(category, name):
    assert categorise_line(name) is category


@pytest.mark.parametrize("name", ["Zzyzx Gadget", "Miscellaneous", "Other charges", "Charges", "", "   ", None, "अज्ञात शुल्क", "Package", "12345"])
def test_a_line_the_words_do_not_settle_is_left_unsorted(name):
    assert categorise_line(name) is C.UNSORTED


def test_spelling_case_and_spacing_do_not_matter():
    assert categorise_line("  ROOM   RENT ") is C.ROOM
    assert categorise_line("ANESTHESIA") is categorise_line("anaesthesia") is C.TREATMENT


def test_a_word_inside_another_word_does_not_count():
    assert categorise_line("Bedazzle Rooming") is C.UNSORTED


def test_a_very_long_name_is_quick():
    assert categorise_line("ward " * 20000) is C.ROOM


# Names from the CGHS list that the first version of the word list got wrong or missed.
@pytest.mark.parametrize("category, name", [
    (C.TESTS, "Blood gas analysis / Arterial Blood Gas (ABG)"), (C.TESTS, "Semen Analysis (Automated/Manual)"), (C.TESTS, "MRI SPECTROSCOPY"),
    (C.TESTS, "Total Leucocytic Count (TLC)"), (C.TESTS, "Anti HEV IgM"), (C.TESTS, "Follicle stimulating hormone (FSH)"), (C.TESTS, "Barium Meal follow through"),
    (C.TREATMENT, "Single drug Chemotherapy"), (C.TREATMENT, "Phaco with foldable IOL (silicone and acrylic)"), (C.TREATMENT, "Pyloric balloon dilatation"),
    (C.TREATMENT, "Haemodialysis for Sero negative cases including the cost of consumables"), (C.TREATMENT, "Amputations - Below Knee"),
    (C.TREATMENT, "Glaucoma surgery with Glaucoma valves"),
])
def test_official_names(category, name):
    assert categorise_line(name) is category
