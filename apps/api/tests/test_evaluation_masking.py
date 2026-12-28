"""The masking scorer (app.evaluation.masking). The held-out set is loaded and checked here, never scored."""

import pytest

from app.evaluation.masking import load_documents, readable, score_documents

TEXT = "Mr. Ramesh Kulkarni\nPolicy PMH-77/2025/003219\nKulkarni Hospital, Rs. 45,000"
DOC = {
    "id": "t1", "language": "en", "kind": "letter", "text": TEXT,
    "identifiers": [
        {"type": "patient_name", "value": "Ramesh Kulkarni"}, {"type": "patient_name", "value": "Kulkarni"},
        {"type": "record_number", "value": "PMH-77/2025/003219"},
    ],
    "keep": [{"type": "organisation", "value": "Kulkarni Hospital"}, {"type": "amount", "value": "45,000"}],
}


def _score(*replacements):
    def mask(text):
        for old in replacements:
            text = text.replace(old, "[REDACTED]", 1)
        return text

    return score_documents([DOC], mask)


def test_nothing_masked_is_all_missed():
    out = _score()
    assert (out["miss_rate"], out["loss_rate"], out["pass"]) == (1.0, 0.0, False)


def test_all_masked_passes_and_a_hospital_with_the_same_name_is_not_a_miss():
    out = _score("Ramesh Kulkarni", "PMH-77/2025/003219")
    assert (out["miss_rate"], out["pass"], out["documents_with_no_miss"]) == (0.0, True, 1)


def test_half_a_name_is_a_miss_and_a_short_prefix_of_a_number_is_not():
    out = _score("Kulkarni", "77/2025/003219")
    assert [m["value"] for m in out["misses"]] == ["Ramesh Kulkarni"]


def test_masked_content_is_a_loss():
    out = _score("Ramesh Kulkarni", "PMH-77/2025/003219", "45,000")
    assert [x["value"] for x in out["losses"]] == ["45,000"]
    assert out["pass"] is False


def test_changed_text_is_refused():
    with pytest.raises(ValueError):
        readable("a b c", "a [REDACTED] d")


def test_every_label_of_the_held_out_set_is_in_its_text():
    documents = load_documents()
    assert len(documents) == 36 and len({d["id"] for d in documents}) == 36
    for doc in documents:
        assert doc["synthetic"] is True and doc["identifiers"] and doc["keep"]
        for item in doc["identifiers"] + doc["keep"]:
            assert item["value"] in doc["text"] and "\n" not in item["value"], (doc["id"], item)
