"""
The cited clause in the person's own policy, or why it cannot be given (plan item I5, ADR-066).

Nothing is chosen for the person: a number that stands in several sections gives every place, and a title that stands under another
number is reported beside the number. Every heading and passage is checked against its page at the end, whatever happened before.
"""

import logging
import re
from itertools import islice
from typing import Callable, List, NamedTuple, Optional, Sequence, Tuple

from kadi.policy_document.models import MatchedBy, NotFoundReason, PolicyClause, PolicyClauseResult
from kadi.policy_document.outline import Marker
from kadi.policy_document.pages import PolicyPage
from kadi.policy_document.reference import ClauseReference, parse_reference
from kadi.policy_document.spans import Outline, Span, heading_of, items_in, parent_of, passages_of, read_outline, span_of
from kadi.policy_document.titles import compare_titles, is_that_title
from kadi.policy_document.words import CODE, LABEL, part_key
from kadi.denial_letter.fields import normalise_digits

logger = logging.getLogger("arogyarakshak.kadi.policy_document")

MAX_CLAUSES = 6
_MOST_PLACES = 50  # looked at for one reference
_MOST_PAGES = 10


class Place(NamedTuple):
    span: Span
    base: Marker  # the numbered clause, when the reference names an item inside it
    matched_by: Tuple[MatchedBy, ...]
    path: str = ""


def _not_found(reason: NotFoundReason, pages: Sequence[Optional[int]] = ()) -> PolicyClauseResult:
    return PolicyClauseResult(status="not_found", reason=reason, mentioned_on=_page_numbers(pages))


def _page_numbers(pages: Sequence[Optional[int]]) -> List[int]:
    return sorted({p for p in pages if p is not None})[:_MOST_PAGES]


def _page(outline: Outline, marker: Marker) -> Optional[int]:
    return outline.pages[outline.lines[marker.at].page].number


# ---- the places a reference may mean

def _where(outline: Outline, matched_by: MatchedBy, fits: Callable[[Marker], bool]) -> List[Place]:
    markers = islice((m for m in outline.markers if fits(m)), _MOST_PLACES)
    return [Place(span_of(outline, m), m, (matched_by,)) for m in markers]


def _in_part(outline: Outline, marker: Marker, part: str) -> bool:
    parent = parent_of(outline, marker)
    while parent:
        if parent.key == (part,):
            return True
        parent = parent_of(outline, parent)
    return False


def _by_number(outline: Outline, ref: ClauseReference) -> List[Place]:
    if ref.number is None:
        return _where(outline, "number", lambda m: m.kind == "part" and m.key == (ref.part,))
    key = tuple(ref.number.split("."))
    places = _where(outline, "number", lambda m: m.kind == "number" and m.key == key)
    if not places and not key[0].isdigit() and len(key) > 1:  # "C.2" for clause 2 of Section C
        places = _where(outline, "number", lambda m: m.kind == "number" and m.key == key[1:] and _in_part(outline, m, part_key(key[0])))
    return places


def _items(outline: Outline, place: Place, subs: Tuple[str, ...]) -> List[Place]:
    places = [place]
    for sub in subs:
        inside = (p._replace(span=s, path=f"{p.path}({sub})") for p in places for s in items_in(outline, p.span, sub))
        places = list(islice(inside, _MOST_PLACES))
    return places


def _has_words(outline: Outline, span: Span) -> bool:
    """Whether anything follows the heading."""
    last = outline.lines[span.last - 1]
    return last.page != outline.lines[span.marker.at].page or last.end > span.marker.heading[1] + 1


def _without_bare_copies(outline: Outline, places: List[Place]) -> List[Place]:
    """A heading alone is left out when the same clause stands elsewhere with its text, as after a list of contents without page numbers."""
    full = [p for p in places if _has_words(outline, p.span)]
    return [p for p in places if p in full or not any(
        p.span.marker.title and compare_titles(p.span.marker.title, f.span.marker.title) == "same" for f in full)]


# ---- comparing what the letter says of the clause

def _join(first: List[Place], second: List[Place]) -> Tuple[List[Place], List[Place]]:
    """(places in both, places in one only)."""
    both = [p._replace(matched_by=(*p.matched_by, *q.matched_by)) for p in first for q in second if p.base.at == q.base.at]
    bases = {p.base.at for p in both}
    return both, [p for p in [*first, *second] if p.base.at not in bases]


def _compare_title(outline: Outline, places: List[Place], cited: str) -> Tuple[List[Place], bool, bool]:
    """(places, whether number and title disagree, whether the title could not be compared)."""
    titles = [(p, [compare_titles(cited, m.title) for m in (p.span.marker, p.base)]) for p in places]
    agreeing = [p._replace(matched_by=(*p.matched_by, "title")) for p, found in titles if {"same", "close"} & set(found)]
    if agreeing:
        return agreeing, False, False
    known = {p.span.marker.at for p in places} | {p.base.at for p in places}
    elsewhere = [p for p in _where(outline, "title", lambda m: m.kind not in ("item", "capitals") and is_that_title(cited, m.title)) if p.base.at not in known]
    if elsewhere:
        return [*places, *_without_bare_copies(outline, elsewhere)], True, False
    if any("different" in found for _, found in titles):
        return places, True, False
    return places, False, True


# ---- the answer

def _clause(outline: Outline, place: Place) -> PolicyClause:
    passages, cut_short = passages_of(outline, place.span)
    marker = place.span.marker
    parent = place.base if marker is not place.base else parent_of(outline, marker)
    number = f"Excl{int(marker.key[0]):02d}" if place.base.kind == "code" else ".".join(place.base.key).upper()
    return PolicyClause(
        number=number + place.path, heading=heading_of(outline, marker), under=heading_of(outline, parent) if parent else None,
        passages=passages, matched_by=list(place.matched_by), end_unsure=place.span.end_unsure, cut_short=cut_short)


def _squash(text: str) -> str:
    return " ".join(text.split())


def _is_exact(clause: PolicyClause, pages: Sequence[PolicyPage]) -> bool:
    """Every word returned is in the document, in that order, on the page that is named."""
    on = {p.page for p in clause.passages}
    own = [_squash(p.text) for p in pages if p.number in on]
    return (
        all(_squash(q.text) and any(_squash(q.text) in _squash(p.text) for p in pages if p.number == q.page) for q in clause.passages)
        and any(_squash(clause.heading) in text for text in own)
        and (clause.under is None or any(_squash(clause.under) in _squash(p.text) for p in pages))
    )


def _written_on(pages: Sequence[PolicyPage], ref: ClauseReference) -> List[Optional[int]]:
    """Pages that name the clause somewhere, for the person to read."""
    if ref.number:
        number = re.escape(ref.number)
        # A whole number is everywhere, so it counts only behind "clause" or another such word.
        written = re.compile(rf"(?<![\d.]){number}(?!\d|\.\d)" if "." in ref.number else rf"{LABEL}[ \t]*{number}(?!\d|\.\d)", re.IGNORECASE)
        return [p.number for p in pages if written.search(normalise_digits(p.text))]
    if ref.code:
        return [p.number for p in pages if any(m.group(1).lstrip("0") == ref.code for m in CODE.finditer(normalise_digits(p.text)))]
    return []


def find_clause(pages: Sequence[PolicyPage], reference: str) -> PolicyClauseResult:
    ref = parse_reference(reference)
    if ref is None:
        return _not_found("reference_not_understood")
    outline = read_outline(pages)

    disagree = not_compared = False
    by_code = _where(outline, "code", lambda m: m.code == ref.code) if ref.code else []
    if ref.number or ref.part:
        bases = _by_number(outline, ref)
        if ref.number and ref.part and bases and any(m.kind == "part" or m.whole_number for m in outline.markers):
            inside = [p for p in bases if _in_part(outline, p.base, ref.part)]
            named = any(m.key == (ref.part,) and (m.kind == "part" or m.whole_number) for m in outline.markers)
            has_parts = any(m.kind == "part" for m in outline.markers)
            disagree = not inside and (named or has_parts)
            bases = inside or bases
        places = [item for p in bases for item in _items(outline, p, ref.subs)]
        if bases and not places:
            return _not_found("part_not_found", [_page(outline, p.base) for p in bases])
        if ref.code:
            both, single = _join(places, by_code)
            places, disagree = (both, disagree) if both else (single, disagree or bool(single))
    elif ref.code:
        places = by_code
    else:
        places = _where(outline, "title", lambda m: m.kind not in ("item", "capitals") and is_that_title(ref.title or "", m.title))
    places = _without_bare_copies(outline, places)

    if ref.title and (ref.number or ref.part or ref.code):
        places, differs, not_compared = _compare_title(outline, places, ref.title)
        disagree = disagree or differs

    readable = [p for p in places if not any(outline.lines[at].page in outline.mixed for at in (p.span.marker.at, p.span.last - 1))]
    out_of_reach = [_page(outline, p.span.marker) for p in places if p not in readable]
    if not readable:
        if places:
            return _not_found("columns_mixed", out_of_reach)
        mentioned = _written_on(pages, ref)
        return _not_found("only_mentioned" if mentioned else "not_there", mentioned)

    clauses = [_clause(outline, p) for p in readable[:MAX_CLAUSES]]
    if not all(_is_exact(c, pages) for c in clauses):
        logger.error("a policy clause did not match its page and was withheld")
        return _not_found("only_mentioned", [_page(outline, p.span.marker) for p in readable])
    status = "mismatch" if disagree else "found" if len(clauses) == 1 else "several"
    return PolicyClauseResult(
        status=status, clauses=clauses, mentioned_on=_page_numbers(out_of_reach), more=len(readable) - len(clauses), title_not_compared=not_compared)
