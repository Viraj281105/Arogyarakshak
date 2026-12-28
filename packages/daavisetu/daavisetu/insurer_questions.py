"""
DaaviSetu: a question from the insurer or the TPA about a cashless request (P7, ADR-069).

Finds which confirmed details and which papers answer it, and drafts a short reply for the hospital desk to complete and
send. The draft states only what the person confirmed. It says nothing medical of its own: where a doctor must answer, it asks for
the doctor's signed note. It is in English, because the desk sends it to the insurer.
"""

import re
from typing import Dict, List, Literal, Optional, Sequence, Tuple, get_args

from pydantic import BaseModel, Field

from daavisetu.readiness import ReadinessItemResult

Topic = Literal["policy", "hospital", "diagnosis", "why_treatment", "history", "reports", "cost"]
TOPICS: Sequence[Topic] = get_args(Topic)
MAX_QUESTION_CHARS = 2000
_HIDDEN = "[REDACTED"


class ConfirmedDetails(BaseModel):
    """Only what the person typed or said yes to: the sheet, and the confirmed facts of the case."""

    patient_name: Optional[str] = None
    policy_number: Optional[str] = None
    insurer_name: Optional[str] = None
    hospital_name: Optional[str] = None
    diagnosis: Optional[str] = None
    treatment_plan: Optional[str] = None
    estimated_cost: Optional[str] = Field(None, description="Rupees, as a plain number.")


class Detail(BaseModel):
    field: str
    label: str
    value: str


class Paper(BaseModel):
    label: str
    found: bool = Field(..., description="A word for it is in what the app kept of the uploaded documents. Not proof that the paper is there.")


class TopicAnswer(BaseModel):
    topic: Topic
    details: List[Detail]
    missing: List[str] = Field(..., description="Details that would answer this and were never confirmed.")
    documents: List[Paper]
    doctor_must_answer: bool
    hospital_must_add: Optional[str] = None


class QuestionReply(BaseModel):
    topics: List[Topic]
    answers: List[TopicAnswer]
    draft: str


class _Rule(BaseModel):
    words: str
    fields: Tuple[str, ...] = ()
    papers: Tuple[str, ...] = ()  # readiness checklist items
    doctor: Optional[str] = None
    hospital: Optional[str] = None


_LABELS = {
    "patient_name": "Patient", "policy_number": "Policy number", "hospital_name": "Hospital",
    "diagnosis": "Diagnosis, as written on the request", "treatment_plan": "Treatment, as written on the request",
    "estimated_cost": "Estimated cost",
}
_RULES: Dict[str, _Rule] = {
    "policy": _Rule(
        words=r"policy (?:no|number|copy|card|id|details)|member(?:ship)? (?:id|no|number|card)|e-?card|name of (?:the )?patient|patient'?s? name",
        fields=("patient_name", "policy_number")),
    "hospital": _Rule(
        words=r"name of (?:the )?hospital|hospital (?:name|registration|details|address)|rohini",
        fields=("hospital_name",)),
    "diagnosis": _Rule(
        words=r"diagnos[ie]s|name of (?:the )?(?:illness|disease)|nature of (?:the )?(?:illness|disease)|icd",
        fields=("diagnosis",), papers=("clinical_findings",), doctor="the diagnosis and the findings it rests on"),
    "why_treatment": _Rule(
        words=r"justif(?:y|ication)|need (?:for|of) (?:the )?(?:admission|hospitali[sz]ation|surgery|treatment|procedure)"
              r"|necessity|indication|line of treatment|why|conservative",
        fields=("diagnosis", "treatment_plan"), papers=("clinical_findings",),
        doctor="why this admission or treatment is proposed"),
    "history": _Rule(
        words=r"since when|(?:past|previous|medical|treatment) history|history of|pre-?existing|duration of|first consultation|onset"
              r"|previous (?:treatment|consultation|papers)",
        papers=("previous_treatment_history",), doctor="since when the condition is known and how it was treated before"),
    "reports": _Rule(
        words=r"(?:investigation|lab|laboratory|test|pathology|radiology|scan|imaging|diagnostic)s? reports?|investigations?|x-?rays?|mri|ct scan"
              r"|usg|ultrasound|sonography|ecg|biopsy|blood tests?",
        papers=("investigation_reports",)),
    "cost": _Rule(
        words=r"break-? ?up|cost|estimate[ds]?|tariff|package (?:rate|charges)|room rent|implant (?:cost|price|invoice)",
        fields=("estimated_cost",), hospital="A break-up of the estimate, from the hospital"),
}
_PATTERNS = {topic: re.compile(rf"(?<!\w)(?:{rule.words})(?!\w)") for topic, rule in _RULES.items()}


def topics_in(question: str) -> List[Topic]:
    """What the question seems to ask, from plain English words. A suggestion: the person picks."""
    text = " ".join(question.lower().split())
    return [topic for topic in TOPICS if _PATTERNS[topic].search(text)]


def _value(details: ConfirmedDetails, name: str) -> Optional[str]:
    value = " ".join((getattr(details, name) or "").split())
    if not value or _HIDDEN in value:
        return None
    return f"INR {float(value):,.2f}" if name == "estimated_cost" else value


def _topic_answer(topic: Topic, details: ConfirmedDetails, papers: Dict[str, ReadinessItemResult]) -> TopicAnswer:
    rule = _RULES[topic]
    known = {name: _value(details, name) for name in rule.fields}
    return TopicAnswer(
        topic=topic,
        details=[Detail(field=n, label=_LABELS[n], value=v) for n, v in known.items() if v],
        missing=[_LABELS[n] for n, v in known.items() if not v],
        documents=[Paper(label=papers[p].label, found=bool(papers[p].evidence)) for p in rule.papers if p in papers],
        doctor_must_answer=rule.doctor is not None,
        hospital_must_add=rule.hospital,
    )


def _unique(lines: List[str]) -> List[str]:
    return list(dict.fromkeys(lines))


def _draft(question: str, answers: List[TopicAnswer], details: ConfirmedDetails) -> str:
    policy = _value(details, "policy_number")
    about = f", policy {policy}" if policy else ""
    parts = [f"To: {_value(details, 'insurer_name') or 'the insurer or TPA'}", f"Subject: Reply to your question on the cashless request{about}", ""]
    if question:
        parts += [f'You asked: "{question}"', ""]
    stated = _unique([f"- {d.label}: {d.value}" for a in answers for d in a.details] + [f"- {m}: [please fill in]" for a in answers for m in a.missing])
    attach = _unique([f"[ ] {p.label}" for a in answers for p in a.documents] + [f"[ ] {a.hospital_must_add}" for a in answers if a.hospital_must_add])
    doctor = [f"[ ] {_RULES[a.topic].doctor}" for a in answers if a.doctor_must_answer]
    for title, lines in (
        ("Details on the request:", stated),
        ("To attach before sending:", attach),
        ("To be answered by the treating doctor in a signed note, to send with this reply:", doctor),
    ):
        if lines:
            parts += [title, *lines, ""]
    if not answers:
        parts += ["[Write the answer here]", ""]
    parts += ["If anything else is needed to decide this request, please tell us in writing what it is.", "", "Hospital insurance desk: [name, signature, date]"]
    return "\n".join(parts)


def answer_question(
    question: str,
    topics: Optional[Sequence[Topic]],
    details: ConfirmedDetails,
    checklist: Sequence[ReadinessItemResult],
) -> QuestionReply:
    """``topics`` is what the person picked; None means nothing was picked yet, so the words decide."""
    if len(question) > MAX_QUESTION_CHARS:
        raise ValueError(f"The question can have at most {MAX_QUESTION_CHARS} characters.")
    # On one line, so that nothing in the question can look like a line of the reply.
    asked = " ".join(question.split())
    chosen = [t for t in TOPICS if t in topics] if topics is not None else topics_in(asked)
    papers = {item.item_id: item for item in checklist}
    answers = [_topic_answer(topic, details, papers) for topic in chosen]
    return QuestionReply(topics=chosen, answers=answers, draft=_draft(asked, answers, details))
