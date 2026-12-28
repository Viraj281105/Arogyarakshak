"""Which sentence states the insurer's reason, and when none is named (plan item K3c). All letters are invented."""

import time

import pytest

from kadi.denial_letter import quote_appears_in, read_letter, reason_options

HEAD = "Example Insurance Co. Ltd.\nDate: 14/11/2026\nPolicy No: EX/12/3456\nClaim No: 7719026\n\n"
OPEN = {
    "en": "Dear Ms. Asha Rao,\n\nWe have received your claim papers for the treatment at Sample Hospital.\n\n",
    "hi": "प्रिय महोदया,\n\nआपका दावा प्रपत्र हमें प्राप्त हुआ। हमने सभी कागजात देखे हैं।\n\n",
    "mr": "महोदया,\n\nआपला दावा अर्ज आम्हाला मिळाला. आम्ही सर्व कागदपत्रे तपासली आहेत.\n\n",
}
END = {
    "en": "\n\nIf you have any prescription or test report that shows something different, please send it within 15 days.\nYou may upload further documents in our app for a review.\n\nYours sincerely,\nClaims Department",
    "hi": "\n\nयदि आपके पास कोई अन्य दस्तावेज हो तो 15 दिन के भीतर भेजें।\nआप पुनर्विचार के लिए आवेदन कर सकते हैं।\n\nभवदीय,\nदावा विभाग",
    "mr": "\n\nआपल्याकडे अन्य कागदपत्रे असल्यास ती १५ दिवसांत पाठवावीत.\nआपण पुनर्विचारासाठी अर्ज करू शकता.\n\nआपला,\nदावा विभाग",
}


def letter(lang, body):
    return HEAD + OPEN[lang] + body + END[lang]


def squash(s):
    return " ".join((s or "").split()).casefold()


def check(lang, body, reason):
    text = letter(lang, body)
    fact = read_letter(text).stated_reason
    assert fact.state.value == "found", (fact, reason_options(text))
    assert quote_appears_in(fact.quote, text)
    got, want = squash(fact.value), squash(reason)
    assert want in got or got in want, fact.value
    assert squash(reason_options(text)[0]) in (got, squash(fact.quote))


REASONS = [
    # cause and refusal in one sentence, in words no list of reasons holds
    ("en", "We cannot accept this claim, as the hernia for which you were treated was not mentioned in the proposal form.", None),
    ("en", "The claim is not admissible since the nursing home does not fulfil the minimum requirements of a hospital laid down in the policy.", None),
    ("en", "Your request is declined because the policy was not in force on the day of admission.", None),
    ("hi", "अस्पताल से मांगी गई जानकारी अब तक नहीं मिलने के कारण हम कैशलेस की मंजूरी नहीं दे पा रहे हैं।", None),
    ("hi", "चूँकि भर्ती की तिथि को पॉलिसी प्रभावी नहीं थी, अतः आपका दावा निरस्त किया जाता है।", None),
    ("hi", "कुछ बिलों के साथ पर्चा नहीं मिला, इसलिए उन बिलों की रकम नहीं दी गई है।", None),
    ("mr", "दाखल होण्याच्या दिवशी पॉलिसी चालू नसल्यामुळे आम्ही ही विनंती मंजूर करू शकत नाही.", None),
    ("mr", "सदर आजार मद्यपानामुळे झालेला असल्याने त्यावरील खर्च पॉलिसीत समाविष्ट नाही.", None),
    # the finding, then a sentence that only concludes
    ("en", "The body mass index recorded before surgery was 31 and does not meet the level required by the policy.\nTherefore we are unable to pay this claim and the file is closed.", 0),
    ("en", "The papers sent by the hospital do not establish why this procedure needs admission.\nHence the request is declined.", 0),
    ("hi", "डिस्चार्ज सारांश से स्पष्ट है कि चोट शराब के नशे में वाहन चलाते समय लगी।\nइसलिए हमें खेद है कि इस दावे में कोई भुगतान नहीं किया जा सकता।", 0),
    ("mr", "आपल्या पॉलिसीत या शस्त्रक्रियेसाठी एका डोळ्यामागे कमाल रु. 40,000 इतकीच मर्यादा आहे.\nत्यामुळे उर्वरित रक्कम देता येणार नाही.", 0),
    # the finding before a sentence that recites the clause
    ("en", "The patient was admitted for tests and observation, and no active treatment was given.\nUnder Exclusion 4.4 (Investigation & Evaluation) of the policy such expenses are not payable.\nThe claim is therefore repudiated.", 0),
    ("hi", "रोगी को मुख्यतः जाँच के उद्देश्य से भर्ती किया गया था।\nपॉलिसी के अपवर्जन खंड 4.4 (जाँच एवं मूल्यांकन) के अनुसार ऐसे व्यय देय नहीं हैं।\nअतः आपका दावा निरस्त किया जाता है।", 0),
    # a sentence that says it is the reason
    ("en", "Gloves and masks are not payable.\nThe main deduction arises because the room was above the daily limit of your plan.", 1),
    ("hi", "दस्ताने आदि का भुगतान नहीं किया जाता।\nकटौती का मुख्य कारण यह है कि आपकी पॉलिसी में 20 प्रतिशत सह-भुगतान आपको स्वयं देना होता है।", 1),
    ("mr", "कपातीचे मुख्य कारण म्हणजे हातमोजे, मास्क यांसारख्या वस्तूंचा खर्च पॉलिसीत देय नसतो.\nनिव्वळ रक्कम आपल्या खात्यात जमा केली आहे.", 0),
    # a labelled row, also with a number or an abbreviation inside
    ("en", "Reason for refusal : Surgery for stones is payable only after 24 months of cover, see policy cl. 4.\nStatus : Declined", 0),
    ("hi", "अस्वीकृति का कारण : पथरी के इलाज पर 24 माह की प्रतीक्षा अवधि लागू है।", None),
    ("mr", "कारण : गुडघ्याच्या शस्त्रक्रियेसाठी पॉलिसीत कमाल मर्यादा रु. 1,50,000 आहे (अट क्र. 3), त्यामुळे त्यावरील रक्कम कापली आहे.", None),
]


@pytest.mark.parametrize("lang, body, line", REASONS)
def test_the_reason_sentence_is_named(lang, body, line):
    reason = body if line is None else body.split("\n")[line]
    if " : " in reason:
        reason = reason.split(" : ", 1)[1]
    check(lang, body, reason)


@pytest.mark.parametrize("lang, body, line", REASONS)
def test_the_reason_is_also_found_when_lines_wrap(lang, body, line):
    reason = body if line is None else body.split("\n")[line]
    if " : " in reason:
        reason = reason.split(" : ", 1)[1]
    words, lines, row = body.replace("\n", " ").split(" "), [], ""
    for w in words:
        if len(row) + len(w) > 62:
            lines.append(row.strip())
            row = ""
        row += w + " "
    if " : " not in body:
        check(lang, "\n".join(lines + [row.strip()]), reason)


@pytest.mark.parametrize(
    "lang, body",
    [
        ("en", "We regret to inform you that your claim is repudiated."),
        ("en", "Your cashless request is declined.\nYou may go ahead with the treatment, pay the hospital and file for reimbursement with all original bills."),
        ("en", "INTIMATION OF DENIAL OF CASHLESS FACILITY"),
        ("en", "Particulars             Amount (Rs)\nTotal bill              1,48,620\nRoom rent excess          12,000\nProportionate deduction   18,450\nNet payable             1,18,170"),
        ("en", "A review request should reach us within 45 days of this intimation."),
        ("en", "Please do not delay any treatment on account of this message."),
        ("hi", "खेद है कि आपका दावा निरस्त किया जाता है।"),
        ("hi", "यदि आपकी पिछली पॉलिसी पोर्ट होकर आई है, तो उसके कागज भेजें ताकि प्रतीक्षा अवधि की दोबारा गणना की जा सके।"),
        ("mr", "आपला दावा नामंजूर करण्यात येत आहे, याची नोंद घ्यावी."),
        ("mr", "विलंब अपरिहार्य कारणामुळे झाला असल्यास त्याचा पुरावा जोडून आपण अर्ज करू शकता."),
        ("mr", "तपशील            बिल       कपात     मंजूर\nऔषधे            14,320     1,120    13,200\nनोंदणी             900       900         0"),
    ],
)
def test_no_reason_is_named_where_none_is_given(lang, body):
    assert read_letter(letter(lang, body)).stated_reason.state.value != "found"


def test_a_sentence_that_only_cites_a_clause_is_offered_but_never_named():
    letter_text = letter("en", "As stated in Exclusion 4.4 of the policy wording, expenses for evaluation are not covered.")
    assert read_letter(letter_text).stated_reason.state.value != "found"
    assert any("Exclusion 4.4" in o for o in reason_options(letter_text))


def test_a_sentence_after_a_why_heading_is_the_reason():
    check("en", "Why was the full amount not paid?\nYour plan has a limit of Rs. 40,000 for each eye.", "Your plan has a limit of Rs. 40,000 for each eye.")


def test_two_equal_reasons_are_left_to_the_person():
    body = "The claim is not payable because the treatment was cosmetic.\nThe claim is not payable because the papers were sent after 60 days."
    text = letter("en", body)
    assert read_letter(text).stated_reason.state.value == "unclear"
    assert {squash(o) for o in reason_options(text)} >= {squash(x) for x in body.split("\n")}


@pytest.mark.parametrize("lang, body, line", REASONS)
def test_advice_and_tables_are_never_offered(lang, body, line):
    table = "\n\nParticulars             Amount (Rs)\nTotal bill              1,48,620\nProportionate deduction   18,450\n"
    for option in reason_options(letter(lang, body + table)):
        assert not any(x in option for x in ("please send", "You may upload", "भेजें", "सकते हैं", "पाठवावीत", "शकता", "Particulars", "18,450")), option


@pytest.mark.parametrize("piece", ["because ", "क्र. ", "1. ", "Reason : ", "not payable. ", "त्यामुळे ", "a 1,000\n", "since the , ", "If you ", "कारण : ", "Reason : late\n", "- a. b\n", "because it is not payable, hence\n", "Why?\n"])
def test_a_long_odd_text_is_ranked_quickly(piece):
    start = time.perf_counter()
    text = piece * (30_000 // len(piece))
    read_letter(text), reason_options(text)
    assert time.perf_counter() - start < 3


# Faults seen when the eleventh set was scored, rewritten as invented lines (not part of that score).
@pytest.mark.parametrize(
    "lang, body, reason",
    [
        ("en", "Reason for deduction:\nThe room was above the daily limit of your plan.\nRegistration fee, food and consumables.", "The room was above the daily limit of your plan."),
        ("hi", "पंजीकरण शुल्क, भोजन एवं उपभोग्य सामग्री।\n\nकटौती का मुख्य कारण:\nघुटने के ऑपरेशन के लिए पॉलिसी में निर्धारित अधिकतम सीमा से अधिक राशि देय नहीं है।", "घुटने के ऑपरेशन के लिए पॉलिसी में निर्धारित अधिकतम सीमा से अधिक राशि देय नहीं है।"),
        ("hi", "कुल बिल: ₹90,000\n10% सह-भुगतान (Co-payment): ₹9,000\nदेय राशि: ₹81,000\n\nआपकी पॉलिसी में हर क्लेम पर 10% सह-भुगतान लागू है, इसलिए यह हिस्सा आपको स्वयं वहन करना होगा।", "आपकी पॉलिसी में हर क्लेम पर 10% सह-भुगतान लागू है, इसलिए यह हिस्सा आपको स्वयं वहन करना होगा।"),
        ("en", "We know this is not the news you wanted, but we are unable to pay this claim.\nYour premium was paid late, so there was no cover on the day of admission.\nYour policy is now active again and the waiting periods are shown in our app.", "Your premium was paid late, so there was no cover on the day of admission."),
    ],
)
def test_faults_seen_after_the_eleventh_score(lang, body, reason):
    check(lang, body, reason)


def test_a_system_footer_in_hindi_is_not_offered():
    text = letter("hi", "आपने मूल बिल जमा नहीं किए, इसलिए दावा देय नहीं है।\n\nयह कंप्यूटर जनित सूचना है, हस्ताक्षर की आवश्यकता नहीं है।")
    assert not any("जनित" in o for o in reason_options(text))


def test_the_first_sentence_under_remarks_has_no_special_right():
    body = "Remarks:\nThe policy has a room rent limit of 1% per day. As the room was above this limit, all linked charges were reduced in the same proportion."
    check("en", body, "As the room was above this limit, all linked charges were reduced in the same proportion.")


def test_the_sentence_a_letter_sets_aside_is_not_the_reason():
    body = "Notice of the admission reached us nine days after the admission. This is noted but has not been treated as the ground of this decision.\nThe claim is closed because the original bills were not submitted."
    check("en", body, "The claim is closed because the original bills were not submitted.")
    assert not any("nine days" in o for o in reason_options(letter("en", body)))
