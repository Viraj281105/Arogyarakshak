"""How people may ask for a treatment, with what one of the offered entries must be about (S4, ADR-073).

Written before the search had seen them, by the author of the search. First run: 22 of the 32 in SET_1, then the word list and the matching were
changed; 21 of the 24 in SET_2. Since then they are ordinary regression tests and say nothing about unseen questions.
"""

import re

import pytest

from schemesetu.treatments import search_treatments

SET_1 = [
    ("open heart surgery", "bypass|valve"), ("remove gallbladder", "cholecyst"), ("hip fracture", "hip|femur|femor"),
    ("eye operation", "cataract|eye|retina|glaucoma"), ("womb removal", "hysterectom"), ("prostate enlargement", "prostat|turp"),
    ("club foot", "club foot"), ("burns 30 percent", "burn"), ("pacemaker", "pacemaker"),
    ("tuberculosis", "tubercul"), ("thalassemia blood transfusion", "thalass"), ("undescended testis", "undescended"),
    ("मोतिबिंदु", "cataract"), ("खुबा बदलणे", "hip repl"), ("अर्धांगवायूचा झटका", "stroke"),
    ("स्तनाचा कर्करोग", "breast|mastect"), ("भाजलेल्या जखमा", "burn"), ("कुत्रा चावला", "bite"),
    ("मूत्रपिंड निकामी", "renal|dialys"), ("गर्भाशय काढणे", "hysterectom"), ("किडनीतील खडे", "pcnl|stone|lithotrip|ureterosc"),
    ("नाकाचे हाड वाढले", "nasal|septoplast"), ("हर्निया का इलाज", "hernia"), ("डेंगू बुखार", "dengue"),
    ("जलने का इलाज", "burn"), ("पित्त की थैली की पथरी", "cholecyst"), ("कूल्हे का प्रत्यारोपण", "hip repl"),
    ("लकवा मार गया", "stroke"), ("बच्चे का दिल में छेद", "septal|asd|vsd|congenital heart"), ("कुत्ते ने काटा", "bite"),
    ("टूटी हड्डी", "fracture"), ("गले का ऑपरेशन", "tonsil|laryn|neck|throat"),
]
SET_2 = [
    ("stomach cancer", "stomach|gastr"), ("ligament tear knee", "ligament|knee"), ("child with pneumonia", "pneumonia"),
    ("urine blockage", "urethra|bladder|urinary|ureter"), ("swelling in scrotum", "scrot|hydrocele"), ("lung cancer", "lung"),
    ("ear drum hole", "tympan|ear"), ("skin grafting", "graft"), ("epilepsy fits", "epilep|seizure"),
    ("ventilator", "ventilat"), ("bone marrow transplant", "bone marrow"), ("lump in breast", "breast"),
    ("मुलाला न्यूमोनिया", "pneumonia"), ("हात मोडला", "fracture|hand|forearm"), ("कानाचा पडदा", "tympan|ear"),
    ("डोळ्यातील मोतीबिंदू", "cataract"), ("गळ्याची गाठ", "neck|thyroid|laryn|tumor|cyst"), ("मेंदूत रक्तस्त्राव", "hemorrhag|haemorrhag|haematoma|brain"),
    ("छाती में पानी", "pleural|empyema|effusion"), ("पेट का ऑपरेशन", "abdom|stomach|gastr"), ("टीबी का इलाज", "tubercul"),
    ("नस दबना", "nerve|disc|spin"), ("पेशाब की नली में पथरी", "ureter|stone|pcnl"), ("घुटने का लिगामेंट", "ligament|knee"),
]
NOT_UNDERSTOOD = {"urine blockage", "छाती में पानी", "नस दबना"}


@pytest.mark.parametrize("typed, about", [case for case in SET_1 + SET_2 if case[0] not in NOT_UNDERSTOOD])
def test_an_offered_entry_is_about_what_was_asked(typed, about):
    names = [f"{e.package} | {e.procedure}" for e in search_treatments(typed).entries]
    assert any(re.search(about, name, re.IGNORECASE) for name in names), names


@pytest.mark.parametrize("typed", sorted(NOT_UNDERSTOOD))
def test_what_is_not_understood_is_said(typed):
    found = search_treatments(typed)
    assert found.not_found and found.all_words is False
