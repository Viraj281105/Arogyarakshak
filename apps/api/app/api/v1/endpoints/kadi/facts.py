"""The shared claim record (ADR-041): facts the person confirmed or typed, so they come back on the next
visit and are asked for once. Mounted under /api/v1/kadi. Owner only, and only with the case's consent."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy.ext.asyncio import AsyncSession

from kadi.claim_facts import MAX_VALUE_CHARS, FactKey, FactSource

from app.api.contract import UtcDatetime
from app.case_auth import require_case_access
from app.consent import require_case_consent
from app.database import get_db
from app.models import KadiCase
from app.services import claim_facts

router = APIRouter()


class ClaimFactInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: FactKey
    value: str = Field(..., min_length=1, max_length=MAX_VALUE_CHARS, description="As confirmed or typed by the person.")
    source: FactSource
    quote: Optional[str] = Field(
        None, max_length=MAX_VALUE_CHARS,
        description="The letter's own words. Accepted only for stated_reason and clause_cited.",
    )


class ClaimFactsUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facts: List[ClaimFactInput] = Field(..., min_length=1, max_length=len(FactKey))

    @field_validator("facts")
    @classmethod
    def _each_fact_once(cls, facts: List[ClaimFactInput]) -> List[ClaimFactInput]:
        if len({f.key for f in facts}) != len(facts):
            raise ValueError("Send each fact once.")
        return facts


class EarlierFactValue(BaseModel):
    value: str
    source: FactSource
    confirmed_at: UtcDatetime
    replaced_at: UtcDatetime


class ClaimFact(BaseModel):
    key: FactKey
    value: str = Field(..., description="Names found in the reason, the clause and the diagnosis are masked.")
    source: FactSource
    quote: Optional[str]
    confirmed_at: UtcDatetime
    earlier: List[EarlierFactValue] = Field(..., description="Values this one replaced, newest first.")


class ClaimFactList(BaseModel):
    facts: List[ClaimFact]


@router.get("/cases/{case_id}/facts", response_model=ClaimFactList)
async def list_claim_facts(
    case_id: str, case: KadiCase = Depends(require_case_access), db: AsyncSession = Depends(get_db)
):
    """The claim facts the person confirmed for this case."""
    require_case_consent(case)
    return {"facts": await claim_facts.list_facts(db, case.id)}


@router.put("/cases/{case_id}/facts", response_model=ClaimFactList)
async def save_claim_facts(
    case_id: str,
    req: ClaimFactsUpdate,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Saves confirmed facts, all or none. Facts not sent stay as they are; a changed one keeps its old value."""
    require_case_consent(case)
    try:
        return {"facts": await claim_facts.save_facts(db, case.id, [f.model_dump() for f in req.facts])}
    except claim_facts.InvalidFact as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc))
    except claim_facts.ConcurrentUpdate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="These details were changed at the same moment. Load them again."
        )


@router.delete("/cases/{case_id}/facts/{key}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_claim_fact(
    case_id: str,
    key: FactKey,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Removes one fact and every earlier value of it."""
    try:
        await claim_facts.remove_fact(db, case.id, key)
    except claim_facts.FactNotFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="This detail is not saved for this case.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
