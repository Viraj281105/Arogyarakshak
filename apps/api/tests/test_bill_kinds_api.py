"""The audit says which kind of charge each line is and what each kind adds up to (ADR-048)."""

from types import SimpleNamespace

from app.services.billnyay_audit import AuditResponse, audit_billing_lines


def _audit(*lines):
    return audit_billing_lines("c", [SimpleNamespace(id=str(n), name=name, value=str(value), meta={}) for n, (name, value) in enumerate(lines)])


def test_each_line_has_a_kind_and_the_groups_add_up_to_the_bill():
    audit = _audit(("Room Rent (Private Ward) 3 days", 13500), ("Doctor Consultation", 900), ("CBC", 500), ("Tab Dolo 650", 40), ("Zzyzx Gadget", 75))
    assert [i.kind for i in audit.audit_items] == ["room", "doctor", "tests", "medicines", "unsorted"]
    assert audit.by_kind[0].kind == "room" and audit.by_kind[-1].kind == "unsorted"
    assert round(sum(g.amount for g in audit.by_kind), 2) == audit.total_charged
    assert sum(g.lines for g in audit.by_kind) == len(audit.audit_items)


def test_an_older_stored_result_still_loads():
    old = _audit(("CBC", 500)).model_dump()
    old.pop("by_kind")
    for item in old["audit_items"]:
        item.pop("kind")
    loaded = AuditResponse(**old)
    assert loaded.by_kind == [] and loaded.audit_items[0].kind == "unsorted"
