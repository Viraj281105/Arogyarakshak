"""
Server-Side Case Retention & Automatic Purge (SEC-03).

Before this module existed, the ONLY way a case (and everything derived from it) was
ever deleted was the client-initiated ``DELETE /cases/{id}`` route (P1-10) — which
requires presenting the case's access token. A client that simply lost that one-time
token (closed the tab, cleared the app's in-memory token store, uninstalled the mobile
app, or just never came back) had no way to ever trigger deletion again, so the case's
data was retained on the server indefinitely by default. That directly contradicted
ADR-003's description of case records as "transient".

This closes that gap with a TTL the server enforces on its own:

- Every case gets a `KadiCase.expires_at` deadline at creation
  (`created_at + settings.case_ttl_days`, see app/config.py) — set unconditionally,
  never dependent on any later client action.
- `sweep_expired_cases` runs on a periodic background task (started from the FastAPI
  lifespan, see app/main.py) and purges every case whose deadline has passed, using the
  exact same cascade (`purge_case`) the client-initiated DELETE route uses — so an
  expired case's entities, redacted document excerpt, generated PDFs, and any
  case-linked BimaNyay record (SEC-04) are all removed, not just the case row.
- A case with a NULL `expires_at` (a pre-existing row from before this column existed)
  is treated as already-expired and purged on the next sweep, never as "keep forever" —
  the safe default for retention is to expire, not to retain silently.

This documents and delivers the actual retention lifecycle ADR-003 always claimed:
cases are genuinely temporary, on a schedule the server itself enforces.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List

from sqlalchemy import delete, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import BimaNyayCase, BimaNyayGrievance, BimaNyayTimelineEvent, KadiCase

logger = logging.getLogger("arogyarakshak.api.case_retention")


async def find_expired_case_ids(db: AsyncSession, *, now: "datetime | None" = None) -> List[str]:
    """Case ids whose retention deadline has passed (or was never set — treated as
    already-expired, never as unlimited retention)."""
    now = now or datetime.utcnow()
    result = await db.execute(
        select(KadiCase.id).where(or_(KadiCase.expires_at.is_(None), KadiCase.expires_at <= now))
    )
    return [row[0] for row in result.all()]


async def sweep_expired_cases(db: AsyncSession) -> int:
    """Purges every expired case via the same cascade the client-initiated DELETE route
    uses. Returns the number of cases purged. Commits per case, so one bad case cannot
    abort the whole sweep."""
    from app.services.case_purge import purge_case

    expired_ids = await find_expired_case_ids(db)
    purged = 0
    for case_id in expired_ids:
        try:
            await purge_case(db, case_id)
            await db.commit()
            purged += 1
        except Exception:
            await db.rollback()
            logger.exception("Failed to purge expired case %s; will retry on the next sweep.", case_id)

    if purged:
        logger.info("Retention sweep purged %d expired case(s).", purged)
    return purged


async def sweep_expired_disputes(db: AsyncSession) -> int:
    """Deletes BimaNyay records made without a case once they are as old as a case may get. They hold a policy
    number and a diagnosis, and nothing else would ever remove them short of deleting the account."""
    cutoff = datetime.utcnow() - timedelta(days=settings.case_ttl_days)
    old_grievances = select(BimaNyayGrievance.id).where(
        BimaNyayGrievance.case_id.is_(None), BimaNyayGrievance.created_at <= cutoff
    )
    try:
        await db.execute(delete(BimaNyayTimelineEvent).where(BimaNyayTimelineEvent.grievance_id.in_(old_grievances)))
        removed = 0
        for model in (BimaNyayGrievance, BimaNyayCase):
            result = await db.execute(delete(model).where(model.case_id.is_(None), model.created_at <= cutoff))
            removed += result.rowcount or 0
        await db.commit()
    except Exception:
        await db.rollback()
        logger.exception("Dispute record sweep failed; will retry on the next sweep.")
        return 0
    if removed:
        logger.info("Retention sweep removed %d stand-alone dispute record(s).", removed)
    return removed


async def sweep_expired_account_records(db: AsyncSession) -> int:
    """ADR-026: deletes revoked, expired or idle sessions and used or expired account
    tokens so those tables stay bounded. Accounts themselves never expire."""
    from app.services.accounts import sweep_expired_account_records as sweep

    try:
        removed = await sweep(db)
        await db.commit()
    except Exception:
        await db.rollback()
        logger.exception("Account record sweep failed; will retry on the next sweep.")
        return 0
    if removed:
        logger.info("Retention sweep removed %d stale session/account-token row(s).", removed)
    return removed


async def run_retention_sweep_loop(stop_event: asyncio.Event) -> None:
    """Runs `sweep_expired_cases` on a fixed interval until `stop_event` is set — the
    long-running background task started from the FastAPI lifespan (app/main.py)."""
    from app.background import get_background_session

    while not stop_event.is_set():
        try:
            async with get_background_session() as session:
                await sweep_expired_cases(session)
                await sweep_expired_disputes(session)
                await sweep_expired_account_records(session)
        except Exception:
            logger.exception("Retention sweep iteration failed; will retry on the next interval.")

        try:
            await asyncio.wait_for(stop_event.wait(), timeout=settings.case_purge_interval_seconds)
        except asyncio.TimeoutError:
            pass  # normal: interval elapsed, loop again
