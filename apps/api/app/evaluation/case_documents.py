"""
Scorer for the readers of a policy schedule, a discharge summary and a printed prescription (plan item K4, ADR-077).

Offline: the readers get text, no scan and no language model. **The papers are invented.** The development set was written by the author
of the readers, so its figures are known data and say nothing about papers nobody has seen.

A field counts as in ``denial_extraction``: correct, wrong, spurious (a value where the paper gives none), missed or abstained.
A medicine line is right only when name, strength, form and instruction are all right. ``dropped`` counts lines of the paper that are
neither read nor given back as unread; it must stay 0, because the person cannot notice a line that is not shown.
"""

import json
import re
from pathlib import Path
from typing import Any, Callable, Dict, List

from app.evaluation.denial_extraction import _ratio
from kadi.case_documents import DocumentReading, DocumentType, PrintedLine, read_document
from kadi.case_documents.models import FIELDS
from kadi.policy_document import pages_from_text

DATA_DIR = Path(__file__).resolve().parents[4] / "data" / "evaluation"
SPLIT_FILES = {
    "dev": "case_documents_dev_synthetic.jsonl",
    # Written 2026-12-29 by the author of the readers after they were frozen, and scored once. The author knew the rules.
    "test1": "case_documents_test_synthetic.jsonl",
    # Written the same day by the same author, after what test1 showed was fixed and the readers were frozen again. Scored once.
    "test2": "case_documents_test2_synthetic.jsonl",
}
OUTCOMES = ("correct", "wrong", "spurious", "missed", "abstained")
_LINE_PARTS = ("name", "limit", "strength", "form", "dose")


def load_documents(split: str = "dev") -> List[Dict[str, Any]]:
    path = DATA_DIR / SPLIT_FILES[split]
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _norm(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip(" .,;:").casefold()


def classify(gold: Dict[str, Any], state: str, value: Any) -> str:
    if gold.get("state") == "found":
        return "missed" if state != "found" else "correct" if _norm(gold["value"]) == _norm(value) else "wrong"
    return "spurious" if state == "found" else "abstained"


def _same_line(gold: Dict[str, Any], line: PrintedLine) -> bool:
    if gold["kind"] != line.kind:
        return False
    if line.kind == "unread":
        return _norm(gold["text"]) == _norm(line.text)
    return all(_norm(gold.get(part)) == _norm(getattr(line, part)) for part in _LINE_PARTS)


def _is_shown(gold: Dict[str, Any], lines: List[PrintedLine]) -> bool:
    wanted = _norm(gold.get("name") or gold.get("text"))
    return any(wanted in _norm(line.text) for line in lines)


def score_documents(documents: List[Dict[str, Any]], read: Callable[..., DocumentReading] = read_document) -> Dict[str, Any]:
    report: Dict[str, Any] = {}
    for kind in DocumentType:
        chosen = [d for d in documents if d["type"] == kind.value]
        counts = dict.fromkeys(OUTCOMES, 0)
        lines = {"gold": 0, "right": 0, "extra": 0, "dropped": 0}
        misses: List[Dict[str, Any]] = []
        for document in chosen:
            reading = read(kind, pages_from_text(document["text"]))
            for name in FIELDS[kind]:
                gold, fact = document["fields"].get(name, {"state": "not_found"}), reading.fact(name)
                outcome = classify(gold, fact.state.value, fact.value)
                counts[outcome] += 1
                if outcome in ("wrong", "spurious", "missed"):
                    misses.append({"id": document["id"], "field": name, "outcome": outcome, "gold": gold.get("value"), "read": fact.value, "state": fact.state.value})
            left = list(reading.lines)
            for gold in document["lines"]:
                lines["gold"] += 1
                hit = next((line for line in left if _same_line(gold, line)), None)
                if hit:
                    left.remove(hit)
                    lines["right"] += 1
                    continue
                lines["dropped"] += not _is_shown(gold, reading.lines)
                misses.append({"id": document["id"], "field": "line", "outcome": "not the same", "gold": gold, "read": [line.model_dump(exclude_none=True) for line in left]})
            lines["extra"] += max(0, len(reading.lines) - len(document["lines"]))
        stated = counts["correct"] + counts["wrong"] + counts["missed"]
        report[kind.value] = {
            "documents": len(chosen), "stated": stated, "counts": counts, "recall": _ratio(counts["correct"], stated),
            "wrong_value_rate": _ratio(counts["wrong"] + counts["spurious"], sum(counts.values())),
            "lines": {**lines, "right_rate": _ratio(lines["right"], lines["gold"])}, "misses": misses}
    return report
