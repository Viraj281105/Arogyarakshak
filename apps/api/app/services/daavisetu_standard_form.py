"""
The standard cashless form of a case: use cases (P1, ADR-074).

The name, the policy number and the hospital come from the information sheet the person has confirmed (ADR-069). Every other
answer lives only in the request that makes the PDF: it is not stored and not logged.
"""

from typing import Dict, List, Mapping, Optional

from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from daavisetu.sheet_progress import Proposal
from daavisetu.standard_form import FIELD, FIELDS, FROM_SHEET, PARTS, QUESTIONS, SOURCE, FormField, FormPart, FormSource
from daavisetu.standard_form_answers import AnswerProblem, AnswersRefused, checked_answers, propose_answers
from daavisetu.standard_form_pdf import checked_standard_form

from app.models import KadiCase
from app.services import claim_facts
from app.services.daavisetu_claims import NoSheet, SheetNotConfirmed, confirmed_sheet, sheet_to_print


class StandardForm(BaseModel):
    source: FormSource
    parts: List[FormPart]
    questions: Dict[str, str] = Field(..., description="Lines that only introduce the fields whose `under` names them.")
    fields: List[FormField] = Field(..., description="All fields, in the order of the official form.")
    from_sheet: Optional[Dict[str, str]] = Field(
        None, description="The values taken from the confirmed information sheet. Null: there is no confirmed sheet yet, so no form can be made."
    )
    proposals: Dict[str, List[Proposal]] = Field(..., description="What the case holds for a field. It waits for the person's yes.")


async def form_of(db: AsyncSession, case: KadiCase) -> StandardForm:
    sheet = await confirmed_sheet(db, case.id)
    facts = {f["key"]: f["value"] for f in await claim_facts.list_facts(db, case.id)}
    return StandardForm(
        source=SOURCE, parts=list(PARTS), questions=QUESTIONS, fields=list(FIELDS),
        from_sheet={name: getattr(sheet, name) for name in FROM_SHEET} if sheet else None, proposals=propose_answers(facts),
    )


async def make_form(db: AsyncSession, case: KadiCase, answers: Mapping[str, str]) -> bytes:
    """The PDF, read back. Raises NoSheet, SheetNotConfirmed or AnswersRefused. Stores nothing."""
    sheet = await sheet_to_print(db, case.id)
    printed = {name: " ".join(getattr(sheet, name).split()) for name in FROM_SHEET}
    return checked_standard_form(sheet.id, {**printed, **checked_answers(answers)})


def refused_message(problems: List[AnswerProblem]) -> str:
    """Names the fields as the form does, never what was written in them."""
    names = [FIELD[p.field].label.rstrip(":") if p.field in FIELD else "a field that is not on the form" for p in problems]
    return "The form was not made. Check: " + "; ".join(dict.fromkeys(names)) + "."


__all__ = ["AnswersRefused", "NoSheet", "SheetNotConfirmed", "StandardForm", "form_of", "make_form", "refused_message"]
