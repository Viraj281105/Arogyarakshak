"""The scorecard (plan items F4 and F2, ADR-071): it must not go stale, and a figure must always say what it is."""

import copy
import json
import warnings
from dataclasses import replace
from datetime import date, timedelta

import pytest

from app.evaluation import scorecard, scorecard_accuracy
from app.evaluation.reference_sets import data_files, overdue, reference_sets
from app.evaluation.scorecard_accuracy import (
    KNOWN,
    NOT_ACCURACY_FILES,
    NOT_MEASURED,
    PLAN_MARKS,
    UNSEEN_ONCE,
    Limit,
    Measurement,
    is_met,
    measurements,
)
from app.evaluation.scorecard_coverage import MODULES, coverage
from app.evaluation.scored_readers import ROOT, changed_files, scored_readers

REGENERATE = "run `python -m app.evaluation.scorecard` from apps/api and commit docs/evaluation/scorecard.*"


@pytest.fixture(scope="module")
def card():
    return scorecard.build()


@pytest.fixture(scope="module")
def measured():
    return measurements()


# --- The committed files ---------------------------------------------------------------------------------------------
def test_the_committed_scorecard_is_what_the_command_produces(card):
    assert scorecard.MARKDOWN_PATH.read_text(encoding="utf-8") == scorecard.render(card), REGENERATE
    assert json.loads(scorecard.JSON_PATH.read_text(encoding="utf-8")) == card, REGENERATE


def test_the_command_writes_both_files_and_notices_a_stale_one(tmp_path, capsys):
    assert scorecard.main(["--check", "--folder", str(tmp_path)]) == 1
    assert scorecard.main(["--folder", str(tmp_path)]) == 0
    assert scorecard.main(["--check", "--folder", str(tmp_path)]) == 0
    page = tmp_path / "scorecard.md"
    page.write_text(page.read_text(encoding="utf-8").replace("not measured", "0"), encoding="utf-8")
    assert scorecard.main(["--check", "--folder", str(tmp_path)]) == 1
    assert "# Scorecard" in capsys.readouterr().out




# --- Every figure says what it is ------------------------------------------------------------------------------------
def test_every_named_file_exists(measured):
    for m in measured:
        for name in [m.result_file, m.data_set, *(file for file, _ in m.quotes)]:
            if name:
                assert (ROOT / name).is_file(), f"{m.key}: {name}"


def test_every_figure_copied_from_a_page_still_stands_there(measured):
    marks = [(mark.module, text) for mark in PLAN_MARKS for text in mark.quotes]
    copied = [(m.key, file, text) for m in measured for file, text in m.quotes]
    copied += [(module, scorecard_accuracy.PLAN, text) for module, text in marks]
    assert copied
    for key, file, text in copied:
        page = " ".join((ROOT / file).read_text(encoding="utf-8").split())
        assert " ".join(text.split()) in page, f"{key}: not found in {file}: {text}"


def test_every_measurement_is_complete(measured):
    assert len({m.key for m in measured}) == len(measured)
    for m in measured:
        assert m.standing in (UNSEEN_ONCE, KNOWN, NOT_MEASURED), m.key
        if m.standing == NOT_MEASURED:
            assert not m.figures and m.met is None and m.gap, m.key
            continue
        assert m.figures and m.items and m.origin in ("invented", "real") and m.scored and m.reader and m.result_file, m.key
        assert (m.met is None) == (not m.limits), m.key


def test_known_data_never_meets_a_pass_mark(measured):
    """A pass mark is for data the reader has not seen. A known set can show a fault, never a pass."""
    assert all(m.met is None for m in measured if m.standing == KNOWN)
    seen = next(m for m in measured if m.standing == KNOWN)
    with pytest.raises(ValueError):
        replace(seen, limits=(Limit("recall", 0.99, at_least=0.8),))


def test_a_figure_and_its_label_stand_in_the_same_cell(card):
    page = scorecard.render(card)
    rows = {m["key"]: m for module in card["modules"].values() for m in module["accuracy"]}
    for m in rows.values():
        cells = [cell for line in page.splitlines() if line.startswith(f"| {m['what']} |") for cell in line.split("|")]
        for figure in m["figures"]:
            assert any(figure in cell and f"**{m['standing']}**" in cell for cell in cells), m["key"]


def test_a_missing_measurement_says_so_and_is_never_zero(card):
    for name in ("dawacheck", "schemesetu", "daavisetu"):
        missing = [m for m in card["modules"][name]["accuracy"] if m["standing"] == NOT_MEASURED]
        assert missing and all(m["figures"] == [] and m["met"] is None for m in missing)
    lines = [line for line in scorecard.render(card).splitlines() if line.startswith("| ") and line.split("|")[2].strip() == f"**{NOT_MEASURED}**"]
    assert len(lines) == sum(m["standing"] == NOT_MEASURED for module in card["modules"].values() for m in module["accuracy"])


def test_every_result_file_is_shown_or_left_out_with_a_reason(measured):
    """A new result file cannot be forgotten, and a bad result cannot be left out quietly."""
    shown = {m.result_file for m in measured} | {file for m in measured for file, _ in m.quotes}
    found = {p.relative_to(ROOT).as_posix() for p in (ROOT / "docs" / "evaluation").glob("*.json")} - {"docs/evaluation/scorecard.json"}
    assert found - shown == set(NOT_ACCURACY_FILES), "show the new result in scorecard_accuracy.py, or name it in NOT_ACCURACY_FILES with the reason"
    assert all(NOT_ACCURACY_FILES.values())


def test_every_held_out_set_is_reported_on_its_own(measured):
    letters = [m for m in measured if m.key.startswith("letters_")]
    scored_once = [m for m in letters if m.standing == UNSEEN_ONCE]
    assert len({m.data_set for m in scored_once}) == len(scored_once) == 11
    assert [m.key for m in scored_once if m.met] == ["letters_heldout11"]
    assert next(m for m in measured if m.key == "masking").met is False


def test_the_scorecard_scores_nothing_itself():
    """A spent set must not be scored again, so the scorecard only reads result files."""
    folder = ROOT / "apps" / "api" / "app" / "evaluation"
    for name in ("scorecard.py", "scorecard_accuracy.py", "scored_readers.py"):
        code = "\n".join(line for line in (folder / name).read_text(encoding="utf-8").splitlines() if line.lstrip().startswith(("import ", "from ")))
        for scorer in ("denial_extraction", "evaluation.masking", "bill_lines", "evaluation.runner", "kadi", "load_dataset"):
            assert scorer not in code, f"{name} uses {scorer}"


def test_the_page_may_say_that_everything_is_invented(measured, card):
    """When the first real document is measured, the warning at the top of the page has to change with it."""
    assert {m.origin for m in measured if m.standing != NOT_MEASURED} == {"invented"}
    assert "Every figure here comes from invented documents" in scorecard.render(card)


def test_the_figures_are_those_of_the_evaluation_pages(measured):
    by_key = {m.key: m for m in measured}
    assert by_key["letters_heldout11"].figures == ("recall 84.6%", "wrong values 1.5%")
    assert by_key["letters_heldout10"].figures == ("recall 82.1%", "wrong values 4.3%")
    assert by_key["papers_policy_schedule_test2"].figures == ("recall 77.6%", "wrong values 0.0%")
    assert by_key["papers_discharge_summary_test2"].figures == ("recall 71.1%", "wrong values 4.8%")
    assert by_key["papers_prescription_test2"].figures == ("recall 92.9%", "wrong values 0.0%", "medicine lines right 69.0%", "lines left out 1")
    assert by_key["masking"].figures == ("missed 29.2%", "needed content lost 0.3%")
    assert "lines read 76.5% (771 of 1008)" in by_key["bill_reading_codes"].figures


def test_the_limits_decide_and_not_a_typed_word():
    assert is_met((Limit("recall", 0.846, at_least=0.80), Limit("wrong", 0.015, at_most=0.03)))
    assert not is_met((Limit("recall", 0.846, at_least=0.80), Limit("wrong", 0.031, at_most=0.03)))
    assert is_met((Limit("recall", 0.80, at_least=0.80),))
    assert is_met(()) is None


# --- Readers changed after their score -------------------------------------------------------------------------------
def test_a_reader_changed_after_its_score_is_reported(measured, card):
    by_key = {m.key: m for m in measured}
    for key in ("letters_heldout11", "masking", "letter_figures"):
        assert by_key[key].changed_since is True, key
    lines = [line for line in scorecard.render(card).splitlines() if line.startswith(f"| {by_key['letters_heldout11'].what} |")]
    assert len(lines) == 1 and "changed since" in lines[0] and "no unseen score" in lines[0]


def test_changed_files_sees_a_change_a_new_file_and_a_lost_one(tmp_path):
    (tmp_path / "reader").mkdir()
    (tmp_path / "reader" / "a.py").write_bytes(b"x = 1\n")
    (tmp_path / "reader" / "b.py").write_bytes(b"y = 1\n")
    record = {"paths": ["reader"], "files": {"reader/a.py": "a60e85f2f4a9", "reader/b.py": "0" * 12, "reader/c.py": "1" * 12}}
    from app.evaluation.scored_readers import git_blob_id

    record["files"]["reader/a.py"] = git_blob_id(b"x = 1\n")[:12]
    assert changed_files(record, tmp_path) == ["reader/b.py", "reader/c.py"]
    (tmp_path / "reader" / "d.py").write_bytes(b"")
    (tmp_path / "reader" / "a.py").write_bytes(b"x = 1\r\n")  # a Windows checkout is not a change
    assert changed_files(record, tmp_path) == ["reader/b.py", "reader/c.py", "reader/d.py"]


def test_the_file_ids_are_the_ones_git_uses():
    from app.evaluation.scored_readers import git_blob_id

    assert git_blob_id(b"") == "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
    assert git_blob_id(b"hello\n") == "ce013625030ba8dba906f756967f9e9ca394464a"


def test_every_scored_reader_is_used(measured):
    assert {m.reader_key for m in measured if m.reader_key} == set(scored_readers())


# --- Coverage --------------------------------------------------------------------------------------------------------
def test_coverage_is_counted_for_every_module():
    rows = coverage()
    assert set(rows) == set(MODULES)
    for module, counts in rows.items():
        assert counts, module
        assert all(isinstance(c.count, int) and c.count >= 0 and c.counted_from for c in counts), module


def test_coverage_follows_the_code(monkeypatch):
    from dawacheck import reference_table

    before = {c.what: c.count for c in coverage()["dawacheck"]}
    table = reference_table.current_table()
    invented = reference_table.row_from_record({"name": "Inventedol", "strength": "5 mg", "form": "Tablet", "unit": "1 Tablet", "price": "1.00"})
    unreadable = reference_table.row_from_record({"name": "Unreadol", "strength": "", "form": "Tablet", "unit": "1 Tablet", "price": "1.00"})
    more = reference_table.ReferenceTable((*table.rows, invented, unreadable))
    monkeypatch.setattr(reference_table, "current_table", lambda: more)
    after = {c.what: c.count for c in coverage()["dawacheck"]}
    assert {what: after[what] - before[what] for what in before} == {
        "Medicines with an NPPA ceiling": 2, "Of these, rows a bill can be compared with": 1, "Different ingredients": 2,
        "Forms (tablet, capsule, ...)": 0, "Prescription short forms explained": 0,
    }


# --- Reference data (F2) ---------------------------------------------------------------------------------------------
def test_overdue_reference_data_is_announced():
    """A warning here, so an unrelated change is not blocked; ``scripts/release/data-dates.mjs`` stops the release."""
    late = overdue(reference_sets(), date.today())
    if late:
        warnings.warn("look at the source again, then update the data or its date: " + "; ".join(f"{s.name} ({s.due})" for s in late), stacklevel=1)


def test_the_expiry_check_can_fail():
    sets = reference_sets()
    first = min(s.due for s in sets)
    assert not overdue(sets, first - timedelta(days=1))
    assert overdue(sets, first)
    assert len(overdue(sets, date(2100, 1, 1))) == len(sets)
    medicines = next(s for s in sets if s.key == "nppa_ceilings")
    assert overdue([medicines], date(2027, 4, 1)) and not overdue([medicines], date(2027, 3, 31))


def test_an_expiry_in_the_source_wins_over_our_own_date():
    one = reference_sets()[0]
    assert replace(one, expires_on=one.review_by - timedelta(days=5)).due == one.review_by - timedelta(days=5)
    assert replace(one, expires_on=one.review_by + timedelta(days=5)).due == one.review_by


def test_every_reference_set_is_complete():
    sets = reference_sets()
    assert len({s.key for s in sets}) == len(sets)
    for s in sets:
        assert s.source and s.effective and s.place and s.review_reason, s.key
        assert s.rows > 0 and 0 <= s.rows_with_place <= s.rows, s.key
        assert all((ROOT / f).is_file() for f in s.files), s.key


def test_the_tax_date_is_the_one_the_package_states():
    from dawacheck.reference_data import MEDICINE_GST_BASIS

    assert next(s for s in reference_sets() if s.key == "medicine_gst").effective == "2025-09-22" and "22 September 2025" in MEDICINE_GST_BASIS


def test_every_data_file_of_the_packages_is_listed():
    named = {f for s in reference_sets() for f in s.files}
    assert data_files() <= named, "add the new data file to reference_sets.py with its source and a date"


def test_nobody_is_named_as_a_reviewer_without_a_record_in_the_code(card):
    """The code records no reviewer today. When it does, this test is changed together with the name."""
    assert {row["reviewed_by"] for row in card["reference_data"]} == {"nobody yet"}
    assert scorecard.render(card).count("nobody yet") >= len(card["reference_data"])


def test_dates_are_shown_as_ours_when_the_source_names_none(card):
    for row in card["reference_data"]:
        assert row["expires_on"] is None or row["expires_on"] <= row["due"]
    assert "our own choice" in scorecard.render(card)


def test_a_wrong_measurement_is_refused():
    with pytest.raises(ValueError):
        Measurement(key="x", module="kadi", what="x", standing="great")
    with pytest.raises(ValueError):
        Measurement(key="x", module="kadi", what="x", standing=NOT_MEASURED, figures=("0%",))
    with pytest.raises(ValueError):
        Measurement(key="x", module="kadi", what="x", standing=UNSEEN_ONCE, figures=("90%",))


def test_building_twice_changes_nothing(card):
    kept = copy.deepcopy(card)
    scorecard.render(card)
    assert card == kept


@pytest.mark.parametrize("address, late", [("MJPJAY_ORDER_2025", {"scheme_criteria", "mjpjay_treatments"}), ("SENIOR_CARD_FAQ", {"scheme_criteria"})])
def test_a_scheme_page_found_changed_stops_a_release_at_once(monkeypatch, address, late):
    """ADR-085: the release check reads these dates, so a changed page is due on the day it was found."""
    from schemesetu import source_pages, thresholds

    citation = getattr(thresholds, address)
    day = date.fromisoformat(citation.retrieved_on)
    assert not late & {one.key for one in overdue(reference_sets(), day)}
    page = source_pages.PAGES[citation.url].model_copy(update={"compared": source_pages.Comparison(on=day, of=day, result="CHANGED")})
    monkeypatch.setitem(source_pages.PAGES, citation.url, page)
    assert late <= {one.key for one in overdue(reference_sets(), day)}
