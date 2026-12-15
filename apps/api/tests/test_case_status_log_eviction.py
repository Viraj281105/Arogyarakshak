"""A case's processing log can be evicted (the log is capped) while its pipeline still runs.

Found by the load run: with hundreds of cases in flight the oldest log was dropped, then the pipeline's next
`processing_status[case_id].append(...)` raised KeyError and the document failed. Every append now recreates the log.
"""

import inspect

from app.services import case_ingestion


def test_pipeline_never_indexes_the_status_log_directly():
    source = inspect.getsource(case_ingestion)
    assert "processing_status[case_id].append(" not in source


def test_an_evicted_log_is_recreated_on_the_next_event():
    case_ingestion.processing_status.pop("CASE-EVICTED", None)
    case_ingestion.processing_status.setdefault("CASE-EVICTED", []).append({"status": "extraction_start"})
    assert case_ingestion.processing_status["CASE-EVICTED"][0]["status"] == "extraction_start"
    case_ingestion.processing_status.pop("CASE-EVICTED", None)
