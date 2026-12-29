"""
BimaNyay API Endpoints.

Handles health insurance denial audits, statutory clause analysis,
and multi-tier IRDAI grievance timeline tracking.
"""

import logging
import os
import uuid
from datetime import date, datetime
from typing import Literal, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Response, UploadFile, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select

from app.account_auth import require_principal
from app.case_auth import authorize_case, require_case_access
from app.clinical.serializers import annex_dict, statement_view
from app.clinical.service import current_statements_for_case, list_case_reviews
from app.config import settings
from app.consent import require_case_consent
from app.database import get_db
from app.models import BimaNyayCase, BimaNyayGrievance, BimaNyayTimelineEvent, KadiCase
from app.services.accounts import Principal
from app.telemetry import claim_flow_metrics as flow
from app.services.denial_letter import ALLOWED_LETTER_EXTENSIONS, DenialLetterReadResponse, OcrBusy, read_denial_letter
from app.services.policy_clause import MAX_REFERENCE_CHARS, MAX_TYPED_POLICY_CHARS, PolicyClauseResponse, find_in_file, find_in_text
from kadi.clinical_review.annex import NO_HUMAN_STATEMENT_NOTICE, render_annex
from bimanyay import (
    ClaimDenialInput,
    DeductionMatchInput,
    DeductionMatchResult,
    DisputeAuditResult,
    DisputeInput,
    DisputePlan,
    FollowUpInput,
    FollowUpResult,
    GrievanceTrackerResponse,
    analyze_insurance_denial,
    calculate_grievance_timeline,
    draft_follow_up,
    match_deduction,
    plan_dispute,
)

logger = logging.getLogger("arogyarakshak.api.bimanyay")
router = APIRouter()


async def _authorize_optional_case(
    case_id: Optional[str], db: AsyncSession, principal: Principal
) -> Optional[KadiCase]:
    """SEC-04: BimaNyay previously created dispute records with no case linkage at all.

    `case_id` stays optional (BimaNyay's own screen can be used without a case). When a caller
    DOES supply one, the case must exist, belong to the signed-in account (ADR-029, the same
    rule as every /cases/{case_id} route) and have opted into cross-module consent: the record
    becomes part of that case's shared context and is deleted with it.
    """
    if not case_id:
        return None

    result = await db.execute(select(KadiCase).where(KadiCase.id == case_id))
    case = result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
    authorize_case(case, principal=principal)

    return require_case_consent(case)


class TimelineRequest(BaseModel):
    insurer_name: str = Field(..., description="Insurance company name")
    date_initiated: str = Field(..., description="Date grievance initiated (YYYY-MM-DD)")
    claim_number: Optional[str] = Field(None, description="Insurance claim reference number")
    current_tier: Literal["LEVEL_1_GRO", "LEVEL_2_BIMA_BHAROSA", "LEVEL_3_OMBUDSMAN"] = Field(
        default="LEVEL_1_GRO", description="Current escalation tier"
    )
    language: Literal["en", "hi", "mr"] = Field(
        default="en",
        description="Language of the titles, instructions and explanations in the response. Hindi and Marathi are unreviewed machine text.",
    )
    insurer_reply_date: Optional[str] = Field(
        None,
        description=(
            "Date of the insurer's rejection or reply (YYYY-MM-DD). The Ombudsman's one-year limit "
            "runs from it; without it the start date is used and the response warns that the real "
            "deadline may be earlier."
        ),
    )

    # Audit 2026-12-11 (RT-05): an unreadable date used to become "today" silently, which
    # moved every deadline later. Refuse it instead (422 with the standard error payload).
    @field_validator("date_initiated", "insurer_reply_date")
    @classmethod
    def _iso_date(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        try:
            parsed = datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Use a real calendar date in the form YYYY-MM-DD.") from None
        return parsed.isoformat()

    @field_validator("insurer_reply_date")
    @classmethod
    def _reply_not_in_future(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and date.fromisoformat(value) > date.today():
            raise ValueError("The insurer's reply date cannot be in the future.")
        return value


@router.post("/analyze", response_model=DisputeAuditResult, status_code=status.HTTP_200_OK)
async def analyze_denial(
    req: ClaimDenialInput,
    language: str = "en",
    case_id: Optional[str] = Query(
        None, description="Optional: link this dispute record to an existing Kadi case (SEC-04)."
    ),
    db: AsyncSession = Depends(get_db),
    principal: Principal = Depends(require_principal),
):
    """
    Audits an insurance claim repudiation or deduction against IRDAI regulations.
    Generates 3-tier appeal documents: GRO, IRDAI Bima Bharosa, and Ombudsman in English, Hindi, or Marathi.
    """
    linked_case = await _authorize_optional_case(case_id, db, principal)
    try:
        with flow.flow_span("bimanyay.analyze", category=str(req.denial_category), language=language):
            result = analyze_insurance_denial(req, language=language)
        flow.record_appeal_analysis(str(req.denial_category), str(result.outcome), language)

        # Persist audit record in database
        record_id = str(uuid.uuid4())
        case_record = BimaNyayCase(
            id=record_id,
            case_id=linked_case.id if linked_case else None,
            # ADR-026: a signed-in caller's stand-alone record belongs to the account, so
            # account deletion erases it. Case-linked records go with their case.
            owner_user_id=None if linked_case else principal.user.id,
            policy_number=req.policy_number,
            insurer_name=req.insurer_name,
            policy_age_years=req.policy_age_years,
            claimed_amount=req.claimed_amount,
            denied_amount=req.denied_or_deducted_amount,
            denial_category=req.denial_category,
            denial_reason_raw=req.denial_reason_raw,
            diagnosis=req.diagnosis,
            outcome=result.outcome,
            primary_grounds=result.primary_dispute_grounds,
            gro_letter=result.level_1_gro_appeal if linked_case else None,
            bima_bharosa_text=result.level_2_bimabharosa_text if linked_case else None,
            ombudsman_statement=result.level_3_ombudsman_grounds if linked_case else None,
        )
        if linked_case:
            # ADR-041: a case has one dispute record, the newest. The claim pack and the clinical
            # review already read only that one; older rows were extra copies of health details.
            await db.execute(delete(BimaNyayCase).where(BimaNyayCase.case_id == linked_case.id))
        else:
            # ADR-060: the same without a case. Each answered question checks again, so rows would pile up.
            await db.execute(
                delete(BimaNyayCase).where(
                    BimaNyayCase.case_id.is_(None),
                    BimaNyayCase.owner_user_id == principal.user.id,
                    BimaNyayCase.policy_number == req.policy_number,
                )
            )
        db.add(case_record)
        await db.commit()

        return result
    except Exception as exc:
        # Re-raised so the application-wide handler returns a safe payload with a
        # correlation id. Returning str(e) here leaked internal detail to the client.
        # Type only: the message or a SQL parameter can carry the policy number.
        logger.error("Error analyzing claim denial (%s)", type(exc).__name__)
        raise


@router.post("/follow-up", response_model=FollowUpResult, status_code=status.HTTP_200_OK)
async def follow_up_letter(
    req: FollowUpInput,
    response: Response,
    language: str = "en",
    principal: Principal = Depends(require_principal),
):
    """
    Drafts the reply to the insurer's answer to a first appeal. It says what changed and states only the grounds the
    newest facts support; anything the first appeal relied on that they no longer support is listed as dropped.
    Nothing is stored: the request and the letter exist only for this call.
    """
    # The letter quotes the person's own documents: keep it out of any shared cache.
    response.headers["Cache-Control"] = "no-store"
    with flow.flow_span("bimanyay.follow_up", reply_kind=str(req.reply_kind), language=language):
        result = draft_follow_up(req, language=language)
    flow.record_followup(str(req.reply_kind), str(result.outcome))
    return result


@router.post("/dispute", response_model=DisputePlan, status_code=status.HTTP_200_OK)
async def plan_dispute_route(
    req: DisputeInput,
    response: Response,
    language: str = "en",
    principal: Principal = Depends(require_principal),
):
    """
    The next step of a dispute after the first complaint, with the letters and papers for it, the conditions of the Insurance
    Ombudsman, the office for the person's state and notes for a hearing (ADR-076). It never says how a case will end.
    Nothing is stored: the dates, the state and the letters exist only for this call.
    """
    response.headers["Cache-Control"] = "no-store"
    with flow.flow_span("bimanyay.dispute", answer=req.answer, language=language):
        plan = plan_dispute(req, language=language)
    flow.record_dispute(plan.step.kind)
    return plan


@router.post("/deductions/match", response_model=DeductionMatchResult, status_code=status.HTTP_200_OK)
async def match_deductions_route(
    req: DeductionMatchInput,
    response: Response,
    principal: Principal = Depends(require_principal),
):
    """
    Shows which lines of the person's itemised bill add up to the amount the insurer deducted. Arithmetic on the
    amounts sent in; it makes no finding about the insurer. Nothing is stored.
    """
    response.headers["Cache-Control"] = "no-store"
    with flow.flow_span("bimanyay.deduction_match", lines=len(req.lines)) as span:
        result = match_deduction(req)
        if span is not None:
            span.set_attribute("arogya.outcome", result.outcome)
    flow.record_deduction_match(result.outcome, len(req.lines))
    return result


async def _checked_upload(file: UploadFile) -> bytes:
    """The bytes of a letter or a policy, once its type and size are allowed."""
    extension = os.path.splitext(file.filename or "")[1].lower()
    if extension not in ALLOWED_LETTER_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported document type. Allowed: " + ", ".join(sorted(ALLOWED_LETTER_EXTENSIONS)),
        )
    file_bytes = await file.read(settings.max_upload_bytes + 1)
    if not file_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty document uploaded")
    if len(file_bytes) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Document exceeds the {settings.max_upload_bytes // (1024 * 1024)} MB upload limit.",
        )
    return file_bytes


def _reader_busy() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="The document reader is busy. Please try again in a moment.",
        headers={"Retry-After": "10"},
    )


@router.post("/denial-letter/read", response_model=DenialLetterReadResponse, status_code=status.HTTP_200_OK)
async def read_denial_letter_route(
    response: Response,
    file: UploadFile = File(..., description="The insurer's rejection letter: PDF, photo or text."),
    principal: Principal = Depends(require_principal),
):
    """
    Reads a rejection letter and proposes the facts the BimaNyay form asks for, each with the
    exact words it came from. Nothing is stored: the file, its text and the result exist only
    for this request. The person must confirm every value before it is used.
    """
    file_bytes = await _checked_upload(file)
    try:
        result = await read_denial_letter(file_bytes, file.filename or "")
    except OcrBusy:
        raise _reader_busy() from None
    # The result quotes the person's letter: keep it out of any shared cache.
    response.headers["Cache-Control"] = "no-store"
    return result


@router.post("/policy-clause/find", response_model=PolicyClauseResponse, status_code=status.HTTP_200_OK)
async def find_policy_clause_route(
    response: Response,
    clause_reference: str = Form(..., min_length=1, max_length=MAX_REFERENCE_CHARS, description="The clause as the insurer's letter writes it."),
    file: Optional[UploadFile] = File(None, description="The person's policy: PDF, photo or text. Send this or policy_text."),
    policy_text: Optional[str] = Form(None, max_length=MAX_TYPED_POLICY_CHARS, description="The policy's words, pasted. Send this or file."),
    principal: Principal = Depends(require_principal),
):
    """
    Finds the clause an insurer cites in the person's own policy. Every returned text is an exact quote from the policy, with
    its page. When the clause is not there, stands in several places, or its number and title do not belong together, the
    answer says so and nothing is chosen. Nothing is stored: the policy and the result exist only for this request.
    """
    typed = (policy_text or "").strip()
    if bool(typed) == (file is not None):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Send the policy as a file or as text, one of the two.")
    try:
        if file is not None:
            result = await find_in_file(await _checked_upload(file), file.filename or "", clause_reference)
        else:
            result = await find_in_text(typed, clause_reference)
    except OcrBusy:
        raise _reader_busy() from None
    # The result quotes the person's policy: keep it out of any shared cache.
    response.headers["Cache-Control"] = "no-store"
    return result


@router.post("/timeline", response_model=GrievanceTrackerResponse, status_code=status.HTTP_200_OK)
async def track_timeline(
    req: TimelineRequest,
    case_id: Optional[str] = Query(
        None, description="Optional: link this grievance record to an existing Kadi case (SEC-04)."
    ),
    db: AsyncSession = Depends(get_db),
    principal: Principal = Depends(require_principal),
):
    """
    Calculates statutory milestone deadlines and SLA tracking for dispute escalation.
    """
    linked_case = await _authorize_optional_case(case_id, db, principal)
    try:
        timeline = calculate_grievance_timeline(
            insurer_name=req.insurer_name,
            date_initiated=req.date_initiated,
            claim_number=req.claim_number,
            current_tier=req.current_tier,
            insurer_reply_date=req.insurer_reply_date,
            language=req.language,
        )
        # The stored record stays in English whatever language the person reads, so the claim pack and any other
        # reader of it see one canonical wording.
        stored = timeline if req.language == "en" else calculate_grievance_timeline(
            insurer_name=req.insurer_name,
            date_initiated=req.date_initiated,
            claim_number=req.claim_number,
            current_tier=req.current_tier,
            insurer_reply_date=req.insurer_reply_date,
        )

        flow.record_timeline(str(req.language), str(req.current_tier))

        # Persist grievance record
        grievance_id = str(uuid.uuid4())
        grievance_record = BimaNyayGrievance(
            id=grievance_id,
            case_id=linked_case.id if linked_case else None,
            owner_user_id=None if linked_case else principal.user.id,
            claim_number=req.claim_number,
            insurer_name=req.insurer_name,
            current_tier=req.current_tier,
            date_initiated=req.date_initiated,
        )
        db.add(grievance_record)

        for event in stored.timeline_events:
            event_record = BimaNyayTimelineEvent(
                id=str(uuid.uuid4()),
                grievance_id=grievance_id,
                tier=event.tier,
                title=event.title,
                deadline_date=event.deadline_date,
                status=event.status,
                instructions=event.instructions,
            )
            db.add(event_record)

        await db.commit()
        return timeline
    except Exception as exc:
        logger.error("Error tracking grievance timeline (%s)", type(exc).__name__)
        raise


@router.get("/cases/{case_id}/clinical-statements")
async def clinical_statements_for_appeal(
    case_id: str,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Finalized, attributed clinician statements for this case's BimaNyay appeal (ADR-011),
    plus the verbatim annex to append to the GRO / Bima Bharosa / Ombudsman drafts. When
    none exists the annex says so — the drafts must never imply a clinician's opinion."""
    require_case_consent(case)
    statements = await current_statements_for_case(db, case_id, ["bimanyay"])
    reviews = [r for r in await list_case_reviews(db, case_id) if r.source_module == "bimanyay"]
    return {
        "case_id": case_id,
        "human_clinical_statement_attached": bool(statements),
        "statements": [statement_view(s) for s in statements],
        "reviews": [{"review_id": r.id, "status": r.status} for r in reviews],
        # Appended to insurer-facing drafts only when a statement exists.
        "annex_text": render_annex([annex_dict(s) for s in statements]) if statements else "",
        # Patient-facing only; never paste this into a filing.
        "clinical_statement_notice": "" if statements else NO_HUMAN_STATEMENT_NOTICE,
    }
