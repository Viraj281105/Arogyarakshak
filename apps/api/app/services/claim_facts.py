"""The shared claim record of a case — use cases (ADR-041).

What may be stored is decided in kadi.claim_facts. Modules read confirmed facts here, never from
each other's tables. A value is never logged.
"""

import secrets
from datetime import datetime
from typing import Any, Dict, List, Sequence, Tuple

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from billnyay.hospital import Hospital, from_answers, is_known_place
from bimanyay.ombudsman_offices import STATES
from kadi.claim_facts import FactError, FactKey, FactSource, clean_quote, clean_value

from app.models import KadiCaseFact

# Far above real use; the oldest values go first.
MAX_EARLIER_VALUES = 20
_ORDER = {key.value: position for position, key in enumerate(FactKey)}


class InvalidFact(Exception):
    """One fact cannot be stored. Names the fact, never its value."""

    def __init__(self, key: FactKey, reason: str) -> None:
        super().__init__(f"{key.value}: {reason}")


class ConcurrentUpdate(Exception):
    """Two saves arrived together; the caller should load the facts again."""


class FactNotFound(Exception):
    pass


async def _rows(db: AsyncSession, case_id: str) -> List[KadiCaseFact]:
    result = await db.execute(select(KadiCaseFact).where(KadiCaseFact.case_id == case_id))
    return list(result.scalars().all())


def _view(rows: Sequence[KadiCaseFact]) -> List[Dict[str, Any]]:
    earlier: Dict[str, List[KadiCaseFact]] = {}
    for row in rows:
        if row.replaced_at is not None:
            earlier.setdefault(row.key, []).append(row)
    current = sorted((r for r in rows if r.replaced_at is None), key=lambda r: _ORDER.get(r.key, len(_ORDER)))
    return [
        {
            "key": r.key, "value": r.value, "source": r.source, "quote": r.quote, "confirmed_at": r.confirmed_at,
            "earlier": [
                {"value": e.value, "source": e.source, "confirmed_at": e.confirmed_at, "replaced_at": e.replaced_at}
                for e in sorted(earlier.get(r.key, []), key=lambda e: e.replaced_at, reverse=True)
            ],
        }
        for r in current
    ]


async def list_facts(db: AsyncSession, case_id: str) -> List[Dict[str, Any]]:
    return _view(await _rows(db, case_id))


async def hospital_of(db: AsyncSession, case_id: str) -> Hospital:
    """What the person said about the hospital: it decides which CGHS rates apply."""
    held = {r.key: r.value for r in await _rows(db, case_id) if r.replaced_at is None}
    return from_answers({
        "city": held.get(FactKey.HOSPITAL_CITY.value),
        "accreditation": held.get(FactKey.HOSPITAL_ACCREDITATION.value),
        "ward": held.get(FactKey.WARD_TYPE.value),
    })


async def save_facts(db: AsyncSession, case_id: str, facts: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Saves what the person confirmed: all of the facts or none. Facts not sent are left alone. A value
    equal to the stored one changes nothing, so its first source and date stay. Commits."""
    now = datetime.utcnow()
    cleaned: List[Tuple[FactKey, FactSource, str, Any]] = []
    for fact in facts:
        key, source = FactKey(fact["key"]), FactSource(fact["source"])
        try:
            value = clean_value(key, fact["value"], now.date())
            if key is FactKey.HOSPITAL_CITY and not is_known_place(value):
                raise FactError("Choose a city from the list, or say it is another place.")
            if key is FactKey.HOME_STATE and value not in STATES:
                raise FactError("Choose a state or union territory from the list.")
            cleaned.append((key, source, value, clean_quote(key, source, fact.get("quote"), value)))
        except FactError as exc:
            raise InvalidFact(key, str(exc)) from None

    rows = await _rows(db, case_id)
    current = {r.key: r for r in rows if r.replaced_at is None}
    new: List[KadiCaseFact] = []
    for key, source, value, quote in cleaned:
        held = current.get(key.value)
        if held is not None and held.value == value:
            continue
        if held is not None:
            held.replaced_at = now
            past = sorted((r for r in rows if r.key == key.value and r.replaced_at), key=lambda r: r.replaced_at, reverse=True)
            for row in past[MAX_EARLIER_VALUES:]:
                await db.delete(row)
        new.append(KadiCaseFact(
            id=f"FACT-{secrets.token_hex(10)}", case_id=case_id, key=key.value, value=value,
            source=source.value, quote=quote, confirmed_at=now,
        ))
    try:
        # The old values are marked replaced first: only one value of a fact may be current.
        await db.flush()
        db.add_all(new)
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise ConcurrentUpdate() from None
    return await list_facts(db, case_id)


async def remove_fact(db: AsyncSession, case_id: str, key: FactKey) -> None:
    """Removes the fact and every earlier value of it. Commits."""
    result = await db.execute(
        delete(KadiCaseFact).where(KadiCaseFact.case_id == case_id, KadiCaseFact.key == key.value)
    )
    if not result.rowcount:
        raise FactNotFound()
    await db.commit()
