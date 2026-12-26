"""
BillNyay appeal and grievance drafting — application use cases.

Moved out of ``app.api.v1.endpoints.billnyay`` (restructuring, 2026-10), where the 5-agent
orchestration lived inside the route handler. Three pieces were duplicated there and are
now shared:

- ``extract_denial``: load the case's document text, run the Auditor Agent, and fall back
  to an explicit "not specified" denial (used by the appeal and the grievance draft);
- ``render_signed_pdf``: compile → SHA-256 → HMAC sign (used when drafting and when a
  clinical statement change re-renders the annex);
- ``load_appeal``: the stored appeal record (drafting, annex refresh, download, verify).

Callers (routes) enforce case access and consent first.
"""

import logging
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Literal, Optional, Tuple

from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.clinical.events import on_statements_changed
from app.clinical.serializers import annex_dict, statement_view
from app.clinical.service import current_statements_for_case
from app.config import settings
from app.models import BillNyayAppeal, KadiCase, KadiEntity
from app.services import billnyay_audit
from app.services.billnyay_llm import llm_client, standard_appeal_letter
from app.services.case_context import load_case_entities
from app.services.claim_facts import hospital_of
from billnyay.agents.auditor import StructuredDenial, keep_only_quoted_facts, run_auditor_agent
from billnyay.agents.clinician import run_clinician_agent
from billnyay.agents.consensus import (
    ConsensusResult,
    compute_weighted_consensus,
    vote_from_auditor,
    vote_from_clinician,
    vote_from_regulatory,
)
from billnyay.agents.feedback_loop import DraftingResult, draft_with_self_correction
from billnyay.agents.judge import JudgeScorecard, run_judge_agent
from billnyay.agents.regulatory import run_regulatory_agent
from billnyay.bill_checks import FindingLine
from billnyay.bill_query_letter import QueriedLine, letter_points, render_bill_query_letter
from billnyay.hospital import rate_version
from billnyay.letter_points import LetterPoint
from billnyay.question_list import BillQuestion
from billnyay.tools.pdf_compiler import compile_appeal_packet_bytes
from billnyay.tools.pdf_integrity import compute_sha256, sign_document
from kadi.clinical_review.annex import NO_HUMAN_STATEMENT_NOTICE, render_annex
from kadi.document_kind import is_insurer_letter

logger = logging.getLogger("arogyarakshak.api.billnyay")

# Rendered into the appeal letter wherever a fact could not be extracted. Deliberately
# reads as unknown rather than resembling a real reference.
UNSPECIFIED_FIELD = "Not specified in the supplied documents"


LetterKind = Literal["insurer_denial_appeal", "hospital_bill_query"]


class AppealResponse(BaseModel):
    case_id: str
    appeal_letter: str
    scorecard: Dict[str, Any]
    status: str
    # False when the Auditor could not extract denial facts from the uploaded document.
    # The letter is then built on placeholders and the user must fill in the real denial
    # code, insurer reason and policy clause before sending it.
    denial_facts_extracted: bool = True
    # Which letter this is (audit 2026-12-11, CHIEF-04): an appeal against an insurer's
    # denial, or (offline, from the bill audit) a request to the hospital to explain charges.
    # Clients show the "fill in the denial details" notice only for the first.
    letter_kind: LetterKind = "insurer_denial_appeal"
    # True only when the letter shown is the AI's own draft. False for the standard letter: no key, a
    # failed call, or a draft that was discarded. Callers must be able to tell the two apart.
    llm_backed: bool
    # True when an AI draft was discarded because it stated a detail that is in none of its sources.
    ai_draft_blocked: bool = False
    # #65 — cooperative pre-drafting vote across Auditor/Clinician/Regulatory, surfaced
    # alongside (not instead of) the Judge's own scoring of the finished letter. Empty for a
    # letter with picked points: no agent votes on it.
    consensus: Dict[str, Any]
    # #68 — how many times the Barrister re-drafted after a needs_revision verdict.
    revision_count: int = 0
    revision_history: List[Dict[str, Any]] = []
    # #66 — integrity of the compiled, persisted PDF. See .../appeal/pdf and
    # .../appeal/verify.
    document_sha256: str
    pdf_download_url: str
    # #39 — the language the letter was actually drafted in (en/hi/mr), confirming the
    # request's ?language= was honoured rather than silently ignored.
    language: str = "en"
    # ADR-011 — attributed human clinical statements appended verbatim (never passed
    # through the LLM). When none exists the annex says so explicitly.
    human_clinical_statement_attached: bool = False
    clinical_statements: List[Dict[str, Any]] = []
    # Verbatim annex included in the PDF; empty when no statement exists.
    clinical_annex: str = ""
    # Patient-facing only (never put in the insurer-facing PDF): says plainly that no
    # clinician's opinion is attached when that is the case.
    clinical_statement_notice: str = ""


class GrievanceResponse(BaseModel):
    case_id: str
    complaint_text: str
    bima_bharosa_fields: Dict[str, str] = {}
    deep_link: str
    # False when the Auditor could not extract real denial facts from the uploaded
    # document (no GROQ_API_KEY, or the call fell back). The complaint is then built on
    # UNSPECIFIED_FIELD placeholders instead of a fabricated denial code/reason —
    # mirrors AppealResponse.denial_facts_extracted for the same reason.
    denial_facts_extracted: bool = True


class AppealDraftingFailed(Exception):
    """The Barrister Agent returned no letter."""


class PointsChanged(Exception):
    """A picked point is not in the audit of the bill as it is now."""


@dataclass
class DenialExtraction:
    denial: StructuredDenial
    # True only when a live LLM call produced the facts — a canned fallback response also
    # parses into a valid StructuredDenial, so "denial is not None" alone proves nothing.
    facts_extracted: bool
    # One of the case's documents is a letter from the insurer, whether or not its facts could be read.
    has_insurer_letter: bool
    client: Any

    @property
    def insurer_decided(self) -> bool:
        """Something in the documents says an insurer refused or cut the claim. A hospital bill alone does not: its
        treatment is read as ``procedure_denied`` although nobody denied it."""
        said = (self.denial.denial_code, self.denial.insurer_reason_snippet, self.denial.policy_clause_text)
        return self.has_insurer_letter or any(value != UNSPECIFIED_FIELD for value in said)

    @property
    def can_be_argued(self) -> bool:
        """Both the treatment and the insurer's reason were read. Without them the model argued for "the proposed
        therapeutic intervention" of a patient it knew nothing about; the standard letter asks for the reason instead."""
        return UNSPECIFIED_FIELD not in (self.denial.procedure_denied, self.denial.insurer_reason_snippet)


def unspecified_denial() -> StructuredDenial:
    """A neutral placeholder that reads as "unknown", never as a plausible denial code. A
    letter quoting "DEN-DEFAULT" as the insurer's reference would be sent to a real
    insurer as though it were genuine."""
    return StructuredDenial(
        denial_code=UNSPECIFIED_FIELD,
        insurer_reason_snippet=UNSPECIFIED_FIELD,
        policy_clause_text=UNSPECIFIED_FIELD,
        procedure_denied=UNSPECIFIED_FIELD,
        confidence_score=0.0,
        raw_evidence_chunks=[],
    )


async def case_document_texts(db: AsyncSession, case_id: str) -> List[str]:
    """The stored excerpt of each document."""
    entities = await load_case_entities(db, case_id, ["document_text"], module="billnyay", context="entities")
    return [e.value for e in entities if e.value]


async def extract_denial(db: AsyncSession, case_id: str, *, empty_text_default: Optional[str]) -> DenialExtraction:
    """Agent 1 (Auditor) over the case's stored document text.

    ``empty_text_default``: what to send the Auditor when the case has no text (the appeal
    sends a generic prompt); ``None`` skips the Auditor entirely (the grievance).

    SEC-01: every agent calls ``client.generate()``, a synchronous urllib call to Groq (or
    an instant canned return offline) — run off the event loop so one in-flight draft
    cannot stall /health or any other request.
    """
    client = llm_client()
    texts = await case_document_texts(db, case_id)
    from_insurer = any(is_insurer_letter(t) for t in texts)
    text = "\n".join(texts) or empty_text_default
    denial = await run_in_threadpool(run_auditor_agent, client=client, denial_text=text) if text else None
    # A canned fallback response is never a reading of the document, and a live one counts only where it
    # quotes the document: every other field reads "not specified".
    if denial is None or client.used_fallback:
        return DenialExtraction(denial=unspecified_denial(), facts_extracted=False, has_insurer_letter=from_insurer, client=client)
    denial = keep_only_quoted_facts(denial, text, UNSPECIFIED_FIELD)
    read = (denial.denial_code, denial.insurer_reason_snippet, denial.policy_clause_text, denial.procedure_denied)
    return DenialExtraction(
        denial=denial, facts_extracted=any(value != UNSPECIFIED_FIELD for value in read), has_insurer_letter=from_insurer,
        client=client)


async def clinical_annex_for(db: AsyncSession, case_id: str):
    """(current statements, annex text). The annex is empty when no statement exists:
    the insurer-facing PDF then simply carries no annex, while the patient is told
    separately (``clinical_statement_notice``) that no clinician opinion is attached."""
    statements = await current_statements_for_case(db, case_id, ["billnyay"])
    annex = render_annex([annex_dict(s) for s in statements]) if statements else ""
    return statements, annex


async def render_signed_pdf(letter: str, case_id: str, annex: str) -> Tuple[bytes, str, str]:
    """(pdf bytes, SHA-256, HMAC signature) — the exact bytes served by .../appeal/pdf and
    checked by .../appeal/verify (#66)."""
    pdf_bytes = await run_in_threadpool(
        compile_appeal_packet_bytes, letter, case_meta={"case_id": case_id}, clinical_annex=annex or None
    )
    return pdf_bytes, compute_sha256(pdf_bytes), sign_document(pdf_bytes, settings.document_signing_secret)


async def load_letters(db: AsyncSession, case_id: str) -> Dict[LetterKind, BillNyayAppeal]:
    """The stored letters of the case by kind, the one written last first."""
    rows = await db.execute(
        select(BillNyayAppeal).where(BillNyayAppeal.case_id == case_id).order_by(BillNyayAppeal.created_at.desc())
    )
    return {letter.kind: letter for letter in rows.scalars()}


async def _bill_letter(
    db: AsyncSession, case_id: str, language: str, audit: billnyay_audit.AuditResponse, asked: List[BillQuestion]
) -> Tuple[str, List[LetterPoint]]:
    """The letter to the hospital with exactly these points of the audit, in the order of the bill, and what each of its
    lines must state."""
    def about(kind: str, items: list) -> list:
        return [items[place] for place in sorted(q.index for q in asked if q.about == kind)]

    items = about("line", audit.audit_items)
    hospital = await hospital_of(db, case_id)
    lines = [
        QueriedLine(
            item_name=i.item_name, charged=i.charged, reference=i.cghs_benchmark, basis=i.benchmark_basis,
            row=f"{i.cghs_row.code}, {i.cghs_row.name}" if i.cghs_row else None,
            count_from_patient=bool(i.count and i.count.answer),
        )
        for i in items if i.status == "overcharged"
    ]
    others: Dict[str, Any] = {
        "findings": about("finding", audit.bill_checks.findings), "packages": about("package", audit.packages),
        "separate": [FindingLine(item_name=i.item_name, charged=i.charged) for i in items if i.status == "bundled"],
        "unexplained": [FindingLine(item_name=i.item_name, charged=i.charged) for i in items if i.status == "not_benchmarked"],
    }
    version = rate_version(billnyay_audit.CGHS_VERSION, hospital)
    return render_bill_query_letter(lines, version, language, hospital, **others), letter_points(lines, **others)


def _judged_bill_letter(letter: str, points: List[LetterPoint]) -> JudgeScorecard:
    """The scorecard of the letter to the hospital. One with a figure that is not the audit's is never handed over."""
    scorecard = run_judge_agent(appeal_letter=letter, letter_kind="hospital_bill_query", points=points)
    if scorecard.blocking:
        logger.error("[BillNyay] The letter to the hospital does not state the figures of its audit.")
        raise AppealDraftingFailed()
    return scorecard


async def bill_query_letter(
    db: AsyncSession, case_id: str, language: str, *, has_insurer_letter: bool = False
) -> Optional[Tuple[str, List[LetterPoint]]]:
    """A letter with every suggested point of this case's audit, or None when there is none. When the case has a letter
    from the insurer, only a line above the reference replaces the appeal. An appeal does not fit a hospital bill that no
    insurer decided on (demo Scenario A)."""
    audit = await billnyay_audit.build_case_audit(case_id, db)
    asked = [q for q in audit.questions if q.suggested]
    above = any(i.status == "overcharged" for i in audit.audit_items)
    if not asked or (has_insurer_letter and not above):
        return None
    return await _bill_letter(db, case_id, language, audit, asked)


async def draft_picked_bill_letter(db: AsyncSession, case_id: str, language: str, include: List[str]) -> AppealResponse:
    """The letter to the hospital with only the points the person picked (ADR-054). No language model is used."""
    audit = await billnyay_audit.build_case_audit(case_id, db)
    picked = set(include)
    asked = [q for q in audit.questions if q.id in picked]
    if len(asked) != len(picked):
        raise PointsChanged()
    letter, points = await _bill_letter(db, case_id, language, audit, asked)
    return await _save_letter(
        db, case_id, language, letter, _judged_bill_letter(letter, points),
        letter_kind="hospital_bill_query", llm_backed=False, denial_facts_extracted=False, consensus={},
    )


async def _save_letter(
    db: AsyncSession, case_id: str, language: str, letter: str, scorecard: JudgeScorecard, *, letter_kind: LetterKind, **details: Any
) -> AppealResponse:
    """Stores the letter as a signed PDF, in place of an earlier one of the same kind, and returns it."""
    # ADR-011: finalized human statements, rendered verbatim by deterministic code. The
    # LLM-drafted letter never contains them.
    statements, annex = await clinical_annex_for(db, case_id)
    pdf_bytes, sha256, signature = await render_signed_pdf(letter, case_id, annex)

    record = (await load_letters(db, case_id)).get(letter_kind)
    if record is None:
        record = BillNyayAppeal(id=f"APPEAL-{uuid.uuid4().hex[:10]}", case_id=case_id, kind=letter_kind)
        db.add(record)
    record.created_at = datetime.utcnow()
    record.appeal_letter = letter
    record.pdf_bytes = pdf_bytes
    record.sha256_hash = sha256
    record.hmac_signature = signature
    await db.commit()

    return AppealResponse(
        case_id=case_id,
        appeal_letter=letter,
        scorecard=scorecard.model_dump(),
        status=scorecard.status,
        document_sha256=sha256,
        pdf_download_url=f"/api/v1/billnyay/cases/{case_id}/appeal/pdf?letter_kind={letter_kind}",
        letter_kind=letter_kind,
        language=language,
        human_clinical_statement_attached=bool(statements),
        clinical_statements=[statement_view(s) for s in statements],
        clinical_annex=annex,
        clinical_statement_notice="" if statements else NO_HUMAN_STATEMENT_NOTICE,
        **details,
    )


async def draft_case_appeal(db: AsyncSession, case_id: str, language: str) -> AppealResponse:
    """The 5-agent pipeline: Auditor → Clinician → Regulatory → consensus vote →
    Barrister drafts / Judge scores with self-correction → signed PDF persisted."""
    extraction = await extract_denial(db, case_id, empty_text_default="Hospital Bill dispute.")
    client, denial = extraction.client, extraction.denial

    # Agent 2 — Clinician: synthesise medical-necessity evidence.
    clinical_evidence = await run_in_threadpool(run_clinician_agent, client=client, denial_details=denial)
    # Agent 3 — Regulatory: applicable statutory provisions (deterministic; kept on the
    # threadpool so it never becomes a blocking call unnoticed if that changes).
    regulatory_evidence = await run_in_threadpool(
        run_regulatory_agent, denial_data=denial.model_dump(), client=client
    )
    # #65: a transparency/triage vote across the three upstream agents, surfaced alongside
    # — not instead of — the Judge's scoring of the finished letter.
    consensus: ConsensusResult = compute_weighted_consensus([
        vote_from_auditor(denial, extraction.facts_extracted),
        vote_from_clinician(clinical_evidence),
        vote_from_regulatory(regulatory_evidence),
    ])
    bill_letter = (
        await bill_query_letter(db, case_id, language, has_insurer_letter=extraction.has_insurer_letter)
        if client.used_fallback or not extraction.insurer_decided
        else None
    )
    # The model wrote an appeal against "the recent denial" for a bill nobody had denied, so it gets no such case.
    ai_may_draft = (
        bill_letter is None and extraction.insurer_decided and extraction.can_be_argued and not client.used_fallback
    )
    if bill_letter is not None:
        # A bill dispute: a deterministic letter from the audit, still scored by the Judge.
        drafting = DraftingResult(
            appeal_letter=bill_letter[0], scorecard=_judged_bill_letter(*bill_letter), revision_count=0, revision_history=[],
        )
    elif not ai_may_draft:
        letter = standard_appeal_letter(language).strip()
        drafting = DraftingResult(
            appeal_letter=letter,
            scorecard=run_judge_agent(
                appeal_letter=letter, denial_details=denial, clinical_evidence=clinical_evidence,
                regulatory_evidence=regulatory_evidence,
            ),
            revision_count=0, revision_history=[],
        )
    else:
        # Agents 4 & 5 — Barrister drafts, Judge scores, with self-correcting revision (#68).
        # Several sequential LLM calls: the most important one to keep off the event loop.
        drafting = await run_in_threadpool(
            draft_with_self_correction,
            client,
            denial_details=denial,
            clinical_evidence=clinical_evidence,
            regulatory_evidence=regulatory_evidence,
            language=language,
        )
    if drafting is None:
        logger.error("[BillNyay] Barrister Agent returned no appeal letter for case %s", case_id)
        raise AppealDraftingFailed()

    ai_draft = ai_may_draft and not client.used_fallback
    ai_draft_blocked = drafting.blocked
    if ai_draft_blocked:
        logger.warning("[BillNyay] Draft discarded for case %s: it states details with no source.", case_id)
        letter = standard_appeal_letter(language).strip()
        drafting.appeal_letter = letter
        drafting.scorecard = run_judge_agent(
            appeal_letter=letter,
            denial_details=denial,
            clinical_evidence=clinical_evidence,
            regulatory_evidence=regulatory_evidence,
        )

    return await _save_letter(
        db, case_id, language, drafting.appeal_letter, drafting.scorecard,
        llm_backed=ai_draft and not ai_draft_blocked,
        ai_draft_blocked=ai_draft_blocked,
        denial_facts_extracted=extraction.facts_extracted,
        letter_kind="hospital_bill_query" if bill_letter is not None else "insurer_denial_appeal",
        consensus=consensus.model_dump(mode="json"),
        revision_count=drafting.revision_count,
        revision_history=[r.model_dump() for r in drafting.revision_history],
    )


@on_statements_changed
async def refresh_appeal_annex(db: AsyncSession, case_id: str, source_module: str) -> None:
    """ADR-011: when a BillNyay statement is finalized, superseded, withdrawn or its review
    cancelled, re-render the stored letters' PDFs with the current annex and re-sign them.
    The letter text is unchanged (no LLM call). A copy downloaded earlier will now fail
    GET .../appeal/verify, which is the intended signal that it is out of date."""
    if source_module != "billnyay":
        return
    letters = await load_letters(db, case_id)
    if not letters:
        return
    _, annex = await clinical_annex_for(db, case_id)
    for record in letters.values():
        record.pdf_bytes, record.sha256_hash, record.hmac_signature = await render_signed_pdf(
            record.appeal_letter, case_id, annex
        )
    logger.info("[BillNyay] Re-rendered %d letter PDF annex(es) for case %s after a statement change.", len(letters), case_id)


async def draft_case_grievance(db: AsyncSession, case: KadiCase) -> GrievanceResponse:
    """IRDAI Bima Bharosa complaint package (#51), built from the same Auditor extraction
    as the appeal — this case's denial facts, or honest placeholders."""
    extraction = await extract_denial(db, case.id, empty_text_default=None)
    denial = extraction.denial
    complaint_text = (
        "Grievance Complaint filed under IRDAI Bima Bharosa Portal.\n"
        f"Case Reference: {case.id}\n"
        f"Denial/Reference Code: {denial.denial_code}\n"
        f"Procedure/Service Disputed: {denial.procedure_denied}\n"
        f"Insurer's Stated Reason: {denial.insurer_reason_snippet}\n"
        # The bill total is not the disputed amount, and the disputed amount is not read here.
        f"Disputed Amount: {UNSPECIFIED_FIELD}\n"
        "The policyholder disputes the above rejection/deduction and asks for a review."
    )
    # Required fields structure for manual copying
    fields = {
        "Complaint Type": "Claim Rejection / Unfair Deduction",
        "Insurer Category": "Health Insurance Company",
        "Disputed Amount": UNSPECIFIED_FIELD,
        "Policyholder Consent": "Yes",
    }
    return GrievanceResponse(
        case_id=case.id,
        complaint_text=complaint_text,
        denial_facts_extracted=extraction.facts_extracted,
        bima_bharosa_fields=fields,
        deep_link="https://bimabharosa.irdai.gov.in/RegisterNewGrievance",
    )
