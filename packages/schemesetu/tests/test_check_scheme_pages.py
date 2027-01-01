"""The tool that compares official pages with the day they were read (ADR-085). All pages here are INVENTED; nothing goes online."""

import http.client
import io
import json
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import check_scheme_pages as tool  # noqa: E402
from schemesetu import source_pages  # noqa: E402
from schemesetu.thresholds import MJPJAY_ORDER_2023, PMJAY  # noqa: E402

READ, LATER = date(2026, 12, 29), date(2027, 3, 1)
PDF_URL, HTML_URL = MJPJAY_ORDER_2023.url, PMJAY.citations[0].url
RULE = "Every family of the invented district is covered from the first of March."
MORE = "The card is made at the help desk of each hospital and costs nothing at all."
HTML = f"<html><head><title>x</title><script>var n = '{'a' * 60}'</script></head><body><p>{RULE}</p><p>Visitors: 1201</p><div>{MORE}</div></body></html>".encode()


def page(kind, body=None, **more):
    return source_pages.Page(saved_as="a." + kind, kind=kind, fingerprint=tool.fingerprint(kind, body, READ) if body else None, **more)


def test_the_same_page_is_the_same_and_short_lines_like_counters_do_not_count():
    other = HTML.replace(b"Visitors: 1201", b"Visitors: 99 and a longer day").replace(b"<p>", b"\n <p class='new'>  ")
    assert tool.compare(page("html", HTML), other).result == "SAME"


def test_a_changed_missing_or_added_sentence_is_a_change():
    for body in (HTML.replace(b"first of March", b"first of April"), HTML.replace(f"<div>{MORE}</div>".encode(), b""),
                 HTML.replace(b"</body>", b"<p>Since January this page is replaced by the order of the same day.</p></body>")):
        assert tool.compare(page("html", HTML), body).result == "CHANGED"


def test_a_new_sentence_is_shown_to_the_maintainer():
    look = tool.compare(page("html", HTML), HTML.replace(b"first of March", b"first of April"))
    assert look.gone == 1 and look.new == [RULE.replace("March", "April")]


def test_a_page_with_nothing_of_the_old_one_is_for_a_person_to_judge():
    wall = b"<html><body><p>Please confirm that you are not a robot before you go on.</p></body></html>"
    assert tool.compare(page("html", HTML), wall).result is None
    assert tool.compare(page("pdf", b"%PDF-1.7 one"), wall).result is None


def test_a_pdf_is_compared_byte_for_byte():
    assert tool.compare(page("pdf", b"%PDF-1.7 one"), b"%PDF-1.7 one").result == "SAME"
    assert tool.compare(page("pdf", b"%PDF-1.7 one"), b"%PDF-1.7 two").result == "CHANGED"


def test_without_a_fingerprint_nothing_is_claimed():
    assert tool.compare(page("html"), HTML).result is None


def test_a_page_without_text_gives_no_fingerprint():
    with pytest.raises(tool.Problem):
        tool.fingerprint("html", b"<html><body><div id='root'></div></body></html>", READ)
    with pytest.raises(tool.Problem):
        tool.fingerprint("pdf", b"<html>moved</html>", READ)


# --- going online, with an opener that answers from memory -------------------------------------------------------------------

class Answer(io.BytesIO):
    status, headers = 200, {"Content-Type": "text/html; charset=utf-8"}


def site(answers):
    asked = []

    def open_(request, timeout):
        asked.append(request)
        body = answers.get(request.full_url, 404)
        if isinstance(body, Exception):
            raise body
        if isinstance(body, int):
            raise urllib.error.HTTPError(request.full_url, body, "x", {}, io.BytesIO())
        return Answer(body)
    return open_, asked


ROBOTS = "https://www.pib.gov.in/robots.txt"


def test_a_page_is_asked_for_once_without_saying_who_asks():
    open_, asked = site({HTML_URL: HTML})
    assert tool.fetch(HTML_URL, open_) == HTML
    assert [r.full_url for r in asked] == [ROBOTS, HTML_URL]
    sent = " ".join(f"{k}: {v}" for r in asked for k, v in r.header_items()).lower()
    assert "@" not in sent and "arogya" not in sent and "viraj" not in sent


def test_a_page_the_site_keeps_from_programs_is_not_asked_for():
    open_, asked = site({ROBOTS: b"User-agent: *\nDisallow: /PressReleasePage.aspx", HTML_URL: HTML})
    with pytest.raises(tool.Problem, match="by hand"):
        tool.fetch(HTML_URL, open_)
    assert [r.full_url for r in asked] == [ROBOTS]


@pytest.mark.parametrize("answer", [403, 500, urllib.error.URLError("no route"), TimeoutError(), http.client.IncompleteRead(b"x")])
def test_a_site_that_does_not_answer_is_not_a_change(answer):
    open_, _ = site({HTML_URL: answer})
    with pytest.raises(tool.Problem):
        tool.fetch(HTML_URL, open_)


@pytest.mark.parametrize("status", [404, 410])
def test_a_page_that_is_gone_is_told_apart(status):
    open_, _ = site({HTML_URL: status})
    assert tool.fetch(HTML_URL, open_) is None


def test_only_cited_pages_are_asked_for():
    open_, asked = site({})
    for url in ("https://example.com/x", "http://www.pib.gov.in/PressReleasePage.aspx?PRID=2116209", HTML_URL + "&more=1"):
        with pytest.raises(tool.Problem):
            tool.fetch(url, open_)
    assert asked == []


def test_a_redirect_to_another_site_or_to_plain_http_is_refused():
    rule = tool.SameSite()
    request = urllib.request.Request(HTML_URL)
    for target in ("https://elsewhere.example/PressReleasePage.aspx", "http://www.pib.gov.in/PressReleasePage.aspx", "https://www.pib.gov.in.example/"):
        with pytest.raises(tool.Problem):
            rule.redirect_request(request, io.BytesIO(), 302, "x", {}, target)
    assert rule.redirect_request(request, io.BytesIO(), 302, "x", {}, "https://www.pib.gov.in/PressReleseDetail.aspx").full_url.endswith("Detail.aspx")


def test_a_page_that_never_ends_is_refused():
    open_, _ = site({HTML_URL: b"x" * (tool.LARGEST + 1)})
    with pytest.raises(tool.Problem):
        tool.fetch(HTML_URL, open_)


# --- the command ---------------------------------------------------------------------------------------------------------------

@pytest.fixture
def record(tmp_path):
    """A copy of the real record in which only the order of 2023 has a fingerprint, from an invented file."""
    pages = {url: one.model_copy(update={"fingerprint": None, "compared": None}) for url, one in source_pages.read_record().items()}
    pages[PDF_URL].fingerprint = tool.fingerprint("pdf", b"%PDF-1.7 one", READ)
    path = tmp_path / "record.json"
    tool.write(pages, path)
    folder = tmp_path / "files"
    folder.mkdir()
    return path, folder, pages[PDF_URL].saved_as


def run(record, *args):
    return tool.main([*args, "--record", str(record[0])], today=date(2027, 4, 1))


def test_files_saved_by_hand_are_compared_and_nothing_is_written_without_being_asked(record, capsys):
    path, folder, name = record
    (folder / name).write_bytes(b"%PDF-1.7 two")
    before = path.read_bytes()
    assert run(record, "--from", str(folder), "--on", LATER.isoformat()) == 1  # something for a person to do
    assert "CHANGED" in capsys.readouterr().out and path.read_bytes() == before
    run(record, "--from", str(folder), "--on", LATER.isoformat(), "--write")
    assert json.loads(path.read_text(encoding="utf-8"))[PDF_URL]["compared"] == {"on": "2027-03-01", "of": "2026-12-29", "result": "CHANGED"}


def test_a_fingerprint_of_an_older_reading_is_not_compared_with(record, monkeypatch, capsys):
    path, folder, name = record
    (folder / name).write_bytes(b"%PDF-1.7 one")
    monkeypatch.setitem(tool.READ_ON, PDF_URL, LATER)
    assert run(record, "--from", str(folder), "--on", LATER.isoformat(), "--write") == 1
    assert "no fingerprint of the reading on 2027-03-01" in capsys.readouterr().out
    assert source_pages.read_record(path)[PDF_URL].compared is None


def test_the_same_file_resets_the_clock(record):
    path, folder, name = record
    (folder / name).write_bytes(b"%PDF-1.7 one")
    assert run(record, "--from", str(folder), "--on", LATER.isoformat(), "--write") == 0
    assert source_pages.read_record(path)[PDF_URL].compared == source_pages.Comparison(on=LATER, of=READ, result="SAME")


def test_a_page_that_changed_stays_changed_until_it_is_read_again(record):
    """Back to the old bytes a week later: a person should still look at why."""
    path, folder, name = record
    for body, day in ((b"%PDF-1.7 two", "2027-03-01"), (b"%PDF-1.7 one", "2027-03-08")):
        (folder / name).write_bytes(body)
        run(record, "--from", str(folder), "--on", day, "--write")
    assert source_pages.read_record(path)[PDF_URL].compared.result == "CHANGED"


def test_a_new_fingerprint_needs_a_reading_of_that_day(record, capsys):
    """Otherwise a changed page could be made to look unchanged without anyone reading it."""
    path, folder, name = record
    (folder / name).write_bytes(b"%PDF-1.7 two")
    assert run(record, "--from", str(folder), "--on", LATER.isoformat(), "--keep") == 1
    assert "retrieved_on" in capsys.readouterr().out
    assert source_pages.read_record(path)[PDF_URL].fingerprint == tool.fingerprint("pdf", b"%PDF-1.7 one", READ)
    assert run(record, "--from", str(folder), "--on", READ.isoformat(), "--keep") == 0
    kept = source_pages.read_record(path)[PDF_URL]
    assert kept.fingerprint == tool.fingerprint("pdf", b"%PDF-1.7 two", READ) and kept.compared is None


@pytest.mark.parametrize("url", [PDF_URL, HTML_URL])
def test_what_a_person_saw_can_be_noted_also_without_a_fingerprint(record, url):
    assert run(record, "--seen", "GONE", url, "--on", LATER.isoformat()) == 0
    seen = source_pages.read_record(record[0])[url].compared
    assert seen == source_pages.Comparison(on=LATER, of=tool.READ_ON[url], result="GONE")


def test_nobody_can_wave_a_page_through_as_the_same(record):
    """Who read the page again changes the day of the reading instead."""
    before = record[0].read_bytes()
    assert run(record, "--seen", "SAME", PDF_URL, "--on", LATER.isoformat()) == 2
    assert record[0].read_bytes() == before


def test_a_page_that_is_gone_cannot_be_kept_as_read(record, monkeypatch, capsys):
    monkeypatch.setattr(tool, "fetch", lambda url, open_: None)
    monkeypatch.setattr(tool, "PAUSE_SECONDS", 0)
    monkeypatch.setattr(tool, "READ_ON", dict.fromkeys(tool.READ_ON, date(2027, 4, 1)))
    before = record[0].read_bytes()
    assert run(record, "--fetch", "--keep") == 1
    assert "fingerprint kept" not in capsys.readouterr().out and record[0].read_bytes() == before


@pytest.mark.parametrize("day", ["2026-12-01", "2999-01-01"])
def test_a_day_before_the_reading_or_in_the_future_is_refused(record, day):
    before = record[0].read_bytes()
    assert run(record, "--seen", "CHANGED", PDF_URL, "--on", day) == 2
    assert record[0].read_bytes() == before


def test_a_cited_page_missing_from_the_record_is_named(record, capsys):
    pages = json.loads(record[0].read_text(encoding="utf-8"))
    del pages[PDF_URL]
    record[0].write_text(json.dumps(pages), encoding="utf-8")
    assert run(record) == 2 and PDF_URL in capsys.readouterr().out
