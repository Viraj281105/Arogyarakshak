"""Keeps the result of the one-time matching test (docs/evaluation/cghs-full-list.md). Once run, the lines are no longer
unseen: a pass here shows that nothing got worse, not that the matcher works on new bills."""

import json
from pathlib import Path

from app.evaluation.bill_lines import evaluate_bill_lines
from app.services.billnyay_audit import CGHS_RATES

LINES = Path(__file__).resolve().parents[3] / "data" / "evaluation" / "bill_lines_heldout_synthetic.jsonl"


def test_no_line_gets_a_wrong_rate_and_no_handled_line_is_lost():
    rows = [json.loads(line) for line in LINES.read_text(encoding="utf-8").splitlines()][1:]
    result = evaluate_bill_lines(rows, CGHS_RATES)
    assert result["lines"] == 110
    assert result["wrong_rate"] == 0, [d for d in result["details"] if d["outcome"] == "wrong_rate"]
    assert result["handled_share"] >= 0.98
