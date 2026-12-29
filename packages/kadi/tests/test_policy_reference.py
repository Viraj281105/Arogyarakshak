"""The clause reference of a letter, taken apart as the insurer wrote it (ADR-066)."""

import pytest

from kadi.policy_document.reference import parse_reference


@pytest.mark.parametrize("written, number, subs, title, code, part", [
    ("Clause 7.1 (Disclosure of Information)", "7.1", (), "Disclosure of Information", None, None),
    ("Exclusion 4.3", "4.3", (), None, None, None),
    ("Section 3.1(b)", "3.1", ("b",), None, None, None),
    ("Cl. 3.2 (b)(ii)", "3.2", ("b", "ii"), None, None, None),
    ("Clause 4.1.b", "4.1", ("b",), None, None, None),
    ("Clause No. 12", "12", (), None, None, None),
    ("Excl01", None, (), None, "1", None),
    ("Code - Excl 02", None, (), None, "2", None),
    ("Exclusion Code Excl-18", None, (), None, "18", None),
    ("कलम ४ (१२)", "4", ("12",), None, None, None),
    ("शर्त क्रमांक 6.3", "6.3", (), None, None, None),
    ("अपवर्जन खंड ७.४ (दंत उपचार)", "7.4", (), "दंत उपचार", None, None),
    ("Section C, Clause 2", "2", (), None, None, "c"),
    ("Section III: Clause 4.2", "4.2", (), None, None, "3"),
    ("Section II(4)", None, ("4",), None, None, "2"),
    ("Section C", None, (), None, None, "c"),
    ("Clause D.2.1", "d.2.1", (), None, None, None),
    ("7.1", "7.1", (), None, None, None),
    ("Disclosure of Information", None, (), "Disclosure of Information", None, None),
])
def test_forms_of_a_reference(written, number, subs, title, code, part):
    ref = parse_reference(written)
    assert ref is not None
    assert (ref.number, ref.subs, ref.title, ref.code, ref.part) == (number, subs, title, code, part)


@pytest.mark.parametrize("written", ["", "   ", "clause", "()", "the policy", "?", "Clause No.", "खंड"])
def test_a_reference_that_names_nothing_is_not_understood(written):
    assert parse_reference(written) is None


def test_words_after_the_clause_are_not_read_as_its_title():
    ref = parse_reference('Clause 7.1 (Disclosure of Information). In my policy, page 4: "7.1 Disclosure of Information"')
    assert (ref.number, ref.title) == ("7.1", "Disclosure of Information")


def test_the_first_of_two_numbers_is_not_picked():
    assert parse_reference("Clause 4.2 and Clause 7.1") is None


@pytest.mark.parametrize("written", ["Clause 7.1 (see page 12)", "Clause 7.1 (page 12)", "Clause 7.1 - your claim is rejected", "Clause 7.1, page 12"])
def test_other_words_are_not_a_title(written):
    ref = parse_reference(written)
    assert (ref.number, ref.title) == ("7.1", None)


@pytest.mark.parametrize("written", ["Clause 7.1 to 7.3", "Clause 7.1 and 7.2", "Clause 7.1, 7.2", "Clause 7.1 & 7.2", "Clauses 7.1 and 7.2", "खंड ७.१ और ७.२", "Excl01 and Excl02"])
def test_two_clauses_are_checked_one_at_a_time(written):
    assert parse_reference(written) is None


def test_a_title_after_a_dash():
    assert parse_reference("Clause 7.1 - Disclosure of Information").title == "Disclosure of Information"
