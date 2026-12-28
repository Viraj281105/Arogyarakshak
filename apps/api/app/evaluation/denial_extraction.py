"""
Per-field scorer for the rejection-letter reader (ADR-038, week plan task 2.7).

Scores ``kadi.denial_letter.read_letter`` against the hand-written labels in
``data/evaluation/denial_letters_{dev,heldout}_synthetic.jsonl``. Offline and deterministic: no network,
no API key, no OCR (the reader is given letter text).

**These letters are synthetic.** A score here shows the reader can read letters written the way we
imagined them; it says nothing about real insurer letters (issue 186). Hindi and Marathi letters and
labels are machine-written and unreviewed.

Outcome of one field on one letter, from the gold label and the reader's fact:

========== ===================================================================================
correct    gold ``found`` and the reader found the same value
wrong      gold ``found`` and the reader found a DIFFERENT value
spurious   the reader found a value where the gold is ``not_found`` or ``unclear`` (it asserted a
           fact the letter does not clearly state)
missed     gold ``found`` and the reader said ``not_found`` or ``unclear`` (it held back)
abstained  gold is ``not_found`` / ``unclear`` and the reader also did not assert a value
========== ===================================================================================

* precision          = correct / (correct + wrong + spurious): of the values it asserted, how many were right
* recall             = correct / (correct + wrong + missed): of the facts the letter states, how many it got
* wrong_value_rate   = (wrong + spurious) / letters: how often it put a false value in front of the person

**Two defensible reason sentences.** A letter often has two sentences that each state the reason (the fact, "you were
admitted for investigations only", and the rule, "which is not within the definition of hospitalisation"), and the label is
one author's pick. The strict figures above count the other one as ``wrong``. ``stated_reason_same_kind`` reports, beside
them and without changing them, how many of those strict wrongs are a sentence of the same kind of reason as the label
(same ``kadi.denial_letter.reason`` lexicon kind), and the wrong-value rate if those were accepted. The kind comes from the
reader's own lexicon, so this can over-credit; it is a second reading, not a replacement.

A wrong value is the costly error (the person is asked to confirm it), a miss is cheap (they type it).
So read ``wrong_value_rate`` first. ``stated_reason`` matches when either normalised sentence contains the
other, because the label is one author's choice of the reason sentence; every other field must match exactly
after whitespace and case normalisation.

**Held-out discipline.** Rules and prompts are tuned on the dev split only. The held-out split is refused
unless ``allow_heldout=True`` is passed, and it must be scored once, when the reader is frozen, and the
number reported as it is (data/evaluation/denial_letters_README.md).
"""

import json
import logging
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from kadi.denial_letter import DenialLetterFacts, read_letter, reason_options
from kadi.denial_letter.reason import reason_kinds

logger = logging.getLogger("arogyarakshak.evaluation.denial_extraction")

FIELDS = (
    "insurer_name",
    "policy_number",
    "claim_number",
    "letter_date",
    "claimed_amount",
    "paid_amount",
    "denied_amount",
    "stated_reason",
    "clause_cited",
)
LENIENT_FIELDS = frozenset({"stated_reason"})
OUTCOMES = ("correct", "wrong", "spurious", "missed", "abstained")

DATA_DIR = Path(__file__).resolve().parents[4] / "data" / "evaluation"
SPLIT_FILES = {
    "dev": "denial_letters_dev_synthetic.jsonl",
    "heldout": "denial_letters_heldout_synthetic.jsonl",
    # Written 2026-12-13 after the first held-out set was spent (docs/evaluation/denial-letters.md); never
    # read by anyone tuning the reader. Scored once, when the reader is frozen again.
    "heldout2": "denial_letters_heldout2_synthetic.jsonl",
    # Written 2026-12-15 after heldout2 was spent. 12 letters (4 en, 4 hi, 4 mr) in layouts the dev and earlier
    # held-out sets do not use (tabular notices, "Re:" letters, one letter with two competing amounts). Written
    # before the reader was changed that day; scored once.
    "heldout3": "denial_letters_heldout3_synthetic.jsonl",
    # Written 2026-12-16 by an agent told the letter format and labelling rules only, and not to open the reader,
    # earlier letter sets or docs (the sets before this were written by someone who knew the rules). Scored once.
    "heldout4": "denial_letters_heldout4_synthetic.jsonl",
    # Written 2026-12-17 blind, by an agent told the letter format and labelling rules only (as for heldout4).
    # Written after the date and clause changes of 2026-12-16, to measure them. Scored once.
    "heldout5": "denial_letters_heldout5_synthetic.jsonl",
    # Written 2026-12-17 blind, as heldout4 and heldout5, after the stated-reason fix (PR 245). Scored once.
    "heldout6": "denial_letters_heldout6_synthetic.jsonl",
    # Written 2026-12-17 blind, as heldout4 to heldout6, after the appeal-line and disclaimed-ground fixes. Scored once.
    "heldout7": "denial_letters_heldout7_synthetic.jsonl",
    # Written 2026-12-19 blind, as heldout4 to heldout7, after the number and amount changes (PR 247). Scored once.
    "heldout8": "denial_letters_heldout8_synthetic.jsonl",
    # Written 2026-12-27 blind by three agents working apart, before the K3 changes to insurer name, date and clause.
    # 36 letters, three times the size of the sets above. Scored once.
    "heldout9": "denial_letters_heldout9_synthetic.jsonl",
    "heldout10": "denial_letters_heldout10_synthetic.jsonl",
    # Written 2026-12-28 blind, as heldout9 and heldout10, before the K3c change to the stated reason. Scored once.
    "heldout11": "denial_letters_heldout11_synthetic.jsonl",
}


class HeldoutNotAllowed(Exception):
    """The held-out split is scored once, on purpose; pass ``allow_heldout=True`` to do that."""


def load_letters(split: str = "dev", allow_heldout: bool = False, directory: Optional[Path] = None) -> List[Dict[str, Any]]:
    if split not in SPLIT_FILES:
        raise ValueError(f"Unknown split {split!r}; use one of {sorted(SPLIT_FILES)}.")
    if split.startswith("heldout") and not allow_heldout:
        raise HeldoutNotAllowed(
            "The held-out letters are scored once, when the reader is frozen. Pass allow_heldout=True to do that."
        )
    path = (directory or DATA_DIR) / SPLIT_FILES[split]
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _norm(value: Optional[str]) -> str:
    return " ".join((value or "").split()).casefold()


def _values_match(field: str, gold: Optional[str], predicted: Optional[str]) -> bool:
    g, p = _norm(gold), _norm(predicted)
    if field in LENIENT_FIELDS:
        return bool(g and p) and (g in p or p in g)
    return g == p


def classify(field: str, gold: Dict[str, Any], predicted_state: str, predicted_value: Optional[str]) -> str:
    gold_found = gold["state"] == "found"
    asserted = predicted_state == "found"
    if gold_found and asserted:
        return "correct" if _values_match(field, gold.get("value"), predicted_value) else "wrong"
    if gold_found:
        return "missed"
    return "spurious" if asserted else "abstained"


def _ratio(numerator: int, denominator: int) -> Optional[float]:
    return round(numerator / denominator, 4) if denominator else None


def _summarise(counts: Dict[str, int], letters: int) -> Dict[str, Any]:
    c, w, s, m = counts["correct"], counts["wrong"], counts["spurious"], counts["missed"]
    return {
        **counts,
        "letters": letters,
        "precision": _ratio(c, c + w + s),
        "recall": _ratio(c, c + w + m),
        "wrong_value_rate": _ratio(w + s, letters),
    }


def _shares_a_reason_kind(gold_value: Optional[str], predicted_value: Optional[str]) -> bool:
    return bool(set(reason_kinds(gold_value or "")) & set(reason_kinds(predicted_value or "")))


def _same_kind_summary(rows, reader, strict_wrong: int, problems, n: int) -> Dict[str, Any]:
    by_id = {r["id"]: r for r in rows}
    same = 0
    for problem in problems:
        if problem["field"] != "stated_reason" or problem["outcome"] != "wrong":
            continue
        row = by_id[problem["id"]]
        predicted = getattr(reader(row["text"]), "stated_reason")
        if _shares_a_reason_kind(row["labels"]["stated_reason"].get("value"), predicted.value):
            same += 1
    other_wrong_or_spurious = len(problems) - strict_wrong
    total_fields = n * len(FIELDS)
    return {
        "strict_wrong": strict_wrong,
        "same_kind": same,
        "different_kind": strict_wrong - same,
        "wrong_value_rate_if_same_kind_accepted": _ratio(other_wrong_or_spurious + strict_wrong - same, total_fields),
    }


def evaluate_reason_options(rows: List[Dict[str, Any]]) -> Dict[str, int]:
    """How often the labelled reason is among the sentences offered to the person, and how often it is the first.
    Kept apart from the field scores: an option is a question to the person, not an assertion by the reader."""
    result = {"letters": 0, "in_options": 0, "first_option": 0, "none_offered": 0, "options_shown": 0}
    for row in rows:
        gold = row["labels"]["stated_reason"]
        if gold["state"] != "found":
            continue
        options = reason_options(row["text"])
        matches = [_values_match("stated_reason", gold["value"], o) for o in options]
        result["letters"] += 1
        result["in_options"] += any(matches)
        result["first_option"] += any(matches[:1])
        result["none_offered"] += not options
        result["options_shown"] += len(options)
    return result


def evaluate_denial_extraction(
    rows: List[Dict[str, Any]],
    reader: Callable[[str], DenialLetterFacts] = read_letter,
) -> Dict[str, Any]:
    per_field = {f: dict.fromkeys(OUTCOMES, 0) for f in FIELDS}
    per_language: Dict[str, Dict[str, int]] = {}
    problems: List[Dict[str, str]] = []

    for row in rows:
        facts = reader(row["text"])
        lang = per_language.setdefault(row["language"], {"letters": 0, "correct": 0, "wrong": 0, "spurious": 0})
        lang["letters"] += 1
        for field in FIELDS:
            predicted = getattr(facts, field)
            outcome = classify(field, row["labels"][field], predicted.state.value, predicted.value)
            per_field[field][outcome] += 1
            if outcome in lang:
                lang[outcome] += 1
            if outcome in ("wrong", "spurious"):
                problems.append({"id": row["id"], "field": field, "outcome": outcome})

    n = len(rows)
    same_kind = _same_kind_summary(rows, reader, per_field["stated_reason"]["wrong"], problems, n)
    totals = {o: sum(per_field[f][o] for f in FIELDS) for o in OUTCOMES}
    result = {
        "metric": "DENIAL_LETTER_FIELD_EXTRACTION",
        "synthetic": True,
        "letters": n,
        "lenient_match_fields": sorted(LENIENT_FIELDS),
        "per_field": {f: _summarise(per_field[f], n) for f in FIELDS},
        "overall": _summarise(totals, n * len(FIELDS)),
        "per_language": per_language,
        "wrong_or_spurious": problems,
        "stated_reason_same_kind": same_kind,
    }
    logger.info(
        "Denial letter extraction over %d letters: wrong_value_rate=%s recall=%s",
        n, result["overall"]["wrong_value_rate"], result["overall"]["recall"],
    )
    return result
