"""The yearly reload of NPPA's prices (plan item M7, ADR-080). Every order, medicine and price here is INVENTED."""

import copy
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import import_nppa_prices as importer  # noqa: E402
import nppa_draft_orders as draft  # noqa: E402
import nppa_list_changes as changes  # noqa: E402

pymupdf = draft.pdf_library()

HEADER = ["Sl. No.", "Medicines", "Dosage form and strength", "Unit", "Ceiling price (w.e.f. 1.4.2027)", "Existing S.O.", "Date"]
REVISED = ["Sl. No.", "Medicines", "Dosage form & strength", "Unit", "Ceiling Price under NLEM", "Revised Ceiling price", "Review", "Existing SO number"]


def _order(path, so, day, header, rows, *, words="", in_force="with effect from 1st April, 2027"):
    """A PDF with the lines of a table, as the Gazette prints it: number and date first, then the ruled rows."""
    with pymupdf.open() as document:
        page = document.new_page(width=900, height=700)
        page.insert_text((40, 40), f"New Delhi, the {day}")
        page.insert_text((40, 55), f"S.O. {so}(E).-In exercise of powers the prices below are fixed {in_force}. {words}")
        width = 820 / len(header)
        for i, cells in enumerate([header, *rows]):
            top = 90 + 30 * i
            for j, cell in enumerate(cells):
                left, right = 40 + j * width, 40 + (j + 1) * width
                for a, b in (((left, top), (right, top)), ((left, top + 30), (right, top + 30)), ((left, top), (left, top + 30)), ((right, top), (right, top + 30))):
                    page.draw_line(a, b, width=0.5)
                page.insert_text((43 + j * width, top + 15), cell, fontsize=5)
        document.save(path)


def _rows(*rows):
    return [[f"{n}.", *row, "1575(E)", "25-03-2026"] for n, row in enumerate(rows, 1)]


@pytest.fixture
def folder(tmp_path):
    _order(tmp_path / "so-7001.pdf", 7001, "24th March, 2027", HEADER, _rows(
        ("Inventol", "Tablet 500 mg", "1 Tablet", "1.02"), ("Inventol", "Tablet 650 mg", "1 Tablet", "2.04"), ("Madeupine", "Capsule 250 mg", "1 Capsule", "9.99")))
    _order(tmp_path / "so-7002.pdf", 7002, "3rd May, 2027", REVISED, [
        ["1.", "Madeupine", "Capsule 250 mg", "1 Capsule", "9.99", "8.50", "file 1", "7001(E) dated 24.03.2027 Sl. No. 3"]], in_force="as below")
    return tmp_path


# --- a draft of the order table -----------------------------------------------------------------


def test_a_new_order_is_described_from_its_own_pages(folder):
    first, second = draft.describe(folder / "so-7001.pdf"), draft.describe(folder / "so-7002.pdf")
    assert (first["so"], first["date"], first["effective_from"]) == ("7001", "2027-03-24", "2027-04-01")
    assert (first["rows"], first["columns"], first["price_column"], first["kind"]) == (3, 7, 5, "ceilings")
    assert (second["so"], second["date"], second["effective_from"]) == ("7002", "2027-05-03", None)
    assert (second["rows"], second["columns"], second["price_column"], second["replaces_column"], second["kind"]) == (1, 8, 6, 8, "revision")


def test_a_draft_says_what_a_person_must_read(tmp_path):
    with pymupdf.open() as scan:
        scan.new_page()
        scan.save(tmp_path / "scan.pdf")
    _order(tmp_path / "caps.pdf", 7003, "1st June, 2027", ["Sl. No.", "Name of Manufacturer"], [["1.", "Invented Works"]], words="This order names the makers whose packs were looked at. " * 3)
    lines = draft.draft(tmp_path)
    assert any("scan.pdf" in line and "no text" in line for line in lines)
    assert any("caps.pdf" in line and "no table with ceiling prices" in line for line in lines)


def test_a_missing_serial_number_is_named_not_counted_over(tmp_path):
    rows = _rows(("Inventol", "Tablet 500 mg", "1 Tablet", "1.02"), ("Inventol", "Tablet 650 mg", "1 Tablet", "2.04"))
    rows[1][0] = "3."
    _order(tmp_path / "so-7001.pdf", 7001, "24th March, 2027", HEADER, rows)
    found = draft.describe(tmp_path / "so-7001.pdf")
    assert found["doubt"] and "1, 3" in found["doubt"]


# --- from the drafted table to the list ---------------------------------------------------------


@pytest.fixture
def next_year(folder, monkeypatch):
    """The readings file as it would look in April 2027, filled from the draft."""
    described = [draft.describe(folder / f"so-{so}.pdf") for so in ("7001", "7002")]
    readings = importer.readings
    monkeypatch.setattr(readings, "ORDERS", [readings.order(**{k: v for k, v in one.items() if k not in ("doubt", "file")}) for one in described])
    for name in ("HAND_READ", "HAND_READ_ORDERS", "NO_PRICE"):
        monkeypatch.setattr(readings, name, [])
    for name in ("NAMES", "SAME_WORDS", "MORE_STRENGTHS"):
        monkeypatch.setattr(readings, name, {})
    return folder


def test_the_drafted_table_loads_the_new_prices(next_year):
    content, problems = importer.build(next_year)
    assert problems == []
    assert {(r["name"], r["strength"]): r["price"] for r in content["rows"]} == {
        ("Inventol", "500 mg"): "1.02", ("Inventol", "650 mg"): "2.04", ("Madeupine", "250 mg"): "8.50"}
    assert content["orders"][0]["effective_from"] == "2027-04-01"


def test_a_note_about_last_year_s_order_stops_the_import(next_year, monkeypatch):
    """Serial numbers change every year: an old one would silently miss its row, or hit another."""
    monkeypatch.setattr(importer.readings, "MORE_STRENGTHS", {("1575", 287): (["Injection 40mg/0.4mL"], [])})
    monkeypatch.setattr(importer.readings, "SAME_WORDS", {"inventolum": ("inventol", "S.O. 1575(E) Sl. No. 17"), "madeupin": ("madeupine", "S.O. 7001(E) Sl. No. 1")})
    _, problems = importer.build(next_year)
    assert any("MORE_STRENGTHS" in p and "287" in p for p in problems)
    assert any("SAME_WORDS" in p and "inventolum" in p for p in problems) and any("SAME_WORDS" in p and "madeupin" in p for p in problems)


# --- the new list beside the old one ------------------------------------------------------------


def _list(prices, in_force="2026-04-01"):
    return {"orders": [{"number": "S.O. 1(E)", "date": in_force, "effective_from": in_force, "rows": len(prices)}], "hand_read": [], "rows": [
        {"order": "S.O. 1(E)", "serial": i, "name": name, "form": "Tablet", "strength": strength, "unit": "1 Tablet", "price": price}
        for i, (name, strength, price) in enumerate(prices, 1)]}


OLD = [(f"Medicine {c}", "500 mg", f"{10 * n}.00") for n, c in enumerate("ABCDEFGHIJ", 1)]


def test_prices_that_moved_with_the_others_are_only_counted():
    new = [(n, "500mg", f"{float(p) * 1.017:.2f}") for n, _, p in OLD]
    found = changes.compare(_list(OLD), _list(new, "2027-04-01"))
    assert found["same_row"] == 10 and found["usual_change"] == pytest.approx(1.7, abs=0.02)
    assert not found["unusual"] and not found["gone"] and not found["new"]


def test_a_price_that_moved_alone_and_rows_that_came_or_went_are_named():
    new = [(n, s, f"{float(p) * 1.017:.2f}") for n, s, p in OLD]
    new[2] = ("Medicine C", "500 mg", "305.10")  # a decimal point lost
    new[5] = ("Medicine Z", "500 mg", "61.02")
    found = changes.compare(_list(OLD), _list(new, "2027-04-01"))
    assert [(o["name"], o["price"], n["price"]) for o, n in found["unusual"]] == [("Medicine C", "30.00", "305.10")]
    assert [r["name"] for r in found["gone"]] == ["Medicine F"] and [r["name"] for r in found["new"]] == ["Medicine Z"]
    page = "\n".join(changes.as_page(found, _list(OLD), _list(new, "2027-04-01")))
    assert "305.10" in page and "Medicine F" in page and "Medicine Z" in page and "1.70%" in page


def test_a_rounding_step_of_a_small_price_is_not_unusual():
    old = OLD + [("Medicine K", "5 mg", "0.12")]
    new = [(n, s, f"{float(p) * 1.017:.2f}") for n, s, p in OLD] + [("Medicine K", "5 mg", "0.13")]
    assert not changes.compare(_list(old), _list(new))["unusual"]


def test_the_same_list_has_no_change():
    found = changes.compare(_list(OLD), copy.deepcopy(_list(OLD)))
    assert found["usual_change"] == 0 and found["same_price"] == 10 and not found["unusual"]


def test_sentences_with_the_old_figures_are_found(tmp_path):
    (tmp_path / "copy.ts").write_text('a\n"In force since 1 April 2026"\n"The list has 10 ceilings"\n', encoding="utf-8")
    new = _list(OLD[:9], "2027-04-01")
    assert changes.old_figures(_list(OLD), new, [tmp_path]) == [(tmp_path / "copy.ts", 2), (tmp_path / "copy.ts", 3)]


def test_the_date_words_are_read():
    assert draft.day_of("the 25th March, 2026") == date(2026, 3, 25) and draft.day_of("01st April, 2027") == date(2027, 4, 1)
    assert draft.day_of("1.4.2027 with WPI") == date(2027, 4, 1) == draft.day_of("01.04.2027, as under")
    assert draft.day_of("soon") is None
