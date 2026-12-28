"""
Scorer for identifier masking (``kadi.privacy.redaction.redact_pii``), plan item K5.

Scores the masking against ``data/evaluation/masking_heldout_synthetic.jsonl``: invented letters, bills,
discharge summaries, prescriptions and lab reports whose authors listed every personal detail
(``identifiers``) and some content a reader needs (``keep``). Offline and deterministic.

* An identifier is **missed** when, in any place it stands, more than a quarter of its letters and digits are
  still readable. "PMH-[REDACTED]" is masked; "Ramesh [REDACTED]" is not.
* Useful content is **lost** when any letter or digit of it is masked in any place it stands.

Rates: ``miss_rate`` = missed / identifiers, ``loss_rate`` = lost / keep. A miss is the worse error: the detail
reaches the language model and the stored excerpt. **The documents are synthetic**: a score says nothing about
real papers. The set is held out: it is scored once, with the masking frozen.
"""

import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable, Dict, List

from kadi.privacy.redaction import REDACTION_MARK, redact_pii

DATA_FILE = Path(__file__).resolve().parents[4] / "data" / "evaluation" / "masking_heldout_synthetic.jsonl"
READABLE_LIMIT = 0.25
MISS_LIMIT = 0.05  # the pass mark, fixed on 2026-12-28 before the documents were seen
LOSS_LIMIT = 0.02


def load_documents(path: Path = DATA_FILE) -> List[Dict[str, Any]]:
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def readable(original: str, masked: str) -> List[bool]:
    """For each character of ``original``, whether it is still there in ``masked``."""
    pieces = masked.split(REDACTION_MARK)
    kept = [False] * len(original)
    position = 0
    for i, piece in enumerate(pieces):
        if i == 0:
            start = 0 if original.startswith(piece) else -1
        elif i == len(pieces) - 1:
            start = len(original) - len(piece) if original.endswith(piece) else -1
        else:
            start = original.find(piece, position)
        if start < position:
            raise ValueError("the masked text is not the original with parts replaced")
        kept[start:start + len(piece)] = [True] * len(piece)
        position = start + len(piece)
    return kept


def _places(text: str, value: str) -> List[int]:
    """Where ``value`` stands as a whole, not inside a longer word."""
    out, at = [], text.find(value)
    while at >= 0:
        before, after = text[at - 1:at], text[at + len(value):at + len(value) + 1]
        if not (before.isalnum() and value[0].isalnum()) and not (after.isalnum() and value[-1].isalnum()):
            out.append(at)
        at = text.find(value, at + 1)
    return out or [text.index(value)]


def _readable_share(text: str, value: str, start: int, kept: List[bool]) -> float:
    counted = [i for i in range(start, start + len(value)) if text[i].isalnum()]
    return sum(kept[i] for i in counted) / len(counted) if counted else 0.0


def score_documents(documents: List[Dict[str, Any]], mask: Callable[[str], str] = redact_pii) -> Dict[str, Any]:
    by_type: Dict[str, Dict[str, int]] = defaultdict(lambda: {"total": 0, "missed": 0})
    by_group: Dict[str, Dict[str, int]] = defaultdict(lambda: {"identifiers": 0, "missed": 0, "keep": 0, "lost": 0})
    misses, losses, clean = [], [], 0
    for doc in documents:
        text = doc["text"]
        kept = readable(text, mask(text))
        needed = [(at, at + len(k["value"])) for k in doc["keep"] for at in _places(text, k["value"])]
        before = len(misses)
        groups = (by_group["all"], by_group[doc["language"]], by_group[doc["kind"]])
        for item in doc["identifiers"]:
            value = item["value"]
            # "Kulkarni" in "Kulkarni Hospital" is the hospital, which the author asked to keep.
            places = [at for at in _places(text, value) if not any(a <= at < b for a, b in needed)]
            missed = any(_readable_share(text, value, at, kept) > READABLE_LIMIT for at in places)
            by_type[item["type"]]["total"] += 1
            by_type[item["type"]]["missed"] += missed
            for group in groups:
                group["identifiers"] += 1
                group["missed"] += missed
            if missed:
                misses.append({"id": doc["id"], **item})
        for item in doc["keep"]:
            lost = any(_readable_share(text, item["value"], at, kept) < 1 for at in _places(text, item["value"]))
            for group in groups:
                group["keep"] += 1
                group["lost"] += lost
            if lost:
                losses.append({"id": doc["id"], **item})
        clean += len(misses) == before
    total = by_group["all"]
    miss_rate = total["missed"] / total["identifiers"] if total["identifiers"] else 0.0
    loss_rate = total["lost"] / total["keep"] if total["keep"] else 0.0
    return {
        "documents": len(documents), "documents_with_no_miss": clean,
        "miss_rate": round(miss_rate, 4), "loss_rate": round(loss_rate, 4),
        "pass": miss_rate <= MISS_LIMIT and loss_rate <= LOSS_LIMIT,
        "by_type": {k: dict(v) for k, v in sorted(by_type.items())},
        "by_group": {k: dict(v) for k, v in by_group.items()},
        "misses": misses, "losses": losses,
    }
