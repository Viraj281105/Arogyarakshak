"""BillNyay rate basis: a recurring CGHS rate (per day / visit / session / shift / bottle)
is applied only to a count the bill line states."""

import pytest

from billnyay.rate_basis import benchmark_line, line_quantity, most_possible


def test_room_rent_for_three_days_is_compared_with_three_days_of_the_rate():
    b = benchmark_line("Room Rent (Private Ward) 3 days", 4500.0, "per_day")
    assert b.benchmark_total == 13500.0
    assert b.basis == "₹4,500 per day × 3 days"
    assert b.reason is None


@pytest.mark.parametrize("name, unit", [("ICU", "per_day"), ("Specialist Consultation", "per_visit"),
                                        ("Paracetamol IV", "per_bottle"), ("Dialysis", "per_session")])
def test_recurring_rate_without_a_count_is_not_compared(name, unit):
    b = benchmark_line(name, 1000.0, unit)
    assert b.benchmark_total is None
    assert "does not say how many" in b.reason


def test_a_count_of_the_wrong_kind_is_not_converted():
    # "2 visits" says nothing about how many days of ICU the line covers.
    assert benchmark_line("ICU 2 visits", 5400.0, "per_day").benchmark_total is None


def test_generic_counts_apply_to_any_unit():
    assert benchmark_line("Dialysis x 3", 1800.0, "per_session").benchmark_total == 5400.0
    assert benchmark_line("Paracetamol IV Qty: 4", 42.0, "per_bottle").benchmark_total == 168.0


def test_one_service_per_line_unless_a_count_is_stated():
    assert benchmark_line("MRI Brain", 3500.0, "per_service").benchmark_total == 3500.0
    assert benchmark_line("MRI Brain x 2", 3500.0, "per_service").benchmark_total == 7000.0
    assert benchmark_line("MRI Brain", 3500.0, None).benchmark_total == 3500.0


def test_a_zero_count_is_refused():
    b = benchmark_line("ICU 0 days", 5400.0, "per_day")
    assert b.benchmark_total is None and "zero" in b.reason


def test_strength_and_dates_are_not_counts():
    assert line_quantity("Paracetamol IV 100ml", "per_bottle") is None
    assert line_quantity("Laparoscopic Appendectomy 2024", "per_service") is None


# --- a count the person gives, for a line that states none ---------------------
def test_a_given_count_is_used_only_when_the_line_states_none():
    b = benchmark_line("Doctor Consultation", 350.0, "per_visit", given_count=3)
    assert b.benchmark_total == 1050.0 and b.count_given and "3 visits" in b.basis
    printed = benchmark_line("Doctor Consultation 2 visits", 350.0, "per_visit", given_count=9)
    assert printed.benchmark_total == 700.0 and not printed.count_given and not printed.needs_count


def test_a_line_without_a_count_says_it_needs_one():
    assert benchmark_line("Doctor Consultation", 350.0, "per_visit").needs_count
    assert not benchmark_line("MRI Brain", 3500.0, "per_service").needs_count
    assert not benchmark_line("ICU 0 days", 5400.0, "per_day").needs_count


def test_a_given_count_never_multiplies_a_rate_for_one_service():
    b = benchmark_line("MRI Brain", 3500.0, "per_service", given_count=4)
    assert b.benchmark_total == 3500.0 and not b.count_given


@pytest.mark.parametrize("unit,most", [("per_eye", 2), ("per_arch", 2), ("per_quadrant", 4), ("per_tooth", 32), ("per_day", 999)])
def test_a_count_that_cannot_be_right_is_not_used(unit, most):
    assert most_possible(unit) == most
    assert benchmark_line("Item", 100.0, unit, given_count=most).benchmark_total == 100.0 * most
    for bad in (0, -1, most + 1, 1.5, "2", True):
        b = benchmark_line("Item", 100.0, unit, given_count=bad)
        assert b.benchmark_total is None and b.needs_count, bad


@pytest.mark.parametrize("name", ["Chest X-Ray PA view 2 nos", "Chest X-Ray PA view Nos. 2", "Chest X-Ray PA view 2 films", "ECG 2 units", "ECG 2 days"])
def test_any_stated_count_multiplies_a_rate_for_one_service(name):
    """The full list matches these lines, so ignoring the count would call two X-rays an overcharge for one."""
    assert benchmark_line(name, 300.0, "per_service").benchmark_total == 600.0


@pytest.mark.parametrize("name", ["Holter monitoring 24 hours", "X-Ray Room no 2", "Chest X-Ray 2 views"])
def test_other_numbers_do_not_multiply_a_rate_for_one_service(name):
    assert benchmark_line(name, 300.0, "per_service").benchmark_total == 300.0
