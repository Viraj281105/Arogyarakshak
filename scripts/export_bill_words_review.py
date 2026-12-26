"""Writes the Hindi and Marathi bill words to a sheet that native speakers can check (ADR-049).

Usage: PYTHONPATH=packages/kadi python scripts/export_bill_words_review.py
"""

import csv
import io
import pathlib

from kadi import bill_words as words

OUT = pathlib.Path(__file__).resolve().parents[1] / "docs" / "validation" / "bill-words-review-sheet.csv"
_GROUPS = (
    ("charge", words._CHARGES), ("other word", words._WORDS), ("total or label", words._LABELS), ("discount or payment", words._ADJUSTMENTS),
    ("person", words._PEOPLE), ("place", words._PLACES), ("including or excluding", words._COMES_FIRST), ("left out of the reading", {"": words._FILLERS}),
)


def render() -> str:
    out = io.StringIO()
    sheet = csv.writer(out, lineterminator="\n")
    sheet.writerow(["group", "read in English as", "written on the bill", "hindi_ok", "marathi_ok", "other_meaning", "missing_words", "reviewer_notes"])
    for group, entries in _GROUPS:
        for english, written in entries.items():
            sheet.writerow([group, english, written.replace("|", ", "), "", "", "", "", ""])
    return out.getvalue()


if __name__ == "__main__":
    OUT.write_text(render(), encoding="utf-8-sig", newline="\n")
    print(f"wrote {OUT.name}")
