#!/usr/bin/env python3
"""How many lines of a bill does Kadi read, for each kind of file a person may upload?

The bills are invented (scripts/synthetic_corpus/bill_formats.py), so this is not accuracy on real bills. A line counts
as read when its amount is right and its name is nearly right. Everything runs offline; it needs the OCR weights.

    python scripts/evaluate_bill_reading.py                      # the bills used for improving the reader
    python scripts/evaluate_bill_reading.py --split heldout --out docs/evaluation/bill-reading-result.json

--cache keeps what the OCR engine returned for each picture, so that a change to the rules after it is scored in seconds.
"""

import argparse
import hashlib
import json
import multiprocessing
import os
import re
import sys
import time
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
# At the end: in front, packages/kadi/tests would hide apps/api/tests from the test suite, which imports this file.
sys.path += [str(ROOT / "scripts"), str(ROOT / "packages" / "kadi")]

_SAME_NAME = 0.8


def _plain(name: str) -> str:
    """The letters and digits of a name. A date or serial number that the bill prints in front of it is not a mistake."""
    from kadi.line_items import without_leading_date

    return re.sub(r"[^a-z0-9]", "", re.sub(r"\(qty \d+\)", "", without_leading_date(name).lower()))


def compare(truth: List[Tuple[str, float]], read: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Which true lines were read, and which lines read are not on the bill. Each line read is used once."""
    left = [(i["item"], float(i["charged"])) for i in read]
    missed, wrong_amount = [], []
    found = 0
    for name, amount in truth:
        close = [(SequenceMatcher(None, _plain(name), _plain(n)).ratio(), k) for k, (n, _) in enumerate(left)]
        exact = [c for c in close if c[0] >= _SAME_NAME and abs(left[c[1]][1] - amount) < 0.01]
        if exact:
            left.pop(max(exact)[1])
            found += 1
        else:
            missed.append(f"{name} {amount:g}")
    for item in list(left):
        if any(SequenceMatcher(None, _plain(n), _plain(item[0])).ratio() >= _SAME_NAME for n, _ in truth):
            wrong_amount.append(f"{item[0]} {item[1]:g}")
            left.remove(item)
    return {"lines": len(truth), "read": found, "wrong_amount": wrong_amount, "extra": [f"{n} {a:g}" for n, a in left], "missed": missed}


class _CachedReader:
    def __init__(self, reader: Any, folder: Path) -> None:
        self._reader, self._folder = reader, folder

    def readtext(self, image: Any, **options: Any) -> List[Any]:
        key = hashlib.sha256(image.tobytes() + repr((image.shape, sorted(options.items()))).encode()).hexdigest()
        path = self._folder / f"{key}.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        result = [([[float(x), float(y)] for x, y in r[0]], r[1], float(r[2])) for r in self._reader().readtext(image, **options)]
        path.write_text(json.dumps(result), encoding="utf-8")
        return result


def read_one(job: Tuple[str, str, int, Optional[str]]) -> Dict[str, Any]:
    kind, split, seed, cache = job
    from kadi.line_items import extract_total_amount
    from kadi.ocr import ocr_parser
    from synthetic_corpus.bill_formats import make

    if cache and not hasattr(ocr_parser, "_uncached_reader"):
        ocr_parser._uncached_reader = ocr_parser._get_easyocr_reader
        ocr_parser._get_easyocr_reader = lambda languages=None: _CachedReader(lambda: ocr_parser._uncached_reader(languages), Path(cache))
    data, name, bill = make(kind, split, seed)
    started = time.monotonic()
    result = ocr_parser.parse_document(data, name)
    row = compare([(n, float(a)) for n, a in bill.truth], result["line_items"])
    row.update(
        kind=kind, seed=seed, seconds=round(time.monotonic() - started, 1), layout=bill.layout,
        total_right=abs(extract_total_amount(result["full_text_content"]) - bill.total) < 0.01,
        said_unread=bool(result["partial"] or not result["extraction_ok"]),
    )
    return row


def summarise(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out = []
    for kind in dict.fromkeys(r["kind"] for r in rows):
        mine = [r for r in rows if r["kind"] == kind]
        total: Counter = Counter()
        for r in mine:
            total.update(lines=r["lines"], read=r["read"], wrong_amount=len(r["wrong_amount"]), extra=len(r["extra"]))
        out.append({
            "kind": kind, "bills": len(mine), **total, "share_read": round(100 * total["read"] / total["lines"], 1),
            "totals_right": sum(r["total_right"] for r in mine),
            "lines_missing_without_saying_so": sum(r["lines"] - r["read"] for r in mine if not r["said_unread"]),
            "slowest_seconds": max(r["seconds"] for r in mine),
        })
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--split", choices=["dev", "heldout", "unseen_2"], default="dev")
    parser.add_argument("--bills", type=int, default=3, help="bills for each kind of file")
    parser.add_argument("--only", help="only kinds that contain this text")
    parser.add_argument("--jobs", type=int, default=5)
    parser.add_argument("--cache", help="folder for what the OCR engine returned")
    parser.add_argument("--show", action="store_true", help="list the lines that went wrong")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    os.environ.setdefault("OCR_TORCH_THREADS", "4")
    from synthetic_corpus.bill_formats import FORMATS

    jobs = [(k, args.split, s, args.cache) for k in FORMATS if not args.only or args.only in k for s in range(args.bills)]
    if args.cache:
        Path(args.cache).mkdir(parents=True, exist_ok=True)
    slow_first = sorted(jobs, key=lambda j: ("several" not in j[0], j[0].startswith("pdf")))
    with multiprocessing.get_context("spawn").Pool(args.jobs) as pool:
        rows = pool.map(read_one, slow_first, chunksize=1)
    order = {k: i for i, k in enumerate(FORMATS)}
    rows.sort(key=lambda r: (order[r["kind"]], r["seed"]))
    summary = summarise(rows)

    print("| Kind of file | Lines read | Wrong amount | Not on the bill | Totals right | Missing without a warning | Slowest |")
    print("|---|---|---|---|---|---|---|")
    for s in summary:
        print(f"| {s['kind']} | {s['read']}/{s['lines']} ({s['share_read']:g}%) | {s['wrong_amount']} | {s['extra']} | {s['totals_right']}/{s['bills']} "
              f"| {s['lines_missing_without_saying_so']} | {s['slowest_seconds']} s |")
    if args.show:
        for r in rows:
            for what in ("missed", "wrong_amount", "extra"):
                if r[what]:
                    print(f"{r['kind']} #{r['seed']} ({r['layout']}) {what}: " + "; ".join(r[what][:12]))
    if args.out:
        args.out.write_text(json.dumps({"split": args.split, "bills_per_kind": args.bills, "summary": summary, "bills": rows}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
