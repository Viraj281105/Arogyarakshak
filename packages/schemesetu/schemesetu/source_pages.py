"""
Is an official page still as it was when its rule was read (plan item S8, ADR-085)?

`data/source_pages.json` holds, for each cited page, a fingerprint from the day it was read and the result of the last
comparison. A maintainer writes it with `scripts/check_scheme_pages.py`. The app itself never contacts those sites: it only reads
the file and the calendar. The day of the reading stands in one place, `Citation.retrieved_on`.

A changed page does not change an answer. Nobody knows yet what the change means, so the person is told and asks the desk.
"""

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel

from schemesetu.official_check import OFFICIAL_LIST_CHECK
from schemesetu.thresholds import (
    MJPJAY,
    MJPJAY_AROGYAMITRA,
    MJPJAY_COMPLAINTS,
    MJPJAY_PAPERS,
    PMJAY,
    PMJAY_ANTYODAYA,
    PMJAY_HELPLINE,
    PMJAY_STATE_NOT_IN,
    Citation,
    PageWarning,
)

RECORD = Path(__file__).resolve().parent / "data" / "source_pages.json"
HOLDS = timedelta(days=180)  # our own choice: pages change without notice (ADR-071)

CITED: List[Citation] = [
    *PMJAY.citations, *MJPJAY.citations, PMJAY_ANTYODAYA, MJPJAY_PAPERS, MJPJAY_AROGYAMITRA, MJPJAY_COMPLAINTS,
    PMJAY_HELPLINE, PMJAY_STATE_NOT_IN, OFFICIAL_LIST_CHECK,
]


class Fingerprint(BaseModel):
    of: date  # the day on which a person read the page
    sha256: Optional[str] = None  # of the file, for a PDF
    lines: Optional[List[str]] = None  # the start of the hash of each long line of text, for a web page


class Comparison(BaseModel):
    on: date
    of: date  # the reading it was compared with
    result: Literal["SAME", "CHANGED", "GONE"]


class Page(BaseModel):
    saved_as: str
    kind: Literal["pdf", "html", "address"]  # address: only that it is there; no rule rests on its text
    fingerprint: Optional[Fingerprint] = None
    compared: Optional[Comparison] = None


def read_record(path: Path = RECORD) -> Dict[str, Page]:
    return {url: Page.model_validate(page) for url, page in json.loads(path.read_text(encoding="utf-8")).items()}


PAGES: Dict[str, Page] = read_record()


def _last_look(citation: Citation) -> Tuple[date, Optional[PageWarning]]:
    read_on, page = date.fromisoformat(citation.retrieved_on), PAGES.get(citation.url)
    # A comparison with an older reading says nothing about what was read later.
    if page is None or page.compared is None or page.compared.of != read_on:
        return read_on, None
    if page.compared.result != "SAME":
        return page.compared.on, page.compared.result
    return max(read_on, page.compared.on), None


def look_again_on(citation: Citation) -> date:
    """The first day on which the page may no longer be relied on without another look."""
    last, warning = _last_look(citation)
    return last if warning else last + HOLDS


def as_of(citation: Citation, today: date) -> Citation:
    """The citation with what is known about its page on that day."""
    last, warning = _last_look(citation)
    if warning is None and today >= last + HOLDS:
        warning = "LONG_AGO"
    return citation.model_copy(update={"page_warning": warning, "last_looked_on": last.isoformat()})
