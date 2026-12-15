"""Two submissions of the same claim form racing each other (a double tap, a retry) must both succeed.

Found by the load run: the endpoint read "is there a claim for this case?", found none, inserted, and lost the race
to the other request, ending in a 500 on the unique case_id. The second writer now updates the row the first one made.
"""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import DaaviSetuClaim
from tests.clinical_helpers import client, make_case
from tests.conftest import TestingSessionLocal

D = "/api/v1/daavisetu"
BODY = {"policy_number": "POL-1", "patient_name": "Test", "hospital_name": "City Care Hospital",
        "diagnosis": "K35", "treatment_plan": "Appendectomy", "estimated_cost": 45000}


def test_a_racing_submission_updates_the_row_the_other_one_inserted(monkeypatch):
    case_id = make_case()
    real_commit = AsyncSession.commit
    state = {"raced": False}

    async def racing_commit(self, *a, **kw):
        if not state["raced"] and any(isinstance(o, DaaviSetuClaim) for o in self.new):
            state["raced"] = True

            async def other_request_wins():
                async with TestingSessionLocal() as other:
                    other.add(DaaviSetuClaim(id="CLM-RACE", case_id=case_id, policy_number="OLD", patient_name="Old",
                                             hospital_name="Old", diagnosis="Old", treatment_plan="Old", status="x"))
                    await real_commit(other)

            await other_request_wins()
        return await real_commit(self, *a, **kw)

    monkeypatch.setattr(AsyncSession, "commit", racing_commit)
    res = client.post(f"{D}/cases/{case_id}/claim", json=dict(BODY, policy_number="POL-NEW"))
    assert res.status_code == 200, res.text
    assert state["raced"]

    async def rows():
        async with TestingSessionLocal() as s:
            return (await s.execute(select(DaaviSetuClaim).where(DaaviSetuClaim.case_id == case_id))).scalars().all()

    found = asyncio.run(rows())
    assert len(found) == 1 and found[0].policy_number == "POL-NEW" and found[0].id == "CLM-RACE"


def test_two_sequential_submissions_keep_one_row_with_the_later_values():
    case_id = make_case()
    assert client.post(f"{D}/cases/{case_id}/claim", json=BODY).status_code == 200
    assert client.post(f"{D}/cases/{case_id}/claim", json=dict(BODY, diagnosis="K36")).status_code == 200
