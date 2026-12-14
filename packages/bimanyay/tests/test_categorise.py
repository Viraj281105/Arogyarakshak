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
    }
    for category, texts in cases.items():
        for text in texts:
            got = suggest_category(text)
            assert got.state == "suggested" and got.category == category, (category, text, got)


def test_two_possible_categories_are_unclear_not_a_guess():
    got = suggest_category("The room rent cap applies, and the policy excludes cosmetic treatment.")
    assert got.state == "unclear" and got.category is None
    assert set(got.candidates) == {"ROOM_RENT_CAPPING", "EXCLUSION_CLAUSE"}


def test_no_reason_wording_gives_no_suggestion():
    for text in ("", "   ", "We write about your claim."):
        got = suggest_category(text)
        assert got.state == "none" and got.category is None and got.candidates == []


def test_not_medically_necessary_is_now_a_category_and_deducted_items_are_still_only_named():
    got = suggest_category("The stay was not medically necessary.")
    assert got.state == "suggested" and got.category == "NOT_MEDICALLY_NECESSARY"
    got = suggest_category("Non-payable items were deducted from the bill.")
    assert got.state == "none" and got.category is None and got.unsupported_kind == "non_payable_items"


def test_only_categories_the_api_accepts_are_ever_suggested():
    assert set(CATEGORY_FOR_KIND.values()) == {
        "PED_NON_DISCLOSURE", "ROOM_RENT_CAPPING", "INVESTIGATION_ONLY", "DELAYED_INTIMATION", "EXCLUSION_CLAUSE",
        "NOT_MEDICALLY_NECESSARY",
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
