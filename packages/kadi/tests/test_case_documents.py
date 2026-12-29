"""Reading a policy schedule, a discharge summary and a printed prescription (ADR-077). Every paper here is invented."""

import time
from datetime import date

import pytest

from kadi.case_documents import CaseRecord, DocumentType, disagreements, read_document
from kadi.case_documents.models import FIELDS
from kadi.denial_letter.models import FactState, quote_appears_in
from kadi.policy_document import PolicyPage, pages_from_text

POLICY, STAY, RX = DocumentType.POLICY_SCHEDULE, DocumentType.DISCHARGE_SUMMARY, DocumentType.PRESCRIPTION


def read(kind, text):
    return read_document(kind, pages_from_text(text))


def value(kind, text, name):
    return read(kind, text).fact(name).value


def medicines(text):
    return [(m.name, m.strength, m.form, m.dose) for m in read(RX, text).lines if m.kind == "medicine"]


def unread(text):
    return [m.text for m in read(RX, text).lines if m.kind == "unread"]


# ---- every type

@pytest.mark.parametrize("kind", list(DocumentType))
def test_every_field_of_the_type_is_there_even_for_an_empty_or_foreign_paper(kind):
    for text in ("", "Dear all, the meeting is on Monday."):
        reading = read(kind, text)
        assert [f.name for f in reading.fields] == list(FIELDS[kind])
        assert reading.count(FactState.NOT_FOUND) == len(FIELDS[kind]) and reading.lines == []


def test_a_value_comes_with_words_that_stand_in_the_paper_and_their_page():
    pages = [PolicyPage(1, "Welcome letter"), PolicyPage(2, "Policy No. : AB/1234/26\nSum Insured : Rs. ५,००,०००")]
    reading = read_document(POLICY, pages)
    for item in reading.fields:
        if item.fact.value:
            assert item.page == 2 and quote_appears_in(item.fact.quote, pages[1].text)
    assert reading.fact("sum_insured").value == "500000"


BIG = 100_000
HOSTILE = {
    "spaces": "Policy No" + " " * BIG, "digits": "1" * BIG, "dashes": "Rx\n" + "- " * (BIG // 2), "labels": "Sum Insured " * (BIG // 12), "label rows": "Sum Insured : 5\n" * (BIG // 16),
    "plus": "Rx\nTab " + "a + " * (BIG // 4), "bars": "|" * BIG, "doctor": "Dr. " + "a " * (BIG // 2), "doctors": "Dr. a b c\n" * (BIG // 10), "one long word": "Dr. " + "a" * BIG,
    "medicines": "Rx\n" + "Tab Paracetamol 500 mg 1-0-1\n" * (BIG // 30), "medicines in a row": "Rx\n" + "Tab Paracetamol 500 mg OD " * (BIG // 26), "words": "Rx\n" + "x y z\n" * (BIG // 6),
    "diagnoses": "Diagnosis: a,\n" * (BIG // 14), "strengths": "Rx\n" + "5 mg + " * (BIG // 7), "dots": "Policy No" + "." * BIG, "brackets": "Policy No " + "(" * BIG, "admitted": "admitted to " * (BIG // 12),
    "from": "From 01/01/2026 " * (BIG // 16), "diagnosis lines": "Diagnosis:\n" + "word\n" * (BIG // 5),
}


@pytest.mark.parametrize("name", list(HOSTILE))
def test_a_strange_paper_neither_stops_the_reader_nor_keeps_it_busy(name):
    for kind in DocumentType:
        started = time.perf_counter()
        read(kind, HOSTILE[name])
        assert time.perf_counter() - started < 2.0, kind


# ---- policy schedule

@pytest.mark.parametrize("period", ["05.02.2026 to 04.02.2027", "05/02/2026 - 04/02/2027", "From 00:00 hrs of 05/02/2026 to midnight of 04/02/2027", "05-Feb-2026 To 04-Feb-2027"])
def test_a_policy_period_in_its_usual_forms(period):
    reading = read(POLICY, f"Policy Period : {period}")
    assert (reading.fact("period_start").value, reading.fact("period_end").value) == ("2026-02-05", "2027-02-04")


def test_two_sums_insured_are_not_chosen_between():
    fact = read(POLICY, "Sum Insured per person 5 Lakhs\nTotal Sum Insured 15 Lakhs").fact("sum_insured")
    assert fact.state is FactState.UNCLEAR and fact.value is None


def test_a_small_figure_is_in_lakhs_only_where_the_paper_says_so():
    assert value(POLICY, "Sum Insured (Rs. in Lakhs) : 10", "sum_insured") == "1000000"
    assert value(POLICY, "Sum Insured : 10", "sum_insured") is None


def test_the_policy_before_this_one_gives_no_values():
    text = "Policy No. : NEW/2026/11\n\nPrevious Policy Details\nPolicy No. : OLD/2025/55\nSum Insured : Rs. 3,00,000\n"
    assert value(POLICY, text, "policy_number") == "NEW/2026/11" and value(POLICY, text, "sum_insured") is None


def test_a_rule_of_the_wording_is_not_a_value_of_the_schedule():
    text = "Waiting period for pre-existing diseases is 36 months under this wording.\nThe initial waiting period of 30 days applies to all."
    reading = read(POLICY, text)
    assert reading.fact("waiting_pre_existing").value is None and reading.fact("waiting_initial").value is None


def test_the_schedule_is_found_among_the_pages_of_the_wording():
    wording = "Section 4\nCo-payment : 50% where the insured chooses a room above the limit\nThe Company shall not be liable."
    schedule = "Policy No. : AB/1234/26\nPolicy Period : 01/04/2026 to 31/03/2027\nSum Insured : Rs. 5,00,000\nCo-payment : 10%"
    reading = read_document(POLICY, [PolicyPage(1, wording), PolicyPage(2, schedule), PolicyPage(3, wording), PolicyPage(4, wording)])
    assert reading.fact("co_payment").value == "10%"
    assert next(f.page for f in reading.fields if f.name == "co_payment") == 2


def test_words_before_the_insurers_name_are_not_part_of_it():
    assert value(POLICY, "Issued by Kaveri United Insurance Co Ltd\nPolicy No: KU/5567/1", "insurer_name") == "Kaveri United Insurance Co Ltd"


def test_a_waiting_period_that_is_waived_is_told():
    for text in ("Pre-existing diseases: Covered from day one", "| Pre-existing diseases | Covered from day one |"):
        assert value(POLICY, text, "waiting_pre_existing") == "Covered from day one"


def test_a_column_of_diseases_is_not_a_waiting_period():
    text = "NAME       SUM INSURED    PRE-EXISTING DISEASE\nA. More    3,00,000       NIL\nB. More    3,00,000       NIL"
    assert value(POLICY, text, "sum_insured") == "300000" and value(POLICY, text, "waiting_pre_existing") is None
    assert value(POLICY, "PED waiting period: Nil", "waiting_pre_existing") == "Nil"


def test_the_day_somebody_joined_the_firm_is_not_the_day_the_cover_began():
    text = "| Date of joining | 01.07.2024 |\n| Cover from | 01.04.2026 |\n| Cover to | 31.03.2027 |"
    reading = read(POLICY, text)
    assert (reading.fact("first_inception_date").value, reading.fact("period_start").value, reading.fact("period_end").value) == (None, "2026-04-01", "2027-03-31")


def test_the_previous_policy_number_on_the_same_row_is_left_out():
    assert value(POLICY, "POLICY NO : 163200/48/5512       PREV. POLICY NO : 163200/48/4410", "policy_number") == "163200/48/5512"


def test_a_marathi_period_and_a_room_limit_in_words():
    text = "विम्याचा कालावधी: २०/०३/२०२६ पासून १९/०३/२०२७ पर्यंत\nविम्याची रक्कम: ₹ ५,००,०००\nRoom rent restricted to Rs.4,000 per day"
    reading = read(POLICY, text)
    assert (reading.fact("period_end").value, reading.fact("sum_insured").value, reading.fact("room_rent_limit").value) == ("2027-03-19", "500000", "Rs.4,000 per day")


def test_a_form_with_one_space_between_label_and_value():
    text = "Policy Number KHI/IND/0091822\nCo-payment No\nWaiting Period for Pre-existing Diseases 2 years\nRoom Rent Eligibility Single Private AC Room"
    reading = read(POLICY, text)
    assert [reading.fact(n).value for n in ("co_payment", "waiting_pre_existing", "room_rent_limit")] == ["No", "2 years", "Single Private AC Room"]
    assert value(POLICY, "Co-payment of 20% applies for treatment in zone A", "co_payment") is None


# ---- discharge summary

def test_a_certificate_in_sentences():
    text = "Shri B. Gaikwad was admitted in Yashoda Nursing Home, Latur from 08/07/2026 to 12/07/2026 under my care.\nDr. Kiran Bhosale\nMBBS MD"
    reading = read(STAY, text)
    assert [reading.fact(n).value for n in ("hospital_name", "admission_date", "discharge_date", "treating_doctor")] == ["Yashoda Nursing Home", "2026-07-08", "2026-07-12", "Dr. Kiran Bhosale"]
    earlier = "He was previously admitted in Asha Hospital from 01/02/2025 to 03/02/2025."
    assert read(STAY, earlier).count(FactState.NOT_FOUND) == len(FIELDS[STAY])


def test_short_labels_of_a_card():
    text = "Admission: 11 June 2026\nDischarge: 14 June 2026\nProvisional Dx : PUO\nFinal Dx : Scrub typhus\nOperative procedure: Nil"
    reading = read(STAY, text)
    assert [reading.fact(n).value for n in ("admission_date", "discharge_date", "diagnosis", "procedure")] == ["2026-06-11", "2026-06-14", "Scrub typhus", "Nil"]



def test_every_line_under_a_diagnosis_heading_is_kept():
    assert value(STAY, "Diagnosis:\nPneumonia, right lower lobe\nCOPD\nTreatment: Oxygen", "diagnosis") == "Pneumonia, right lower lobe; COPD"
    assert value(STAY, "Diagnosis\nPneumonia\n\nPatient is a teacher.", "diagnosis") == "Pneumonia"


def test_a_provisional_diagnosis_is_not_the_diagnosis():
    assert value(STAY, "Provisional Diagnosis : Unstable angina\nFinal Diagnosis : Gastritis", "diagnosis") == "Gastritis"
    assert value(STAY, "Provisional Diagnosis : Unstable angina", "diagnosis") is None


def test_an_earlier_stay_is_left_out_and_two_dates_are_not_chosen_between():
    text = "She was admitted on 2 January 2026 and discharged on 9 January 2026. She had a previous admission on 11 August 2024."
    assert value(STAY, text, "admission_date") == "2026-01-02" and value(STAY, text, "discharge_date") == "2026-01-09"
    assert read(STAY, "Date of Admission: 03/04/2026\nDate of Admission: 04/03/2026").fact("admission_date").state is FactState.UNCLEAR


def test_a_second_line_of_the_same_cell_belongs_to_the_diagnosis():
    text = "Discharge Diagnosis : Acute ischaemic stroke\n                      Atrial fibrillation\nProcedures   : MRI brain"
    assert value(STAY, text, "diagnosis") == "Acute ischaemic stroke; Atrial fibrillation"


def test_a_speciality_in_brackets_and_an_owner_are_not_names():
    text = "Mangalmurti Hospital\n(A unit of Mangalmurti Healthcare LLP)\nPrimary Consultant : Dr. Rohit Nair (Neurology)"
    assert value(STAY, text, "hospital_name") == "Mangalmurti Hospital" and value(STAY, text, "treating_doctor") == "Dr. Rohit Nair"


# ---- prescription

def test_a_combination_is_never_shortened_to_its_first_medicine():
    for line, name, strength in [
        ("Tab Metformin 500 mg + Glimepiride 2 mg OD", "Metformin 500 mg + Glimepiride 2 mg", None),
        ("Tab. Telmisartan 40 mg & Hydrochlorothiazide 12.5 mg OD", "Telmisartan 40 mg & Hydrochlorothiazide 12.5 mg", None),
        ("Tab Amoxicillin + Clavulanic Acid 625 mg OD", "Amoxicillin + Clavulanic Acid", "625 mg"),
        ("Tab Telmisartan + Amlodipine 40 mg + 5 mg OD", "Telmisartan + Amlodipine", "40 mg + 5 mg"),
    ]:
        assert medicines(f"Rx\n{line}") == [(name, strength, "Tab", "OD")]


def test_a_volume_to_take_is_not_a_strength():
    assert medicines("Rx\nSyp. Lactulose 15 ml at bed time") == [("Lactulose", None, "Syp", "15 ml at bed time")]
    assert medicines("Rx\nSyp. Paracetamol 250 mg/5 ml 10 ml TDS") == [("Paracetamol", "250 mg/5 ml", "Syp", "10 ml TDS")]


def test_two_medicines_on_one_line_are_two_medicines():
    assert medicines("Rx\nTab Paracetamol 500 mg TDS, Tab Cetirizine 10 mg HS") == [("Paracetamol", "500 mg", "Tab", "TDS"), ("Cetirizine", "10 mg", "Tab", "HS")]
    assert medicines("Rx\nTab Azithromycin 500 mg OD Tab Pantoprazole 40 mg OD") == [("Azithromycin", "500 mg", "Tab", "OD"), ("Pantoprazole", "40 mg", "Tab", "OD")]
    assert medicines("Rx\nTab Paracetamol 500 mg 1 tab Morning 1 tab Night") == [("Paracetamol", "500 mg", "Tab", "1 tab Morning 1 tab Night")]


@pytest.mark.parametrize("line", [
    "Stop Tab Atenolol 50 mg", "Tab Metformin 1 g - on hold", "Do not take Aspirin 75 mg", "Tab Ibuprofen 400 mg - discontinued", "Allergic to Penicillin 500 mg", "Tab Atenolol 50 mg OD (stop after 2 days?)",
    "टैबलेट एटेनोलोल 50 मिग्रा बंद करें", "टॅबलेट ॲटेनोलोल 50 मिग्रा घेऊ नका"])
def test_a_medicine_to_stop_or_avoid_is_shown_but_not_taken_as_prescribed(line):
    text = f"Rx\nTab Paracetamol 500 mg OD\n{line}"
    assert [m[0] for m in medicines(text)] == ["Paracetamol"] and unread(text) == [line]


def test_letters_that_stand_for_digits_leave_the_line_unread():
    assert unread("Rx\nTab Paracetamol 65O mg 1-0-1\nTab Thyronorm 5O mcg") == ["Tab Paracetamol 65O mg 1-0-1", "Tab Thyronorm 5O mcg"]


def test_a_number_that_belongs_to_the_name_and_short_form_letters():
    assert medicines("Rx\nTab. Dolo-650 1-1-1\nT. Amlodipine 5 mg OD\nC. Omez 20 BD") == [
        ("Dolo-650", None, "Tab", "1-1-1"), ("Amlodipine", "5 mg", "T", "OD"), ("Omez 20", None, "C", "BD")]


def test_a_medicine_printed_over_several_lines_is_put_together():
    text = "Rx\n1.\nTab Paracetamol\n650 mg\n1-0-1\n2.\nTab Cetirizine\n10 mg\n0-0-1"
    assert medicines(text) == [("Paracetamol", "650 mg", "Tab", "1-0-1"), ("Cetirizine", "10 mg", "Tab", "0-0-1")] and unread(text) == []


def test_a_medicine_after_the_advice_or_before_the_heading_is_not_lost():
    assert [m[0] for m in medicines("Rx\nTab Paracetamol 500 mg OD\nNote: take with food\nTab Cetirizine 10 mg HS\nSignature")] == ["Paracetamol", "Cetirizine"]
    text = "On Tab Metformin 500 mg BD\nTab Telma 40 mg OD\nRx\nTab Paracetamol 500 mg OD"
    assert [m[0] for m in medicines(text)] == ["Paracetamol"] and "Tab Telma 40 mg OD" in unread(text)


def test_the_words_of_a_line_are_kept_in_their_own_digits():
    assert medicines("औषधे\n१. टॅबलेट डायक्लोफेनॅक ५० मिग्रा दिवसातून दोन वेळा") == [("डायक्लोफेनॅक", "५० मिग्रा", "टॅबलेट", "दिवसातून दोन वेळा")]


def test_the_head_gives_the_doctor_and_the_date():
    text = "Dr. A. B. Deshpande MD (Med)\nOPD  24.09.2026   Nasreen Pathan 46 F\nRx\nS.No  Drug Name    Form\n1     Rivaroxaban  Tab\nDr. A. B. Deshpande"
    assert value(RX, text, "prescription_date") == "2026-09-24" and value(RX, text, "prescriber") == "Dr. A. B. Deshpande"
    assert value(RX, "Name  Drug Name\nDrug Name: Rivaroxaban", "prescriber") is None


def test_an_order_for_a_test_is_shown_and_not_taken_for_a_medicine():
    text = "Rx\nTab Paracetamol 500 mg OD\nRepeat S. creatinine after 5 days"
    assert medicines(text) == [("Paracetamol", "500 mg", "Tab", "OD")] and unread(text) == ["Repeat S. creatinine after 5 days"]


@pytest.mark.parametrize("line", ["Amoxyclav 625 1 BD 5 days", "Repeat all medicines as before", "Two white tablets from the ward", "~~ smudge ~~", "Folic acid"])
def test_no_line_between_two_medicines_is_ever_dropped(line):
    reading = read(RX, f"Dr. A. Rao\nDate 04.03.2026\nRx\n{line}\nTab Paracetamol 500 mg OD\n{line}\nTab Cetirizine 10 mg HS")
    assert [item.text for item in reading.lines] == [line, "Tab Paracetamol 500 mg OD", line, "Tab Cetirizine 10 mg HS"]


def test_words_after_the_name_are_not_part_of_the_name():
    assert medicines("Rx\nTab. Ecosprin 75 to restart after 2 weeks\nPovidone iodine ointment L/A BD\nE/D Nepafenac 0.1% TDS\nAmoxyclav 625 1 BD\nInj. Enoxaparin 0.6 ml S/C - once daily") == [
        ("Ecosprin 75", None, "Tab", "to restart after 2 weeks"), ("Povidone iodine", None, "ointment", "L/A BD"),
        ("Nepafenac", "0.1%", "E/D", "TDS"), ("Amoxyclav 625", None, None, "1 BD"), ("Enoxaparin", None, "Inj", "0.6 ml S/C - once daily")]


# ---- the paper against the case

def test_a_difference_is_named_and_nothing_is_decided():
    reading = read(POLICY, "Policy No. : AB/1234/26\nPolicy Period : 01/04/2026 to 31/03/2027\nSum Insured : Rs. 5,00,000")
    case = CaseRecord(facts={"policy_number": "ab-1234-26", "sum_insured": "300000", "admission_date": "2026-03-20"})
    assert [(d.kind, d.field) for d in disagreements(reading, case)] == [("differs_from_case", "sum_insured"), ("stay_outside_policy_period", "period_start")]


def test_a_stay_is_compared_with_the_policy_period_of_the_case():
    reading = read(STAY, "Date of Admission: 20/03/2026\nDate of Discharge: 25/03/2026")
    case = CaseRecord(facts={"policy_start": "2026-04-01", "policy_end": "2027-03-31"})
    assert [(d.kind, d.field, d.other_value) for d in disagreements(reading, case)] == [("stay_outside_policy_period", "admission_date", "2026-04-01 / 2027-03-31")]


def test_a_paper_that_contradicts_itself_is_told_without_a_case():
    reading = read(STAY, "Date of Admission: 15/03/2026\nDate of Discharge: 12/03/2026")
    assert [d.kind for d in disagreements(reading)] == ["ends_before_it_starts"]


def test_names_in_two_scripts_are_not_called_different():
    reading = read(STAY, "आशा अस्पताल\nभर्ती की तिथि : 10/04/2026")
    assert disagreements(reading, CaseRecord(facts={"hospital_name": "Asha Hospital"})) == []


def test_the_reader_needs_no_clock():
    assert date.fromisoformat(value(RX, "Date : 16/03/2026\nRx\nTab Paracetamol 500 mg OD", "prescription_date"))


@pytest.mark.parametrize("line, name, limit", [
    ("Cataract limit : Rs. 40,000 per eye", "Cataract limit", "Rs. 40,000 per eye"),
    ("Joint replacement surgery capping : Rs. 1,50,000", "Joint replacement surgery capping", "Rs. 1,50,000"),
    ("Maternity limit      Rs. 50,000", "Maternity limit", "Rs. 50,000"),
])
def test_a_limit_named_after_its_treatment_is_a_limit(line, name, limit):
    lines = read_document(DocumentType.POLICY_SCHEDULE, pages_from_text(f"Policy No. : AB/1234\n{line}\nCo-payment : 10%")).lines
    assert [(x.kind, x.name, x.limit) for x in lines] == [("sub_limit", name, limit)]


def test_the_other_limits_of_a_policy_are_not_limits_of_a_treatment():
    text = "Policy No. : AB/1234\nRoom Rent Limit : 1% of the sum insured\nLimit of indemnity : Rs. 5,00,000\nAge limit : 65 years"
    assert read_document(DocumentType.POLICY_SCHEDULE, pages_from_text(text)).lines == []
