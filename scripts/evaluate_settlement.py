"""Runs the settlement explainer test (docs/evaluation/settlement-explainer.md). Offline, invented bills only.

    PYTHONPATH=apps/api python scripts/evaluate_settlement.py --seed 1 [--bills 400] [--out result.json]
"""

import argparse
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "apps" / "api"))

from app.evaluation.settlement import cells, evaluate_cell  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--bills", type=int, default=400)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--out", type=pathlib.Path)
    args = parser.parse_args()
    with ProcessPoolExecutor(args.workers) as pool:
        jobs = [pool.submit(evaluate_cell, args.seed, *cell, args.bills) for cell in cells()]
        rows = [job.result() for job in jobs]
    report = {"seed": args.seed, "data": "invented bills", "cells": rows}
    if args.out:
        args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for r in rows:
        print(json.dumps(r))


if __name__ == "__main__":
    main()
