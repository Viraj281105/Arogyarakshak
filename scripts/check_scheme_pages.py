"""Compare the official pages SchemeSetu cites with how they were on the day they were read (ADR-085).

    python scripts/check_scheme_pages.py                                  list the pages and their dates; goes nowhere
    python scripts/check_scheme_pages.py --fetch [--write]                ask each site once for its page and compare
    python scripts/check_scheme_pages.py --from FOLDER --on DAY [--write] compare files saved by hand on that day
    python scripts/check_scheme_pages.py --seen CHANGED|GONE URL          note what a person saw in a browser
    ... --keep                                                            store a new fingerprint, after reading the page again

Only a maintainer runs this, by hand. The app, its tests and CI never do. `--fetch` asks only for the cited addresses, over verified
TLS, one request each, and not for a page that the site's robots.txt keeps from programs. The way to work: docs/operations/scheme-pages.md.
Exit status: 0 nothing to do, 1 a person should look at something, 2 wrong use.
"""

import argparse
import hashlib
import http.client
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import urllib.robotparser
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages" / "schemesetu"))
from schemesetu import source_pages  # noqa: E402
from schemesetu.source_pages import Comparison, Fingerprint, Page  # noqa: E402

READ_ON = {c.url: date.fromisoformat(c.retrieved_on) for c in source_pages.CITED}
LARGEST = 30 * 1024 * 1024
LONG_LINE = 40  # shorter lines are menus, dates and visitor counters
PAUSE_SECONDS = 5
AGENT = "Mozilla/5.0 (compatible; page-change-check)"


class Problem(Exception):
    """Nothing can be said about the page; the text says why and what to do."""


class Look(NamedTuple):
    result: Optional[str]  # None: a person has to judge
    gone: int = 0
    new: List[str] = []


# --- what a page says --------------------------------------------------------------------------------------------------------

class _Text(HTMLParser):
    _INLINE = {"a", "b", "strong", "i", "em", "u", "span", "font", "sup", "sub", "small", "abbr", "mark"}
    _HIDDEN = {"script", "style", "noscript", "template", "title"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: List[str] = []
        self._hidden = 0

    def handle_starttag(self, tag, attrs):
        self._hidden += tag in self._HIDDEN
        if tag not in self._INLINE:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self._HIDDEN:
            self._hidden = max(0, self._hidden - 1)
        if tag not in self._INLINE:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self._hidden:
            self.parts.append(re.sub(r"\s+", " ", data))


def long_lines(body: bytes) -> Dict[str, str]:
    """The long lines of text on a web page, by the start of their hash."""
    named = re.search(rb"charset=[\"']?([\w-]+)", body[:4096])
    try:
        text = body.decode(named.group(1).decode() if named else "utf-8", "replace")
    except LookupError:
        text = body.decode("utf-8", "replace")
    parser = _Text()
    parser.feed(text)
    parser.close()
    lines = (re.sub(r"\s+", " ", unicodedata.normalize("NFKC", line)).strip() for line in "".join(parser.parts).split("\n"))
    return {hashlib.sha256(line.encode()).hexdigest()[:16]: line for line in lines if len(line) >= LONG_LINE}


def fingerprint(kind: str, body: bytes, of: date) -> Fingerprint:
    if kind == "address":
        return Fingerprint(of=of)
    if kind == "pdf":
        if not body.startswith(b"%PDF"):
            raise Problem("this is not a PDF")
        return Fingerprint(of=of, sha256=hashlib.sha256(body).hexdigest())
    lines = long_lines(body)
    if not lines:
        raise Problem("the page has no text without its scripts: save it from a browser")
    return Fingerprint(of=of, lines=sorted(lines))


def compare(page: Page, body: bytes) -> Look:
    if page.fingerprint is None:
        return Look(None)
    if page.kind == "address":
        return Look("SAME")
    if page.kind == "pdf":
        if not body.startswith(b"%PDF"):
            return Look(None)
        return Look("SAME" if hashlib.sha256(body).hexdigest() == page.fingerprint.sha256 else "CHANGED")
    now, then = long_lines(body), set(page.fingerprint.lines or ())
    if not then & set(now):
        return Look(None)  # a notice, a login or a question for robots: not the page at all, or all of it is new
    gone, new = then - set(now), [line for key, line in now.items() if key not in then]
    return Look("CHANGED" if gone or new else "SAME", len(gone), new)


# --- asking a site -------------------------------------------------------------------------------------------------------------

class SameSite(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old, new = urlsplit(req.full_url), urlsplit(newurl)
        if new.scheme != "https" or new.netloc != old.netloc:
            raise Problem(f"the site sends the request on to {new.scheme}://{new.netloc}: look at the page by hand")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _get(url: str, open_: Callable) -> Optional[bytes]:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    try:
        with open_(request, timeout=40) as answer:
            body = answer.read(LARGEST + 1)
    except urllib.error.HTTPError as error:
        if error.code in (404, 410):
            return None
        raise Problem(f"the site answered {error.code}: look at the page by hand") from error
    except (OSError, http.client.HTTPException) as error:  # also no route, a time-out and a certificate that does not hold
        raise Problem(f"the site did not answer ({error}): try again later or look by hand") from error
    if len(body) > LARGEST:
        raise Problem("the page is too large")
    return body


def fetch(url: str, open_: Callable) -> Optional[bytes]:
    """The page, or None when the site says it is gone. Raises Problem when nothing can be said."""
    if url not in READ_ON or not url.startswith("https://"):
        raise Problem("not a page that SchemeSetu cites")
    site = urlsplit(url)
    rules = urllib.robotparser.RobotFileParser()
    rules.parse((_get(f"https://{site.netloc}/robots.txt", open_) or b"").decode("utf-8", "replace").splitlines())
    if not rules.can_fetch(AGENT, url):
        raise Problem("the site keeps this page from programs: look at it by hand")
    return _get(url, open_)


# --- the command ----------------------------------------------------------------------------------------------------------------

def write(pages: Dict[str, Page], path: Path) -> None:
    text = json.dumps({url: page.model_dump(mode="json", exclude_none=True) for url, page in pages.items()}, ensure_ascii=False, indent=1)
    path.write_text(text + "\n", encoding="utf-8", newline="\n")


def _list(pages: Dict[str, Page]) -> None:
    for url, page in pages.items():
        fits = page.fingerprint is not None and page.fingerprint.of == READ_ON[url]
        last = f"{page.compared.result} on {page.compared.on}" if page.compared else "never compared"
        due = min(source_pages.look_again_on(c) for c in source_pages.CITED if c.url == url)
        print(f"{url}\n  read on {READ_ON[url]}, {'fingerprint of that day' if fits else 'NO fingerprint of that day'}, {last}, look again by {due}")


def _keep(url: str, page: Page, body: Optional[bytes], day: date) -> bool:
    if READ_ON[url] != day:
        print(f"  not kept: read the page, check every statement in thresholds.py, set its retrieved_on to {day}, then run this again")
        return False
    if body is None:
        raise Problem("not kept: the site says the page is gone")
    page.fingerprint, page.compared = fingerprint(page.kind, body, day), None
    print("  fingerprint kept")
    return True


def _judge(url: str, page: Page, body: Optional[bytes], day: date) -> bool:
    """Compares and notes the result in `page`. True when a person has nothing to do."""
    if page.fingerprint is None or page.fingerprint.of != READ_ON[url]:
        print(f"  no fingerprint of the reading on {READ_ON[url]}: read the page again and use --keep")
        return False
    look = Look("GONE") if body is None else compare(page, body)
    if look.result is None:
        print("  nothing of the page we read is there: look by hand, then use --seen")
        return False
    print(f"  {look.result}" + (f": {look.gone} lines gone, {len(look.new)} new" if look.gone or look.new else ""))
    for line in look.new[:20]:
        print(f"    new: {line[:200]}")
    if look.result == "SAME" and page.compared and page.compared.result != "SAME":
        print(f"  it was {page.compared.result} on {page.compared.on}: that stands until the page is read again")
        return False
    page.compared = Comparison(on=day, of=page.fingerprint.of, result=look.result)
    return look.result == "SAME"


def main(argv: Optional[Sequence[str]] = None, today: Optional[date] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--fetch", action="store_true")
    source.add_argument("--from", dest="folder", type=Path)
    source.add_argument("--seen", nargs=2, metavar=("RESULT", "URL"))
    parser.add_argument("--on", type=date.fromisoformat, help="day on which the files were saved or the page was seen; today if left out")
    parser.add_argument("--write", action="store_true", help="write the results into the record")
    parser.add_argument("--keep", action="store_true", help="store fingerprints instead of comparing")
    parser.add_argument("--record", type=Path, default=source_pages.RECORD, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    pages, day = source_pages.read_record(args.record), args.on or today or date.today()
    wrong = sorted(set(pages) ^ set(READ_ON))
    if wrong:
        print("The record and the citations name different pages:", *wrong, sep="\n  ")
        return 2
    if day > (today or date.today()) or (args.fetch and day != (today or date.today())):
        print("That day is not possible.")
        return 2

    if args.seen:
        result, url = args.seen
        page = pages.get(url)
        if page is None or result not in ("CHANGED", "GONE") or day < READ_ON[url]:
            print("Give CHANGED or GONE, a cited address, and a day after its reading. Who read it again changes retrieved_on instead.")
            return 2
        page.compared = Comparison(on=day, of=READ_ON[url], result=result)
        write(pages, args.record)
        return 0
    if not args.fetch and args.folder is None:
        _list(pages)
        return 0

    open_ = urllib.request.build_opener(SameSite).open
    nothing_to_do, asked = True, 0
    for url, page in pages.items():
        print(url)
        try:
            if args.fetch:
                time.sleep(PAUSE_SECONDS if asked else 0)
                asked += 1
                body = fetch(url, open_)
            else:
                file = args.folder / page.saved_as
                if not file.is_file():
                    print(f"  no file {page.saved_as}")
                    continue
                if page.fingerprint and day < page.fingerprint.of:
                    raise Problem("that day is before the reading")
                body = file.read_bytes()
            nothing_to_do &= _keep(url, page, body, day) if args.keep else _judge(url, page, body, day)
        except Problem as problem:
            print(f"  {problem}")
            nothing_to_do = False
    if args.write or args.keep:
        write(pages, args.record)
    return 0 if nothing_to_do else 1


if __name__ == "__main__":
    sys.exit(main())
