"""Is this treatment in the Maharashtra list? (plan item S4, ADR-073)"""

import logging

import pytest

from app.main import app
from tests.auth_test_client import AuthAwareTestClient

client = AuthAwareTestClient(app)
URL = "/api/v1/schemesetu/treatment-search"


def search(text):
    response = client.post(URL, json={"text": text})
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.parametrize("text", ["knee replacement", "घुटने का प्रत्यारोपण", "गुडघा बदलणे"])
def test_the_closest_entries_come_back_as_printed_with_their_page(text):
    body = search(text)
    assert 0 < len(body["entries"]) <= 8
    assert any("Knee Replacement" in f"{e['package']} {e['procedure']}" for e in body["entries"])
    assert all(e["number"] and e["page"] for e in body["entries"])


def test_the_answer_says_which_order_the_list_is_from():
    source = search("dialysis")["searched_list"]
    assert source["order_date"] == "2025-11-04" and source["count"] == 2399
    assert source["link"].startswith("https://gr.maharashtra.gov.in/")


def test_nothing_in_the_answer_reads_as_a_yes():
    text = client.post(URL, json={"text": "cataract"}).text.lower()
    for word in ("covered", "eligible", "approved", "qualif"):
        assert word not in text


def test_an_unknown_treatment_gives_no_entry_and_says_which_word_was_not_found():
    body = search("qwertyzz")
    assert body["entries"] == [] and body["not_found"] == ["qwertyzz"]


def test_what_was_typed_is_not_logged(caplog):
    with caplog.at_level(logging.DEBUG):
        search("Zebunissa Testwala dialysis")
    assert "zebunissa" not in caplog.text.lower()


@pytest.mark.parametrize("body", [{}, {"text": "x" * 201}, {"text": 5}, {"text": None}])
def test_a_body_that_is_not_a_short_text_is_refused(body):
    assert client.post(URL, json=body).status_code == 422


@pytest.mark.parametrize("text", ["", "   ", "???", "\u0000", "%27 OR 1=1", "🩺", "\u200d\u093c"])
def test_odd_text_is_answered_with_nothing_and_no_error(text):
    assert search(text)["entries"] == []
