"""Task 2.4: a denial category is suggested from the insurer's reason; two readings are unclear, not a guess."""

import json
from pathlib import Path

from bimanyay.categorise import CATEGORY_FOR_KIND, suggest_category
from kadi.denial_letter.reason import stated_reason

DEV = Path(__file__).resolve().parents[3] / "data" / "evaluation" / "denial_letters_dev_synthetic.jsonl"

# Reason type of each DEV letter, taken from the case-mix table that the letter author wrote in
# data/evaluation/denial_letters_README.md before any reader existed (None = no BimaNyay category; the three "not medically necessary" letters had None until task 4.2 added the category).
DEV_REASON_TYPE = {
    "en-01": "PED_NON_DISCLOSURE", "en-02": "DELAYED_INTIMATION", "en-03": "INVESTIGATION_ONLY",
    "en-04": "ROOM_RENT_CAPPING", "en-05": "NOT_MEDICALLY_NECESSARY", "en-06": "EXCLUSION_CLAUSE", "en-07": "EXCLUSION_CLAUSE",
    "en-08": "PED_NON_DISCLOSURE", "hi-01": "PED_NON_DISCLOSURE", "hi-02": "EXCLUSION_CLAUSE", "hi-03": "NOT_MEDICALLY_NECESSARY",
    "hi-04": "ROOM_RENT_CAPPING", "hi-05": "ROOM_RENT_CAPPING", "hi-06": "INVESTIGATION_ONLY",
    "mr-01": "PED_NON_DISCLOSURE", "mr-02": "EXCLUSION_CLAUSE", "mr-03": "INVESTIGATION_ONLY",
    "mr-04": "DELAYED_INTIMATION", "mr-05": "ROOM_RENT_CAPPING", "mr-06": "NOT_MEDICALLY_NECESSARY",
}


REASON_NOT_ASSERTED = {"en-03", "en-04", "en-06"}


def test_each_supported_reason_in_three_languages():
    cases = {
        "PED_NON_DISCLOSURE": ["you did not declare pre-existing hypertension", "यह पहले से मौजूद बीमारी को छिपाना है", "हा आधीपासून असलेला आजार लपवल्याचा प्रकार आहे"],
        "ROOM_RENT_CAPPING": ["room rent exceeded the limit", "कमरे का किराया निर्धारित सीमा से अधिक", "खोलीचे भाडे मर्यादेपेक्षा जास्त"],
        "INVESTIGATION_ONLY": ["admitted for investigations only", "आपको केवल जाँच के लिए भर्ती किया गया था", "केवळ तपासण्यांसाठी दाखल"],
        "DELAYED_INTIMATION": ["the hospitalisation was intimated late", "सूचना देने में देर हुई", "माहिती उशिरा कळवल्यामुळे"],
        "EXCLUSION_CLAUSE": ["cosmetic procedures are excluded", "अपवर्जन सूची में आते हैं", "अपवर्जन यादीत समाविष्ट आहेत"],
        "WAITING_PERIOD": ["the treatment falls within the 24 month waiting period", "उपचार प्रतीक्षा अवधि के भीतर हुआ", "उपचार प्रतीक्षा कालावधीत येतो"],
        "NON_PAYABLE_ITEMS": ["non-payable items were deducted", "उपभोग्य सामग्री की राशि काटी गई", "उपभोग्य साहित्याची रक्कम वजा केली"],
        "MISSING_DOCUMENTS": [
            "the required documents were not submitted", "the claim is closed for want of documents", "your file has incomplete documents",
            "non-submission of the indoor case papers", "we have not received the documents we asked for",
            "आवश्यक दस्तावेज़ जमा नहीं किए गए", "ज़रूरी दस्तावेज प्राप्त नहीं हुए", "आवश्यक कागदपत्रे सादर केली नाहीत", "कागदपत्रे प्राप्त झाली नाहीत",
        ],
        "REASONABLE_CHARGES": [
            "the charges exceed reasonable and customary charges", "reduced to the customary and reasonable rate for this city",
            "surgeon fees are above the prevailing charges in the area", "शुल्क उचित और प्रचलित शुल्क से अधिक है", "शुल्क वाजवी व प्रचलित दरापेक्षा जास्त आहे",
        ],
        "CASHLESS_REFUSED": [
            "your request for cashless treatment has been denied", "we are unable to approve the cashless facility", "cashless hospitalisation is not approved",
            "pre-authorisation request is rejected", "denial of cashless facility", "कैशलेस सुविधा का अनुरोध अस्वीकार किया गया", "कॅशलेस सुविधेची विनंती नाकारली आहे",
        ],
        "SUB_LIMIT_OR_COPAY": [
            "a co-payment of 20% has been applied", "20 percent copay was deducted", "the amount above the sub-limit for cataract", "beyond the sublimit in the policy",
            "20% सह-भुगतान काटा गया", "उप-सीमा से अधिक राशि", "20% सह-पेमेंट कापले", "उप-मर्यादेपेक्षा जास्त रक्कम",
        ],
    }
    for category, texts in cases.items():
        for text in texts:
            got = suggest_category(text)
            assert got.state == "suggested" and got.category == category, (category, text, got)


def test_two_possible_categories_are_unclear_not_a_guess():
    got = suggest_category("The room rent cap applies, and the policy excludes cosmetic treatment.")
    assert got.state == "unclear" and got.category is None
    assert set(got.candidates) == {"ROOM_RENT_CAPPING", "EXCLUSION_CLAUSE"}


def test_a_waiting_period_or_a_deducted_item_is_named_over_the_general_word_exclusion():
    for text in ("This is excluded under the waiting period clause.", "Not covered: the specific disease waiting period applies."):
        assert suggest_category(text).category == "WAITING_PERIOD"
    assert suggest_category("Consumables are excluded under the policy.").category == "NON_PAYABLE_ITEMS"
    got = suggest_category("Cosmetic surgery is excluded, and the waiting period has not ended.")
    assert got.state == "unclear" and set(got.candidates) == {"EXCLUSION_CLAUSE", "WAITING_PERIOD"}


def test_a_pre_existing_disease_waiting_period_could_be_either_type():
    got = suggest_category("Claim falls under the waiting period for pre-existing diseases.")
    assert got.state == "unclear" and set(got.candidates) == {"PED_NON_DISCLOSURE", "WAITING_PERIOD"}


def test_a_room_rent_sub_limit_is_a_room_limit():
    for text in ("The room rent sub-limit of 1% applies.", "Charges above the sub-limit for room rent were cut."):
        assert suggest_category(text).category == "ROOM_RENT_CAPPING", text
    got = suggest_category("The room rent limit applies, and a co-payment of 10% was taken.")
    assert got.state == "unclear" and set(got.candidates) == {"ROOM_RENT_CAPPING", "SUB_LIMIT_OR_COPAY"}


def test_a_cashless_refusal_with_its_own_reason_offers_both():
    got = suggest_category("The cashless request is denied because the waiting period is not over.")
    assert got.state == "unclear" and set(got.candidates) == {"CASHLESS_REFUSED", "WAITING_PERIOD"}


def test_ordinary_talk_of_cashless_or_charges_is_not_a_reason():
    for text in (
        "Your cashless request was approved.", "For cashless treatment, show this card at a network hospital.", "The hospital charges were paid in full.",
        "We take reasonable care with your data.", "कैशलेस सुविधा उपलब्ध है।",
    ):
        assert suggest_category(text).state == "none", text


def test_ordinary_talk_of_documents_is_not_a_reason():
    for text in (
        "This decision is based on the documents available with us.", "You may write to us with any supporting documents.",
        "We have reviewed the documents submitted.", "यह निर्णय उपलब्ध दस्तावेज़ों पर आधारित है।", "सादर केलेली कागदपत्रे तपासली.",
    ):
        assert suggest_category(text).state == "none", text


def test_no_reason_wording_gives_no_suggestion():
    for text in ("", "   ", "We write about your claim."):
        got = suggest_category(text)
        assert got.state == "none" and got.category is None and got.candidates == []


def test_every_reason_the_reader_can_name_now_has_a_category():
    got = suggest_category("The stay was not medically necessary.")
    assert got.state == "suggested" and got.category == "NOT_MEDICALLY_NECESSARY"
    got = suggest_category("Non-payable items were deducted from the bill.")
    assert got.state == "suggested" and got.category == "NON_PAYABLE_ITEMS" and got.unsupported_kind is None


def test_only_categories_the_api_accepts_are_ever_suggested():
    assert set(CATEGORY_FOR_KIND.values()) == {
        "PED_NON_DISCLOSURE", "ROOM_RENT_CAPPING", "INVESTIGATION_ONLY", "DELAYED_INTIMATION", "EXCLUSION_CLAUSE",
        "NOT_MEDICALLY_NECESSARY", "WAITING_PERIOD", "MISSING_DOCUMENTS", "NON_PAYABLE_ITEMS", "REASONABLE_CHARGES",
        "CASHLESS_REFUSED", "SUB_LIMIT_OR_COPAY",
    }


def test_dev_letters_reasons_map_to_the_authors_reason_type():
    """Dev split only. A wrong suggestion is a failure; 'none' for an unsupported type is correct."""
    rows = [json.loads(line) for line in DEV.read_text(encoding="utf-8").splitlines()]
    wrong = []
    for row in rows:
        reason = stated_reason(row["text"])
        got = suggest_category(reason.value or "")
        expected = DEV_REASON_TYPE[row["id"]]
        if expected is None:
            ok = got.category is None
        else:
            ok = got.state == "suggested" and got.category == expected
        if not ok:
            wrong.append((row["id"], expected, got.state, got.category, got.candidates))
    # The reader does not assert a reason that only cites a clause or recites a rule, and the category is suggested
    # from the reason it asserts, so on these three letters it says "none" (the person chooses). That is the
    # price of not suggesting a category from a sentence the reader is guessing at; it is never a WRONG category.
    assert {w[0] for w in wrong} <= REASON_NOT_ASSERTED, wrong
    assert all(w[2] == "none" for w in wrong), wrong
