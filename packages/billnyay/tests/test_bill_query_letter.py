import pytest

from billnyay.bill_query_letter import QueriedLine, render_bill_query_letter


def test_lists_every_line_with_its_amounts_and_the_rate_list():
    letter = render_bill_query_letter(
        [QueriedLine("MRI Brain", 12000, 2750, "₹2,750 per service"), QueriedLine("Ward", 9000, 4500)],
        "CGHS-2025-10-13-NABH-TIER1",
    )
    assert "MRI Brain: billed ₹12,000; CGHS reference ₹2,750 (₹2,750 per service)" in letter
    assert "Ward: billed ₹9,000; CGHS reference ₹4,500\n" in letter
    assert "CGHS-2025-10-13-NABH-TIER1" in letter
    assert "not a cap" in letter


def test_says_when_the_rate_list_version_is_unknown():
    assert "(version not recorded)" in render_bill_query_letter([QueriedLine("X", 2, 1)], None)


@pytest.mark.parametrize("language", ["hi", "mr"])
def test_hindi_and_marathi_keep_names_and_figures(language):
    letter = render_bill_query_letter([QueriedLine("MRI Brain", 12000, 2750)], "V1", language)
    assert "MRI Brain" in letter and "₹12,000" in letter and "₹2,750" in letter and "V1" in letter
    assert "SUBJECT" not in letter


def test_unknown_language_falls_back_to_english():
    assert render_bill_query_letter([QueriedLine("X", 2, 1)], "V1", "ta").startswith("SUBJECT:")


def test_refuses_an_empty_list():
    with pytest.raises(ValueError):
        render_bill_query_letter([], "V1")
