"""DaaviSetu routes for the full standard cashless form, Part C (P1, ADR-074)."""

from typing import Dict, NoReturn

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.contract import file_response
from app.case_auth import require_case_access
from app.consent import require_case_consent
from app.database import get_db
from app.models import KadiCase
from app.services import daavisetu_standard_form as forms
from daavisetu.standard_form import FAMILY_FIELDS

router = APIRouter()


class StandardFormAnswers(BaseModel):
    """What the person typed or said yes to. A field that is left out stays empty on the paper; nothing is filled in for it."""

    model_config = ConfigDict(extra="forbid")

    answers: Dict[str, str] = Field(
        default_factory=dict, max_length=len(FAMILY_FIELDS),
        description="Field id to answer, for the fields whose `who` is `family`. Boxes: one of the field's `options`. Date of birth: "
        "YYYY-MM-DD. Age: years, or years/months. Not stored.",
    )


def _conflict(message: str) -> NoReturn:
    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=message)


@router.get("/cases/{case_id}/claim/standard-form", response_model=forms.StandardForm)
async def standard_form(case_id: str, case: KadiCase = Depends(require_case_access), db: AsyncSession = Depends(get_db)):
    """All fields of the official form, who fills each one, and what this case holds for the family's part."""
    require_case_consent(case)
    return await forms.form_of(db, case)


@router.post("/cases/{case_id}/claim/standard-form", response_class=Response, responses=file_response("application/pdf"))
async def make_standard_form(
    case_id: str, req: StandardFormAnswers, case: KadiCase = Depends(require_case_access), db: AsyncSession = Depends(get_db)
):
    """The full form as a PDF on our own paper, read back first. The doctor's, the hospital's and the declaration fields are empty,
    and an answer for one of them is refused (422). The answers are used for this file only and are not stored."""
    require_case_consent(case)
    try:
        pdf = await forms.make_form(db, case, req.answers)
    except forms.NoSheet:
        _conflict("Confirm the patient's name, the policy number and the hospital on the information sheet first.")
    except forms.SheetNotConfirmed:
        _conflict("The information sheet of this case has to be checked again first.")
    except forms.AnswersRefused as refused:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={"message": forms.refused_message(refused.problems), "failed_fields": [p.model_dump() for p in refused.problems]},
        )
    return Response(
        content=pdf, media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=cashless_form_{case_id}.pdf"},
    )
