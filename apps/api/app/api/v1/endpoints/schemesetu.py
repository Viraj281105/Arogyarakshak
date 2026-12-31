"""
SchemeSetu API Endpoints.

Handles government healthcare scheme eligibility checks (PMJAY, MJPJAY).
"""

from datetime import datetime
from typing import Any, List, Literal, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.contract import Number, WholeNumber
from app.auto_triggers import run_triggers_in_background, upsert_insight
from app.case_auth import require_case_access
from app.consent import require_case_consent
from app.database import get_db
from app.models import KadiCase, KadiModuleInsight, SchemeSetuCaseProfile
from app.services.schemesetu_eligibility import (  # noqa: F401 — re-exported for existing importers
    CaseMedicalNeedMissing,
    build_case_eligibility,
    case_medical_need,
)
# Import schemesetu packages
from schemesetu.agent import check_eligibility, EligibilityRequest, SchemeResult, ThreeWay
from schemesetu.household import HouseholdAnswers, HouseholdCheck, check_household
from schemesetu.treatments import MAX_TEXT, TreatmentSearch, search_treatments
from schemesetu.triggers import IncomeProfile, IncomeTriggerDecision, evaluate_income_trigger
from schemesetu.reasoning_agent import reason_about_eligibility, EligibilityReasoning
from schemesetu.trend_estimator import (
    project_future_eligibility,
    EligibilityTrendResult,
    IncomeDataPoint,
)
from schemesetu.transition_adviser import advise_transition, TransitionAdvice

router = APIRouter()


# --- Pydantic Schemas ---------------------------------------------------------
class DecidingAnswers(BaseModel):
    """The facts that can decide a scheme. Omit (or null) when not asked. Not stored."""

    has_member_aged_70_or_above: Optional[bool] = Field(None, description="A family member is aged 70 or above")
    is_asha_or_anganwadi_family: Optional[bool] = Field(
        None, description="A family member is an ASHA, Anganwadi Worker or Anganwadi Helper"
    )
    on_pmjay_list: Optional[ThreeWay] = Field(
        None, description="What the official PM-JAY check or a hospital help desk said: the family is on the list, or it is not"
    )
    maharashtra_ration_card: Optional[ThreeWay] = Field(
        None, description="The family has a ration card issued by Maharashtra. Left out, it counts as not known: MJPJAY is then not certain"
    )
    antyodaya_ration_card: Optional[ThreeWay] = Field(
        None, description="That ration card is an Antyodaya card. In Maharashtra it decides PM-JAY (order of 28 July 2023, page 3)"
    )
    maharashtra_special_group: Optional[ThreeWay] = Field(
        None, description="Someone belongs to a special group of the Maharashtra order of 28 July 2023 (page 3, group C)"
    )

    def deciding_answers(self) -> dict:
        return {name: getattr(self, name) for name in DecidingAnswers.model_fields}


class IntakeEligibilityRequest(DecidingAnswers):
    income: Number = Field(..., description="Annual family income in INR", json_schema_extra={"example": 120000.0})
    location_state: str = Field(..., description="State of residence", json_schema_extra={"example": "Maharashtra"})
    category: str = Field(default="General", description="Social category", json_schema_extra={"example": "OBC"})
    medical_need: str = Field(..., description="Medical procedure or diagnosis", json_schema_extra={"example": "Heart bypass"})


class CaseIntakeEligibilityRequest(DecidingAnswers):
    """Intake for /cases/{case_id}/eligibility (#23).

    income, location_state and category are never derivable from a hospital bill, so
    they remain required, direct user input. Only medical_need may be omitted — it is
    then resolved from the case's Kadi-extracted diagnosis/procedure entities.
    """

    income: Number = Field(..., description="Annual family income in INR", json_schema_extra={"example": 120000.0})
    location_state: str = Field(..., description="State of residence", json_schema_extra={"example": "Maharashtra"})
    category: str = Field(default="General", description="Social category", json_schema_extra={"example": "OBC"})
    medical_need: Optional[str] = Field(
        None,
        description="Medical procedure or diagnosis. When omitted, resolved from the "
        "case's diagnosis/procedure entities as extracted by Kadi from BillNyay/"
        "DawaCheck uploads.",
    )



# --- Route Implementations ----------------------------------------------------

@router.post("/eligibility", response_model=List[SchemeResult], status_code=status.HTTP_200_OK)
async def check_scheme_eligibility(intake: IntakeEligibilityRequest):
    """Checks estimated government healthcare scheme eligibility based on intake variables."""
    # Convert api pydantic request to package pydantic request
    req = EligibilityRequest(
        income=intake.income,
        location_state=intake.location_state,
        category=intake.category,
        medical_need=intake.medical_need,
        **intake.deciding_answers(),
    )

    results = check_eligibility(req)
    return results


@router.post(
    "/cases/{case_id}/eligibility", response_model=List[SchemeResult], status_code=status.HTTP_200_OK
)
async def check_case_scheme_eligibility(
    case_id: str,
    intake: CaseIntakeEligibilityRequest,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Checks scheme eligibility using context Kadi extracted for this case (#23).

    This route reads cross-module case context (diagnosis/procedure entities), unlike
    the request-body-only /eligibility route above, so it requires the case's
    consent_opt_in (see app.consent) before returning anything.
    """
    require_case_consent(case)
    try:
        return await build_case_eligibility(
            case_id,
            income=intake.income,
            location_state=intake.location_state,
            category=intake.category,
            medical_need=intake.medical_need,
            **intake.deciding_answers(),
            db=db,
        )
    except CaseMedicalNeedMissing:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={
                "message": (
                    "medical_need was not supplied and no diagnosis or procedure was "
                    "extracted for this case. Provide it explicitly — eligibility "
                    "cannot be assessed against nothing."
                ),
            },
        )


@router.post("/household-check", response_model=HouseholdCheck, status_code=status.HTTP_200_OK)
async def household_check(answers: HouseholdAnswers):
    """A few answers in, one clear answer for each scheme out: qualifies, does not, or the one step that can decide it. Also
    the questions still worth asking, what to carry, and what to do when refused (ADR-068). Nothing is stored; every field
    may be left out, and an unknown answer counts neither for nor against the person."""
    return check_household(answers)


class TreatmentQuestion(BaseModel):
    text: str = Field(..., max_length=MAX_TEXT, description="A treatment as the person says it, in English, Hindi or Marathi")


@router.post("/treatment-search", response_model=TreatmentSearch, status_code=status.HTTP_200_OK)
async def treatment_search(question: TreatmentQuestion):
    """The entries of the Maharashtra list of treatments that are closest to what was typed, as printed, with their page
    (ADR-073). It never says that a treatment is covered: the person picks the entry, and an entry is not an approval. The
    text is sent in the body, so it stays out of addresses and access logs, and it is neither stored nor logged."""
    return search_treatments(question.text)


# --- Consent-bounded income profile & recommendation trigger (#92) ------------

class IncomeProfileRequest(BaseModel):
    annual_income_inr: Number = Field(..., ge=0, le=1e10, allow_inf_nan=False, json_schema_extra={"example": 120000.0})
    state: str = Field(..., min_length=2, max_length=64, json_schema_extra={"example": "Maharashtra"})


class IncomeProfileResponse(BaseModel):
    case_id: str
    annual_income_inr: float
    state: str
    trigger: IncomeTriggerDecision
    background_eligibility: Literal["queued", "not_ready", "not_triggered"]
    missing_context: List[str] = Field(default_factory=list)


class StoredIncomeProfile(BaseModel):
    case_id: str
    annual_income_inr: float
    state: str
    updated_at: Any


@router.put("/cases/{case_id}/income-profile", response_model=IncomeProfileResponse)
async def save_income_profile(
    case_id: str,
    body: IncomeProfileRequest,
    background_tasks: BackgroundTasks,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Saves the case's income profile and, when a scheme newly applies (first profile,
    or a move into a state with its own scheme), queues a background eligibility run (#92).

    Consent-bounded: without the case's stored consent_opt_in nothing is saved (403).
    Only annual income and state are stored. State decides which schemes apply; income is
    recorded but non-determinative, so an income change alone never queues a run.
    """
    require_case_consent(case)

    stored = await db.get(SchemeSetuCaseProfile, case_id)
    previous = IncomeProfile(annual_income_inr=stored.annual_income_inr, state=stored.state) if stored else None
    current = IncomeProfile(annual_income_inr=body.annual_income_inr, state=body.state.strip())
    decision = evaluate_income_trigger(current, previous)

    if stored is None:
        stored = SchemeSetuCaseProfile(case_id=case_id)
        db.add(stored)
    stored.annual_income_inr = current.annual_income_inr
    stored.state = current.state
    stored.updated_at = datetime.utcnow()
    await db.commit()

    background = "not_triggered"
    missing: List[str] = []
    if decision.status == "FIRE":
        if await case_medical_need(case_id, db):
            background_tasks.add_task(
                run_triggers_in_background, case_id, "income_profile_updated", ["schemesetu_eligibility"]
            )
            background = "queued"
        else:
            background = "not_ready"
            missing = ["diagnosis or procedure"]
            await upsert_insight(
                db,
                case_id,
                "schemesetu_eligibility",
                status="NOT_READY",
                trigger="income_profile_updated",
                missing_context=missing,
            )
            await db.commit()

    return IncomeProfileResponse(
        case_id=case_id,
        annual_income_inr=current.annual_income_inr,
        state=current.state,
        trigger=decision,
        background_eligibility=background,
        missing_context=missing,
    )


@router.get("/cases/{case_id}/income-profile", response_model=StoredIncomeProfile)
async def get_income_profile(
    case_id: str,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    require_case_consent(case)
    stored = await db.get(SchemeSetuCaseProfile, case_id)
    if stored is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No income profile saved for this case")
    return StoredIncomeProfile(
        case_id=case_id, annual_income_inr=stored.annual_income_inr, state=stored.state, updated_at=stored.updated_at
    )


@router.delete("/cases/{case_id}/income-profile", status_code=status.HTTP_204_NO_CONTENT)
async def delete_income_profile(
    case_id: str,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Withdraws the income profile. The scheme insight derived from it is deleted too."""
    require_case_consent(case)
    stored = await db.get(SchemeSetuCaseProfile, case_id)
    if stored is not None:
        await db.delete(stored)
    insight = (
        await db.execute(
            select(KadiModuleInsight).where(
                KadiModuleInsight.case_id == case_id, KadiModuleInsight.module_check == "schemesetu_eligibility"
            )
        )
    ).scalar_one_or_none()
    if insight is not None:
        await db.delete(insight)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/eligibility/reasoning", response_model=EligibilityReasoning, status_code=status.HTTP_200_OK)
async def eligibility_reasoning(intake: IntakeEligibilityRequest):
    """Returns the same eligibility verdict as /eligibility, plus a step-by-step
    reasoning trace of which criteria were checked and why (#21). See
    schemesetu.reasoning_agent for why this is an explainable rules index, not
    retrieval-augmented generation over a vector store."""
    req = EligibilityRequest(
        income=intake.income,
        location_state=intake.location_state,
        category=intake.category,
        medical_need=intake.medical_need,
        **intake.deciding_answers(),
    )
    return reason_about_eligibility(req)


class TrendEligibilityRequest(BaseModel):
    income_history: List[IncomeDataPoint] = Field(
        ..., min_length=2, description="At least 2 historical (year, annual_income) data points"
    )
    target_year: WholeNumber = Field(..., ge=1900, le=2200, description="Calendar year to project eligibility for")
    location_state: str
    category: str = "General"
    medical_need: str = "Not specified"


@router.post("/eligibility/trend", response_model=EligibilityTrendResult, status_code=status.HTTP_200_OK)
async def eligibility_trend(intake: TrendEligibilityRequest):
    """Projects income from caller-supplied historical data points via linear trend and
    runs the eligibility rules on it (#70). Income is non-determinative for both schemes,
    so the projection cannot change a verdict. ArogyaRakshak has no real historical
    demographic dataset of its own — see schemesetu.trend_estimator — so this only
    projects a trend from data the caller actually provides."""
    try:
        return project_future_eligibility(
            income_history=intake.income_history,
            target_year=intake.target_year,
            location_state=intake.location_state,
            category=intake.category,
            medical_need=intake.medical_need,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(e))


class TransitionEligibilityRequest(BaseModel):
    previous: IntakeEligibilityRequest
    current: IntakeEligibilityRequest


@router.post("/eligibility/transition", response_model=TransitionAdvice, status_code=status.HTTP_200_OK)
async def eligibility_transition(intake: TransitionEligibilityRequest):
    """Generates a transition checklist when eligibility moves between PMJAY and
    MJPJAY across two intakes (#71) — e.g. before/after relocating to/from Maharashtra."""
    previous_req = EligibilityRequest(
        income=intake.previous.income,
        location_state=intake.previous.location_state,
        category=intake.previous.category,
        medical_need=intake.previous.medical_need,
        **intake.previous.deciding_answers(),
    )
    current_req = EligibilityRequest(
        income=intake.current.income,
        location_state=intake.current.location_state,
        category=intake.current.category,
        medical_need=intake.current.medical_need,
        **intake.current.deciding_answers(),
    )
    return advise_transition(previous_req, current_req)
