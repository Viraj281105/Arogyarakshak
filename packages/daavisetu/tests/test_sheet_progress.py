"""P2: what the case already holds is only proposed. It reaches the sheet after a yes, never on its own."""

from daavisetu.readiness import CaseEvidence
from daavisetu.sheet_progress import HOSPITAL_FIELDS, propose, sheet_progress


def _evidence(**entities):
    return CaseEvidence(entities={k: [{"value": v, "source_file": "Document 1 (.pdf)"} for v in vs] for k, vs in entities.items()})


def _state(progress):
    return {f.field: f.state for f in progress.fields}


def test_each_proposal_says_where_it_came_from():
    evidence = _evidence(hospital=["Ruby Hall Clinic"], procedure=["Appendectomy"])
    evidence.case_total = 45030.0
    proposals = propose({"policy_number": "POL-1", "diagnosis": "Fever"}, evidence)
    assert [(p.value, p.source, p.document) for p in proposals["policy_number"]] == [("POL-1", "case_fact", None)]
    assert [(p.value, p.source, p.document) for p in proposals["hospital_name"]] == [("Ruby Hall Clinic", "document", "Document 1 (.pdf)")]
    assert [(p.value, p.source) for p in proposals["estimated_cost"]] == [("45030", "bill_total")]
    assert "patient_name" not in proposals


def test_two_different_values_are_both_shown_and_the_confirmed_one_is_first():
    proposals = propose({"hospital_name": "City Care"}, _evidence(hospital=["Ruby Hall Clinic", "ruby  hall clinic", "CITY CARE"]))
    assert [(p.value, p.source) for p in proposals["hospital_name"]] == [("City Care", "case_fact"), ("Ruby Hall Clinic", "document")]


def test_a_masked_or_empty_or_overlong_value_is_never_proposed():
    proposals = propose({"diagnosis": "[REDACTED] with fever", "policy_number": "  "}, _evidence(hospital=["", "x" * 5000]))
    assert proposals == {}


def test_a_long_bill_gives_only_a_few_treatments_to_choose_from():
    assert len(propose({}, _evidence(procedure=[f"Item {n}" for n in range(300)]))["treatment_plan"]) == 5


def test_a_bill_total_of_nothing_is_not_an_estimate():
    for total in (0.0, -5.0, float("nan"), float("inf")):
        evidence = CaseEvidence()
        evidence.case_total = total
        assert propose({}, evidence) == {}


def test_a_total_that_is_a_sum_of_decimals_is_shown_in_whole_paise():
    evidence = CaseEvidence(case_total=0.1 + 0.2)
    assert propose({}, evidence)["estimated_cost"][0].value == "0.3"


def test_progress_tells_filled_waiting_and_missing_apart():
    proposals = propose({}, _evidence(hospital=["Ruby Hall Clinic"]))
    progress = sheet_progress({"patient_name": "Asha Rao"}, proposals)
    assert _state(progress) == {
        "patient_name": "filled", "policy_number": "missing", "hospital_name": "waiting",
        "diagnosis": "missing", "treatment_plan": "missing", "estimated_cost": "missing",
    }
    assert (progress.filled, progress.waiting, progress.missing) == (1, 1, 4)
    assert not progress.ready
    assert progress.fields[2].value is None, "a waiting value is not the value of the field"


def test_the_hospital_fills_in_only_what_the_hospital_knows():
    progress = sheet_progress({}, {})
    assert {f.field for f in progress.fields if f.who_fills == "hospital"} == set(HOSPITAL_FIELDS)
    assert set(HOSPITAL_FIELDS) == {"diagnosis", "treatment_plan", "estimated_cost"}


def test_a_field_left_for_the_hospital_does_not_block_the_sheet():
    typed = {"patient_name": "Asha Rao", "policy_number": "P-1", "hospital_name": "City Care"}
    progress = sheet_progress(typed, {}, left_for_hospital=["diagnosis", "treatment_plan", "estimated_cost"])
    assert progress.ready
    assert _state(progress)["diagnosis"] == "left_for_hospital"


def test_the_persons_own_details_cannot_be_left_for_the_hospital():
    progress = sheet_progress({}, {}, left_for_hospital=["patient_name", "policy_number", "hospital_name"])
    assert {_state(progress)[f] for f in ("patient_name", "policy_number", "hospital_name")} == {"missing"}


def test_a_typed_value_wins_over_leaving_the_field_for_the_hospital():
    progress = sheet_progress({"diagnosis": "Fever"}, {}, left_for_hospital=["diagnosis"])
    assert _state(progress)["diagnosis"] == "filled"


def test_only_spaces_is_not_a_value():
    assert _state(sheet_progress({"patient_name": " \n "}, {}))["patient_name"] == "missing"
