"""
Which Insurance Ombudsman's office belongs to a state or union territory (plan item I6).

OFFICES is EMPTY on purpose. The Council for Insurance Ombudsmen fixes the places and areas (rule 11 of the Insurance Ombudsman
Rules, 2017); its list is on OFFICIAL_PAGE and has not been saved in this project. Until it is, the app names no office and shows
that page. Never fill a row from memory or from another website: copy it from the saved official page, with its address and the
day it was read. The page also links two annexes for the areas around Mumbai and Thane, which have to be read too.

A row covers a whole state (``part_of_state`` None) or the part the list names. When a state has several rows, or only a part of it
is covered, the answer is "split": the person looks for the district and nothing is chosen.
"""

from datetime import date
from typing import List, NamedTuple, Optional, Sequence, Tuple, get_args
from urllib.parse import urlparse

from bimanyay.dispute_models import OfficeAnswer, OfficeStatus, OmbudsmanOffice, State
from bimanyay.dispute_wording import OFFICE, say

OFFICIAL_PAGE = "https://www.cioins.co.in/ombudsman"
_OFFICIAL_SITES = ("cioins.co.in", "irdai.gov.in")
STATES: Tuple[str, ...] = get_args(State)


class OfficeRow(NamedTuple):
    state: str
    office: OmbudsmanOffice


OFFICES: Tuple[OfficeRow, ...] = ()


def row_problems(rows: Sequence[OfficeRow]) -> List[str]:
    """What is wrong with the table. A test keeps it empty of problems, so a row without its official source cannot be shipped."""
    problems = []
    for state, office in rows:
        site = (urlparse(office.source_url).hostname or "").removeprefix("www.")
        if state not in STATES:
            problems.append(f"{office.centre}: {state} is not a state or union territory")
        if not office.source_url.startswith("https://") or not any(site == s or site.endswith("." + s) for s in _OFFICIAL_SITES):
            problems.append(f"{office.centre}, {state}: the source is not an official page")
        try:
            date.fromisoformat(office.read_on)
        except ValueError:
            problems.append(f"{office.centre}, {state}: no day on which the source was read")
    whole = [state for state, office in rows if office.part_of_state is None]
    problems += [f"{state}: more than one office for the whole state" for state in sorted({s for s in whole if whole.count(s) > 1})]
    return problems


def office_for(state: Optional[str], language: str = "en", rows: Optional[Sequence[OfficeRow]] = None) -> OfficeAnswer:
    rows = OFFICES if rows is None else rows
    found = [office for name, office in rows if name == state]
    status: OfficeStatus
    if state is None:
        status = "STATE_NOT_GIVEN"
    elif not rows:
        status = "NO_OFFICIAL_LIST"
    elif not found:
        status = "NOT_ON_LIST"
    elif len(found) == 1 and found[0].part_of_state is None:
        status = "ONE_OFFICE"
    else:
        status = "SPLIT"
    text = say(OFFICE, status, language)
    if state is not None:
        text += " " + say(OFFICE, "either_office", language)
    return OfficeAnswer(status=status, text=text, offices=found, official_page=OFFICIAL_PAGE)
