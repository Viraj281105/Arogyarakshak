"""Reading the words of a medicine strip, box or bottle (plan item M4, ADR-078). Every pack here is invented."""

import time

import pytest

from kadi.denial_letter.models import FactState, quote_appears_in
from kadi.medicine_pack import read_pack

STRIP = """Paracetamol Tablets IP 650 mg
FEVONIL-650
Each uncoated tablet contains:
Paracetamol IP ........ 650 mg
Excipients q.s.
Dosage: As directed by the Physician.
Do not take more than 4 tablets in 24 hours.
Store below 30°C, protected from light and moisture.
B.No. FVN2603   MFG. 03/2026   EXP. 02/2029
M.R.P. Rs. 30.75 FOR 15 TABLETS (Incl. of all taxes)
USP Rs. 2.05 per tablet
Mfd. by: Invented Pharma Pvt. Ltd., Baddi 173205
15 Tablets"""


def facts(text):
    got = read_pack(text)
    return got.name.value, got.strength.value, got.contents.value, got.price.value


def test_a_strip_gives_name_strength_contents_and_price_with_their_words():
    got = read_pack(STRIP)
    assert facts(STRIP) == ("Paracetamol", "650 mg", "15 TABLETS", "30.75")
    assert got.form_words == ["Tablets", "uncoated tablet"] and got.unread == [] and not got.several
    for fact in (got.name, got.strength, got.contents, got.price):
        assert quote_appears_in(fact.quote, STRIP)


# ---- what is in it

@pytest.mark.parametrize("body, name, strength", [
    ("Each film coated tablet contains:\nAmoxycillin Trihydrate IP\nequivalent to Amoxycillin 500 mg\nPotassium Clavulanate Diluted IP\nequivalent to Clavulanic Acid 125 mg",
     "Amoxycillin + Clavulanic Acid", "500 mg + 125 mg"),
    ("Each tablet contains: Atorvastatin Calcium IP eq. to Atorvastatin 10 mg", "Atorvastatin", "10 mg"),
    ("Each hard gelatin capsule contains: Omeprazole IP 20 mg (as enteric coated pellets)\nExcipients q.s.", "Omeprazole", "20 mg"),
    ("Each vial contains:\nCeftriaxone Sodium IP (Sterile)\nEquivalent to Ceftriaxone 1 g", "Ceftriaxone", "1 g"),
    ("Each 5 ml contains:\nParacetamol IP 125 mg\nFlavoured syrupy base q.s.", "Paracetamol", "125 mg/5 ml"),
    ("Each ml contains: Ondansetron Hydrochloride IP eq. to Ondansetron 2 mg\nWater for Injection IP q.s.", "Ondansetron", "2 mg/ml"),
    ("Each 5 ml (after reconstitution) contains: Amoxycillin Trihydrate IP eq. to Amoxycillin 200 mg, Potassium Clavulanate Diluted IP eq. to Clavulanic Acid 28.5 mg",
     "Amoxycillin + Clavulanic Acid", "200 mg/5 ml + 28.5 mg/5 ml"),
    ("Composition:\nClotrimazole IP 1% w/w\nCream base q.s.", "Clotrimazole", "1% w/w"),
    ("Each tablet contains: Metformin Hydrochloride IP 500 mg", "Metformin Hydrochloride", "500 mg"),
    ("Each tablet contains: Omeprazole Magnesium IP 20.6 mg equivalent to Omeprazole 20 mg", "Omeprazole", "20 mg"),
    ("Each tablet contains Paracetamol IP 325 mg & Tramadol Hydrochloride IP 37.5 mg Colour: Titanium Dioxide IP", "Paracetamol + Tramadol Hydrochloride", "325 mg + 37.5 mg"),
    ("EACH UNCOATED TABLET CONTAINS\nTELMISARTAN I.P.   40 mg\nAMLODIPINE BESYLATE I.P. EQ. TO AMLODIPINE   5 mg", "TELMISARTAN + AMLODIPINE", "40 mg + 5 mg"),
    ("Each capsule contains: Cholecalciferol IP 60,000 I.U.", "Cholecalciferol", "60,000 I.U."),
    ("Eachuncoatedtabletcontains:\nParacetamol IP 650mg", "Paracetamol", "650mg"),
    ("Eachuncoatedtabletcontains:\nParacetamolIP650mg", "Paracetamol", "650mg"),
])
def test_the_ingredients_come_from_the_composition(body, name, strength):
    got = read_pack(body)
    assert (got.name.value, got.strength.value) == (name, strength)


@pytest.mark.parametrize("title, name, strength", [
    ("Telmisartan Tablets IP 40 mg", "Telmisartan", "40 mg"),
    ("Azithromycin 500 mg Tablets", "Azithromycin", "500 mg"),
    ("Ondansetron Injection IP 2 mg/ml", "Ondansetron", "2 mg/ml"),
    ("Metoprolol Succinate Prolonged-release Tablets IP 50 mg", "Metoprolol Succinate", "50 mg"),
    ("Paracetamol Tablets IP", "Paracetamol", None),
])
def test_without_a_composition_the_generic_title_is_used(title, name, strength):
    got = read_pack(title + "\nInvented Pharma Ltd.")
    assert (got.name.value, got.strength.value) == (name, strength)


def test_a_brand_alone_is_not_turned_into_a_medicine():
    got = read_pack("FEVONIL-650\nInvented Pharma Ltd.\nMRP Rs. 30.00")
    assert got.name.state is FactState.NOT_FOUND and got.price.value == "30.00"


# ---- half a combination is another medicine

@pytest.mark.parametrize("body", [
    "Each tablet contains:\nParacetamol IP 500 mg\nCaffeine IP 65 rng\nExcipients q.s.",
    "Each tablet contains:\nParacetamol IP 500 mg\nCaffeine IP\nExcipients q.s.",
    "Each tablet contains: Paracetamol IP 500 mg + Caff3!ne IP 65 mg",
    "Each tablet contains:\nP@r@cet@mol IP 500 mg\nCaffeine IP 65 mg",
])
def test_an_ingredient_that_cannot_be_read_leaves_the_whole_name_open(body):
    got = read_pack("Paracetamol Tablets\n" + body)
    assert got.name.state is FactState.NOT_FOUND and got.strength.state is FactState.NOT_FOUND
    assert got.unread and all(quote_appears_in(line, body) for line in got.unread)


def test_two_medicines_in_one_photo_are_said_and_none_is_chosen():
    two = "Each tablet contains: Paracetamol IP 500 mg\nExcipients q.s.\nEach capsule contains: Omeprazole IP 20 mg\nExcipients q.s."
    got = read_pack(two)
    assert got.several and got.name.state is FactState.NOT_FOUND and got.strength.state is FactState.NOT_FOUND


def test_the_print_repeated_on_the_foil_is_one_medicine():
    got = read_pack("\n".join([STRIP] * 3))
    assert not got.several and facts("\n".join([STRIP] * 3)) == facts(STRIP)


def test_a_title_that_says_another_strength_leaves_the_strength_open():
    got = read_pack("Paracetamol Tablets IP 500 mg\nEach tablet contains: Paracetamol IP 650 mg")
    assert got.name.value == "Paracetamol" and got.strength.state is FactState.UNCLEAR
    assert got.strength.candidates == ["650 mg", "500 mg"]
    same = read_pack("Ceftriaxone Injection IP 1000 mg\nEach vial contains: Ceftriaxone Sodium IP eq. to Ceftriaxone 1 g")
    assert same.strength.value == "1 g"


# ---- the price

@pytest.mark.parametrize("printed, price", [
    ("M.R.P. Rs. 30.75", "30.75"),
    ("MRP ₹ 1,250.00 (incl. of all taxes)", "1250.00"),
    ("MRP(Incl. of all taxes) Rs.\n95.50", "95.50"),
    ("M.R.P.Rs.12/-", "12"),
    ("M.R.P. PER 10 TABS. RS. 33.70", "33.70"),
    ("Maximum Retail Price: Rs 210.00", "210.00"),
    ("MRP: 45.20", "45.20"),
    ("MRP Rs. 30.75 USP Rs. 2.05/Tab", "30.75"),
    ("B.No.  MFG  EXP  M.R.P.Rs.\nAB12  03/2026  02/2029  61.40", "61.40"),
])
def test_the_printed_price(printed, price):
    got = read_pack(printed)
    assert got.price.value == price and quote_appears_in(got.price.quote, printed)


@pytest.mark.parametrize("printed", [
    "USP Rs. 2.05 per tablet", "Unit Sale Price: Rs. 2.05", "MRP Rs. 2.05 per tablet", "MRP: 03/2026", "MRP 15 Tablets", "MRP: 650 mg",
    "Paracetamol Tablets USP 650 mg", "Rs. 30.75", "MRP: see pack", "M.R.P.\nB.No. 4521", "MRP: 4521",
])
def test_what_is_not_the_price_of_the_pack(printed):
    assert read_pack(printed).price.state is FactState.NOT_FOUND


def test_two_prices_are_both_shown():
    got = read_pack("MRP Rs. 35.00\nNew MRP Rs. 33.70")
    assert got.price.state is FactState.UNCLEAR and got.price.candidates == ["35.00", "33.70"]


# ---- how much is in the pack

@pytest.mark.parametrize("printed, contents", [
    ("10 Tablets", "10 Tablets"), ("Strip of 15 tablets", "15 tablets"), ("MRP Rs. 33.70 per 10 Tabs", "10 Tabs"), ("Net Qty: 60 ml", "60 ml"),
    ("Net Wt. 30 g", "30 g"), ("100 ml", "100 ml"), ("Pack of 6 Capsules", "6 Capsules"), ("Contents : 14 Capsules", "14 Capsules"),
])
def test_how_much_the_pack_holds(printed, contents):
    assert read_pack(printed).contents.value == contents


@pytest.mark.parametrize("printed", [
    "Do not take more than 8 tablets in 24 hours", "Adults: 1 to 2 tablets three times a day", "Each 5 ml contains: Paracetamol IP 125 mg",
    "10 x 10 Tablets", "Take 2 tablets", "Dose: 10 ml twice a day",
])
def test_a_dose_or_a_box_of_strips_is_not_the_content(printed):
    assert read_pack(printed).contents.state is FactState.NOT_FOUND


def test_the_price_says_for_how_many_it_is():
    got = read_pack("15 Tablets\nMRP Rs. 33.70 for 10 Tablets")
    assert got.contents.value == "10 Tablets"
    assert read_pack("15 Tablets\n10 Capsules").contents.state is FactState.UNCLEAR


# ---- nothing to read, too much to read

def test_words_that_are_no_pack_give_nothing():
    for text in ("", "Dear all, the meeting is on Monday."):
        got = read_pack(text)
        assert {f.state for f in (got.name, got.strength, got.contents, got.price)} == {FactState.NOT_FOUND}
        assert (got.form_words, got.unread, got.several) == ([], [], False)


def test_digits_of_another_script_are_read_and_quoted_as_printed():
    got = read_pack("एम.आर.पी. MRP Rs. ३०.७५")
    assert got.price.value == "30.75" and "३०.७५" in got.price.quote


BIG = 50_000
HOSTILE = {
    "each": "Each tablet contains " * (BIG // 21), "mg": "5 mg " * (BIG // 5), "spaces": "Each" + " " * BIG, "names": "Each tablet contains: " + "abc " * (BIG // 4),
    "dots": "Each tablet contains: A" + "." * BIG, "mrp": "MRP " * (BIG // 4), "mrp digits": "MRP " + "1" * BIG, "rs": "MRP " + "Rs. " * (BIG // 4), "equal": "Each tablet contains: " + "eq. to a " * (BIG // 9),
    "tablets": "10 Tablets " * (BIG // 11), "titles": "Tablets IP " * (BIG // 11), "lines": "a\n" * (BIG // 2), "one word": "a" * BIG, "brackets": "Each tablet contains: " + "(" * BIG,
    "each lines": "Each tablet contains: Paracetamol IP 5 mg\n" * (BIG // 42),
}


@pytest.mark.parametrize("name", HOSTILE)
def test_a_hostile_text_is_read_in_reasonable_time(name):
    started = time.perf_counter()
    read_pack(HOSTILE[name])
    assert time.perf_counter() - started < 3


# ---- what text recognition makes of the print

@pytest.mark.parametrize("body, name, strength", [
    ("Each film coated tablet contains:\nAtorvastatin Calcium IP\neq: to Atorvastatin 10 mg", "Atorvastatin", "10 mg"),
    ("Composition:\nClotrimazole IP 1% wlw\nCream base q.s.", "Clotrimazole", "1% w/w"),
    ("Composition:\nXylometazoline IP 0.1% wlv", "Xylometazoline", "0.1% w/v"),
    ("Ondansetron Injection IP 2 mglml", "Ondansetron", "2 mg/ml"),
    ("Ondansetron Injection IP 2 mgIml", "Ondansetron", "2 mg/ml"),
    ("Each 5 mlcontains:\nParacetamol IP 250 mg", "Paracetamol", "250 mg/5 ml"),
])
def test_a_stroke_read_as_a_letter(body, name, strength):
    got = read_pack(body)
    assert (got.name.value, got.strength.value) == (name, strength)
    assert quote_appears_in(got.strength.quote, body)
