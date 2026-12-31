"""Every value the schedule reader takes from the invented evaluation papers can be sent to the check, and quotes the paper (ADR-083)."""

import json
from datetime import date
from pathlib import Path

import pytest

from daavisetu.coverage import PlannedStay, PolicyWords, check_coverage
from kadi.case_documents import DocumentType, read_document
from kadi.policy_document import pages_from_text

SETS = sorted((Path(__file__).parents[3] / "data" / "evaluation").glob("case_documents_*_synthetic.jsonl"))
USED = {
    "period_start", "period_end", "first_inception_date", "continuous_cover_years", "sum_insured", "room_rent_limit", "co_payment",
    "waiting_initial", "waiting_specific", "waiting_pre_existing"}
PLAN = PlannedStay(admission_date=date(2026, 9, 1), estimated_cost=250000, already_claimed=0, room_charge_per_day=9000, days=3, on_the_list=True, had_before=True)


def _papers(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        text = record.get("text") or ""
        reading = read_document(DocumentType.POLICY_SCHEDULE, pages_from_text(text))
        words = [
            PolicyWords(field=f.name, value=f.fact.value, quote=f.fact.quote, page=f.page)
            for f in reading.fields if f.name in USED and f.fact.value and f.fact.quote]
        words += [PolicyWords(field="sub_limit", value=x.limit, quote=x.text, page=x.page) for x in reading.lines if x.kind == "sub_limit" and x.name and x.limit]
        if words:
            yield text, words


@pytest.mark.parametrize("path", SETS, ids=lambda p: p.stem)
def test_what_was_read_can_be_checked_and_every_finding_quotes_the_paper(path):
    papers = list(_papers(path))
    assert len(papers) >= 3
    for text, words in papers:
        plain = " ".join(text.split())
        findings = check_coverage(words, PLAN).findings
        assert findings
        for finding in findings:
            for w in finding.words:
                assert all(" ".join(part.split()) in plain for part in w.quote.splitlines()), w.quote
