"""The matcher never prices a line with the wrong rate, and keeps its measured mapping accuracy."""

import json
import pathlib

from app.evaluation.bma import classify
from app.services import billnyay_audit as bn

DATASET = pathlib.Path(__file__).resolve().parents[3] / "data" / "evaluation" / "bma_synthetic.jsonl"

def _rows():
    lines = DATASET.read_text(encoding="utf-8").splitlines()
    return [json.loads(l) for l in lines if l.strip() and "_meta" not in json.loads(l)]


def _outcome_by_id():
    return {
        r["id"]: classify(r["expected_keys"], bn._match_cghs_key(r["hospital_line"].lower().strip(), bn.CGHS_RATES))
        for r in _rows()
    }


def test_no_bma_row_is_wrong_key_or_false_match():
    bad = {i: o for i, o in _outcome_by_id().items() if o in ("wrong_key", "false_match")}
    assert not bad, bad


# Measured 2026-11-25 on the October 2025 table. The six misses are wording the matcher does not
# read (BMA-019, 022, 047, 048, 053, 054); they leave a line uncompared, never wrongly priced.
def test_bma_accuracy_does_not_fall_below_the_measured_72_of_78():
    outcomes = _outcome_by_id()
    assert len(outcomes) == 78
    assert sum(1 for o in outcomes.values() if o == "correct") >= 72


def test_billing_unit_uses_the_same_match_as_the_rate(monkeypatch):
    # Behavioural: 'ppe' inside 'appendectomy' must not supply a per-shift unit either.
    assert bn._billing_unit_of("appendectomy (open)", bn.CGHS_RATES) is None
    assert bn._billing_unit_of("icu day charges", bn.CGHS_RATES) == "per_day"
    # Structural: _billing_unit_of must delegate to _match_cghs_key (a private copy of the
    # matcher would ignore this stub and fall back to its own substring logic).
    monkeypatch.setattr(bn, "_match_cghs_key", lambda name, rates: "haemodialysis sero negative")
    assert bn._billing_unit_of("appendectomy (open)", bn.CGHS_RATES) == "per_session"
