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


# A sentence that only recites the claim ("you claimed Rs. ... for treatment at ...") can match the reason words through
# a hospital's or a plan's name; it states what was claimed, not why the claim was refused. Lines are invented.
def test_a_claim_recital_with_a_matching_hospital_name_is_not_the_reason():
    text = (
        "You have claimed Rs. 1,20,000 for treatment taken at Example Aesthetic Care Hospital between 3 and 5 November 2026.\n"
        "Such procedures are not covered under the policy.\n"
    )
    fact = stated_reason(text)
    assert fact.state is FactState.FOUND
    assert fact.value == "Such procedures are not covered under the policy."


def test_a_claim_recital_in_marathi_is_not_the_reason():
    text = (
        "आपण नमुना सौंदर्य रुग्णालयात घेतलेल्या उपचारासाठी रु. १,८५,०००/- चा दावा केला आहे.\n"
        "अशा शस्त्रक्रिया पॉलिसीच्या अपवर्जन यादीत समाविष्ट आहेत.\n"
    )
    assert stated_reason(text).value.startswith("अशा शस्त्रक्रिया")


def test_a_refusal_that_states_the_amount_is_still_the_reason():
    text = "Your claim of Rs. 90,000 is not payable because the condition was pre-existing and not disclosed."
    assert stated_reason(text).state is FactState.FOUND


def test_a_claim_recital_alone_is_not_asserted_as_the_reason():
    text = "You have claimed Rs. 1,20,000 for treatment taken at Example Aesthetic Care Hospital."
    assert stated_reason(text).state is not FactState.FOUND


# The way to appeal is not the reason. "within 15 days" in a grievance line is the appeal deadline, not a late-notice
# rule. Lines are invented, written from the shape of the failures; no held-out letter was copied.
def test_an_appeal_route_sentence_is_not_the_reason():
    text = (
        "If you disagree with this decision, you may represent your case to the Grievance Officer within 15 days.\n"
        "The claim is not payable as the waiting period of 24 months has not been completed.\n"
    )
    assert stated_reason(text).value.startswith("The claim is not payable")


def test_a_please_write_to_line_with_a_deadline_is_not_the_reason():
    text = (
        "Please write to the Grievance Cell within 30 days if you have a valid reason for the delay.\n"
        "The treatment is excluded under the policy as it is cosmetic in nature.\n"
    )
    assert "excluded" in stated_reason(text).value


def test_marathi_and_hindi_appeal_lines_are_not_the_reason():
    mr = "विलंबाचे सबळ कारण असल्यास १५ दिवसांत लेखी कळवावे.\nप्रतीक्षा कालावधी पूर्ण न झाल्यामुळे दावा नाकारला आहे.\n"
    hi = "यदि विलंब का कोई ठोस कारण हो तो आप 15 दिनों में लिखित रूप से बता सकते हैं।\nप्रतीक्षा अवधि पूरी न होने के कारण दावा अस्वीकृत किया गया है।\n"
    assert stated_reason(mr).value.startswith("प्रतीक्षा कालावधी")
    assert stated_reason(hi).value.startswith("प्रतीक्षा अवधि")


def test_a_late_notice_reason_that_names_its_deadline_is_still_the_reason():
    text = "The claim is rejected because you informed us 21 days after discharge, and not within 48 hours as the policy requires."
    assert stated_reason(text).state is FactState.FOUND


# A letter that says a matter "is not treated as the ground" is telling the reader it is not the reason.
def test_a_ground_the_letter_disclaims_is_not_the_reason():
    text = (
        "Intimation of the admission reached us nine days after the admission.\n"
        "The delay in intimation is not treated as the ground for this decision.\n"
        "The claim is not payable as the surgery falls within the waiting period.\n"
    )
    assert "waiting period" in stated_reason(text).value


def test_a_disclaimed_ground_alone_gives_no_reason():
    text = "The delay in intimation is not treated as the ground for this decision.\n"
    assert stated_reason(text).state is not FactState.FOUND
