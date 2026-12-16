"""Common ways Indian letters write the letter's date and a clause reference. All lines here are invented."""

import pytest

from kadi.denial_letter import read_letter

HEAD = "Example Insurance Co. Ltd.\n"


@pytest.mark.parametrize(
    "line",
    [
        "Date: 12-Nov-2026",
        "Date: 12/Nov/2026",
        "Date of letter: 12/11/2026",
        "Date of Issue : 12.11.2026",
        "Date of this notice: 12 November 2026",
        "Pune, 12 November 2026",
        "Navi Mumbai, 12/11/2026",
        "पुणे, 12 नवंबर 2026",
    ],
)
def test_letter_date_forms(line):
    fact = read_letter(HEAD + line + "\nDear Sir, your claim is rejected.").letter_date
    assert (fact.state.value, fact.value) == ("found", "2026-11-12")


@pytest.mark.parametrize(
    "other",
    [
        "Admission Date: 01/11/2026",
        "Discharge Date: 01/11/2026",
        "Date of Admission: 01/11/2026",
        "Intimation date: 01/11/2026",
        "Policy commencement date: 01/11/2024",
        "भर्ती दिनांक: 01/11/2026",
        "डिस्चार्ज तारीख: 01/11/2026",
        "We refer to your claim intimation dated 01/11/2026.",
        "This is about your request dated 01/11/2026.",
    ],
)
def test_the_date_of_something_else_is_not_the_letter_date(other):
    fact = read_letter(HEAD + "Date: 12/11/2026\n" + other).letter_date
    assert (fact.state.value, fact.value) == ("found", "2026-11-12")


def test_a_letter_with_only_an_admission_date_has_no_letter_date():
    assert read_letter(HEAD + "Admission Date: 01/11/2026").letter_date.state.value == "not_found"


def test_two_dates_both_labelled_as_the_letter_stay_unclear():
    fact = read_letter(HEAD + "Date: 12/11/2026\nDate of issue: 14/11/2026").letter_date
    assert fact.state.value == "unclear"


@pytest.mark.parametrize(
    "line, clause",
    [
        ("Rejected under Clause No. 4.2 of the policy.", "Clause No. 4.2"),
        ("Rejected under Condition No 5.1.", "Condition No 5.1"),
        ("Rejected under Exclusion Code Excl01.", "Exclusion Code Excl01"),
        ("Rejected as per Code-Excl 04.", "Code-Excl 04"),
        ("पॉलिसी के खंड क्रमांक 4.2 के अंतर्गत दावा अस्वीकार है।", "खंड क्रमांक 4.2"),
        ("पॉलिसीच्या कलम क्र. 4.2 नुसार दावा नाकारला आहे.", "कलम क्र. 4.2"),
        ("धारा संख्या ४.२ के अनुसार।", "धारा संख्या ४.२"),
    ],
)
def test_clause_forms(line, clause):
    fact = read_letter(line).clause_cited
    assert (fact.state.value, fact.value) == ("found", clause)


@pytest.mark.parametrize(
    "tail",
    [
        "You may appeal under Rule 14 of the Insurance Ombudsman Rules and Section 45 of the Insurance Act.",
        "This is subject to Section 45 of the Insurance Act, 1938.",
        "See Para 8 of the IRDAI Master Circular.",
        "Rights under Clause 17 of the Insurance Regulations are unaffected.",
    ],
)
def test_a_statute_is_not_a_policy_clause(tail):
    fact = read_letter("Rejected under Clause 4.2 of the policy. " + tail).clause_cited
    assert (fact.state.value, fact.value) == ("found", "Clause 4.2")


def test_a_policy_clause_that_also_mentions_rules_is_kept():
    fact = read_letter("Rejected under Clause 4.2 of the Policy read with the Claim Rules.").clause_cited
    assert (fact.state.value, fact.value) == ("found", "Clause 4.2")
