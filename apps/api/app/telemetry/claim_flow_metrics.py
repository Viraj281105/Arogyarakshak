"""Metrics and spans for the rejected-claim flow (v1.2: reading a rejection letter, matching deductions to bill
lines, the follow-up letter, the appeal analysis and the deadline timeline).

Counters and histograms, on the existing private registry:

- ``arogya_denial_letter_reads_total{status,source}``        status: read | partly_read | unreadable | busy;
  source: text | pdf | image
- ``arogya_denial_letter_facts_total{field,state}``          one per field per read; state: found | unclear | not_found
- ``arogya_denial_letter_photo_quality_total{quality}``      clear | low | refused | not_ocr
- ``arogya_denial_letter_ocr_confidence``                    histogram of the mean OCR confidence of image reads
- ``arogya_denial_letter_wrong_value_signals_total``         not a measure of accuracy: 0 until people correct a value
- ``arogya_deduction_matches_total{outcome}``                one_match | several_matches | no_match | too_many
- ``arogya_deduction_bill_lines``                            histogram of bill lines submitted
- ``arogya_followup_letters_total{reply_kind,outcome}``      the follow-up letter by what the insurer did
- ``arogya_dispute_plans_total{step}``                      the next step a dispute was given
- ``arogya_appeal_analyses_total{category,outcome,language}``
- ``arogya_deadline_timelines_total{language,tier}``

Every label comes from a closed set (anything else collapses to ``other``). Values, quotes, names and amounts never
become a label or a span attribute: events carry counts and vocabulary words only. Recording never raises into the
code it measures.
"""

import logging
import threading
from contextlib import contextmanager
from typing import Iterator, Optional, Tuple

from prometheus_client import Counter, Histogram

from app.telemetry import metrics as m

logger = logging.getLogger("arogyarakshak.telemetry")

READ_STATUSES = frozenset({"read", "partly_read", "unreadable", "busy"})
SOURCES = frozenset({"text", "pdf", "image"})
FIELDS = frozenset({"insurer_name", "policy_number", "claim_number", "letter_date", "claimed_amount", "paid_amount", "denied_amount", "stated_reason", "clause_cited"})
FACT_STATES = frozenset({"found", "unclear", "not_found"})
QUALITIES = frozenset({"clear", "low", "refused", "not_ocr"})
MATCH_OUTCOMES = frozenset({"one_match", "several_matches", "no_match", "too_many"})
REPLY_KINDS = frozenset({"REJECTED_AGAIN", "NEW_REASON", "PART_PAID", "NO_REPLY", "ASKED_FOR_PAPERS"})
FOLLOWUP_OUTCOMES = frozenset({"GROUNDS_FOUND", "NEEDS_MORE_INFORMATION", "NO_GROUNDS_FOUND"})
CATEGORIES = frozenset({"PED_NON_DISCLOSURE", "ROOM_RENT_CAPPING", "INVESTIGATION_ONLY", "DELAYED_INTIMATION", "EXCLUSION_CLAUSE", "NOT_MEDICALLY_NECESSARY",
                        "WAITING_PERIOD", "MISSING_DOCUMENTS", "NON_PAYABLE_ITEMS", "REASONABLE_CHARGES", "CASHLESS_REFUSED",
                        "SUB_LIMIT_OR_COPAY"})
LANGUAGES = frozenset({"en", "hi", "mr"})
TIERS = frozenset({"LEVEL_1_GRO", "LEVEL_2_BIMA_BHAROSA", "LEVEL_3_OMBUDSMAN"})

DISPUTE_STEPS = frozenset({"SEND_COMPLAINT", "WAIT_FOR_INSURER", "BIMA_BHAROSA", "SEND_PAPERS", "SAY_IF_REASON_IS_NEW", "ANSWER_NEW_REASON",
                           "ANSWER_QUESTIONS", "SEND_REPAYMENT_CLAIM", "OMBUDSMAN", "OMBUDSMAN_LATE", "OTHER_CASE_RUNNING", "CHECK_PAYMENT"})

_lock = threading.Lock()
_bound_registry = None
_metrics: Optional[Tuple] = None


def _bind() -> Tuple:
    """(Re)binds every metric whenever the telemetry registry was rebuilt (tests do that)."""
    global _bound_registry, _metrics
    with _lock:
        if _metrics is None or _bound_registry is not m.registry:
            r = m.registry
            _metrics = (
                Counter("arogya_denial_letter_reads_total", "Rejection-letter reads by outcome and source.", ["status", "source"], registry=r),
                Counter("arogya_denial_letter_facts_total", "Facts read from rejection letters, by field and state.", ["field", "state"], registry=r),
                Counter("arogya_denial_letter_photo_quality_total", "Photographed letters by reading quality.", ["quality"], registry=r),
                Histogram("arogya_denial_letter_ocr_confidence", "Mean OCR confidence of photographed or scanned letters.", buckets=(0.1, 0.2, 0.35, 0.5, 0.55, 0.65, 0.8, 0.9, 1.0), registry=r),
                Counter("arogya_deduction_matches_total", "Deduction-to-bill-line matching by outcome.", ["outcome"], registry=r),
                Histogram("arogya_deduction_bill_lines", "Bill lines submitted to the deduction matcher.", buckets=(1, 5, 10, 20, 40, 80, 160, 320, 500), registry=r),
                Counter("arogya_followup_letters_total", "Follow-up letters by what the insurer did and the result.", ["reply_kind", "outcome"], registry=r),
                Counter("arogya_appeal_analyses_total", "Denial analyses by category, outcome and language.", ["category", "outcome", "language"], registry=r),
                Counter("arogya_deadline_timelines_total", "Deadline timelines calculated, by language and current tier.", ["language", "tier"], registry=r),
                Counter("arogya_dispute_plans_total", "Dispute plans by the next step given.", ["step"], registry=r),
            )
            _bound_registry = r
        return _metrics


def _c(value: object, allowed: frozenset) -> str:
    return value if isinstance(value, str) and value in allowed else m.OTHER


def record_letter_read(status: str, source: str, *, states: Optional[dict] = None, quality: Optional[str] = None, confidence: Optional[float] = None) -> None:
    try:
        reads, facts, photo, conf, *_ = _bind()
        reads.labels(_c(status, READ_STATUSES), _c(source, SOURCES)).inc()
        for field, state in (states or {}).items():
            facts.labels(_c(field, FIELDS), _c(getattr(state, "value", state), FACT_STATES)).inc()
        if quality is not None:
            photo.labels(_c(quality, QUALITIES)).inc()
        if isinstance(confidence, (int, float)) and not isinstance(confidence, bool):
            conf.observe(max(0.0, min(1.0, float(confidence))))
    except Exception as exc:
        logger.debug("letter metric not recorded (%s)", type(exc).__name__)


def record_deduction_match(outcome: str, lines: int) -> None:
    try:
        _, _, _, _, matches, line_hist, *_ = _bind()
        matches.labels(_c(outcome, MATCH_OUTCOMES)).inc()
        if isinstance(lines, int) and not isinstance(lines, bool) and lines >= 0:
            line_hist.observe(lines)
    except Exception as exc:
        logger.debug("deduction metric not recorded (%s)", type(exc).__name__)


def record_followup(reply_kind: str, outcome: str) -> None:
    try:
        _bind()[6].labels(_c(reply_kind, REPLY_KINDS), _c(outcome, FOLLOWUP_OUTCOMES)).inc()
    except Exception as exc:
        logger.debug("follow-up metric not recorded (%s)", type(exc).__name__)


def record_appeal_analysis(category: str, outcome: str, language: str) -> None:
    try:
        _bind()[7].labels(_c(category, CATEGORIES), _c(outcome, FOLLOWUP_OUTCOMES), _c(language, LANGUAGES)).inc()
    except Exception as exc:
        logger.debug("appeal metric not recorded (%s)", type(exc).__name__)


def record_timeline(language: str, tier: str) -> None:
    try:
        _bind()[8].labels(_c(language, LANGUAGES), _c(tier, TIERS)).inc()
    except Exception as exc:
        logger.debug("timeline metric not recorded (%s)", type(exc).__name__)


def record_dispute(step: str) -> None:
    try:
        _bind()[9].labels(_c(step, DISPUTE_STEPS)).inc()
    except Exception as exc:
        logger.debug("dispute metric not recorded (%s)", type(exc).__name__)


@contextmanager
def flow_span(name: str, **attributes: object) -> Iterator[object]:
    """A span named for a step of the claim flow. Attributes must be vocabulary words or counts (never values).
    A no-op when OpenTelemetry is not installed or tracing is off."""
    try:
        from opentelemetry import trace
    except Exception:  # tracing not installed
        yield None
        return
    tracer = trace.get_tracer("arogyarakshak.claim_flow")
    with tracer.start_as_current_span(name) as span:
        for key, value in attributes.items():
            if isinstance(value, (str, int, float, bool)):
                span.set_attribute(f"arogya.{key}", value)
        yield span
