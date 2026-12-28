"""
After the cashless request was sent: a question from the insurer, or a refusal (ADR-069, plan item P7).

Neither changes the sheet. The question is answered in memory and is not stored or logged. A refusal is handed to BimaNyay
through the shared claim record (ADR-041), so no module reads another one's tables.
"""

from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from daavisetu.insurer_questions import ConfirmedDetails, QuestionReply, Topic, answer_question
from kadi.claim_facts import DenialCategory, FactKey, FactSource

from app import daavisetu_playbooks as playbooks
from app.clinical import service as clinical_service
from app.clinical.context import load_entity_records
from app.models import DaaviSetuClaim, KadiCase
from app.services import claim_facts
from app.services.daavisetu_claims import confirmed_sheet

# What the BimaNyay check cannot start without (bimanyay.models.ClaimDenialInput).
_CHECK_NEEDS = (
    FactKey.INSURER_NAME, FactKey.POLICY_NUMBER, FactKey.POLICY_AGE_YEARS, FactKey.CLAIMED_AMOUNT, FactKey.DENIED_AMOUNT,
    FactKey.STATED_REASON, FactKey.DIAGNOSIS,
)


class OtherDispute(Exception):
    """The case already holds another kind of rejection, whose details must not be mixed with this one."""


@dataclass(frozen=True)
class Refusal:
    """What the person says about the refusal. Everything is optional: nothing is guessed."""

    insurer_name: Optional[str] = None
    reason: Optional[str] = None
    letter_date: Optional[date] = None
    whole_amount_refused: Optional[bool] = None


def _rupees(amount: float) -> str:
    return f"{amount:.2f}"


async def reply_to_question(db: AsyncSession, case: KadiCase, question: str, topics: Optional[Sequence[Topic]]) -> QuestionReply:
    facts = {f["key"]: f["value"] for f in await claim_facts.list_facts(db, case.id)}
    sheet = await confirmed_sheet(db, case.id)
    if sheet:
        details = ConfirmedDetails(
            patient_name=sheet.patient_name, policy_number=sheet.policy_number, hospital_name=sheet.hospital_name,
            diagnosis=sheet.diagnosis or None, treatment_plan=sheet.treatment_plan or None,
            estimated_cost=None if sheet.estimated_cost is None else _rupees(sheet.estimated_cost),
        )
    else:
        # The diagnosis is quoted "as written on the request", so without a sheet there is none to quote.
        details = ConfirmedDetails(policy_number=facts.get("policy_number"), hospital_name=facts.get("hospital_name"))
    details.insurer_name = facts.get("insurer_name")
    checklist = playbooks.build_report(
        await load_entity_records(db, case.id), case.total_charged or 0.0, await clinical_service.latest_fact_decisions(db, case.id), None
    )
    return answer_question(question, topics, details, checklist.items)


def _carried(sheet: Optional[DaaviSetuClaim], refusal: Refusal) -> Dict[FactKey, str]:
    values: Dict[FactKey, Optional[str]] = {
        FactKey.DENIAL_CATEGORY: DenialCategory.CASHLESS_REFUSED.value,
        FactKey.INSURER_NAME: refusal.insurer_name,
        FactKey.STATED_REASON: refusal.reason,
        FactKey.LETTER_DATE: refusal.letter_date.isoformat() if refusal.letter_date else None,
    }
    if sheet:
        values[FactKey.POLICY_NUMBER] = sheet.policy_number
        values[FactKey.HOSPITAL_NAME] = sheet.hospital_name
        values[FactKey.DIAGNOSIS] = sheet.diagnosis
        if sheet.sum_insured:
            values[FactKey.SUM_INSURED] = _rupees(sheet.sum_insured)
        if sheet.estimated_cost:
            # For a refused cashless request BimaNyay calls these the amount asked for and the amount not approved (ADR-046).
            values[FactKey.CLAIMED_AMOUNT] = _rupees(sheet.estimated_cost)
            if refusal.whole_amount_refused:
                values[FactKey.DENIED_AMOUNT] = _rupees(sheet.estimated_cost)
    return {key: value.strip() for key, value in values.items() if value and value.strip()}


async def hand_over_refusal(db: AsyncSession, case: KadiCase, refusal: Refusal) -> Dict[str, List[Any]]:
    """Puts the confirmed details where BimaNyay reads them. Raises OtherDispute, or claim_facts.InvalidFact. Commits."""
    held = {f["key"]: f["value"] for f in await claim_facts.list_facts(db, case.id)}
    if held.get(FactKey.DENIAL_CATEGORY.value) not in (None, DenialCategory.CASHLESS_REFUSED.value):
        raise OtherDispute()
    carried = _carried(await confirmed_sheet(db, case.id), refusal)
    saved = await claim_facts.save_facts(
        db, case.id, [{"key": key, "value": value, "source": FactSource.TYPED} for key, value in carried.items()]
    )
    now_held = {f["key"] for f in saved}
    return {"carried": list(carried), "still_needed": [key for key in _CHECK_NEEDS if key.value not in now_held]}
