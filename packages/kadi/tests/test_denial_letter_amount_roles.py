"""Claimed, paid and refused amounts in rows, tables and sentences (plan item K3b). All lines are invented."""

import time

import pytest

from kadi.denial_letter import quote_appears_in, read_letter

HEAD = "Example Insurance Co. Ltd.\nDate: 14/11/2026\nPolicy No: EX/12/3456\nClaim No: 7719026\n\n"


def amounts(text):
    facts = read_letter(HEAD + text)
    out = []
    for name in ("claimed_amount", "paid_amount", "denied_amount"):
        fact = getattr(facts, name)
        if fact.state.value == "found":
            assert quote_appears_in(fact.quote, HEAD + text)
        out.append(fact.value if fact.state.value == "found" else fact.state.value)
    return tuple(out)


NONE = "not_found"

# ---------------------------------------------------------------------------------------------------------- rows


@pytest.mark.parametrize(
    "row",
    [
        "Amount requested: INR 81,500",
        "Estimated cost : INR 81,500",
        "Estimated expenses (cashless) : Rs. 81,500/-",
        "Bills submitted: Rs. 81,500/-",
        "Total bill 81,500.00",
        "Total hospital bill                       81,500",
        "Total claim: Rs. 81,500",
        "Billed amount | 81,500",
        "Gross claim amount : 81,500",
        "दावा की गई राशि — 81,500",
        "क्लेम की गई राशि : ₹81,500",
        "अनुमानित खर्च : ₹81,500",
        "कुल बिल : रु. 81,500",
        "अनुरोधित राशि: ८१,५००",
        "क्लेमची रक्कम: Rs. 81,500",
        "अंदाजित रक्कम : रु 81,500",
        "अपेक्षित खर्च   : रु . 81,500",
        "एकूण दावा    : Rs. 81,500",
        "एकूण बिल : ₹ ८१,५००",
    ],
)
def test_rows_for_the_claimed_amount(row):
    value, paid, denied = amounts(row)
    assert value.split(".")[0] == "81500" and (paid, denied) == (NONE, NONE)


@pytest.mark.parametrize(
    "row, value",
    [
        ("Net payable 61,500.00", "61500.00"),
        ("Net payab1e 61,500", "61500"),
        ("Net amount payable                     61,500", "61500"),
        ("Total payable by the insurer : Rs. 61,500", "61500"),
        ("Settled: Rs. 0.00", "0.00"),
        ("Payable: Rs. 0.", "0"),
        ("Amount approved: Nil", "0"),
        ("Approved | 61,500", "61500"),
        ("स्वीकृत राशि — 61,500", "61500"),
        ("मंज़ूर राशि : ₹61,500", "61500"),
        ("भुगतान: रु. O", "0"),
        ("शुद्ध देय राशि : 61,500", "61500"),
        ("मंजूर रक्कम : शून्य", "0"),
        ("निव्वळ देय रक्कम : ₹ ६१,५००", "61500"),
        ("मंजूर केलेली रक्कम : रु. 61,500", "61500"),
    ],
)
def test_rows_for_the_paid_amount(row, value):
    assert amounts(row) == (NONE, value, NONE)


@pytest.mark.parametrize(
    "row",
    [
        "Total deduction 21,500",
        "Total deductions                            21,500",
        "Deducted (non-payable items) : Rs. 21,500",
        "Deducted         : INR 21,500",
        "Declined: Rs. 21,500",
        "Amount not payable : Rs. 21,500",
        "कटौती — 21,500",
        "काटी गई राशि : ₹21,500",
        "अस्वीकृत : रु. 21,500",
        "नाकारलेली : रु. 21,500",
        "वजावट केलेली रक्कम : रु. 21,500",
        "एकूण कपात : ₹ २१,५००",
    ],
)
def test_rows_for_the_refused_amount(row):
    assert amounts(row) == (NONE, NONE, "21500")


def test_a_list_of_deductions_gives_the_total_and_not_an_item():
    text = "Particulars   Amount (Rs)\nTotal bill 81,500.00\nNon-payable items 6,300.00\nProportionate deduction 15,200.00\nTotal deduction 21,500.00\nNet payable 60,000.00"
    assert amounts(text) == ("81500.00", "60000.00", "21500.00")


def test_two_deductions_without_a_total_are_not_added_up():
    text = "Total bill: Rs. 81,500\nNon-payable items deducted: Rs. 6,300\nProportionate deduction: Rs. 15,200\nNet payable: Rs. 60,000"
    claimed, paid, denied = amounts(text)
    assert (claimed, paid) == ("81500", "60000") and denied in (NONE, "unclear")


# -------------------------------------------------------------------------------------------------------- tables


@pytest.mark.parametrize(
    "table",
    [
        "Head            Claimed     Deducted    Payable\nRoom rent       21,500      6,500       15,000\nMedicines       60,000      15,000      45,000\nTOTAL           81,500      21,500      60,000",
        "Head            Billed      Approved    Disallowed\nRoom            21,500      15,000      6,500\nGrand Total     81,500      60,000      21,500",
        "| Item | Claimed | Deducted | Payable |\n| Room | 21,500 | 6,500 | 15,000 |\n| Total | 81,500 | 21,500 | 60,000 |",
        "मद             दावा        कटौती       देय\nकमरा           21,500      6,500       15,000\nकुल            81,500      21,500      60,000",
        "तपशील          दावा        कपात        मंजूर\nखोली           21,500      6,500       15,000\nएकूण           81,500      21,500      60,000",
    ],
)
def test_the_total_row_of_a_table(table):
    assert amounts(table) == ("81500", "60000", "21500")


@pytest.mark.parametrize(
    "table",
    [
        # the columns do not add up, so which is which is not certain
        "Head            Claimed     Deducted    Payable\nTOTAL           81,500      21,500      50,000",
        # no heading says what the columns are
        "Room            21,500      6,500       15,000\nTOTAL           81,500      21,500      60,000",
        # a column that is not known
        "Head            Claimed     Tariff      Deducted    Payable\nTOTAL           81,500      70,000      21,500      60,000",
    ],
)
def test_a_table_that_cannot_be_trusted_gives_nothing(table):
    assert amounts(table) == (NONE, NONE, NONE)


# ----------------------------------------------------------------------------------------------------- sentences


@pytest.mark.parametrize(
    "sentence",
    [
        "You sent us bills for treatment from 1 to 5 October 2026 for a total sum of Rs. 81,500/-.",
        "We refer to the claim form submitted by you for Rs. 81,500 towards treatment of your wife.",
        "Your claim for Rs. 81,500 has been examined and is repudiated.",
        "The hospital requested cashless approval of Rs. 81,500 for this stay.",
        "आपके द्वारा रु. 81,500 के लिए प्रस्तुत दावे की हमने जाँच की।",
        "आपने कुल 81,500 रुपये का दावा किया है।",
        "आपने कुल 0.815 लाख रुपये का दावा किया है।",
        "उपचार पर हुए व्यय रु. 81,500/- की\nप्रतिपूर्ति की माँग की है।",
        "आपने जो दावा प्रस्तुत किया, उसकी राशि रु. ८१,५०० है।",
        "तुमच्या रु. ८१,५०० च्या दाव्याबाबत कळविण्यात येते.",
        "आपण रु. 81,500 साठी सादर केलेल्या दाव्याचा विचार केला.",
        "अंदाजे खर्चापोटी हॉस्पिटलने ₹81,500 ची मागणी केली आहे.",
        "आपण उपचारांच्या खर्चापोटी रु. ८१,५०० इतक्या रकमेची मागणी केली आहे.",
        "आपला दावा रु. ८१,५०० चा होता.",
    ],
)
def test_sentences_for_the_claimed_amount(sentence):
    assert amounts(sentence) == ("81500", NONE, NONE)


@pytest.mark.parametrize(
    "sentence, value",
    [
        ("The amount payable under the claim is accordingly Nil and the file is closed.", "0"),
        ("The amount paid is nil.", "0"),
        ("An amount of Rs. 0 is payable.", "0"),
        ("Rs. 61,500 has been credited to your bank account.", "61500"),
        ("We have settled your claim for Rs. 61,500 by NEFT.", "61500"),
        ("पॉलिसी के अनुसार रु. 61,500 की स्वीकृति दी गई है।", "61500"),
        ("₹ ६१,५०० की राशि आपके बैंक खाते में NEFT द्वारा भेजी गई है।", "61500"),
        ("रु. ६१,५००/- इतकी रक्कम मंजूर करण्यात आली आहे.", "61500"),
        ("रु. 61,500 तुमच्या खात्यात जमा केले आहेत.", "61500"),
    ],
)
def test_sentences_for_the_paid_amount(sentence, value):
    assert amounts(sentence) == (NONE, value, NONE)


@pytest.mark.parametrize(
    "sentence",
    [
        "The remaining Rs. 21,500 relates to items that are not payable under the policy.",
        "Rs. 21,500 has been deducted from your bill.",
        "We have disallowed Rs. 21,500 as per the policy.",
        "रोकी गई राशि रु. 21,500 है।",
        "इन मदों के कारण ₹ 21,500 की कटौती की गई है।",
        "शेष ₹ 21,500 अस्वीकृत किए गए हैं।",
        "रु. २१,५०० ची रक्कम नाकारण्यात आली आहे.",
        "उर्वरित रु. २१,५०० वजा करण्यात आले आहेत.",
        "संपूर्ण रक्कम रु. २१,५०० नामंजूर करण्यात आली आहे.",
    ],
)
def test_sentences_for_the_refused_amount(sentence):
    assert amounts(sentence) == (NONE, NONE, "21500")


def test_three_amounts_in_one_sentence_each_get_their_own_role():
    text = "Against your claim of Rs. 81,500, we have approved Rs. 60,000 and deducted Rs. 21,500."
    assert amounts(text) == ("81500", "60000", "21500")


# ------------------------------------------------------------------------------------- amounts that are none of the three


@pytest.mark.parametrize(
    "line",
    [
        "Sum insured : Rs. 5,00,000",
        "Total sum insured 5,00,000",
        "Your policy has a sum insured of Rs. 5,00,000 and the claim was made in the first year.",
        "Room rent limit : Rs. 5,000 per day",
        "The policy pays room rent up to Rs. 5,000 per day.",
        "Room rent claimed at Rs. 8,000 per day is above the limit.",
        "Premium paid : Rs. 18,400",
        "The premium of Rs. 18,400 was paid on 3 March 2026.",
        "Co-payment of 10%, that is Rs. 6,000, applies to every claim.",
        "Deductible : Rs. 25,000",
        "Sub-limit for cataract: Rs. 40,000 per eye",
        "बीमा राशि : रु. 5,00,000",
        "कमरे के किराये की सीमा रु. 5,000 प्रति दिन है।",
        "विमा रक्कम : रु. 5,00,000",
        "खोली भाड्याची मर्यादा रु. ५,००० प्रतिदिन आहे.",
        "प्रीमियम भुगतान : रु. 18,400",
        "Claim registration ID 44081275",
        "Claim ref : 26,110",
        "Claims helpline 1800-000-111",
        "Total days in hospital 4",
    ],
)
def test_other_amounts_and_numbers_are_none_of_the_three(line):
    assert amounts(line) == (NONE, NONE, NONE)


def test_two_different_claimed_amounts_stay_a_choice():
    text = "Amount claimed: Rs. 81,500\nYour claim form says you claimed Rs. 90,000."
    assert amounts(text)[0] == "unclear"


def test_no_amount_is_worked_out():
    assert amounts("Total bill: Rs. 81,500\nNet payable: Rs. 60,000") == ("81500", "60000", NONE)


@pytest.mark.parametrize("piece", ["Total 1,000 2,000 ", "Rs. 1,000 ", "claimed ", "TOTAL ", "Total bill 1,000\n", "| Claimed ", "दावा रु. 1,000 ", "Nil "])
def test_a_long_odd_text_is_read_quickly(piece):
    start = time.perf_counter()
    read_letter(piece * (30_000 // len(piece)))
    assert time.perf_counter() - start < 3


# ------------------------------------------------------------------------------ the same labels in other words

CLAIMED_LABELS = [
    "Amt. claimed", "Total amount claimed", "Total expenses claimed", "Requested amount", "Amount requested by hospital",
    "Estimated cost of treatment", "Estimate given by the hospital", "Hospital bill amount", "Amount of bill", "Total of bills submitted",
    "Cashless amount requested", "Pre-authorisation amount requested", "Claimed amt", "Claim value", "Final bill amount",
    "दावे की कुल राशि", "कुल दावा राशि", "बिल की राशि", "उपचार का अनुमानित खर्च", "माँगी गई राशि", "कैशलेस अनुरोध राशि",
    "दाव्याची एकूण रक्कम", "एकूण दावा रक्कम", "उपचाराचा अंदाजे खर्च", "मागितलेली रक्कम", "मागणी केलेली रक्कम", "बिलाची रक्कम",
]
PAID_LABELS = [
    "Amt. paid", "Net amount paid to hospital", "Amount finally approved", "Approved amt", "Amount sanctioned", "Settled amount", "Claim amount payable",
    "Amount payable to you", "Total approved amount", "Amount paid by us", "भुगतान की गई कुल राशि", "कुल भुगतान", "अंतिम देय राशि", "स्वीकृत की गई राशि", "भुगतान हेतु कुल देय",
    "मंजूर झालेली रक्कम", "प्रत्यक्ष देय रक्कम", "अदा केलेली रक्कम", "एकूण मंजूर रक्कम",
]
DENIED_LABELS = [
    "Amt. deducted", "Total amount deducted", "Total deductions made", "Less: Deductions", "Balance not payable", "Total non-payable amount", "Disallowed amount",
    "Claim amount disallowed", "घटाई गई राशि", "कुल काटी गई राशि", "अमान्य राशि", "एकूण वजावट", "कमी केलेली रक्कम", "नामंजूर केलेली रक्कम", "एकूण नाकारलेली रक्कम",
]


@pytest.mark.parametrize("form", ["{} : Rs. 81,500", "{} (Rs.)     81,500.00", "{} - ₹81,500/- (see below)", "2. {}: INR 81,500 only"])
@pytest.mark.parametrize(
    "label, role", [(x, 0) for x in CLAIMED_LABELS] + [(x, 1) for x in PAID_LABELS] + [(x, 2) for x in DENIED_LABELS]
)
def test_labels_in_other_words(label, role, form):
    got = amounts(form.format(label))
    assert (got[role] or "").split(".")[0] == "81500" and [v for i, v in enumerate(got) if i != role] == [NONE, NONE]


@pytest.mark.parametrize(
    "label",
    [
        "Amount payable by you", "Payable by patient", "Amount paid by the patient", "Balance payable by the insured", "Advance paid", "Premium paid", "Premium payable",
        "Already paid under claim 1", "Balance sum insured", "Sum insured", "Policy limit", "Room rent limit", "Room rent", "Medicines", "Deductible", "Voluntary deductible",
        "Co-payment amount", "Amount", "Total", "Balance", "Claim registration fee", "Bill No", "Claim No", "Claim settled on", "Cumulative bonus", "Rate approved per day",
        "बीमा राशि", "बीमित राशि", "प्रीमियम राशि", "शेष बीमा राशि", "मरीज द्वारा देय राशि", "आपके द्वारा देय राशि", "अग्रिम भुगतान", "कमरे का किराया", "सह-भुगतान",
        "विमा रक्कम", "हप्त्याची रक्कम", "रुग्णाने भरायची रक्कम", "तुम्ही भरलेली रक्कम", "शिल्लक विमा रक्कम", "खोली भाडे", "सह-देय रक्कम",
    ],
)
@pytest.mark.parametrize("form", ["{} : Rs. 81,500", "{}     81,500"])
def test_labels_of_other_sums_are_none_of_the_three(label, form):
    assert amounts(form.format(label)) == (NONE, NONE, NONE)


@pytest.mark.parametrize(
    "sentence, expected",
    [
        ("The claim was registered for Rs. 81,500/-.", ("81500", NONE, NONE)),
        ("This is about the claim lodged by you for Rs. 81,500.", ("81500", NONE, NONE)),
        ("आपके दावे रु. 81,500 पर विचार किया गया।", ("81500", NONE, NONE)),
        ("आपने इक्यासी हज़ार रुपये मात्र की राशि के लिए प्रतिपूर्ति दावा प्रस्तुत किया है।", ("81000", NONE, NONE)),
        ("आपण उपचार घेतले आणि रुपये दोन लाख चाळीस हजार फक्त इतक्या रकमेचा दावा सादर केला.", ("240000", NONE, NONE)),
        ("अतः रु. 81,500 की पूरी राशि अस्वीकृत की जाती है।", (NONE, NONE, "81500")),
        ("कुछ खर्चों के लिए ₹ 60,000 स्वीकृत किए गए हैं और शेष ₹ 21,500 अस्वीकृत किए जाते हैं।", (NONE, "60000", "21500")),
        ("कमरे की सीमा के कारण अनुपातिक कटौती की गई है। स्वीकृत राशि रु. 60,000 है और कटौती रु. 21,500 है।", (NONE, "60000", "21500")),
        ("आपका दावा रु. 60,000 में निपटाया गया है।", (NONE, "60000", NONE)),
        ("Out of Rs. 81,500 claimed, Rs. 60,000 is payable and Rs. 21,500 is not payable.", ("81500", "60000", "21500")),
        ("We have deducted Rs. 6,300 for gloves and Rs. 15,200 for food.", (NONE, NONE, NONE)),
        ("We have not approved Rs. 81,500.", (NONE, NONE, NONE)),
        ("Please pay Rs. 21,500 to the hospital yourself.", (NONE, NONE, NONE)),
        ("You have already paid Rs. 5,000 as deposit to the hospital.", (NONE, NONE, NONE)),
        ("You have paid Rs. 5,000 as deposit to the hospital.", (NONE, NONE, NONE)),
        ("The patient has paid Rs. 5,000 to the hospital.", (NONE, NONE, NONE)),
        ("आपने रु. 5,000 का भुगतान किया है।", (NONE, NONE, NONE)),
        ("If you send the bills, an amount up to Rs. 40,000 is payable.", (NONE, NONE, NONE)),
        ("Under this policy cataract surgery is paid up to Rs. 40,000 per eye.", (NONE, NONE, NONE)),
    ],
)
def test_more_sentences(sentence, expected):
    assert amounts(sentence) == expected


def test_two_refused_amounts_that_differ_stay_a_choice():
    text = "The whole claim is refused (amount refused Rs. 95,000).\n\nSummary:\nAmount refused : Rs. 77,000"
    assert amounts(text)[2] == "unclear"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Your form shows the amount claimed as Rs. 80,000. The final hospital bill shows a total of Rs. 86,500.", ("unclear", NONE, NONE)),
        ("Claimed: Rs. 81,500, Approved: Rs. 60,000, Deducted: Rs. 21,500", ("81500", "60000", "21500")),
        ("Claimed: Rs. 81,500    Approved: Rs. 60,000    Deducted: Rs. 21,500", ("81500", "60000", "21500")),
        ("Amount claimed\nRs. 81,500\nAmount approved\nRs. 60,000", ("81500", "60000", NONE)),
        # all the labels first, then all the sums: which belongs to which cannot be seen
        ("Amount claimed\nAmount approved\nRs. 81,500\nRs. 60,000", (NONE, NONE, NONE)),
        ("Total bill: Rs. 1.2 lakh", ("120000", NONE, NONE)),
        ("Amount claimed : 95 , 000", ("95000", NONE, NONE)),
        ("Amount claimed : 32,BO0", (NONE, NONE, NONE)),
        ("Total bill 14/11/2026", (NONE, NONE, NONE)),
        ("Approved on 2026", (NONE, NONE, NONE)),
        ("Claimed 2 times", (NONE, NONE, NONE)),
        ("Deduction 10% of the bill", (NONE, NONE, NONE)),
        ("", (NONE, NONE, NONE)),
    ],
)
def test_layouts_and_odd_figures(text, expected):
    assert amounts(text) == expected


@pytest.mark.parametrize(
    "piece",
    ["Total ", "1,", "रु. 1,000 की ", "81,500 रुपये ", "रुपये दोन ", "Rs. 1,000\nAmount claimed\n", "Claimed  Deducted  Payable\nTotal  9  4  5\n", "- - ", "for a total of ", "O O ", "Rs. 1 for a and ", "  ", "\t ", "Rs.      "],
)
def test_more_odd_texts_are_read_quickly(piece):
    start = time.perf_counter()
    read_letter(piece * (30_000 // len(piece)))
    assert time.perf_counter() - start < 3


# ------------------------------------------ faults seen in the tenth held-out set after it was scored; lines invented


@pytest.mark.parametrize(
    "text, expected",
    [
        ("आम्ही आपला दावा रु. 60,000 इतक्या रकमेस मंजूर केला आहे.", (NONE, "60000", NONE)),
        ("आपण एकूण रु. 81,500 इतक्या रकमेची बिले सादर केली होती.", ("81500", NONE, NONE)),
        ("त्यापैकी रु. 60,000 मंजूर करून आपल्या खात्यात जमा करत आहोत.", (NONE, "60000", NONE)),
        ("मंजूर रक्कम     : निरंक", (NONE, "0", NONE)),
        ("Amount transferred         60,000.50", (NONE, "60000.50", NONE)),
        # not a stated amount: the development labels say so, and a miss costs less than a wrong value
        ("No amount is payable on this claim.", (NONE, NONE, NONE)),
        ("No amount is payable by you.", (NONE, NONE, NONE)),
        ("No amount is payable for gloves and masks.", (NONE, NONE, NONE)),
        ("We have received your claim papers for Rs. 81,500/-\non 19-09-2026.", ("81500", NONE, NONE)),
        ("हॉस्पिटलचे बिल: ₹81,500", ("81500", NONE, NONE)),
        ("अस्पताल का बिल: ₹81,500", ("81500", NONE, NONE)),
    ],
)
def test_plain_faults_found_after_the_tenth_set(text, expected):
    assert amounts(text) == expected


@pytest.mark.parametrize("row", ["Date & Time            : 14/11/2026  18:42", "सूचना दिनांक          : १४ नोव्हेंबर २०२६", "विवरण जारी करने की तिथि : 14/11/2026"])
def test_more_labels_of_the_letters_own_date(row):
    fact = read_letter("Example Insurance Co. Ltd.\n\nNotice\n\n" + row + "\nPolicy No: EX/12/3456\nAdmitted: 02/11/2026").letter_date
    assert fact.value == "2026-11-14"


@pytest.mark.parametrize("row", ["Date & Time of admission : 14/11/2026  18:42", "भर्ती सूचना दिनांक : 14/11/2026", "Claim intimation date & time: 14/11/2026"])
def test_a_time_of_another_event_is_not_the_letters_date(row):
    assert read_letter("Example Insurance Co. Ltd.\n\nNotice\n\n" + row + "\nPolicy No: EX/12/3456").letter_date.value is None
