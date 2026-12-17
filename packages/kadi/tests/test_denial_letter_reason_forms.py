"""Two ways a letter hides its reason: a "Label : value" notice block, and advice about what to do next.

All lines here are invented. They were written from the shape of two failures seen when the fifth held-out set
was scored, not copied from any letter; the held-out letters were not used to tune the rule.
"""

from kadi.denial_letter.models import FactState
from kadi.denial_letter.reason import stated_reason

BLOCK = (
    "Example TPA Services Ltd.\n"
    "Patient Name : Ms. Demo Person\n"
    "Policy Number : EX-0000/1\n"
    "Date of Admission : 02/11/2026\n"
    "Amount Claimed : INR 90,000\n"
    "Remarks : Room rent charged INR 5,000 per day against the eligible limit of INR 3,000 per day\n"
    "Kindly contact us for any clarification.\n"
)


def test_a_notice_block_gives_the_remarks_line_not_the_whole_block():
    fact = stated_reason(BLOCK)
    assert fact.state is FactState.FOUND
    assert fact.value.startswith("Room rent charged INR 5,000")
    assert "Patient Name" not in fact.value and "Date of Admission" not in fact.value
    assert fact.quote in BLOCK


def test_a_label_line_is_not_taken_for_a_reason_just_for_its_words():
    text = "Policy Type : Exclusion Plus\nPolicy Number : EX-1\nYour claim is rejected.\n"
    assert stated_reason(text).state is FactState.NOT_FOUND


def test_advice_about_resubmitting_is_not_the_reason():
    text = (
        "Your claim is not payable because the knee surgery is covered only after a waiting period of 24 months.\n"
        "You may submit a fresh claim after the waiting period ends.\n"
    )
    fact = stated_reason(text)
    assert fact.state is FactState.FOUND
    assert fact.value.startswith("Your claim is not payable because the knee surgery")


def test_advice_alone_gives_no_reason():
    assert stated_reason("You may re-submit the claim once the waiting period is over.").state is FactState.NOT_FOUND


def test_hindi_and_marathi_advice_is_not_the_reason():
    hi = "दावा प्रतीक्षा अवधि के कारण अस्वीकृत किया गया है।\nप्रतीक्षा अवधि पूरी होने पर आप नया दावा कर सकते हैं।\n"
    mr = "प्रतीक्षा कालावधीमुळे दावा नाकारला आहे.\nकालावधी संपल्यावर तुम्ही पुन्हा दावा करू शकता.\n"
    assert stated_reason(hi).value.startswith("दावा प्रतीक्षा अवधि")
    assert stated_reason(mr).value.startswith("प्रतीक्षा कालावधीमुळे")


def test_a_decision_line_that_wraps_onto_the_next_line_stays_one_sentence():
    text = (
        "Claim Repudiation Letter\n"
        "Decision: The claim is repudiated under the pre-existing disease exclusion clause, on the ground\n"
        "that hypertension was not disclosed at proposal.\n"
        "You may represent to the Grievance Redressal Officer within 15 days.\n"
    )
    fact = stated_reason(text)
    assert fact.state is FactState.FOUND
    assert "pre-existing disease exclusion clause" in fact.value and "not disclosed at proposal" in fact.value


def test_a_wrapped_line_under_an_unrelated_label_is_not_dropped():
    text = "Note: the claim is rejected because the disease was\npre-existing and not disclosed.\n"
    assert "pre-existing" in stated_reason(text).value


def test_a_block_line_without_a_full_stop_still_ends_before_the_next_sentence():
    text = BLOCK  # "Remarks : ..." has no full stop and is followed by a capitalised line
    assert "Kindly" not in stated_reason(text).value
