"""An official page that changed, went away, or was not looked at for long is marked wherever it is named (plan item S8, ADR-085)."""

from datetime import date, timedelta

import pytest

from schemesetu import source_pages, treatments
from schemesetu.agent import EligibilityRequest, check_eligibility
from schemesetu.citations import CitedSpan, verify_citation
from schemesetu.household import HouseholdAnswers, check_household
from schemesetu.source_words import IN_OUR_WORDS, with_words
from schemesetu.thresholds import MJPJAY_ORDER_2023, MJPJAY_ORDER_2025, MJPJAY_PAPERS, PMJAY_ANTYODAYA

READ = date.fromisoformat(MJPJAY_ORDER_2023.retrieved_on)
SOON = READ + timedelta(days=3)
FAMILY = HouseholdAnswers(
    location_state="Maharashtra", has_maharashtra_ration_card=True, has_antyodaya_ration_card=False, has_member_aged_70_or_above=True
)


@pytest.fixture
def record(monkeypatch):
    def put(url, **entry):
        pages = {**source_pages.PAGES, url: source_pages.Page.model_validate({"saved_as": "x.pdf", "kind": "pdf", **entry})}
        monkeypatch.setattr(source_pages, "PAGES", pages)
    return put


def compared(result, on, of=READ):
    return {"fingerprint": {"of": of, "sha256": "0" * 64}, "compared": {"on": on, "of": of, "result": result}}


def test_a_page_within_its_time_has_no_warning(record):
    record(MJPJAY_ORDER_2023.url)
    now = source_pages.as_of(MJPJAY_ORDER_2023, READ + source_pages.HOLDS - timedelta(days=1))
    assert (now.page_warning, now.last_looked_on) == (None, READ.isoformat())


def test_after_that_time_the_person_is_told(record):
    record(MJPJAY_ORDER_2023.url)
    now = source_pages.as_of(MJPJAY_ORDER_2023, READ + source_pages.HOLDS)
    assert (now.page_warning, now.last_looked_on) == ("LONG_AGO", READ.isoformat())


def test_a_comparison_that_found_the_same_page_starts_the_time_again(record):
    later = READ + timedelta(days=170)
    record(MJPJAY_ORDER_2023.url, **compared("SAME", later))
    now = source_pages.as_of(MJPJAY_ORDER_2023, READ + timedelta(days=200))
    assert (now.page_warning, now.last_looked_on) == (None, later.isoformat())
    assert source_pages.look_again_on(MJPJAY_ORDER_2023) == later + source_pages.HOLDS


@pytest.mark.parametrize("result", ["CHANGED", "GONE"])
def test_a_changed_page_is_marked_at_once_and_is_due_at_once(record, result):
    record(MJPJAY_ORDER_2023.url, **compared(result, SOON))
    now = source_pages.as_of(MJPJAY_ORDER_2023, SOON)
    assert (now.page_warning, now.last_looked_on) == (result, SOON.isoformat())
    assert source_pages.look_again_on(MJPJAY_ORDER_2023) == SOON


def test_a_comparison_with_an_older_reading_says_nothing_about_the_new_one(record):
    """The page was read again later: the old result must neither warn nor reassure."""
    for result in ("CHANGED", "SAME"):
        record(MJPJAY_ORDER_2023.url, **compared(result, SOON, of=READ - timedelta(days=90)))
        now = source_pages.as_of(MJPJAY_ORDER_2023, SOON)
        assert (now.page_warning, now.last_looked_on) == (None, READ.isoformat())


def test_every_mention_of_the_page_in_an_answer_is_marked(record):
    record(MJPJAY_ORDER_2023.url, **compared("CHANGED", SOON))
    check = check_household(FAMILY, today=SOON)
    named = [c for s in check.schemes for c in s.sources] + [i.source for i in check.carry]
    named += [r.source for r in check.if_refused.rules_to_show] + [p.link for p in check.if_refused.where_to_go if p.link]
    marked = {(c.url, c.pages) for c in named if c.page_warning == "CHANGED"}
    assert {(c.url, c.pages) for c in named if c.url == MJPJAY_ORDER_2023.url} == marked and (MJPJAY_PAPERS.url, "3") in marked
    assert all(c.page_warning is None for c in named if c.url != MJPJAY_ORDER_2023.url)
    assert MJPJAY_ORDER_2023.page_warning is None  # the record itself stays as it is


def test_a_changed_page_does_not_change_the_answer(record):
    before = check_household(FAMILY, today=SOON)
    record(MJPJAY_ORDER_2023.url, **compared("CHANGED", SOON))
    after = check_household(FAMILY, today=SOON)
    assert [(s.key, s.outcome, s.because) for s in before.schemes] == [(s.key, s.outcome, s.because) for s in after.schemes]


def test_the_step_that_decides_marks_its_page(record):
    record("https://beneficiary.nha.gov.in", kind="address", **compared("GONE", SOON))
    family = check_household(HouseholdAnswers(location_state="Kerala"), today=SOON).schemes[0]
    assert family.step_link.page_warning == "GONE"


def test_the_older_form_and_the_treatment_search_mark_it_too(record):
    record(MJPJAY_ORDER_2025.url, **compared("CHANGED", SOON))
    request = EligibilityRequest(income=1, location_state="Maharashtra", category="General", medical_need="x")
    warnings = {c.url: c.page_warning for r in check_eligibility(request, today=SOON) for c in r.sources}
    assert warnings[MJPJAY_ORDER_2025.url] == "CHANGED" and warnings[MJPJAY_ORDER_2023.url] is None
    found = treatments.search_treatments("knee", today=SOON)
    assert (found.searched_list.page_warning, found.searched_list.last_looked_on) == ("CHANGED", SOON.isoformat())


def test_the_record_lists_every_cited_page_and_no_other():
    assert set(source_pages.PAGES) == {c.url for c in source_pages.CITED}
    for page in source_pages.PAGES.values():
        assert page.compared is None or page.compared.result != "SAME" or page.fingerprint, "nothing to be the same as"


def test_one_page_has_one_day_of_reading():
    days = {}
    for citation in source_pages.CITED:
        assert days.setdefault(citation.url, citation.retrieved_on) == citation.retrieved_on


def test_each_source_of_an_answer_says_in_three_languages_what_it_states():
    for state, card, antyodaya in (("Maharashtra", True, True), ("Maharashtra", True, None), ("Kerala", False, None)):
        answers = HouseholdAnswers(location_state=state, has_maharashtra_ration_card=card, has_antyodaya_ration_card=antyodaya, has_member_aged_70_or_above=True)
        for scheme in check_household(answers).schemes:
            for source in scheme.sources:
                assert source.in_our_words and set(source.in_our_words) == {"en", "hi", "mr"}, source.document
    assert all(i.source.in_our_words is None for i in check_household(FAMILY).carry)  # sent once, not with every mention


def test_our_words_have_no_figure_that_the_record_of_the_source_lacks():
    assert set(IN_OUR_WORDS) <= {c.supports for c in source_pages.CITED}
    for statement, words in IN_OUR_WORDS.items():
        span = CitedSpan(source="x", page=1, quote=statement)
        for lang, text in words.items():
            verdict = verify_citation(text, span)
            assert verdict.status == ("supported" if any(ch.isdigit() for ch in text) else "scheme_only"), (text, verdict.reasons)


def test_two_statements_on_one_page_keep_their_own_words():
    assert (PMJAY_ANTYODAYA.url, PMJAY_ANTYODAYA.pages) == (MJPJAY_PAPERS.url, MJPJAY_PAPERS.pages)
    assert "Antyodaya" in with_words(PMJAY_ANTYODAYA).in_our_words["en"] and with_words(MJPJAY_PAPERS).in_our_words is None
