"""Whatever the document and the reference, every returned word is in the document (plan item I5, ADR-066)."""

from collections import Counter

import pytest
from hypothesis import HealthCheck, given, settings, strategies as st
from pydantic import ValidationError

from kadi.policy_document import PolicyClause, PolicyClauseResult, PolicyPage, find_clause
from kadi.policy_document import finder
from policy_samples import sample

SETTINGS = settings(max_examples=400, deadline=None, suppress_health_check=[HealthCheck.too_slow])
numbers = st.sampled_from(["1.", "2.", "3", "4.1", "4.2", "4.3", "7.1", "७.१", "Clause 7.1", "Section C", "SECTION D:", "(a)", "(b)", "(i)", "1)", "2)", "खंड ४"])
words = st.sampled_from(["Disclosure of", "Information", "Dental treatment", "and", "subject to clause", "Code-Excl01", "दंत उपचार", "2.5 lakh",
                         "........ 12", "Page 3 of 9", "  ", "We pay.", "  Right side of the page", "Contents", "", "\t", "\u00a0", "(", ")"])
line = st.tuples(st.one_of(st.just(""), numbers), st.lists(words, max_size=5)).map(lambda t: " ".join([t[0], *t[1]]))
titles = st.sampled_from(["Disclosure of Information", "Disclosure of", "Dental treatment", "Dental treatment (Code-Excl01)", "First weeks: Code-Excl03", "दंत उपचार"])
heading = st.tuples(numbers, titles).map(" ".join)
page = st.one_of(st.lists(st.one_of(heading, line), min_size=1, max_size=25).map("\n".join), st.text(max_size=300))
references = st.one_of(
    st.sampled_from(["Clause 7.1 (Disclosure of Information)", "Exclusion 4.3", "Excl01", "Section C", "Section C, Clause 2", "4.1(b)", "Clause 1(a)(i)",
                     "कलम ४ (१)", "Clause 4.2 (Dental treatment)", "Dental treatment", "Clause 2"]),
    st.text(max_size=60))


def squashed(text):
    return " ".join(text.split())


ANSWERS: Counter = Counter()


def check(pages, result):
    ANSWERS[result.status] += 1
    for clause in result.clauses:
        assert clause.passages
        for passage in clause.passages:
            source = next(p.text for p in pages if p.number == passage.page)
            assert passage.text.strip() and squashed(passage.text) in squashed(source)
        assert any(squashed(clause.heading) in squashed(p.text) for p in pages)
        if clause.under is not None:
            assert any(squashed(clause.under) in squashed(p.text) for p in pages)
    counts = {"found": 1, "not_found": 0}
    assert len(result.clauses) == counts.get(result.status, len(result.clauses))


@SETTINGS
@given(st.lists(page, max_size=5), references)
def test_every_returned_text_is_an_exact_quote(texts, reference):
    pages = [PolicyPage(number=n, text=t) for n, t in enumerate(texts, start=1)]
    check(pages, find_clause(pages, reference))


@SETTINGS
@given(st.data(), references)
def test_the_sample_policies_with_lines_taken_out(data, reference):
    pages = []
    for p in sample(data.draw(st.sampled_from(["asha_health", "nadi_care"]))):
        lines = p.text.split("\n")
        gone = data.draw(st.sets(st.integers(0, len(lines) - 1), max_size=6))
        pages.append(PolicyPage(number=p.number, text="\n".join(x for i, x in enumerate(lines) if i not in gone)))
    check(pages, find_clause(pages, reference))


def test_the_property_is_tried_on_clauses_and_not_only_on_misses():
    ANSWERS.clear()
    test_every_returned_text_is_an_exact_quote()
    assert sum(ANSWERS.values()) - ANSWERS["not_found"] >= 40 and ANSWERS["found"] >= 5, dict(ANSWERS)


def test_a_text_that_is_not_in_the_document_is_never_returned(monkeypatch):
    """The last check stands on its own: a fault in the finder gives "not found", not invented words."""
    real = finder._clause

    def faulty(*args, **kwargs):
        clause = real(*args, **kwargs)
        clause.passages[0].text = "The insurer may refuse any claim."
        return clause

    monkeypatch.setattr(finder, "_clause", faulty)
    result = find_clause(sample("asha_health"), "Clause 4.3")
    assert result.status == "not_found" and result.clauses == []


def test_a_result_cannot_contradict_itself():
    clause = find_clause(sample("asha_health"), "Clause 4.3").clauses[0]
    for status, clauses in [("found", []), ("found", [clause, clause]), ("not_found", [clause]), ("several", [clause]), ("mismatch", [])]:
        with pytest.raises(ValidationError):
            PolicyClauseResult(status=status, clauses=clauses)
    with pytest.raises(ValidationError):
        PolicyClause(number="1", heading="1", passages=[], matched_by=["number"])
