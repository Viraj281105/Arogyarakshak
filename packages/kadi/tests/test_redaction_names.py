"""Names and contact details as rejection letters and bills really write them (audit 2026-12-19, N4).

The grid has 20 invented people in every way of writing a name below: 480 cases. The ways come from the
project's synthetic letters, sets 1 to 6. Passing it means these formats are covered, not that every letter is.
"""

import pytest

from kadi.privacy.redaction import REDACTION_MARK, redact_pii

PEOPLE = [
    "Ramesh Kulkarni", "Sunita Patil", "Imran Ansari", "Farida Shaikh", "Venkatesh Iyer", "A. K. Sharma",
    "Harpreet Kaur Gill", "Joseph D'Souza", "Lakshmi Narayanan", "Priya Nair", "Mohd. Aslam Khan", "Anita Deshpande",
    "Deepak Rathod", "Gurpreet Singh", "Meera Joshi", "Prakash Vitthal Jadhav", "Kavita Rao", "Suresh Menon",
    "Tenzin Dolma", "RAJESH KUMAR MEENA",
]
ENGLISH = [
    "Dear Mr. {n},", "Dear Mrs {n},", "Dear {n},", "Dear Mr. {n} (Policy HLT-1),", "Kind attention: Ms. {n}",
    "Policyholder: {n}", "Policy Holder Name : {n}", "Member Name: {n}", "Name of Insured: {n}",
    "Name of the Policyholder - {n}", "Claimant: {n}", "Proposer : {n}", "Insured Person: {n}", "Name: {n}",
    "Patient Name {n}", "Insured: {n} Policy Number: TA/H/2023/0455192",
    "Claim No: 12 Patient: {n} Age: 45", "We refer to the claim for your wife {n} who was admitted",
    "hospitalisation of Mr. {n} at City Hospital", "To,\n{n}\n12 MG Road\nPune 411004\n\nSubject: Claim",
]
PEOPLE_DEV = [
    "रमेश कुलकर्णी", "सुनीता पाटील", "इमरान अंसारी", "प्रकाश विठ्ठल जाधव", "कमला देवी वर्मा", "अश्विनी देशपांडे",
    "राजेश कुमार मीणा", "दीपक राठोड", "मीरा जोशी", "मोहन नमुनेकर",
]
DEVANAGARI = [
    "प्रिय श्री {n} जी,", "आदरणीय श्री. {n},", "श्रीमती {n} यांस,", "बीमाधारक: {n}", "विमाधारक : {n}",
    "बीमित व्यक्ति: {n}", "विमाधारकाचे नाव : {n}", "अंतर्गत सौ. {n} यांच्या उपचारासंबंधी",
]


def _parts(name):
    return [p for p in name.replace(".", " ").split() if len(p) > 2]


@pytest.mark.parametrize("form", ENGLISH)
@pytest.mark.parametrize("name", PEOPLE)
def test_a_name_in_an_english_letter_is_masked(form, name):
    out = redact_pii(form.format(n=name))
    assert not [p for p in _parts(name) if p in out], out


@pytest.mark.parametrize("form", DEVANAGARI)
@pytest.mark.parametrize("name", PEOPLE_DEV)
def test_a_name_in_a_hindi_or_marathi_letter_is_masked(form, name):
    out = redact_pii(form.format(n=name))
    assert not [p for p in _parts(name) if p in out], out


def test_a_name_found_once_is_masked_everywhere():
    out = redact_pii("Dear Mr. Ramesh Kulkarni,\nThe records of Ramesh Kulkarni show that Kulkarni was stable.")
    assert "Ramesh" not in out and "Kulkarni" not in out


@pytest.mark.parametrize("text,secret", [
    ("DOB: 12/04/1961", "1961"), ("Date of Birth - 12 April 1961", "1961"), ("जन्म तारीख: 12/04/1961", "1961"),
    ("Mobile 98765 43210", "43210"), ("call 987 654 3210 today", "3210"), ("Ph +91-98765-43210", "43210"),
    ("मोबाइल ९८७६५४३२१०", "९८७६५"), ("Tel 020-25501234", "25501234"), ("Our Ref: CLM/2026/778812", "778812"),
    ("Claim Ref. No: 2026-778812", "778812"), ("Your Reference No. HLT-99812", "99812"),
    ("A/c No: 003401556677", "003401556677"), ("Account Number 003401556677", "003401556677"),
    ("UPI ramesh.k@okaxis", "ramesh"), ("Dr. Anil Mehta examined", "Mehta"),
])
def test_other_identifiers_are_masked(text, secret):
    assert secret not in redact_pii(text)


# What the rules and the model need must survive: over-masking is also a defect.
@pytest.mark.parametrize("text", [
    "Dear Sir / Madam,", "Dear Policyholder,", "Dear Valued Customer,", "Dear Insured,", "प्रिय पॉलिसीधारक,",
    "To,\nThe Grievance Redressal Officer\nSynthetic Insurance Ltd\nPune", "Insurer Name: Synthetic General Insurance",
    "Hospital Name: Ruby Hall Clinic", "Medicine Name: Augmentin 625", "Name: Paracetamol 500 mg",
    "Reason: not medically necessary", "Ref No. IRDAI/HLT/REG/CIR/177/09/2019", "Claimed Rs 1,72,350 on 12/04/2026",
    "Sum Insured : 3,00,000", "The insured was a known case of hypertension", "Toll free 1800 266 7780",
    "Policy clause 4.1 applies", "Dr. D. Y. Patil Hospital, Pune", "Date of admission: 12/04/2026",
    "the patient was admitted for evaluation", "रुग्णालय : पंचगंगा किडनी केअर", "Claimed amount: 98765",
    "IRDAI Master Circular on Health Insurance", "Late Submission of documents", "Dr Consultation 500.00", "Dr. Visit Charges", "Nominee: Wife",
    "Claimant means any person who submits a claim", "Proposer shall disclose all material facts",
])
def test_what_is_not_personal_is_kept(text):
    assert redact_pii(text) == text


@pytest.mark.parametrize("form", ENGLISH + DEVANAGARI)
def test_masking_twice_changes_nothing(form):
    """The model cache stores only text that masking leaves unchanged (kadi.llm.cache)."""
    once = redact_pii(form.format(n="Ramesh Kulkarni"))
    assert REDACTION_MARK in once
    assert redact_pii(once) == once


@pytest.mark.parametrize("text,secret", [
    ("Mr. Ramesh Kulkarni\nFlat 4, Shanti Niwas, MG Road\nPune 411004\n\nDear Sir,", ["Shanti", "MG Road", "411004"]),
    ("Mrs. Sunita Patil,\n12 Lake Lane, Kothrud\n\nRe: your claim", ["Lake Lane", "Kothrud"]),
    ("श्री रमेश कुलकर्णी\nफ्लैट 4, गांधी मार्ग\nपुणे 411004\n\nविषय: दावा", ["गांधी", "411004"]),
])
def test_an_address_under_a_name_is_masked_without_a_to_line(text, secret):
    """Found on held-out letter en-40, 2026-12-20: only blocks under "To," were handled."""
    out = redact_pii(text)
    assert not [s for s in secret if s in out], out


@pytest.mark.parametrize("text", [
    "Mr. Ramesh Kulkarni\nWe regret that your claim for Rs 45,000 is refused.\nReason: waiting period",
    "Mr. Ramesh Kulkarni\nRoom rent 5000\nRoad ambulance 1200",
])
def test_what_follows_a_name_is_kept_when_it_is_not_an_address(text):
    assert redact_pii(text).split("\n")[1:] == text.split("\n")[1:]
