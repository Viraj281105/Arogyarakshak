"""A section's own total is not one more charge. It is left out only when its name and its amount both say so."""

import pytest

from kadi.line_items import names_a_section_total, parse_line_items


def _items(text):
    return [(i["item"], i["charged"]) for i in parse_line_items(text)]


@pytest.mark.parametrize("label", ["Lab Total", "Total Laboratory Charges", "Sub Total Investigations", "Laboratory - Total", "Total (Lab)", "Carried Forward"])
def test_a_section_total_that_equals_the_lines_above_it_is_left_out(label):
    assert _items(f"X Ray 700\nCBC 500\nLFT 1000\n{label} 1500\nTablet Pan 40 90\n") == [("X Ray", 700), ("CBC", 500), ("LFT", 1000), ("Tablet Pan 40", 90)]


def test_the_total_of_a_section_with_one_line_is_left_out():
    assert _items("Room Rent 3 days 9000\nTotal Room Charges 9000\n") == [("Room Rent 3 days", 9000)]


def test_a_carried_and_a_brought_forward_amount_are_both_left_out():
    text = "CBC 500\nLFT 1000\nCarried forward 1500\nBrought forward 1500\nX Ray 700\nTotal: 2200"
    assert _items(text) == [("CBC", 500), ("LFT", 1000), ("X Ray", 700)]


def test_a_bill_that_lists_only_section_totals_keeps_them():
    text = "Total Pharmacy Charges 5000\nTotal Room Charges 8000\nGrand Total 13000"
    assert _items(text) == [("Total Pharmacy Charges", 5000), ("Total Room Charges", 8000)]


def test_a_section_total_that_does_not_fit_is_kept():
    assert ("Lab Total", 1600) in _items("CBC 500\nLFT 1000\nLab Total 1600")


@pytest.mark.parametrize(
    "name", ["Total Knee Replacement", "Total Bilirubin", "Bilirubin Total", "Total Protein", "IgE Total", "Total Leucocyte Count", "Calcium - Total", "Total", "Total T3", "Room Rent"]
)
def test_a_charge_with_total_in_its_name_is_not_a_section_total(name):
    assert not names_a_section_total(name)


def test_a_test_named_total_stays_even_when_its_price_equals_the_lines_above():
    assert _items("CBC 200\nLFT 100\nTotal Bilirubin 300\n")[-1] == ("Total Bilirubin", 300)


def test_section_totals_that_are_left_out_still_count_towards_the_line_limit():
    text = "CBC 1500\n" + "Lab Total 1500\n" * 20 + "X Ray 700\n"
    assert _items(text)[-1] == ("X Ray", 700)
    assert [i["item"] for i in parse_line_items(text, max_items=10)] == ["CBC"]
