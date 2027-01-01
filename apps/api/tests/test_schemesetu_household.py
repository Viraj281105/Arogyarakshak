"""The household check, and the two new optional answers on the older routes (plan items S3 and S7, ADR-068)."""

import logging

import pytest

from app.main import app
from tests.auth_test_client import AuthAwareTestClient

client = AuthAwareTestClient(app)
URL = "/api/v1/schemesetu/household-check"
OLD = {"income": 900000, "location_state": "Maharashtra", "medical_need": "Knee replacement"}


def test_with_no_answers_every_result_names_a_step_and_the_first_question_is_open():
    body = client.post(URL, json={}).json()
    assert [s["outcome"] for s in body["schemes"]] == ["ONE_STEP"] * 3
    assert all(s["step"] for s in body["schemes"])
    assert body["open_questions"][0] == "location_state"


def test_a_full_set_of_answers_gives_results_a_list_and_a_path_when_refused():
    response = client.post(URL, json={
        "location_state": "Maharashtra", "has_maharashtra_ration_card": True, "has_member_aged_70_or_above": True,
        "is_asha_or_anganwadi_family": False, "on_pmjay_list": False, "has_antyodaya_ration_card": False,
    })
    assert response.status_code == 200
    body = response.json()
    assert {s["key"]: s["outcome"] for s in body["schemes"]} == {
        "PMJAY_FAMILY": "DOES_NOT_QUALIFY", "PMJAY_AGED_70": "QUALIFIES", "MJPJAY_FAMILY": "QUALIFIES",
    }
    assert body["open_questions"] == []
    assert [i["key"] for i in body["carry"]] == [
        "RATION_CARD", "PHOTO_ID", "GOVERNMENT_EMPLOYEE_DECLARATION", "AADHAAR_AGED_70", "PMJAY_CARD_AGED_70",
    ]
    assert [r["scheme"] for r in body["if_refused"]["rules_to_show"]] == ["PMJAY_AGED_70", "MJPJAY_FAMILY"]


def test_a_name_or_a_number_sent_by_mistake_is_neither_returned_nor_logged(caplog):
    with caplog.at_level(logging.DEBUG):
        response = client.post(URL, json={"location_state": "Goa", "name": "Zebunissa Testwala", "aadhaar": "999911112222"})
    assert response.status_code == 200
    for text in ("Zebunissa", "999911112222"):
        assert text not in response.text and text not in caplog.text


def test_an_answer_that_is_not_yes_no_or_unknown_is_refused():
    assert client.post(URL, json={"on_pmjay_list": "perhaps"}).status_code == 422
    assert client.post(URL, json={"location_state": "x" * 65}).status_code == 422


def verdicts(**extra):
    body = client.post("/api/v1/schemesetu/eligibility", json={**OLD, **extra}).json()
    return {r["scheme_name"].split(" ")[0]: r["estimated_eligibility"] for r in body}


def test_a_client_that_does_not_ask_about_the_card_gets_the_same_open_answer_as_the_household_check():
    """Until ADR-073 this route said "eligible" where the household check said "one step"."""
    assert verdicts() == {"PMJAY": "ambiguous", "MJPJAY": "ambiguous"}
    household = client.post(URL, json={"location_state": "Maharashtra"}).json()["schemes"]
    assert {s["key"]: s["outcome"] for s in household}["MJPJAY_FAMILY"] == "ONE_STEP"


def test_the_older_route_uses_the_special_group_answer():
    assert verdicts(location_state="Goa", maharashtra_ration_card="no", maharashtra_special_group="yes")["MJPJAY"] == "eligible"
    assert verdicts(location_state="Goa", maharashtra_ration_card="no", maharashtra_special_group="no")["MJPJAY"] == "ineligible"


@pytest.mark.parametrize("card,expected", [("yes", "eligible"), ("no", "ambiguous"), ("not_sure", "ambiguous")])
def test_the_older_route_uses_the_ration_card_answer(card, expected):
    assert verdicts(maharashtra_ration_card=card)["MJPJAY"] == expected


def test_both_routes_use_the_antyodaya_answer():
    """The Maharashtra order counts these families as PM-JAY families (ADR-082)."""
    body = client.post(URL, json={"location_state": "Maharashtra", "has_maharashtra_ration_card": True, "has_antyodaya_ration_card": True}).json()
    assert body["schemes"][0]["because"] == "ANTYODAYA_FAMILY"
    assert verdicts(maharashtra_ration_card="yes", antyodaya_ration_card="yes")["PMJAY"] == "eligible"


def test_the_older_routes_use_the_list_answer():
    assert verdicts(on_pmjay_list="yes")["PMJAY"] == "eligible"
    trace = client.post("/api/v1/schemesetu/eligibility/reasoning", json={**OLD, "on_pmjay_list": "yes"}).json()
    assert trace["scheme_results"][0]["estimated_eligibility"] == "eligible"


def test_an_official_page_found_changed_is_marked_in_every_route_that_names_it(monkeypatch):
    """Plan item S8 (ADR-085). The answer itself stays the same; the person is told to ask."""
    from schemesetu import source_pages
    from schemesetu.thresholds import MJPJAY_ORDER_2025 as order

    page = source_pages.PAGES[order.url].model_copy(update={"compared": source_pages.Comparison(on=order.retrieved_on, of=order.retrieved_on, result="CHANGED")})
    monkeypatch.setitem(source_pages.PAGES, order.url, page)
    answers = {"location_state": "Maharashtra", "has_maharashtra_ration_card": True}
    schemes = client.post("/api/v1/schemesetu/household-check", json=answers).json()["schemes"]
    state_scheme = next(s for s in schemes if s["key"] == "MJPJAY_FAMILY")
    marked = {s["url"]: s["page_warning"] for s in state_scheme["sources"]}
    assert marked[order.url] == "CHANGED" and state_scheme["outcome"] == "QUALIFIES"
    assert all(set(s["in_our_words"]) == {"en", "hi", "mr"} for s in state_scheme["sources"])

    found = client.post("/api/v1/schemesetu/treatment-search", json={"text": "knee"}).json()
    assert found["searched_list"]["page_warning"] == "CHANGED"
    older = client.post("/api/v1/schemesetu/eligibility", json={"income": 1, "location_state": "Maharashtra", "medical_need": "x"}).json()
    assert "CHANGED" in {s["page_warning"] for result in older for s in result["sources"]}
