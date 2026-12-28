"""
The scorecard: what each module covers, what was measured, and how old its reference data is (plan items F4 and F2, ADR-071).

Run from ``apps/api``:

    python -m app.evaluation.scorecard            # print it and write docs/evaluation/scorecard.md and scorecard.json
    python -m app.evaluation.scorecard --check    # write nothing; exit 1 when the committed files are stale or data has expired

Nothing is scored here and nothing is typed into the pages by hand. The files name no day of their own, so they change only when the code,
the data or a result changes.
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from app.evaluation.reference_sets import as_row, overdue, reference_sets
from app.evaluation.scored_readers import ROOT
from app.evaluation.scorecard_accuracy import KNOWN, NOT_ACCURACY_FILES, NOT_MEASURED, PLAN_MARKS, UNSEEN_ONCE, Measurement, measurements
from app.evaluation.scorecard_coverage import MODULES, NAMES, coverage

FOLDER = ROOT / "docs" / "evaluation"
MARKDOWN_PATH = FOLDER / "scorecard.md"
JSON_PATH = FOLDER / "scorecard.json"

_INTRO = f"""# Scorecard

Made by `python -m app.evaluation.scorecard` (run from `apps/api`). Do not edit by hand; a test fails when this page is stale. Why it looks like this: ADR-071.

**Every figure here comes from invented documents. Not one says how the app does on real ones.**

How to read a figure:

- **{UNSEEN_ONCE}**: the reader had not been built on this data, and it was scored one time. The set is spent now.
- **{KNOWN}**: the data was used while building, or is run again and again. It can show a fault. It is never a pass.
- **{NOT_MEASURED}**: nobody knows yet. It is not a zero.
- **changed since**: the files of the reader are not the ones that were scored. The figure is about the old version; there is no unseen score for the present one.
- Sets are never added together. Two sets hold different documents, so a difference between them is not progress."""


def _measured(one: Measurement) -> Dict[str, Any]:
    return {
        "key": one.key, "what": one.what, "standing": one.standing, "figures": list(one.figures), "items": one.items, "origin": one.origin, "data_set": one.data_set,
        "scored": one.scored, "reader": one.reader, "changed_since_score": one.changed_since, "pass_mark": one.pass_mark if one.standing == UNSEEN_ONCE else None,
        "met": one.met, "result_file": one.result_file, "note": one.note or one.gap,
    }


def build() -> Dict[str, Any]:
    """The whole scorecard as plain data. The same code and data always give the same result."""
    counts, measured = coverage(), measurements()
    marks = {mark.module: mark for mark in PLAN_MARKS}
    return {
        "made_by": "python -m app.evaluation.scorecard (from apps/api). Do not edit by hand.",
        "warning": "Every accuracy figure comes from invented documents. None says how the app does on real ones.",
        "modules": {
            module: {
                "name": NAMES[module],
                "plan_mark": {"text": marks[module].text, "measured_by": marks[module].measured_by, "gap": marks[module].gap},
                "coverage": [{"what": c.what, "count": c.count, "counted_from": c.counted_from, "note": c.note} for c in counts[module]],
                "accuracy": [_measured(m) for m in measured if m.module == module],
            }
            for module in MODULES
        },
        "reference_data": [as_row(one) for one in reference_sets()],
        "result_files_left_out": dict(NOT_ACCURACY_FILES),
    }


def _table(head: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "/").replace("\n", " ") for cell in row) + " |")
    return "\n".join(lines)


def _figure(m: Dict[str, Any]) -> str:
    """The figure and what it is, always in one cell."""
    return f"**{m['standing']}**" + (": " + "; ".join(m["figures"]) if m["figures"] else "")


def _version(m: Dict[str, Any]) -> str:
    if m["standing"] == NOT_MEASURED:
        return "-"
    if m["changed_since_score"]:
        return f"{m['reader']}; **changed since**, no unseen score for the present version" if m["standing"] == UNSEEN_ONCE else f"{m['reader']}; **changed since**"
    return m["reader"] + ("" if m["changed_since_score"] is None else "; not changed since")


def _mark(m: Dict[str, Any]) -> str:
    if m["standing"] != UNSEEN_ONCE:
        return "-"
    if m["met"] is None:
        return m["pass_mark"]
    return f"{m['pass_mark']}: " + ("**met**" if m["met"] else "**not met**")


def _data(m: Dict[str, Any]) -> str:
    if m["standing"] == NOT_MEASURED:
        return "-"
    return f"{m['items']}, {m['origin']}" + (f" (`{m['data_set'].rsplit('/', 1)[-1]}`)" if m["data_set"] else "")


def _plan_row(module: Dict[str, Any]) -> List[str]:
    mark = module["plan_mark"]
    found = next((m for m in module["accuracy"] if m["key"] == mark["measured_by"]), None)
    if found is None:
        return [module["name"], mark["text"], f"**{NOT_MEASURED}**", mark["gap"]]
    result = ("**met once**" if found["met"] else "**not met**") + f" on {found['items']} ({found['origin']}), {found['scored']}"
    if found["changed_since_score"]:
        result += "; the reader has **changed since**"
    return [module["name"], mark["text"], result, mark["gap"]]


def render(card: Dict[str, Any]) -> str:
    modules = card["modules"]
    everything = {m["key"]: m for module in modules.values() for m in module["accuracy"]}
    plan = [_plan_row({**module, "accuracy": list(everything.values())}) for module in modules.values()]
    parts = [_INTRO, "## The pass marks of the plan", _table(("Module", "Pass mark, fixed before measuring", "Where it stands", "Still missing"), plan)]
    for module in modules.values():
        parts += [
            f"## {module['name']}",
            "**What it covers**",
            _table(("What", "Count", "Counted from", "Remark"), [(c["what"], f"{c['count']:,}", f"`{c['counted_from']}`" if " " not in c["counted_from"] else c["counted_from"], c["note"]) for c in module["coverage"]]),
            "**What was measured**",
            _table(
                ("What", "Figure", "Data", "Scored", "Version scored", "Pass mark", "Result file", "Remark"),
                [
                    (m["what"], _figure(m), _data(m), m["scored"] or "-", _version(m), _mark(m), f"`{m['result_file'].rsplit('/', 1)[-1]}`" if m["result_file"] else "-", m["note"])
                    for m in module["accuracy"]
                ],
            ),
        ]
    sets = card["reference_data"]
    parts += [
        "## Reference data",
        "Every list the app relies on. No source read so far names an end date, so each \"look again by\" date is **our own choice**, with its reason. "
        "From that day on the tests warn and no release can be made until someone has looked at the source again. \"Checked by\" means a qualified person outside the team.",
        _table(
            ("Data", "Source", "In force from", "Rows", "Rows with their place in the source", "Ends, says the source", "Look again by", "Reason for that date", "Checked by", "Remark"),
            [
                (s["name"], s["source"], s["effective"], f"{s['rows']:,}", f"{s['rows_with_place']:,} ({s['place']})", s["expires_on"] or "not stated", s["review_by"], s["review_reason"], s["reviewed_by"], s["note"])
                for s in sets
            ],
        ),
        "Word lists that only help to recognise wording (rejection reasons, names, kinds of charges) are not in this table.",
        "## Result files not shown",
        _table(("File", "Why"), [(f"`{file}`", reason) for file, reason in card["result_files_left_out"].items()]),
    ]
    return "\n\n".join(parts) + "\n"


def _as_json(card: Dict[str, Any]) -> str:
    return json.dumps(card, ensure_ascii=False, indent=1) + "\n"


def _is(path: Path, text: str) -> bool:
    return path.is_file() and path.read_text(encoding="utf-8") == text


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Print and write the scorecard.")
    parser.add_argument("--check", action="store_true", help="write nothing; exit 1 when the files are stale or reference data has expired")
    parser.add_argument("--folder", type=Path, default=FOLDER, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    card = build()
    pages = {args.folder / MARKDOWN_PATH.name: render(card), args.folder / JSON_PATH.name: _as_json(card)}
    late = overdue(reference_sets(), date.today())
    if args.check:
        stale = [path.name for path, text in pages.items() if not _is(path, text)]
        for name in stale:
            print(f"STALE: {name}. Run python -m app.evaluation.scorecard and commit the result.")
        for one in late:
            print(f"EXPIRED: {one.name}, due {one.due}. {one.review_reason}")
        return 1 if stale or late else 0

    for path, text in pages.items():
        path.write_text(text, encoding="utf-8", newline="\n")
    print(pages[args.folder / MARKDOWN_PATH.name])
    for one in measurements():
        if one.changed_files:
            print(f"changed since {one.reader} ({one.key}): {', '.join(Path(name).name for name in one.changed_files)}")
    print("Reference data to look at again today: " + (", ".join(one.name for one in late) or "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
