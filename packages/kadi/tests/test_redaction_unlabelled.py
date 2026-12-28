"""Names and numbers that stand without a label, or beside a label written another way (plan item K5)."""

import json
import re
import time
from pathlib import Path

import pytest

from kadi.privacy.redaction import REDACTION_MARK, redact_pii

DATA = Path(__file__).resolve().parents[3] / "data" / "evaluation"


@pytest.mark.parametrize("text,secret", [
    # by its shape, with no label
    ("Your claim KG-HC-90218 has been reviewed", "90218"), ("Re: SMH-77/2025/003219", "003219"),
    ("आपल्या क्लेम KG-HC-90218 बाबत निर्णय", "90218"), ("एसबीएच/२०२५/३३०९१ के अंतर्गत", "३३०९१"),
    ("(5104/HF/00823377/02)", "00823377"), ("0310-2255-86-01", "2255"), ("ref CLM778812 closed", "778812"),
    ("voter card ABC1234567", "1234567"), ("003401556677", "556677"),
    # by a label written another way
    ("Policy: ELI-HLT-90/2026/118204", "118204"), ("Pre-Auth Ref. No.      : MQ/PA/26/0718834", "0718834"),
    ("Ref. SW/PN/OUT/30291", "30291"), ("Ref No: 778812", "778812"), ("Receipt No. 4471", "4471"),
    ("Cheque No. 004512", "004512"), ("File No. 88/2026", "88/2026"), ("your claim 2608-33145", "33145"),
    ("Policy No. SBH 2025 00 45213", "45213"), ("पॉलिसी सं.    : UHB-2026-HLT-30915", "30915"),
    ("क्लेम नं.: CL-26-0771845", "0771845"), ("पॉलिसी न०  : HG/RTL/२०२५/६६१०४", "६६१०४"),
    ("पॉलिसी क्रमांक: एसबीएच/२०२५/३३०९१", "३३०९१"), ("जा. क्र. अवे/आरोग्य/२०२६/४४२", "४४२"),
    ("रसीद क्र. 5512", "5512"), ("पावती क्रमांक ७७१२", "७७१२"), ("संदर्भ : उसु/पत्र/२६/९०१", "९०१"),
    ("Policy: SBH 2025 00 45213", "45213"), ("पत्रांक: उजइ/लख/स्वा.दा./2026/618", "618"), ("एजेंट कोड 07731", "07731"),
    ("Aadhaar XXXX XXXX 4821", "4821"), ("A/c ******7712", "7712"),
    ("Mob. 98220-41190", "41190"), ("Ph 0231 265594", "265594"), ("मो. ९८२२० ४११९०", "४११९०"),
    ("Born on 4 May 1961", "1961"), ("जन्म दि. 04.05.1961", "1961"),
])
def test_a_number_without_a_usual_label_is_masked(text, secret):
    assert secret not in redact_pii(text)


def test_a_number_found_beside_a_label_is_masked_everywhere():
    out = redact_pii("Claim No. 90218837\nWe have closed 90218837 today.")
    assert "90218837" not in out


NAMES = [
    "Ramesh Kulkarni", "S. Raghavan", "Sunita R. Patil", "FARIDA SHAIKH", "Prakash Vitthal Jadhav", "Kulkarni Ramesh",
    "Harpreet Gill", "Anita Belsare",
]


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("form", [
    "{n}\nBill of Supply", "The records of {n} were checked.", "{n} was admitted on 12/04/2026.", "Hi {n},",
    "Room 204 | {n} | 45 / F", "Prepared by {n}", "Received Rs. 5,000 from {n} in cash",
    "Yours faithfully,\n{n}\nClaims Manager", "W/o {n}, aged 45",
])
def test_a_name_with_no_label_is_masked(form, name):
    out = redact_pii(form.format(n=name))
    assert not [p for p in re.findall(r"\w{3,}", name) if p in out], out


@pytest.mark.parametrize("text,secrets", [
    # a name no list holds, but its place shows that it is one
    ("Regards,\nLalrinpuia Ngente\nClaims Manager", ["Lalrinpuia", "Ngente"]),
    ("Zothanpuii\nSenior Executive - Claims", ["Zothanpuii"]), ("Cashier: Ngente", ["Ngente"]),
    ("Referred by: Tenzin Lhamo", ["Tenzin", "Lhamo"]), ("Hi Zothanpuii,", ["Zothanpuii"]),
    ("Master Pranoy Ngente was admitted", ["Pranoy", "Ngente"]), ("Pt. Name Tenzin Lhamo", ["Tenzin", "Lhamo"]),
    ("Baby of Zothanpuii", ["Zothanpuii"]), ("S/o Tenzin Lhamo", ["Tenzin", "Lhamo"]),
    # Hindi and Marathi
    ("मरीज रमेश कुलकर्णी को भर्ती किया गया", ["रमेश", "कुलकर्णी"]), ("रमेश विठ्ठल जाधव यांना दाखल केले", ["रमेश", "जाधव"]),
    ("डॉ. अनिल मेहता", ["अनिल", "मेहता"]), ("आपकी पत्नी सुनीता वर्मा का उपचार", ["सुनीता", "वर्मा"]),
    ("श्री. रमेश कुलकर्णी\nकुलकर्णींचा दावा", ["रमेश", "कुलकर्णी"]), ("सुनीता पाटीलांनी अर्ज केला", ["सुनीता", "पाटील"]),
    ("तपासणारे : सुरेश पवार", ["सुरेश", "पवार"]), ("भवदीय,\nसुरेश पवार\nदावा अधिकारी", ["सुरेश", "पवार"]),
    ("भवदीय,\n(हस्ता/-)\n(झिंगू बघेल)\nवरिष्ठ मंडल प्रबंधक", ["झिंगू", "बघेल"]), ("आपली,\nझिंगू\nकॅशलेस कक्ष", ["झिंगू"]),
    ("Warm regards,\n\nZothanpuii\nCashless Team", ["Zothanpuii"]), ("नमस्कार झिंगू,", ["झिंगू"]), ("श्रीमान झिंगू बघेल जी,", ["झिंगू", "बघेल"]),
    ("Mr. Ramesh Kulkarni\nKULKARNI, bed 4", ["KULKARNI"]),
])
def test_a_name_shown_by_its_place_is_masked(text, secrets):
    out = redact_pii(text)
    assert not [s for s in secrets if s in out], out


@pytest.mark.parametrize("text,secrets", [
    ("Address: Flat 4, Shanti Niwas,\nMG Road, Kothrud,\nPune 411038\nBill date: 12/04/2026", ["Shanti", "Kothrud", "411038"]),
    ("Ramesh Kulkarni\n12 Lake Lane\nPune 411004\n\nDear Sir", ["Lake Lane", "411004"]),
    ("Flat No. 7, Sai Apartments, Baner", ["Sai", "Baner"]), ("residing at H. No. 12, Gandhi Nagar, Nashik", ["12", "Gandhi"]),
    ("रा. घर क्र. 12, गांधी नगर, नाशिक", ["गांधी"]), ("पता : मकान नं 45, नेहरू मार्ग,\nलखनऊ 226001", ["नेहरू", "226001"]),
])
def test_a_home_address_is_masked(text, secrets):
    out = redact_pii(text)
    assert not [s for s in secrets if s in out], out


# Over-masking is a defect too: the rules and the model need these.
@pytest.mark.parametrize("text", [
    "Shanti Jyoti Hospital, Pune", "Kulkarni Nursing Home", "Sanjeevani Heart Institute", "Rajiv Gandhi Hospital",
    "Mahatma Jyotirao Phule Jan Arogya Yojana", "श्री गणेश हॉस्पिटल, पुणे", "महात्मा ज्योतिबा फुले जन आरोग्य योजना", "राजीव गांधी अस्पताल",
    "Coronary Artery Disease", "Room Rent Capping", "Senior Manager\nClaims Department", "Authorised Signatory",
    "Family Floater Policy", "More Details Below", "Date Of Admission", "Type 2 Diabetes Mellitus", "General Ward", "Cataract Surgery",
    "Master Circular on Health Insurance", "Tab Augmentin 625 Duo", "Example General Insurance Co. Ltd.",
    "Tab. Telmisartan 40/12.5 mg 1-0-1", "BP 140/90 mmHg", "500mg/125mg", "ICD-10 K35.80", "Policy period 2025-2026", "FY2025-26",
    "15-Oct-2026", "01/04/2026-31/03/2027", "2l/08/2026", "१२-१२-२०२६", "12/मार्च/2026", "UIN: SHAHLIP22028V032122", "GSTIN 27ABCDE1234F1Z5",
    "Circular No. IRDAI/HLT/CIR/2024/12345", "Circular Ref. 2024/HLT/12345", "HSN 30049099", "CGHS code 123456", "Batch BT-240977",
    "Rs 45000/-", "Rs.1234567", "INR45000", "₹123456789", "रु. ४५०००/-", "Amount 12345678", "Sr. No. 1 Room rent 5000", "अ.क्र. १ खोली भाडे",
    "Clause 4.1.2 and Section 45", "धारा 45", "Excl08", "COVID-19", "HbA1c 7.2", "Toll free 1800-266-7780", "Claim No. of days 4",
    "The claim is not payable", "Policy: Family Floater 2025", "R/o malaria", "मेरी राय में दावा सही है", "उत्तम प्रकाश में जांच", "विकास दर",
    "दावा नामंजूर", "रुग्णाला दाखल करण्याची गरज नव्हती", "Hi Team,", "Regards,\nClaims Team", "Thanks,\nExample Health Insurance", "भवदीय,\n\nवरिष्ठ मंडल प्रबंधक", "भवदीय,\nदावा समीक्षा समिति", "धन्यवाद,\nकैशलेस टीम", "भवदीय,\nशाखाधिकारी", "Claim: 185000/-", "भवदीय,\nकृते नमुना विमा कंपनी", "नमस्कार,\nआपला दावा", "भवदीय,\nदावा अधिकारी", "आपला विश्वासू\nव्यवस्थापक", "धन्यवाद\nदावा अधिकारी",
    "Hb 11.2 ग्राम/डेसीलीटर", "संदर्भ : आपला अर्ज दि. २१.१०.२०२६", "अभिलेखों से पता चला कि आपने प्रस्ताव पत्र में नहीं बताया", "दोन लाख चाळीस हजार फक्त",
    "Regional Claims Hub, 2nd Floor, Crescent House, Kochi", "Ayushman Bharat card", "Reference: DEN-9034", "Prepared by Accounts Department", "Consultant: Cardiology",
])
def test_what_a_reader_needs_is_kept(text):
    assert redact_pii(text) == text


@pytest.mark.parametrize("text", [
    "Dear Mr. Rathod,\nRathod was admitted to hospital", "Dear Mr. Rathod,\nRathod and the health claim", "RAMESH RATHOD Policy No: 5512",
    "श्री. राठोड\nराठोड को अस्पताल में भर्ती किया", "श्री. राठोड\nराठोड यांना आरोग्य विमा",
])
def test_an_ordinary_sentence_is_not_an_organisation(text):
    out = redact_pii(text)
    assert not [s for s in ("Rathod", "RATHOD", "राठोड") if s in out], out


@pytest.mark.parametrize("text", ["Kulkarni Hospital\nPatient: Ramesh Kulkarni", "Patient: Ramesh Kulkarni\nAt Kulkarni Heart Hospital"])
def test_a_hospital_with_the_patients_surname_is_kept(text):
    out = redact_pii(text)
    assert "Ramesh" not in out and out.count("Kulkarni") == 1


def _letters():
    for path in sorted(DATA.glob("denial_letters_*synthetic.jsonl")):
        with open(path, encoding="utf-8") as handle:
            yield from (d for d in map(json.loads, filter(str.strip, handle)) if "text" in d)


def test_numbers_and_needed_facts_in_the_older_letters():
    """The 222 synthetic rejection letters the rules were built on: 92 of 217 policy numbers passed before K5."""
    passed, lost, numbers, facts = [], [], 0, 0
    for doc in _letters():
        out = redact_pii(doc["text"])
        for field, label in doc["labels"].items():
            value = label.get("quote") if field.endswith("amount") else label.get("value")
            if label["state"] != "found" or not value or value not in doc["text"]:
                continue
            if field in ("policy_number", "claim_number"):
                numbers += 1
                passed += [(doc["id"], value)] if value in out else []
            elif field != "stated_reason":
                facts += 1
                lost += [(doc["id"], field, value)] if value not in out else []
    assert len(passed) <= numbers * 0.01, passed
    assert len(lost) <= facts * 0.02, lost


@pytest.mark.parametrize("text", [
    "Address: Flat 4, Shanti Niwas,\nPune 411038", "Yours,\nS. Raghavan\nClaims Manager", "Policy: ELI-HLT-90/2026/118204",
    "Mob. 98220-41190", "डॉ. अनिल मेहता", "Aadhaar XXXX XXXX 4821",
])
def test_masking_again_changes_nothing(text):
    once = redact_pii(text)
    assert REDACTION_MARK in once and redact_pii(once) == once


@pytest.mark.parametrize("piece", [
    "Ramesh ", "रमेश ", "A. ", "a-", "1-", "1/a/", " ", "क्र. ", "Policy ", "No. ", "Address: x,\n", "Flat ", "Hi ", "X", "Dr. ", "\n", "ref ",
    "To,\nA B\n", "Kumar Kumar\n", "claim no ", "12/04/2026-", "0", "मो. ", "S/o ",
])
def test_long_odd_text_is_masked_quickly(piece):
    started = time.perf_counter()
    redact_pii(piece * (20_000 // len(piece)))
    assert time.perf_counter() - started < 2
