"""Item I1: every provision the module relies on has a saved source and a clause number in data/legal_sources."""

import re
from pathlib import Path

from bimanyay import tracker
from bimanyay.dated_rules import RULES

PACK = Path(__file__).resolve().parents[3] / "data" / "legal_sources"
README = (PACK / "README.md").read_text(encoding="utf-8")
ROWS = {m.group(1): m.group(0) for m in re.finditer(r"^\| `([a-z0-9_]+)` \|.*$", README, re.M)}
SAVED = dict(reversed(line.split("  ")) for line in (PACK / "sha256.txt").read_text(encoding="utf-8").splitlines())


def test_every_rule_and_deadline_has_a_row_with_a_saved_file_and_a_page():
    needed = {rule.id for rule in RULES} | {"grievance_officer", "bima_bharosa", "ombudsman_filing", "ombudsman_award"}
    assert needed - ROWS.keys() == set()
    for key in needed:
        files = re.findall(r"`([\w-]+\.(?:pdf|html))`", ROWS[key])
        assert files and all(name in SAVED for name in files), key
        assert re.search(r"(paragraph|clause|rule|item|code|section)s? ", ROWS[key], re.I), key


def test_the_hashes_are_whole():
    assert SAVED and all(re.fullmatch(r"[0-9a-f]{64}", value) for value in SAVED.values())


def test_no_deadline_rests_on_the_code_itself():
    for _, _, source in tracker._TIER_RULES.values():
        assert "tracker.py" not in source and "per code comment" not in source and "not read" not in source
