"""The bill audit against the October 2025 CGHS table."""

from types import SimpleNamespace

from app.services import billnyay_audit as bn


def _audit(*lines):
    items = [SimpleNamespace(name=name, value=value, meta=None) for name, value in lines]
    return bn.audit_billing_lines("case", items).audit_items


def test_a_procedure_says_that_implants_are_extra_wherever_the_result_is_explained():
    item = _audit(("Total Knee Replacement", 300000))[0]
    assert item.status == "overcharged" and item.cghs_benchmark == 152000.0
    assert "extra" in item.benchmark_basis
    facts = {f.label: f.value for rule in item.explanation.rules for f in rule.facts}
    assert "extra" in facts["Not included in this rate"]
    assert facts["CGHS procedure code"] == "OR089"
    assert facts["Page of the notification file"] == "104"


def test_a_vague_line_is_reported_as_not_compared():
    item = _audit(("MRI", 9000))[0]
    assert item.status == "not_benchmarked" and item.cghs_benchmark is None


def test_no_made_up_rates_are_used_when_the_table_cannot_be_read(monkeypatch):
    monkeypatch.setattr(bn.os.path, "exists", lambda _path: False)
    assert bn._load_cghs_rates() == {}
