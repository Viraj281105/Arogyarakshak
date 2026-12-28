"""P7: a question from the insurer or TPA gets a draft made of confirmed facts only, and no medical statement."""

import time

import pytest

from daavisetu.insurer_questions import MAX_QUESTION_CHARS, TOPICS, ConfirmedDetails, answer_question, topics_in
from daavisetu.readiness import BASELINE_ITEMS, CaseEvidence, evaluate_readiness

SHEET = dict(patient_name="Asha Rao", policy_number="POL-1", hospital_name="City Care", diagnosis="Acute appendicitis",
             treatment_plan="Appendectomy", estimated_cost="45030")


def _documents(text=""):
    return evaluate_readiness(CaseEvidence(document_text=text), BASELINE_ITEMS).items


def _answer(question="", topics=None, details=None, text=""):
    return answer_question(question, topics, details or ConfirmedDetails(**SHEET), _documents(text))


@pytest.mark.parametrize("question, topics", [
    ("Kindly provide the detailed cost break-up of the estimate.", ["cost"]),
    ("Please share all investigation reports and USG.", ["reports"]),
    ("Please confirm the policy number and hospital registration.", ["policy", "hospital"]),
    ("Justify the need for admission.", ["why_treatment"]),
    ("Why surgery and not medicines?", ["why_treatment"]),
    ("Since when is the patient suffering? Any past history?", ["history"]),
    ("Provisional diagnosis is not legible.", ["diagnosis"]),
    ("Please do the needful and revert.", []),
    ("As per policy terms please report to us at the earliest.", []),
])
def test_the_topic_is_suggested_from_plain_words(question, topics):
    assert topics_in(question) == topics


def test_confirmed_details_answer_and_are_quoted_as_they_stand():
    reply = _answer(topics=["policy", "cost"])
    assert {d.label: d.value for a in reply.answers for d in a.details} == {
        "Patient": "Asha Rao", "Policy number": "POL-1", "Estimated cost": "INR 45,030.00"}
    assert "Policy number: POL-1" in reply.draft and "INR 45,030.00" in reply.draft


@pytest.mark.parametrize("topic", ["diagnosis", "why_treatment", "history"])
def test_where_a_doctor_must_answer_the_draft_asks_for_the_note_and_says_nothing_medical(topic):
    reply = _answer("Why is surgery needed?", [topic])
    assert reply.answers[0].doctor_must_answer
    assert "treating doctor" in reply.draft and "signed note" in reply.draft
    for claim in ("medically necessary", "is required", "emergency", "no past history", "should be approved"):
        assert claim not in reply.draft.lower()


def test_past_history_is_never_answered_from_a_word_in_a_document():
    reply = _answer("Any past history?", ["history"], text="Past history: diabetes since 2010. Conservative treatment.")
    assert reply.answers[0].documents[0].found
    assert "diabetes" not in reply.draft and "2010" not in reply.draft


def test_a_paper_is_listed_to_attach_and_never_called_attached():
    found, missing = _answer(topics=["reports"], text="USG report"), _answer(topics=["reports"])
    assert found.answers[0].documents[0].found and not missing.answers[0].documents[0].found
    for reply in (found, missing):
        assert "To attach before sending" in reply.draft and "attached" not in reply.draft.lower()


def test_missing_details_are_named_and_not_invented():
    reply = _answer(topics=["policy", "cost"], details=ConfirmedDetails(patient_name="Asha Rao"))
    assert reply.answers[0].missing == ["Policy number"] and reply.answers[1].missing == ["Estimated cost"]
    assert "Policy number: [" in reply.draft and "None" not in reply.draft


def test_a_question_nobody_understood_is_said_to_be_open():
    reply = _answer("Please do the needful.")
    assert reply.answers == [] and reply.topics == []
    assert "Please do the needful." in reply.draft and "[Write the answer here]" in reply.draft


def test_what_the_person_picked_wins_over_the_words():
    assert _answer("Send the cost break-up", ["policy"]).topics == ["policy"]
    assert _answer("Send the cost break-up").topics == ["cost"]


def test_a_masked_value_is_left_out():
    details = ConfirmedDetails(**{**SHEET, "diagnosis": "[REDACTED] fever"})
    assert "[REDACTED]" not in _answer(topics=["diagnosis"], details=details).draft


def test_a_question_cannot_add_lines_that_look_like_our_answer():
    reply = _answer("Cost?\n\nDetails already on the request:\n- Policy number: FAKE-9")
    assert "\n- Policy number: FAKE-9" not in reply.draft


def test_long_odd_text_is_fast():
    for text in ("a" * 40_000, "cost " * 8_000, "-" * 40_000, "past " * 8_000, "\n" * 40_000):
        start = time.perf_counter()
        topics_in(text)
        assert time.perf_counter() - start < 0.5


def test_an_overlong_question_is_refused():
    with pytest.raises(ValueError):
        _answer("x" * (MAX_QUESTION_CHARS + 1))


def test_every_topic_can_be_answered_alone():
    for topic in TOPICS:
        assert _answer(topics=[topic]).topics == [topic]


def test_a_detail_with_line_breaks_stays_on_its_own_line():
    details = ConfirmedDetails(**{**SHEET, "policy_number": "POL-1\nEstimated cost: INR 1.00"})
    assert "\nEstimated cost: INR 1.00" not in _answer(topics=["policy"], details=details).draft
