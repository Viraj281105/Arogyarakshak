"""DaaviSetu: what the person's own policy may not pay for a planned stay (plan item P5, ADR-083). Nothing is stored."""

import logging
from typing import List

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.account_auth import require_principal
from app.services.accounts import Principal
from daavisetu.coverage import CoverageCheck, PlannedStay, PolicyWords, check_coverage

logger = logging.getLogger("arogyarakshak.api.daavisetu")
router = APIRouter()

MAX_WORDS = 80


class CoverageRequest(BaseModel):
    """The values the person confirmed on their policy schedule, as `POST /kadi/cases/{case_id}/papers/read` gave them, and their plan."""

    model_config = ConfigDict(extra="forbid")

    policy: List[PolicyWords] = Field(..., min_length=1, max_length=MAX_WORDS, description="Only what the person confirmed. A treatment limit (sub_limit) may come more than once.")
    plan: PlannedStay = PlannedStay()

    @model_validator(mode="after")
    def _one_value_for_each_field(self) -> "CoverageRequest":
        fields = [words.field for words in self.policy if words.field != "sub_limit"]
        if len(fields) != len(set(fields)):
            raise ValueError("A field was given twice.")
        return self


@router.post("/coverage/check", response_model=CoverageCheck)
async def check_policy_coverage(req: CoverageRequest, response: Response, principal: Principal = Depends(require_principal)):
    """
    Compares the confirmed words of a policy schedule with a planned stay: the period, the sum insured, the room limit, the co-payment,
    limits for single treatments and the waiting periods. Every finding carries the words it rests on. It is not a promise that the
    insurer pays, and `not_checked` names what was not compared. Nothing is stored.
    """
    result = check_coverage(req.policy, req.plan)
    response.headers["Cache-Control"] = "no-store"  # the answer quotes the person's policy
    logger.info("coverage check: warnings=%d findings=%d", sum(f.outcome == "warning" for f in result.findings), len(result.findings))
    return result
