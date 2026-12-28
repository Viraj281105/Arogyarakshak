"""
DaaviSetu: the fields of the standard cashless request form, Part C (plan item P1, ADR-074).

Copied by hand from the page images of the circular named in ``SOURCE``: section, printed label, order and page. Spelling and
punctuation are the form's own. Two things are ours, because the form does not say them: the number of each part, and who fills the
first part (the form names nobody). For the doctor's parts the form says "Treating Doctor/Hospital" and does not divide them;
``who`` is our division.

``tests/test_standard_form.py`` holds the same list again. Change both together, and only with the circular open.
"""

from typing import Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, ConfigDict, Field

Kind = Literal["text", "date", "time", "month_year", "days", "age", "yes_no", "choice", "boxes", "tick", "amount", "seal", "signature"]
Who = Literal["family", "doctor", "hospital", "declaration"]


class FormSource(BaseModel):
    title: str
    circular: str
    issued: str
    pages: str
    not_known: str


SOURCE = FormSource(
    title="Request for Cashless Hospitalisation for Health Insurance Policy, Part C (Revised)",
    circular="IRDA/HLT/REG/CIR/86/05/2019",
    issued="2019-05-27",
    pages="3 to 8",
    not_known="We have not found a statement that this version is still in force. Your hospital or insurer may use another one.",
)


class FormPart(BaseModel):
    model_config = ConfigDict(frozen=True)

    number: int = Field(..., description="Our own number. The form does not number its parts.")
    heading: str = Field(..., description="As printed on the form.")


PARTS: Tuple[FormPart, ...] = (
    FormPart(number=1, heading="DETAILS OF THE THIRD PARTY ADMINISTRATOR/ INSURER/ HOSPITAL:"),
    FormPart(number=2, heading="TO BE FILLED BY INSURED/PATIENT"),
    FormPart(number=3, heading="TO BE FILLED BY TREATING DOCTOR/HOSPITAL"),
    FormPart(number=4, heading="DETAILS OF PATIENT ADMITTED"),
    FormPart(number=5, heading="DECLARATION"),
    FormPart(number=6, heading="DECLARATION BY THE PATIENT / REPRESENTATIVE"),
    FormPart(number=7, heading="HOSPITAL DECLARATION"),
)

# "boxes": the form prints boxes and does not say whether they take a tick or a number.
# Lines that have a letter of their own on the form but nothing to fill in: they introduce the lines below them.
QUESTIONS: Dict[str, str] = {
    "3.G": "Proposed line of treatment:",
    "3.L": "In case of accident",
    "4.D": "Mandatory Past History of any chronic illness",
}

# Points of the declarations a person reads before signing. They hold nothing to fill in, and the sheet does not reprint them.
DECLARATION_POINTS: Dict[int, int] = {6: 8, 7: 9}


class FormField(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    part: int
    page: int = Field(..., description="Page of the circular.")
    ref: str = Field(..., description="Part and the letters printed on the form, for example 2.J.i. Lines without a letter have a word.")
    label: str = Field(..., description="As printed on the form.")
    kind: Kind
    who: Who
    hint: str = Field("", description="What the form prints beside the empty space.")
    options: Tuple[str, ...] = Field((), description="The boxes printed on the form, in their order.")
    under: Optional[str] = Field(None, description="The line of QUESTIONS that this one belongs to.")
    same_as: Optional[str] = Field(None, description="The form asks for this again; this is the field that asked first. No line has room for several entries.")
    only_if_yes: Optional[str] = Field(None, description="Has a meaning only when this field is answered with yes.")


_YES_NO = ("Yes", "No")


def _part(part: int, page: int, who: Who, *rows: Tuple[str, str, str, Kind, dict]) -> List[FormField]:
    return [
        FormField(**{"id": id_, "part": part, "page": page, "ref": f"{part}.{mark}", "label": label, "kind": kind, "who": who,
                     **({"options": _YES_NO} if kind == "yes_no" else {}), **more})
        for id_, mark, label, kind, more in rows
    ]


_HOSPITAL = {"who": "hospital"}
_DAY = {"hint": "(DD/MM/YYYY)"}
_LINE = {"under": "3.G"}
_ACCIDENT = {"under": "3.L"}
_PAST = {"under": "4.D", "who": "doctor", "hint": "If yes (Since month/year)"}

FIELDS: Tuple[FormField, ...] = (
    *_part(1, 3, "family",
           ("tpa_or_insurer", "a", "Name of TPA/Insurance company:", "text", {}),
           ("toll_free_phone", "b", "Toll free phone number:", "text", {}),
           ("toll_free_fax", "c", "Toll free fax:", "text", _HOSPITAL),
           ("hospital_name", "d", "Name of Hospital:", "text", {}),
           ("hospital_address", "d.i", "Address", "text", _HOSPITAL),
           ("hospital_rohini_id", "d.ii", "Rohini ID", "text", _HOSPITAL),
           ("hospital_email", "d.iii", "e-mail id", "text", _HOSPITAL)),
    *_part(2, 3, "family",
           ("patient_name", "A", "Name of the Patient:", "text", {}),
           ("gender", "B", "Gender:", "choice", {"options": ("Male", "Female", "Third Gender")}),
           ("age", "C", "Age:", "age", {"hint": "(Years) / (Month)"}),
           ("date_of_birth", "D", "Date of Birth:", "date", _DAY),
           ("contact_number", "E", "Contact number:", "text", {}),
           ("relative_contact_number", "F", "Contact number of attending Relative:", "text", {}),
           ("insured_card_id", "G", "Insured Card ID number:", "text", {}),
           ("policy_number", "H", "Policy number/Name of Corporate:", "text", {}),
           ("employee_id", "I", "Employee ID:", "text", {}),
           ("other_insurance", "J", "Currently do you have any other mediclaim /health insurance:", "yes_no", {}),
           ("other_insurance_company", "J.i", "Company Name:", "text", {"only_if_yes": "other_insurance"}),
           ("other_insurance_details", "J.ii", "Give Details:", "text", {"only_if_yes": "other_insurance"}),
           ("family_physician", "K", "Do you have a family Physician:", "yes_no", {}),
           ("family_physician_name", "L", "Name of the Family Physician:", "text", {"only_if_yes": "family_physician"}),
           ("family_physician_contact", "M", "Contact number, if any:", "text", {"only_if_yes": "family_physician"}),
           ("patient_address", "N", "Current Address of Insured Patient:", "text", {}),
           ("occupation", "O", "Occupation of Insured Patient:", "text", {})),
    *_part(3, 4, "doctor",
           ("doctor_name", "A", "Name of the treating Doctor:", "text", {}),
           ("doctor_contact", "B", "Contact number:", "text", {}),
           ("illness_and_complaint", "C", "Nature of Illness/Disease with presenting complaint:", "text", {}),
           ("critical_findings", "D", "Relevant Critical Findings:", "text", {}),
           ("ailment_duration", "E", "Duration of the present ailment", "days", {"hint": "Days"}),
           ("first_consultation_date", "E.i", "Date of First consultation:", "date", {"hint": "DD/MM/YYYY"}),
           ("ailment_past_history", "E.ii", "Past history of present ailment, if any", "text", {}),
           ("provisional_diagnosis", "F", "Provisional diagnosis:", "text", {}),
           ("diagnosis_icd_10", "F.i", "ICD 10 code", "text", {}),
           ("treatment_medical", "G.i", "Medical Management", "tick", _LINE),
           ("treatment_surgical", "G.ii", "Surgical Management", "tick", _LINE),
           ("treatment_intensive_care", "G.iii", "Intensive care", "tick", _LINE),
           ("treatment_investigation", "G.iv", "Investigation", "tick", _LINE),
           ("treatment_non_allopathic", "G.v", "Non-allopathic treatment", "tick", _LINE),
           ("treatment_details", "H", "If investigation and/or Medical Management, provide details", "text", {}),
           ("drug_route", "H.i", "Route of Drug Administration", "text", {}),
           ("surgery_name", "I", "If surgical, name of surgery", "text", {}),
           ("surgery_icd_10_pcs", "I.i", "ICD 10 PCS code", "text", {}),
           ("other_treatment_details", "J", "If other treatment, provide details", "text", {}),
           ("injury_cause", "K", "How did injury occur", "text", {}),
           ("accident_rta", "L.i", "Is it RTA:", "yes_no", _ACCIDENT),
           ("injury_date", "L.ii", "Date of Injury:", "date", {**_DAY, **_ACCIDENT}),
           ("police_report", "L.iii", "Report to Police", "yes_no", _ACCIDENT),
           ("fir_number", "L.iv", "FIR NO", "text", _ACCIDENT),
           ("substance_related", "L.v", "Injury /Disease caused due to substance abuse/alcohol consumption", "yes_no", _ACCIDENT),
           ("substance_test", "L.vi", "Test conducted to establish this (if yes, attach report)", "yes_no", _ACCIDENT),
           ("maternity", "m", "In case of Maternity", "boxes", {"options": ("G", "P", "L", "A")}),
           ("delivery_due_date", "m.i", "expected date of Delivery", "date", {"hint": "DD/MM/YYYY"})),
    *_part(4, 5, "hospital",
           ("admission_date", "A", "Date of admission", "date", _DAY),
           ("admission_time", "B", "Time of admission", "time", {"hint": "( HH : MM )"}),
           ("emergency_or_planned", "C", "Is this an emergency/planned hospitalization event:", "choice", {"options": ("Emergency", "Planned")}),
           ("history_diabetes", "D.i", "Diabetes", "month_year", _PAST),
           ("history_heart_disease", "D.ii", "Heart disease", "month_year", _PAST),
           ("history_hypertension", "D.iii", "Hypertension", "month_year", _PAST),
           ("history_hyperlipidemias", "D.iv", "Hyperlipidemias", "month_year", _PAST),
           ("history_osteoarthritis", "D.v", "Osteoarthritis", "month_year", _PAST),
           ("history_asthma_copd_bronchitis", "D.vi", "Asthma/COPD/Bronchitis", "month_year", _PAST),
           ("history_cancer", "D.vii", "Cancer", "month_year", _PAST),
           ("history_alcohol_drug_abuse", "D.viii", "Alcohol/Drug abuse", "month_year", _PAST),
           ("history_hiv_std", "D.ix", "Any HIV/ or STD Related ailment", "month_year", _PAST),
           ("history_other", "D.x", "Any other ailment, give details", "text", _PAST),
           ("stay_days", "E", "Expected number of Days/stay in hospital", "days", {"hint": "Days"}),
           ("icu_days", "F", "Days in ICU", "days", {"hint": "Days"}),
           ("room_type", "G", "Room Type", "text", {}),
           ("room_charges_per_day", "H", "Per day room rent+nursing and service charges+ patients diet", "amount", {}),
           ("investigation_cost", "I", "Expected cost of investigation + diagnostic", "amount", {}),
           ("icu_charges", "J", "ICU charges", "amount", {}),
           ("ot_charges", "K", "OT charges", "amount", {}),
           ("professional_fees", "L", "Professional fees Surgeon + Anesthetist Fees + consultation Charges:", "amount", {}),
           ("medicines_and_implants", "M", "Medicines + Consumables + Cost of Implants (if applicable please specify)", "amount", {}),
           ("other_expenses", "N", "Other hospital expenses if any", "amount", {}),
           ("package_charges", "O", "All-inclusive package charges if any applicable", "amount", {}),
           ("total_cost", "P", "Sum Total expected cost of hospitalization", "amount", {})),
    *_part(5, 6, "declaration",
           ("signing_doctor_name", "a", "Name of the treating doctor", "text", {"same_as": "doctor_name"}),
           ("doctor_qualification", "b", "Qualification:", "text", {}),
           ("doctor_registration", "c", "Registration number with State code", "text", {}),
           ("hospital_seal", "seal", "Hospital Seal (Must include Hospital ID)", "seal", {}),
           ("patient_name_and_sign", "sign", "Patient/Insured Name and Sign", "signature", {})),
    *_part(6, 7, "declaration",
           ("signing_patient_name", "a", "Patient’s / Insured’s Name:", "text", {"same_as": "patient_name"}),
           ("signing_contact_number", "b", "Contact number:", "text", {"same_as": "contact_number"}),
           ("signing_email", "email", "e-mail Id (optional)", "text", {}),
           ("patient_signature", "d", "Patient’s / Insured’s Signature:", "signature", {}),
           ("patient_signed_date", "date", "Date:", "date", {}),
           ("patient_signed_time", "time", "Time:", "time", {})),
    *_part(7, 8, "declaration",
           ("hospital_seal_again", "seal", "Hospital Seal", "seal", {"same_as": "hospital_seal"}),
           ("doctor_signature", "sign", "Doctor's Signature", "signature", {}),
           ("hospital_signed_date", "date", "Date:", "date", {}),
           ("hospital_signed_time", "time", "Time:", "time", {})),
)

FIELD: Dict[str, FormField] = {field.id: field for field in FIELDS}
FAMILY_FIELDS: Tuple[str, ...] = tuple(field.id for field in FIELDS if field.who == "family")
# Taken from the information sheet the person has confirmed (ADR-069), so the two papers cannot differ.
FROM_SHEET: Tuple[str, ...] = ("hospital_name", "patient_name", "policy_number")
