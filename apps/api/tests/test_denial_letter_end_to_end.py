"""Demo letter D, from upload to the three finished drafts (week plan task 3.8).

The chain a person walks: upload the rejection letter, see what was read, confirm it, add what the letter
does not say, and get the three drafts. Runs on the suite's SQLite database; set E2E_POSTGRES_URL to an
EMPTY PostgreSQL database (postgresql://user:pass@host/db) to run the same chain on PostgreSQL, which is
where the app really runs (CI does). The synthetic letter is demo/documents/D_insurance_denial_letter.txt.
"""

import asyncio
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.database import Base, get_db
from app.main import app
from app.models import BimaNyayCase
from tests.account_helpers import PASSWORD, fresh_email

LETTER = Path(__file__).resolve().parents[3] / "demo" / "documents" / "D_insurance_denial_letter.txt"
POSTGRES_URL = os.environ.get("E2E_POSTGRES_URL", "")

BACKENDS = ["sqlite", pytest.param("postgres", marks=pytest.mark.skipif(not POSTGRES_URL, reason="E2E_POSTGRES_URL not set"))]


@pytest.fixture(params=BACKENDS)
def session_factory(request):
    """The database the whole chain runs on: the suite's SQLite file, or the PostgreSQL database."""
    if request.param == "sqlite":
        from tests.conftest import TestingSessionLocal

        yield TestingSessionLocal
        return
    url = POSTGRES_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
    engine = create_async_engine(url, poolclass=NullPool)

    async def reset(drop_only=False):
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            if not drop_only:
                await conn.run_sync(Base.metadata.create_all)

    asyncio.run(reset())
    factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False, autoflush=False)

    async def pg_db():
        async with factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    previous = app.dependency_overrides[get_db]
    app.dependency_overrides[get_db] = pg_db
    yield factory
    app.dependency_overrides[get_db] = previous
    asyncio.run(reset(drop_only=True))
    asyncio.run(engine.dispose())


def _signed_in() -> TestClient:
    client = TestClient(app)
    email = fresh_email()
    assert client.post("/api/v1/kadi/auth/register", json={"email": email, "password": PASSWORD}).status_code == 202
    login = client.post("/api/v1/kadi/auth/login", json={"email": email, "password": PASSWORD, "session_transport": "bearer"})
    assert login.status_code == 200, login.text
    client.headers["Authorization"] = f"Bearer {login.json()['token']}"
    return client


def _count_cases(factory) -> int:
    async def count():
        async with factory() as session:
            return (await session.execute(select(func.count()).select_from(BimaNyayCase))).scalar_one()

    return asyncio.run(count())


def _confirmed_request(read: dict, confirmed: set, chosen_category: str) -> dict:
    """What the web screen sends: only facts the person confirmed, plus what they typed or chose themselves."""
    facts = read["facts"]
    value = lambda name: facts[name]["value"] if name in confirmed and facts[name]["state"] == "found" else None
    return {
        "policy_number": value("policy_number"),
        "claim_number": value("claim_number"),
        "denial_reason_raw": value("stated_reason") or "(not given)",
        "denial_category": chosen_category,
        # The letter gives none of these, so the person types them: nothing is guessed for them.
        "insurer_name": "Demo Health Insurer",
        "policy_age_years": 6,
        "claimed_amount": 180000,
        "denied_or_deducted_amount": 180000,
        "diagnosis": "Cerebral infarction",
        "fraud_alleged": False,
        "policy_clause_cited": True,
    }


def test_letter_d_to_three_finished_drafts(session_factory):
    client = _signed_in()

    # 1. Upload: the reader proposes, with the exact words, and invents nothing the letter does not say.
    read = client.post(
        "/api/v1/bimanyay/denial-letter/read",
        files={"file": (LETTER.name, LETTER.read_bytes(), "text/plain")},
    )
    assert read.status_code == 200, read.text
    body = read.json()
    assert body["requires_confirmation"] is True
    facts = body["facts"]
    assert facts["policy_number"]["value"] == "DEMO-POL-0042" and facts["policy_number"]["quote"]
    assert facts["claim_number"]["value"] == "DEMO-D-7788"
    assert facts["stated_reason"]["state"] == "found"
    for gap in ("claimed_amount", "denied_amount", "letter_date", "insurer_name"):
        assert facts[gap]["state"] == "not_found", f"{gap} is not in the letter and must not be guessed"
    # The letter cites both a non-disclosure and an exclusion clause, so the reader does not pick for the person.
    assert body["category_suggestion"]["state"] == "unclear"
    assert body["category_suggestion"]["category"] is None
    assert set(body["category_suggestion"]["candidates"]) == {"PED_NON_DISCLOSURE", "EXCLUSION_CLAUSE"}
    assert _count_cases(session_factory) == 0, "reading a letter stores nothing"

    # 2. The person confirms the found facts and types the rest; 3. the analysis and the three drafts.
    request = _confirmed_request(body, confirmed={"policy_number", "claim_number", "stated_reason"}, chosen_category="PED_NON_DISCLOSURE")
    request["insurer_letter_date"] = None  # the letter has no date, and none was typed
    analysed = client.post("/api/v1/bimanyay/analyze?language=en", json=request)
    assert analysed.status_code == 200, analysed.text
    result = analysed.json()
    drafts = (result["level_1_gro_appeal"], result["level_2_bimabharosa_text"], result["level_3_ombudsman_grounds"])
    # The 60-month rule has a start date, so without the letter's date no ground is claimed (ADR-042).
    assert all(drafts) and result["outcome"] == "NEEDS_MORE_INFORMATION"
    assert any("date on the insurer's letter" in item for item in result["information_needed"])
    for draft in drafts[:2]:
        assert "DEMO-D-7788" in draft and "DEMO-POL-0042" in draft
    assert "DEMO-D-7788" in drafts[0], "the claim number is in the letter to the insurer"
    assert "Date of the insurer's letter" not in drafts[0], "no date was given, so none is printed"
    assert len(drafts[1]) <= 2000

    # The person types the date from the envelope or e-mail, and the ground is stated.
    dated = client.post("/api/v1/bimanyay/analyze?language=en", json={**request, "insurer_letter_date": "2026-11-04"}).json()
    assert dated["outcome"] == "GROUNDS_FOUND" and "Date of the insurer's letter: 2026-11-04" in dated["level_1_gro_appeal"]

    # The check is a saved record on the real database, and checking again replaces it (ADR-060).
    assert _count_cases(session_factory) == 1


def test_an_unconfirmed_claim_number_never_reaches_the_drafts(session_factory):
    client = _signed_in()
    body = client.post(
        "/api/v1/bimanyay/denial-letter/read", files={"file": (LETTER.name, LETTER.read_bytes(), "text/plain")}
    ).json()
    request = _confirmed_request(body, confirmed={"policy_number", "stated_reason"}, chosen_category="PED_NON_DISCLOSURE")  # claim number not confirmed
    result = client.post("/api/v1/bimanyay/analyze?language=en", json=request).json()
    assert "DEMO-D-7788" not in result["level_1_gro_appeal"]
    assert "[CLAIM NUMBER]" in result["level_1_gro_appeal"], "the letter asks the person for it instead"
    assert "DEMO-POL-0042" in result["level_1_gro_appeal"]
