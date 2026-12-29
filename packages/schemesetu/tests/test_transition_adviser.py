from schemesetu.agent import EligibilityRequest
from schemesetu.transition_adviser import advise_transition


CARD = {"maharashtra_ration_card": "yes"}


def test_no_transition_when_eligibility_unchanged():
    req = EligibilityRequest(income=100000.0, location_state="Maharashtra", medical_need="Surgery")
    advice = advise_transition(req, req)
    assert advice.transition_detected is False
    assert advice.checklist == []


def test_relocating_out_of_maharashtra_loses_mjpjay():
    previous = EligibilityRequest(income=100000.0, location_state="Maharashtra", medical_need="Surgery")
    current = EligibilityRequest(income=100000.0, location_state="Karnataka", medical_need="Surgery")

    advice = advise_transition(previous, current)
    assert advice.transition_detected is True
    # Without the ration card neither side is certain, but "no change" would be wrong (ADR-073).
    assert "moved out of Maharashtra" in advice.note
    assert "Lost eligibility: none" in advice.note
    assert any("ration card" in step.lower() for step in advice.checklist)


def test_relocating_into_maharashtra_gains_mjpjay():
    previous = EligibilityRequest(income=100000.0, location_state="Karnataka", medical_need="Surgery")
    current = EligibilityRequest(income=100000.0, location_state="Maharashtra", medical_need="Surgery")

    advice = advise_transition(previous, current)
    assert advice.transition_detected is True
    assert "moved into Maharashtra" in advice.note
    assert "Gained eligibility: none" in advice.note
    assert any("mjpjay" in step.lower() for step in advice.checklist)


def test_income_change_alone_is_not_a_transition():
    """Regression: a rise past the old unverified Rs 2.5L heuristic used to 'lose' PMJAY."""
    previous = EligibilityRequest(income=200000.0, location_state="Karnataka", medical_need="Surgery")
    current = EligibilityRequest(income=500000.0, location_state="Karnataka", medical_need="Surgery")

    advice = advise_transition(previous, current)
    assert advice.transition_detected is False
    assert advice.checklist == []


def _move(previous, current, **facts):
    return advise_transition(*(
        EligibilityRequest(income=1, location_state=state, medical_need="", **facts) for state in (previous, current)
    ))


def test_with_a_ration_card_a_move_out_is_no_longer_certain_but_not_lost():
    """The order does not say whether a family with a card is covered in another state."""
    advice = _move("Maharashtra", "Karnataka", **CARD)
    assert "No longer certain: MJPJAY" in advice.note and "Lost eligibility: none" in advice.note
    assert "MJPJAY" in advice.from_schemes and "MJPJAY (Mahatma Jyotirao Phule Jan Arogya Yojana) (not certain)" in advice.to_schemes


def test_with_a_ration_card_a_move_in_is_a_gain():
    assert "Gained eligibility: MJPJAY" in _move("Karnataka", "Maharashtra", **CARD).note


def test_a_move_between_two_other_states_is_not_a_change():
    assert _move("Karnataka", "Goa").transition_detected is False


def test_a_place_that_is_not_clearly_a_state_is_not_called_a_move():
    advice = _move("Maharashtra", "Baramati side")
    assert "moved" not in advice.note.lower()


def test_a_member_of_70_who_moves_to_the_state_without_pmjay_is_told():
    advice = _move("Goa", "West Bengal", has_member_aged_70_or_above=True)
    assert "No longer certain: PMJAY" in advice.note and advice.checklist
