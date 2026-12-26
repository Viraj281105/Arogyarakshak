"""A bill with a date column gets the same rates as one without it (ADR-051)."""

from types import SimpleNamespace

import pytest

from app.services.billnyay_audit import audit_billing_lines


def _audit(name):
    return audit_billing_lines("c", [SimpleNamespace(id="1", name=name, value="700", meta={})]).audit_items[0]


@pytest.mark.parametrize("name", ["ECG", "Lipid Profile", "Complete Blood Count (Qty 2)", "Private Ward Room Rent 3 days", "Consultation", "Semi private ward 2 days"])
def test_a_date_in_front_changes_nothing_but_the_name(name):
    plain, dated = _audit(name), _audit(f"06/09/2026 {name}")
    same = ("cghs_row", "candidates", "cghs_benchmark", "status", "benchmark_basis", "kind", "count", "not_benchmarked_reason")
    assert {k: getattr(plain, k) for k in same} == {k: getattr(dated, k) for k in same}
    assert dated.item_name == f"06/09/2026 {name}"


def test_the_same_test_on_two_days_is_not_a_repeated_line():
    items = [SimpleNamespace(id=str(n), name=f"0{n}/09/2026 Chest X-Ray", value="230", meta={"source_file": "Document 1 (.pdf)"}) for n in (6, 7)]
    from billnyay.bill_checks import BillLine, check_bill

    assert check_bill([BillLine(line_id=i.id, item_name=i.name, charged=230.0) for i in items], {}).findings == []
