"""The script that measures bill reading counts what it says it counts."""

import importlib.util
from pathlib import Path

import pytest

_PATH = Path(__file__).resolve().parents[3] / "scripts" / "evaluate_bill_reading.py"
_SPEC = importlib.util.spec_from_file_location("evaluate_bill_reading", _PATH)
measure = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(measure)

TRUTH = [("Lipid Profile", 700.0), ("ECG", 300.0), ("ECG", 300.0)]


def _compare(*read):
    return measure.compare(TRUTH, [{"item": name, "charged": amount} for name, amount in read])


def test_a_line_counts_only_with_its_name_and_its_amount():
    result = _compare(("06/09/2026 Lipid Profi1e (Qty 2)", 700), ("ECG", 30), ("Page of", 3))
    assert (result["read"], result["wrong_amount"], result["extra"]) == (1, ["ECG 30"], ["Page of 3"])
    assert result["missed"] == ["ECG 300", "ECG 300"]


def test_one_line_read_cannot_stand_for_two_lines_of_the_bill():
    assert _compare(("ECG", 300))["read"] == 1
    assert _compare(("ECG", 300), ("ECG", 300), ("Lipid Profile", 700))["read"] == 3


def test_missing_lines_without_a_warning_are_counted_apart():
    rows = [{"kind": "scan", "lines": 3, "read": n, "wrong_amount": [], "extra": [], "total_right": True, "said_unread": said, "seconds": 1}
            for n, said in ((1, True), (2, False))]
    assert measure.summarise(rows)[0]["lines_missing_without_saying_so"] == 1


def test_the_unseen_bills_use_other_names_and_a_bill_can_be_made_again():
    formats = pytest.importorskip("synthetic_corpus.bill_formats")
    names = {split: {name for _, group in formats._NAMES[split] for name in group} for split in ("dev", "heldout")}
    assert not names["dev"] & names["heldout"]
    assert formats.make("scan", "dev", 1)[0] == formats.make("scan", "dev", 1)[0]


def test_loading_the_script_does_not_change_which_tests_package_is_found(monkeypatch):
    import sys

    before = list(sys.path)
    monkeypatch.setattr(sys, "path", list(before))
    _SPEC.loader.exec_module(importlib.util.module_from_spec(_SPEC))
    assert sys.path[: len(before)] == before
