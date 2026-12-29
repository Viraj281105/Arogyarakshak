"""Claim-flow metrics (v1.2): closed label sets, counts only, never a value, never raises."""

import asyncio

from prometheus_client.parser import text_string_to_metric_families

from app.services import denial_letter as service
from app.telemetry import claim_flow_metrics as flow
from app.telemetry import metrics as m


def _samples(name):
    out = {}
    for fam in text_string_to_metric_families(m.render().decode()):
        for s in fam.samples:
            if s.name == name:
                out[tuple(sorted(s.labels.items()))] = s.value
    return out


def setup_function(_):
    m.reset_for_tests()


def test_unknown_label_values_collapse_to_other_and_a_value_never_becomes_a_label():
    flow.record_letter_read("CASE-123-secret", "weird")
    keys = list(_samples("arogya_denial_letter_reads_total"))
    assert keys == [(("source", "other"), ("status", "other"))]


def test_a_letter_read_counts_status_source_quality_and_each_field_state():
    states = {"policy_number": "found", "claim_number": "not_found", "claimed_amount": "unclear", "not_a_field": "found"}
    flow.record_letter_read("partly_read", "image", states=states, quality="low", confidence=0.4)
    assert _samples("arogya_denial_letter_reads_total")[(("source", "image"), ("status", "partly_read"))] == 1
    facts = _samples("arogya_denial_letter_facts_total")
    assert facts[(("field", "policy_number"), ("state", "found"))] == 1
    assert facts[(("field", "other"), ("state", "found"))] == 1
    assert _samples("arogya_denial_letter_photo_quality_total")[(("quality", "low"),)] == 1
    assert _samples("arogya_denial_letter_ocr_confidence_count")[()] == 1


def test_deduction_followup_analysis_and_timeline_counters():
    flow.record_deduction_match("one_match", 12)
    flow.record_deduction_match("surprise", -3)
    flow.record_followup("NEW_REASON", "GROUNDS_FOUND")
    flow.record_appeal_analysis("ROOM_RENT_CAPPING", "NO_GROUNDS_FOUND", "mr")
    flow.record_timeline("hi", "LEVEL_1_GRO")
    d = _samples("arogya_deduction_matches_total")
    assert d[(("outcome", "one_match"),)] == 1 and d[(("outcome", "other"),)] == 1
    assert _samples("arogya_deduction_bill_lines_count")[()] == 1  # the negative count was not observed
    assert _samples("arogya_followup_letters_total")[(("outcome", "GROUNDS_FOUND"), ("reply_kind", "NEW_REASON"))] == 1
    assert _samples("arogya_appeal_analyses_total")[(("category", "ROOM_RENT_CAPPING"), ("language", "mr"), ("outcome", "NO_GROUNDS_FOUND"))] == 1
    assert _samples("arogya_deadline_timelines_total")[(("language", "hi"), ("tier", "LEVEL_1_GRO"))] == 1


def test_every_step_of_a_dispute_has_its_own_label():
    from typing import get_args

    from bimanyay.dispute_models import StepKind

    assert set(get_args(StepKind)) == flow.DISPUTE_STEPS
    flow.record_dispute("OMBUDSMAN")
    flow.record_dispute("SYN-POLICY-1")
    assert _samples("arogya_dispute_plans_total") == {(("step", "OMBUDSMAN"),): 1, (("step", "other"),): 1}


def test_recording_never_raises_on_garbage():
    flow.record_letter_read(None, None, states={"x": object()}, quality=5, confidence="high")
    flow.record_deduction_match(None, None)
    flow.record_followup(None, None)
    flow.record_appeal_analysis(None, None, None)
    flow.record_timeline(None, None)


def test_the_service_records_a_read_without_any_value_in_the_metrics(monkeypatch):
    text = "Sample Insurer Ltd\nPolicy No: SYN-POL-4455\nClaim No: SYN-CLM-9021\nAmount claimed: Rs. 85,000\n"
    monkeypatch.setattr(service, "parse_document", lambda **_: {"extraction_ok": True, "full_text_content": text, "partial": False, "ocr_segments": []})
    asyncio.run(service.read_denial_letter(b"x", "letter.txt"))
    exposed = m.render().decode()
    assert 'arogya_denial_letter_reads_total{source="text",status="read"} 1.0' in exposed
    assert "SYN-POL-4455" not in exposed and "85,000" not in exposed and "Sample Insurer" not in exposed


def test_flow_span_is_harmless_with_tracing_off():
    with flow.flow_span("bimanyay.test", count=3, secret=object()) as span:
        assert span is None or hasattr(span, "set_attribute")
