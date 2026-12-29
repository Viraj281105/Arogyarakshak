"""P1: the fields of the official form, pinned. This list was typed from the page images on its own, not from the code."""

from daavisetu.standard_form import (
    DECLARATION_POINTS, FAMILY_FIELDS, FIELD, FIELDS, FROM_SHEET, PARTS, QUESTIONS, SOURCE,
)

# page of the circular | part and letters | label as printed | what goes in | who fills it
OFFICIAL = """
3|1.a|Name of TPA/Insurance company:|text|family
3|1.b|Toll free phone number:|text|family
3|1.c|Toll free fax:|text|hospital
3|1.d|Name of Hospital:|text|family
3|1.d.i|Address|text|hospital
3|1.d.ii|Rohini ID|text|hospital
3|1.d.iii|e-mail id|text|hospital
3|2.A|Name of the Patient:|text|family
3|2.B|Gender:|choice Male/Female/Third Gender|family
3|2.C|Age:|age (Years) / (Month)|family
3|2.D|Date of Birth:|date (DD/MM/YYYY)|family
3|2.E|Contact number:|text|family
3|2.F|Contact number of attending Relative:|text|family
3|2.G|Insured Card ID number:|text|family
3|2.H|Policy number/Name of Corporate:|text|family
3|2.I|Employee ID:|text|family
3|2.J|Currently do you have any other mediclaim /health insurance:|yes_no Yes/No|family
3|2.J.i|Company Name:|text|family
3|2.J.ii|Give Details:|text|family
3|2.K|Do you have a family Physician:|yes_no Yes/No|family
3|2.L|Name of the Family Physician:|text|family
3|2.M|Contact number, if any:|text|family
3|2.N|Current Address of Insured Patient:|text|family
3|2.O|Occupation of Insured Patient:|text|family
4|3.A|Name of the treating Doctor:|text|doctor
4|3.B|Contact number:|text|doctor
4|3.C|Nature of Illness/Disease with presenting complaint:|text|doctor
4|3.D|Relevant Critical Findings:|text|doctor
4|3.E|Duration of the present ailment|days Days|doctor
4|3.E.i|Date of First consultation:|date DD/MM/YYYY|doctor
4|3.E.ii|Past history of present ailment, if any|text|doctor
4|3.F|Provisional diagnosis:|text|doctor
4|3.F.i|ICD 10 code|text|doctor
4|3.G.i|Medical Management|tick|doctor
4|3.G.ii|Surgical Management|tick|doctor
4|3.G.iii|Intensive care|tick|doctor
4|3.G.iv|Investigation|tick|doctor
4|3.G.v|Non-allopathic treatment|tick|doctor
4|3.H|If investigation and/or Medical Management, provide details|text|doctor
4|3.H.i|Route of Drug Administration|text|doctor
4|3.I|If surgical, name of surgery|text|doctor
4|3.I.i|ICD 10 PCS code|text|doctor
4|3.J|If other treatment, provide details|text|doctor
4|3.K|How did injury occur|text|doctor
4|3.L.i|Is it RTA:|yes_no Yes/No|doctor
4|3.L.ii|Date of Injury:|date (DD/MM/YYYY)|doctor
4|3.L.iii|Report to Police|yes_no Yes/No|doctor
4|3.L.iv|FIR NO|text|doctor
4|3.L.v|Injury /Disease caused due to substance abuse/alcohol consumption|yes_no Yes/No|doctor
4|3.L.vi|Test conducted to establish this (if yes, attach report)|yes_no Yes/No|doctor
4|3.m|In case of Maternity|boxes G/P/L/A|doctor
4|3.m.i|expected date of Delivery|date DD/MM/YYYY|doctor
5|4.A|Date of admission|date (DD/MM/YYYY)|hospital
5|4.B|Time of admission|time ( HH : MM )|hospital
5|4.C|Is this an emergency/planned hospitalization event:|choice Emergency/Planned|hospital
5|4.D.i|Diabetes|month_year If yes (Since month/year)|doctor
5|4.D.ii|Heart disease|month_year If yes (Since month/year)|doctor
5|4.D.iii|Hypertension|month_year If yes (Since month/year)|doctor
5|4.D.iv|Hyperlipidemias|month_year If yes (Since month/year)|doctor
5|4.D.v|Osteoarthritis|month_year If yes (Since month/year)|doctor
5|4.D.vi|Asthma/COPD/Bronchitis|month_year If yes (Since month/year)|doctor
5|4.D.vii|Cancer|month_year If yes (Since month/year)|doctor
5|4.D.viii|Alcohol/Drug abuse|month_year If yes (Since month/year)|doctor
5|4.D.ix|Any HIV/ or STD Related ailment|month_year If yes (Since month/year)|doctor
5|4.D.x|Any other ailment, give details|text If yes (Since month/year)|doctor
5|4.E|Expected number of Days/stay in hospital|days Days|hospital
5|4.F|Days in ICU|days Days|hospital
5|4.G|Room Type|text|hospital
5|4.H|Per day room rent+nursing and service charges+ patients diet|amount|hospital
5|4.I|Expected cost of investigation + diagnostic|amount|hospital
5|4.J|ICU charges|amount|hospital
5|4.K|OT charges|amount|hospital
5|4.L|Professional fees Surgeon + Anesthetist Fees + consultation Charges:|amount|hospital
5|4.M|Medicines + Consumables + Cost of Implants (if applicable please specify)|amount|hospital
5|4.N|Other hospital expenses if any|amount|hospital
5|4.O|All-inclusive package charges if any applicable|amount|hospital
5|4.P|Sum Total expected cost of hospitalization|amount|hospital
6|5.a|Name of the treating doctor|text|declaration
6|5.b|Qualification:|text|declaration
6|5.c|Registration number with State code|text|declaration
6|5.seal|Hospital Seal (Must include Hospital ID)|seal|declaration
6|5.sign|Patient/Insured Name and Sign|signature|declaration
7|6.a|Patient’s / Insured’s Name:|text|declaration
7|6.b|Contact number:|text|declaration
7|6.email|e-mail Id (optional)|text|declaration
7|6.d|Patient’s / Insured’s Signature:|signature|declaration
7|6.date|Date:|date|declaration
7|6.time|Time:|time|declaration
8|7.seal|Hospital Seal|seal|declaration
8|7.sign|Doctor's Signature|signature|declaration
8|7.date|Date:|date|declaration
8|7.time|Time:|time|declaration
""".strip().splitlines()


def _line(field):
    printed = "/".join(field.options) or field.hint
    return f"{field.page}|{field.ref}|{field.label}|{f'{field.kind} {printed}'.strip()}|{field.who}"


def test_every_field_of_the_official_form_in_its_order():
    assert [_line(f) for f in FIELDS] == OFFICIAL
    assert len(OFFICIAL) == 92


def test_the_parts_and_the_lines_that_only_introduce_others():
    assert [p.heading for p in PARTS] == [
        "DETAILS OF THE THIRD PARTY ADMINISTRATOR/ INSURER/ HOSPITAL:", "TO BE FILLED BY INSURED/PATIENT",
        "TO BE FILLED BY TREATING DOCTOR/HOSPITAL", "DETAILS OF PATIENT ADMITTED", "DECLARATION",
        "DECLARATION BY THE PATIENT / REPRESENTATIVE", "HOSPITAL DECLARATION"]
    assert QUESTIONS == {"3.G": "Proposed line of treatment:", "3.L": "In case of accident",
                         "4.D": "Mandatory Past History of any chronic illness"}
    assert {f.under for f in FIELDS if f.under} == set(QUESTIONS)
    assert all(f.ref.startswith(f"{f.under}.") for f in FIELDS if f.under)
    assert DECLARATION_POINTS == {6: 8, 7: 9}


def test_ids_and_letters_are_used_once_and_point_at_real_fields():
    assert len(FIELD) == len({f.ref for f in FIELDS}) == len(FIELDS)
    order = {f.id: at for at, f in enumerate(FIELDS)}
    for f in FIELDS:
        if f.same_as:
            assert order[f.same_as] < order[f.id]
        if f.only_if_yes:
            assert FIELD[f.only_if_yes].kind == "yes_no"
    assert {f.id: f.same_as for f in FIELDS if f.same_as} == {
        "signing_doctor_name": "doctor_name", "signing_patient_name": "patient_name", "signing_contact_number": "contact_number",
        "hospital_seal_again": "hospital_seal"}


def test_the_family_is_never_asked_for_a_clinical_statement_a_cost_or_a_signature():
    assert len(FAMILY_FIELDS) == 20 and set(FROM_SHEET) < set(FAMILY_FIELDS)
    assert {FIELD[n].part for n in FAMILY_FIELDS} == {1, 2}
    assert not {FIELD[n].kind for n in FAMILY_FIELDS} & {"amount", "tick", "seal", "signature", "month_year", "days"}


def test_the_source_is_named_with_what_is_not_known():
    assert SOURCE.circular == "IRDA/HLT/REG/CIR/86/05/2019" and SOURCE.issued == "2019-05-27"
    assert "still in force" in SOURCE.not_known


def test_the_information_sheet_uses_the_words_and_order_of_the_form():
    from daavisetu.schema import FORM_SECTIONS

    printed = [f.label for f in FIELDS] + list(QUESTIONS.values())
    assert set(FORM_SECTIONS.values()) <= set(printed)
    assert list(FORM_SECTIONS) == ["hospital_name", "patient_name", "policy_number", "diagnosis", "treatment_plan", "estimated_cost"]
