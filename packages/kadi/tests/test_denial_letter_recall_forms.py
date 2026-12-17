"""More ways Indian rejection letters write the policy and claim number and the three amounts.

Every line here is invented (the values are not from any letter). They were written from the *shape* of what the reader
held back on when sets 4 to 6 were scored: Hindi and Marathi label abbreviations, amount labels it did not know, amounts
inside a sentence and amounts written in words. A wrong value is worse than a held-back one, so the guards at the end
check that the reader still refuses.
"""

import pytest

from kadi.denial_letter import read_letter
from kadi.denial_letter.models import FactState


def _fact(text, field):
    return getattr(read_letter(text), field)


# --------------------------------------------------------------------------- policy and claim numbers


@pytest.mark.parametrize(
    "line, value",
    [
        ("पॉलिसी न०  : XY/ABC/२०२४/१२३४५", "XY/ABC/२०२४/१२३४५"),
        ("पॉलिसी नं: QRS-4455112-26", "QRS-4455112-26"),
        ("पॉलिसी नं. : उपक/एचएल/३३०१२४", "उपक/एचएल/३३०१२४"),
        ("पॉलिसी सं.    : LMN-2026-HLT-80125", "LMN-2026-HLT-80125"),
        ("विमा पत्र क्रमांक: TUV/HEALTH/771204", "TUV/HEALTH/771204"),
        ("पॉलिसी: PQR-2026-HM-660213", "PQR-2026-HM-660213"),
        ("पॉलिसी: PQR-स्वा-०२२३४५", "PQR-स्वा-०२२३४५"),
    ],
)
def test_policy_number_labels_in_hindi_and_marathi(line, value):
    fact = _fact("Example Insurance Co. Ltd.\n" + line + "\nविषय: दावा\n", "policy_number")
    assert (fact.state, fact.value) == (FactState.FOUND, value)


@pytest.mark.parametrize(
    "line, value",
    [
        ("क्लेम न०   : ABC/CLM/6O1122", "ABC/CLM/6O1122"),
        ("क्लेम नं: ABC/CL/771204", "ABC/CL/771204"),
        ("दावा सं.      : CLM/26/00912", "CLM/26/00912"),
        ("क्लेम नं.  : उस्वा-२६-०९८१३", "उस्वा-२६-०९८१३"),
    ],
)
def test_claim_number_labels_in_hindi_and_marathi(line, value):
    fact = _fact("Example Insurance Co. Ltd.\n" + line + "\nविषय: दावा\n", "claim_number")
    assert (fact.state, fact.value) == (FactState.FOUND, value)


@pytest.mark.parametrize(
    "line",
    [
        "पॉलिसी की शर्त संख्या 6.2 के अनुसार दावा देय नहीं है।",
        "पॉलिसी: बीमा",
        "पॉलिसी 2026 के अनुसार",
        "क्लेम सं. समीक्षा के अधीन है",
    ],
)
def test_a_phrase_that_only_looks_like_a_number_label_gives_no_number(line):
    assert _fact(line + "\n", "policy_number").state is not FactState.FOUND
    assert _fact(line + "\n", "claim_number").state is not FactState.FOUND


# --------------------------------------------------------------------------- amounts by label


@pytest.mark.parametrize(
    "line, field, value",
    [
        ("दावे की रकम : रु. 2,10,000", "claimed_amount", "210000"),
        ("दावा केलेली रक्कम : INR 1,02,350.50", "claimed_amount", "102350.50"),
        ("एकूण दावा केलेली रक्कम        रु. 4,12,500", "claimed_amount", "412500"),
        ("दावे की राशि रुपये 1,80,000 है।", "claimed_amount", "180000"),
        ("स्वीकृत भुगतान : Rs. 81,475", "paid_amount", "81475"),
        ("खाते में भेजी गई राशि : रु. 86,600", "paid_amount", "86600"),
        ("कटौती : रु. 18,400", "denied_amount", "18400"),
        ("वजावट - रु. 29,350", "denied_amount", "29350"),
        ("कुल कटौती: रु. 31,800", "denied_amount", "31800"),
        ("अस्वीकृत राशि रुपये 1,80,000 है।", "denied_amount", "180000"),
        ("The amount claimed was Rs. 2,86,500.", "claimed_amount", "286500"),
        ("Amount claimed as per form : Rs. 2,98,000", "claimed_amount", "298000"),
        ("Amount approved and paid: INR 93,230", "paid_amount", "93230"),
        ("The amount payable under the claim is Nil.", "paid_amount", "0"),
    ],
)
def test_amount_labels(line, field, value):
    fact = _fact("Example Insurance Co. Ltd.\n" + line + "\n", field)
    assert (fact.state, fact.value) == (FactState.FOUND, value)


@pytest.mark.parametrize(
    "line, field, value",
    [
        ("इस कारण ₹23,180 का आपका दावा स्वीकार नहीं किया जा सकता।", "claimed_amount", "23180"),
        ("आपने रुपये 45,000 की राशि का दावा किया है।", "claimed_amount", "45000"),
        ("आपण रु. 1,72,350/- च्या खर्चाच्या प्रतिपूर्तीसाठी दावा केला आहे.", "claimed_amount", "172350"),
        ("The amount of Rs. 2,45,000/- claimed is repudiated in full.", "denied_amount", "245000"),
        ("उर्वरित Rs. 31,500 देता येणार नाहीत.", "denied_amount", "31500"),
        ("अपघाताच्या उपचाराचा खर्च Rs. 6,500 मान्य करण्यात आला आहे.", "paid_amount", "6500"),
    ],
)
def test_amounts_inside_a_sentence(line, field, value):
    fact = _fact("Example Insurance Co. Ltd.\n" + line + "\n", field)
    assert (fact.state, fact.value) == (FactState.FOUND, value)


def test_two_requested_and_billed_amounts_are_unclear_not_guessed():
    text = "प्रस्तुत बिल राशि : रु. 1,05,000\nअनुरोधित राशि : रु. 98,000\n"
    fact = _fact(text, "claimed_amount")
    assert fact.state is FactState.UNCLEAR and set(fact.candidates) == {"105000", "98000"}


# --------------------------------------------------------------------------- amounts in words


@pytest.mark.parametrize(
    "line, field, value",
    [
        ("आपने एक लाख बीस हज़ार रुपये का क्लेम प्रस्तुत किया है।", "claimed_amount", "120000"),
        ("पचहत्तर हजार रुपये का दावा प्रस्तुत किया गया है।", "claimed_amount", "75000"),
        ("अस्वीकृत राशि : सत्तर हजार रुपये मात्र", "denied_amount", "70000"),
        ("दावा केलेली रक्कम : अठ्ठावन्न हजार पाचशे रुपये फक्त", "claimed_amount", "58500"),
        ("दावा केलेली रक्कम : एक लाख पंचवीस हजार रुपये फक्त", "claimed_amount", "125000"),
        ("दावा राशि : तीन लाख पंद्रह हजार रुपये मात्र", "claimed_amount", "315000"),
        ("दावा राशि : पाँच सौ रुपये", "claimed_amount", "500"),
    ],
)
def test_amounts_written_in_hindi_and_marathi_words(line, field, value):
    fact = _fact("Example Insurance Co. Ltd.\n" + line + "\n", field)
    assert (fact.state, fact.value) == (FactState.FOUND, value)


@pytest.mark.parametrize(
    "line",
    [
        "दावा राशि : अमुक हजार रुपये मात्र",  # a word that is not a number
        "दावा राशि : हजार रुपये मात्र",  # a scale with no count in front of it
        "दावा केलेली रक्कम : अठ्ठावनन हजार पाचशे रुपये फक्त",  # a misspelt number word must not become 1,500
    ],
)
def test_a_number_word_that_is_not_understood_is_never_guessed(line):
    assert _fact("Example Insurance Co. Ltd.\n" + line + "\n", "claimed_amount").state is not FactState.FOUND


def test_english_words_after_rupees_on_the_next_line():
    text = "We received your request for reimbursement of expenses of Rupees"+chr(10)+"Eighty-Five Thousand only towards the procedure."
    fact = _fact(text, "claimed_amount")
    assert (fact.state, fact.value) == (FactState.FOUND, "85000")


def test_a_figure_beside_words_is_read_from_the_figure():
    fact = _fact("दावा राशि : रु. 58,500 (अठ्ठावन्न हजार पाचशे रुपये फक्त)\n", "claimed_amount")
    assert (fact.state, fact.value) == (FactState.FOUND, "58500")


# --------------------------------------------------------------------------- guards: still refuses


def test_a_policy_limit_or_room_rent_is_not_the_claimed_amount():
    text = "पॉलिसी में कमरे का किराया प्रतिदिन 3,000 रुपये तक सीमित है।\nआपने 5,000 रुपये प्रतिदिन लिया।\n"
    assert _fact(text, "claimed_amount").state is not FactState.FOUND


def test_a_deduction_label_does_not_turn_the_claim_into_a_denial():
    text = "दावे की रकम : रु. 2,10,000\nकटौती : रु. 18,400\n"
    facts = read_letter(text)
    assert (facts.claimed_amount.value, facts.denied_amount.value) == ("210000", "18400")
