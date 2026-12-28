"""More ways a letter gives the claimed amount (plan item K3d). All lines are invented, in other words than the letters read."""

import time

import pytest

from kadi.denial_letter import quote_appears_in, read_letter

HEAD = "Example Insurance Co. Ltd.\nDate: 14/11/2026\nPolicy No: EX/12/3456\nClaim No: 7719026\n\n"
NONE = "not_found"


def amounts(text):
    facts = read_letter(HEAD + text)
    out = []
    for name in ("claimed_amount", "paid_amount", "denied_amount"):
        fact = getattr(facts, name)
        if fact.state.value == "found":
            assert quote_appears_in(fact.quote, HEAD + text)
        out.append(fact.value if fact.state.value == "found" else fact.state.value)
    return tuple(out)


@pytest.mark.parametrize(
    "sentence",
    [
        "You sent us bills aggregating to Rs. 81,500 for the treatment.",
        "Hospital bills amounting to a total of INR 81,500/- were enclosed.",
        "We received a claim worth Rs. 81,500 on 2 November 2026.",
        "The expenses claimed by you, totalling Rs. 81,500, were examined.",
        "Your clairn of Rs. 81,500/- was examined by our doctor.",
        "The hospital sent a cashless request of Rs. 81,500 on 2 November 2026.",
        "अस्पताल ने ₹81,500 का प्री-ऑथ अनुरोध भेजा था।",
        "हमें अस्पताल से ₹81,500 की कैशलेस मांग प्राप्त हुई।",
        "अस्पताल ने 81,500 रुपये का अनुमान भेजा था।",
        "81,500 रुपये के अनुमानित खर्च पर कैशलेस सुविधा नहीं दी जा सकती।",
        "रुग्णालयाकडून रु. 81,500 ची कॅशलेस विनंती मिळाली.",
        "रु. 81,500 इतक्या अंदाजे खर्चाची पूर्वमंजुरी विनंती मिळाली.",
        "रु. ८१,५००/- चा औषधोपचार खर्चाचा दावा मिळाला.",
        "रुग्णालयाने रु. 81,500 चा अंदाज पाठवला होता.",
    ],
)
def test_sentences_with_the_claimed_amount(sentence):
    assert amounts(sentence) == ("81500", NONE, NONE)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("आपके दावे की पूरी राशि ₹81,500 नामंजूर की जाती है।", ("81500", NONE, "81500")),
        ("The entire claimed amount of Rs. 81,500 stands rejected.", ("81500", NONE, "81500")),
        ("आपल्या दाव्याची संपूर्ण रक्कम रु. 81,500 नामंजूर करण्यात येत आहे.", ("81500", NONE, "81500")),
        ("दवाइयों और अस्पताल का कुल बिल : ₹81,500", ("81500", NONE, NONE)),
        ("रुग्णालय व औषधांचे एकूण बिल : रु. 81,500", ("81500", NONE, NONE)),
        ("Total bill of hospital and medicines: Rs. 81,500", ("81500", NONE, NONE)),
        ("1. | Claimed amount | Rs. 81,500.00\n2. | Approved amount | Nil\n3. | Rejected amount | Rs. 81,500.00", ("81500.00", "0", "81500.00")),
        ("४. | दावा रक्कम | रु. ८१,५००\n५. | मंजूर रक्कम | रु. ६१,५००", ("81500", "61500", NONE)),
        ("(3) | मांगी गई राशि | ₹81,500", ("81500", NONE, NONE)),
        ("Item          Claimed    Admitted   Not admitted\nRoom rent      40,000     30,000     10,000\nMedicines      41,500     41,500          0\nTotal (INR)    81,500     71,500     10,000", ("81500", "71500", "10000")),
        ("मद            दावा      स्वीकृत     अस्वीकृत\nकमरा        40,000     30,000     10,000\nकुल (₹)      81,500     71,500     10,000", ("81500", "71500", "10000")),
        ("Item | Billed | Paid | Not paid\nGrand total (in Rs.) | 81,500 | 71,500 | 10,000", ("81500", "71500", "10000")),
    ],
)
def test_rows_tables_and_whole_claims(text, expected):
    assert amounts(text) == expected


@pytest.mark.parametrize(
    "line",
    [
        "Medicines bill : Rs. 1,500",
        "दवाइयों का बिल : ₹1,500",
        "एकूण औषधांचे बिल : रु. 1,500",
        "Premiums amounting to Rs. 21,500 were received.",
        "Deposits aggregating to Rs. 5,000 were taken by the hospital.",
        "This policy is worth Rs. 5,00,000.",
        "Bills for the policy with a cover amounting to Rs. 5,00,000 are enclosed.",
        "₹500 का अनुरोध शुल्क लागू है।",
        "₹5,00,000 की बीमा राशि का अनुरोध",
        "रु. 5,000 च्या मर्यादेची विनंती",
        "1. | Room limit | Rs. 5,000",
        "Item | Billed | Paid | Not paid\nTotal (4 days) | 81,500 | 71,500 | 20,000",
        "Total (5 items) 81,500",
        "Original bills amounting to Rs. 6,500 have not been received.",
        "Kindly send the original bills totalling Rs. 6,500.",
        "Please submit bills amounting to Rs. 6,500 within 15 days.",
        "Duplicate bills amounting to Rs. 6,500 were found.",
        "We have received only bills amounting to Rs. 6,500.",
        "Earlier claims amounting to Rs. 90,000 were settled in this policy year.",
        "Expenses amounting to Rs. 12,000 before admission are not covered.",
        "Pharmacy bills amounting to Rs. 6,500 are outside the policy.",
        "The estimate of expenses totalling Rs. 95,000 was revised later.",
        "रु. 6,500 च्या औषध खर्चाचा दावा देय नाही.",
        "Hospital medicines total bill : Rs. 6,500",
        "अस्पताल की दवाइयों का कुल बिल : ₹6,500",
        "A deposit against bills totalling Rs. 20,000 was collected.",
        "Expenses worth Rs. 4,000 for attendant food are personal items.",
        "Bills worth Rs. 3,000 were returned to you.",
        "₹5,000 का अनुमान गलत था।",
        "कृपया ₹6,500 के अनुमानित खर्च का विवरण भेजें।",
        "पिछले दावे में ₹40,000 का अनुरोध था।",
        "मागील वर्षी रु. 40,000 ची कॅशलेस विनंती मिळाली होती.",
        "कृपया रु. 6,500 चा अंदाज पाठवा.",
    ],
)
def test_other_sums_are_not_the_claimed_amount(line):
    assert amounts(line)[0] == NONE


def test_unsigned_bills_do_not_compete_with_the_claim():
    assert amounts("Bills worth Rs. 81,500 were received. Bills worth Rs. 3,000 were returned.")[0] == "81500"
    assert amounts("Bills for Rs. 81,500 were received, of which bills amounting to Rs. 6,500 are unsigned.")[0] == "81500"


@pytest.mark.parametrize("line", ["दावे की पूरी राशि ₹81,500 स्वीकृत की जाती है।", "दाव्याची संपूर्ण रक्कम रु. 81,500 मंजूर करण्यात आली आहे."])
def test_a_whole_claim_that_is_paid_is_the_paid_amount(line):
    assert amounts(line)[1:] == ("81500", NONE)


def test_a_part_of_the_bill_that_is_refused_is_not_the_claim():
    assert amounts("Out of the claimed amount, medicines amounting to Rs. 1,500 are not payable.") == (NONE, NONE, "1500")


@pytest.mark.parametrize("piece", ["bills amounting to ", "1. | ", "Total (Rs.) ", "Total ( ", "रु. 1,000 चा वैद्यकीय ", "claim a b c ", "दावे की पूरी ", "1. |  |"])
def test_long_odd_text_is_read_quickly(piece):
    started = time.perf_counter()
    read_letter(HEAD + piece * (40_000 // len(piece)))
    assert time.perf_counter() - started < 5
