"""A policy as a PDF: page numbers, and two columns that Kadi's layout reads across (plan item I5, ADR-066). Invented text."""

import fitz

from kadi.ocr.ocr_parser import parse_document
from kadi.policy_document import PolicyPage
from policy_samples import sample
from test_policy_clause_finder import found, not_found, text_of


def _pages(columns_by_page):
    """Each page is a list of (x, lines)."""
    doc = fitz.open()
    for columns in columns_by_page:
        page = doc.new_page()
        for x, lines in columns:
            for row, text in enumerate(lines):
                page.insert_text((x, 60 + 14 * row), text, fontsize=8)
    data = doc.tobytes()
    doc.close()
    parsed = parse_document(data, "policy.pdf")
    assert parsed["extraction_ok"]
    return [PolicyPage(n, text) for n, text in enumerate(parsed["page_texts"], start=1)]


def test_the_page_of_a_clause_in_a_pdf():
    pages = _pages([[(50, p.text.splitlines())] for p in sample("asha_health")])
    clause = found(pages, "Clause 7.1 (Disclosure of Information)")
    assert [p.page for p in clause.passages] == [4, 5]
    assert text_of(clause).endswith("know and could not have known.")


def test_two_columns_in_a_pdf_are_not_quoted():
    left = [t for n in range(1, 9) for t in (f"7.{n} Left heading of the page", "and some words that follow it")]
    right = [t for n in range(1, 9) for t in (f"9.{n} Right heading of the page", "and other words that follow it")]
    result = not_found(_pages([[(40, left), (320, right)]]), "Clause 7.3")
    assert result.reason == "columns_mixed" and result.mentioned_on == [1]


def test_a_text_file_has_no_pages():
    assert parse_document(b"7.1 Disclosure", "policy.txt")["page_texts"] == []
