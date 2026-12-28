"""DaaviSetu routes for after the cashless request was sent: a question from the insurer, or a refusal (ADR-069)."""

from datetime import date
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy.ext.asyncio import AsyncSession

from app.case_auth import require_case_access
from app.consent import require_case_consent
from app.database import get_db
from app.models import KadiCase
from app.services import claim_facts
from app.services.daavisetu_after_request import OtherDispute, Refusal, hand_over_refusal, reply_to_question
from daavisetu.insurer_questions import MAX_QUESTION_CHARS, TOPICS, QuestionReply, Topic
from kadi.claim_facts import MAX_VALUE_CHARS, FactKey

router = APIRouter()


class InsurerQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    question: str = Field("", max_length=MAX_QUESTION_CHARS, description="What the insurer or TPA asked, in its own words. Not stored.")
    topics: Optional[List[Topic]] = Field(
        None, max_length=len(TOPICS), description="What the person says it is about. Without it the words of the question decide."
    )

    @model_validator(mode="after")
    def _something_was_asked(self) -> "InsurerQuestion":
        if not self.question and not self.topics:
            raise ValueError("Type the question or pick what it is about.")
        return self


class RefusedRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    insurer_name: Optional[str] = Field(None, max_length=300)
    reason: Optional[str] = Field(None, max_length=MAX_VALUE_CHARS, description="The reason the insurer or TPA gave, in its own words.")
    letter_date: Optional[date] = Field(None, description="The date of the refusal.")
    whole_amount_refused: Optional[bool] = Field(None, description="Null when the person is not sure.")


class RefusalHandedOver(BaseModel):
    next_module: Literal["bimanyay"] = "bimanyay"
    carried: List[FactKey] = Field(..., description="Details now in the case's claim record, where BimaNyay reads them.")
    still_needed: List[FactKey] = Field(..., description="Details the BimaNyay check still has to ask the person for.")


@router.post("/cases/{case_id}/claim/question", response_model=QuestionReply)
async def answer_insurer_question(
    case_id: str, req: InsurerQuestion, case: KadiCase = Depends(require_case_access), db: AsyncSession = Depends(get_db)
):
    """Drafts a reply for the hospital desk from confirmed details. Makes no medical statement, and sends nothing."""
    require_case_consent(case)
    return await reply_to_question(db, case, req.question, req.topics)


@router.post("/cases/{case_id}/claim/refused", response_model=RefusalHandedOver)
async def hand_refusal_to_bimanyay(
    case_id: str, req: RefusedRequest, case: KadiCase = Depends(require_case_access), db: AsyncSession = Depends(get_db)
):
    """The cashless request was refused: carries the confirmed details over, so the BimaNyay check starts with them."""
    require_case_consent(case)
    try:
        return await hand_over_refusal(db, case, Refusal(**req.model_dump()))
    except OtherDispute:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This case already has the details of another rejection. Remove them on the case page first, "
                   "or start a new case for the refused cashless request.",
        )
    except claim_facts.InvalidFact as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc))
    except claim_facts.ConcurrentUpdate:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="These details were changed at the same moment. Try again.")
