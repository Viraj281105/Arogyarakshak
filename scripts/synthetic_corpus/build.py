"""Build the synthetic corpus: users, cases and input documents with ground truth, into MongoDB, and optionally
the accounts and cases into a SEPARATE Postgres database for load tests.

    python -m scripts.synthetic_corpus.build --profile smoke --mongo mongodb://mongo:27017
    python -m scripts.synthetic_corpus.build --profile standard --mongo ... --postgres postgresql+asyncpg://.../arogya_stress

Deterministic for a given --seed. See README.md.
"""

import argparse
import asyncio
import hashlib
import json
import multiprocessing as mp
import random
import sys
import time
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from scripts.synthetic_corpus import CORPUS_VERSION, docs, people  # noqa: E402
from scripts.synthetic_corpus.letters import REASONS, make_letter  # noqa: E402
from scripts.synthetic_corpus.render import render  # noqa: E402

PASSWORD = "SyntheticPass!2026"  # the same invented password for every synthetic account; local test databases only
EMAIL_DOMAIN = "example.test"  # a reserved name: never a real mailbox


@dataclass(frozen=True)
class Profile:
    users: int
    render_share: float  # share of documents rendered as pdf/scan/photo rather than text
    journeys: Tuple[int, int]  # min, max cases per user


PROFILES = {
    "smoke": Profile(users=120, render_share=0.5, journeys=(1, 3)),
    "standard": Profile(users=5_000, render_share=0.35, journeys=(1, 4)),
    "large": Profile(users=50_000, render_share=0.2, journeys=(1, 4)),
}
JOURNEYS = {  # name -> weight
    "rejected_claim": 5, "preauth": 2, "bill_audit": 2, "scheme_eligibility": 1, "pharmacy": 1,
}
LANG_BY_STATE_NOISE = 0.12  # share of people who use a language other than their state's usual one


def _variant(rng: random.Random, share: float) -> str:
    if rng.random() >= share:
        return "txt"
    return rng.choices(["pdf", "scan", "photo"], weights=[4, 3, 3])[0]


def _journey_docs(rng: random.Random, journey: str, lang: str, p: Dict[str, Any], ins: Dict[str, str], hosp: Dict[str, str]) -> List[Tuple[str, str, Dict[str, Any]]]:
    """(kind, language, made) for one journey."""
    out: List[Tuple[str, str, Dict[str, Any]]] = []
    if journey == "rejected_claim":
        out.append(("policy_schedule", "en", docs.make_policy(rng, p, ins)))
        out.append(("discharge_summary", "en", docs.make_discharge(rng, p, hosp)))
        out.append(("hospital_bill", "en", docs.make_bill(rng, p, hosp, overcharge=rng.choice([0.0, 0.2, 0.5]))))
        out.append(("rejection_letter", lang, make_letter(rng, lang, p, ins, reason=rng.choice(REASONS))))
        out.append(("claim_form", "en", docs.make_claim_form(rng, p, ins)))
        if rng.random() < 0.3:
            out.append(("insurer_reply", lang, docs.make_insurer_reply(rng, lang, p, ins)))
        for _ in range(rng.randint(1, 2)):
            out.append(("prescription", "en", docs.make_prescription(rng, p, hosp)))
        if rng.random() < 0.4:
            out.append(("lab_report", "en", docs.make_lab(rng, p, hosp)))
    elif journey == "preauth":
        out += [("preauth_request", "en", docs.make_preauth(rng, p, hosp, ins)), ("policy_schedule", "en", docs.make_policy(rng, p, ins)),
                ("prescription", "en", docs.make_prescription(rng, p, hosp)), ("lab_report", "en", docs.make_lab(rng, p, hosp))]
    elif journey == "bill_audit":
        out += [("hospital_bill", "en", docs.make_bill(rng, p, hosp, overcharge=rng.choice([0.3, 0.6, 0.9]))), ("discharge_summary", "en", docs.make_discharge(rng, p, hosp))]
    elif journey == "scheme_eligibility":
        out += [("income_certificate", "en", docs.make_income_certificate(rng, p, lang))]
        if rng.random() < 0.5:
            out.append(("discharge_summary", "en", docs.make_discharge(rng, p, hosp)))
    else:  # pharmacy
        out += [("prescription", "en", docs.make_prescription(rng, p, hosp)), ("pharmacy_receipt", "en", docs.make_pharmacy(rng, p))]
    return out


def gen_user(args: Tuple[int, int, str]) -> Dict[str, Any]:
    idx, seed, profile_name = args
    prof = PROFILES[profile_name]
    rng = random.Random(seed * 1_000_003 + idx)
    people.seed_faker(seed * 7 + idx)
    lang = rng.choices(["en", "hi", "mr"], weights=[40, 30, 30])[0]
    home = [st for st, (l, _) in people.STATES.items() if l == lang] or list(people.STATES)
    # most people live where their language is spoken; some do not (a Marathi speaker in Delhi)
    state = rng.choice(home) if rng.random() > LANG_BY_STATE_NOISE else rng.choice(list(people.STATES))
    p = people.person(rng, lang, state)
    uid = f"USR-SYN-{idx:07d}"
    user = {"_id": uid, "email": f"synthetic.user{idx}@{EMAIL_DOMAIN}", "language": lang, "state": state, "city": p["city"],
            "name": p["name"], "age": p["age"], "persona": rng.choice(["first_time", "relative_helping", "experienced", "low_vision", "low_literacy"])}
    cases, documents = [], []
    for c in range(rng.randint(*prof.journeys)):
        journey = rng.choices(list(JOURNEYS), weights=list(JOURNEYS.values()))[0]
        ins, hosp = people.insurer(rng), people.hospital(rng, p["city"])
        cid = f"CASE-SYN-{idx:07d}-{c}"
        token = hashlib.sha256(f"syn-case-token:{seed}:{cid}".encode()).hexdigest()[:40]
        doc_ids = []
        for n, (kind, dlang, made) in enumerate(_journey_docs(rng, journey, lang, p, ins, hosp)):
            variant = _variant(rng, prof.render_share)
            try:
                data, ext, mime = render(made["text"], variant, rng)
            except Exception:  # a rendering failure falls back to text so the corpus is never short of a document
                variant = "txt"
                data, ext, mime = made["text"].encode("utf-8"), "txt", "text/plain"
            did = f"DOC-SYN-{idx:07d}-{c}-{n:02d}"
            doc_ids.append(did)
            documents.append({
                "_id": did, "user_id": uid, "case_id": cid, "kind": kind, "language": dlang, "variant": variant, "ext": ext, "mime": mime,
                "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), "text": made["text"] if variant == "txt" else None,
                "truth": made["truth"], "meta": made.get("meta", {}), "data": data if variant != "txt" else None, "synthetic": True,
            })
        cases.append({"_id": cid, "user_id": uid, "journey": journey, "language": lang, "token": token, "document_ids": doc_ids, "insurer": ins["en"]})
    return {"user": user, "cases": cases, "documents": documents}


def _mongo(url: str):
    from pymongo import MongoClient

    return MongoClient(url, serverSelectionTimeoutMS=8000)


def build_mongo(url: str, profile_name: str, seed: int, workers: int, drop: bool, users: int = 0) -> Dict[str, Any]:
    from bson import Binary

    prof = PROFILES[profile_name]
    n = users or prof.users
    client = _mongo(url)
    db = client["arogya_corpus"]
    if drop:
        for name in ("users", "cases", "documents", "manifest"):
            db[name].drop()
    started = time.time()
    counts: Counter = Counter()
    with mp.Pool(workers) as pool:
        ub, cb, db_buf = [], [], []

        def flush():
            if ub:
                db.users.insert_many(ub, ordered=False)
            if cb:
                db.cases.insert_many(cb, ordered=False)
            if db_buf:
                db.documents.insert_many(db_buf, ordered=False)
            ub.clear(), cb.clear(), db_buf.clear()

        for i, res in enumerate(pool.imap_unordered(gen_user, [(k, seed, profile_name) for k in range(n)], chunksize=8), 1):
            ub.append(res["user"])
            cb.extend(res["cases"])
            for d in res["documents"]:
                if d["data"] is not None:
                    d["data"] = Binary(d["data"])
                counts[(d["kind"], d["language"], d["variant"])] += 1
                db_buf.append(d)
            if len(db_buf) >= 400:
                flush()
            if i % 500 == 0:
                print(f"  {i}/{n} users, {sum(counts.values())} documents, {time.time() - started:.0f}s", flush=True)
        flush()
    for field in ("kind", "language", "variant", "user_id", "case_id", "truth.denial_reason", "truth.denial_category"):
        db.documents.create_index(field)
    db.cases.create_index("user_id")
    db.users.create_index("email", unique=True)
    by_kind: Counter = Counter()
    by_variant: Counter = Counter()
    by_lang: Counter = Counter()
    for (k, l, v), c in counts.items():
        by_kind[k] += c
        by_variant[v] += c
        by_lang[l] += c
    manifest = {"_id": "manifest", "version": CORPUS_VERSION, "profile": profile_name, "seed": seed, "users": n, "documents": sum(counts.values()),
                "by_kind": dict(by_kind), "by_variant": dict(by_variant), "by_language": dict(by_lang), "built_at": datetime.utcnow().isoformat() + "Z",
                "seconds": round(time.time() - started, 1), "password_for_all_accounts": PASSWORD, "synthetic": True}
    db.manifest.replace_one({"_id": "manifest"}, manifest, upsert=True)
    return manifest


async def seed_postgres(mongo_url: str, pg_url: str) -> Dict[str, int]:
    """Copy the corpus's accounts and cases into the stress database (created and migrated by the caller)."""
    sys.path.insert(0, str(REPO / "apps" / "api"))
    from sqlalchemy import insert
    from sqlalchemy.ext.asyncio import create_async_engine

    from app.case_auth import hash_case_access_token
    from app.models import KadiCase, KadiUser
    from app.services.passwords import hash_password

    client = _mongo(mongo_url)["arogya_corpus"]
    pw = hash_password(PASSWORD)
    now = datetime.utcnow()
    engine = create_async_engine(pg_url)
    users = cases = 0
    async with engine.begin() as conn:
        batch = []
        for u in client.users.find({}, {"email": 1}):
            batch.append({"id": u["_id"], "email": u["email"], "password_hash": pw, "email_verified_at": now, "password_changed_at": now, "created_at": now, "updated_at": now})
            if len(batch) >= 2000:
                await conn.execute(insert(KadiUser), batch)
                users += len(batch)
                batch = []
        if batch:
            await conn.execute(insert(KadiUser), batch)
            users += len(batch)
        batch = []
        far = datetime(2100, 1, 1)
        for c in client.cases.find({}, {"user_id": 1, "token": 1}):
            batch.append({"id": c["_id"], "status": "active", "consent_opt_in": True, "access_token_hash": hash_case_access_token(c["token"]), "expires_at": far,
                          "owner_user_id": c["user_id"], "created_at": now, "updated_at": now, "total_charged": 0.0})
            if len(batch) >= 2000:
                await conn.execute(insert(KadiCase), batch)
                cases += len(batch)
                batch = []
        if batch:
            await conn.execute(insert(KadiCase), batch)
            cases += len(batch)
    await engine.dispose()
    return {"users": users, "cases": cases}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profile", choices=sorted(PROFILES), default="smoke")
    ap.add_argument("--users", type=int, default=0, help="override the profile's user count")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--workers", type=int, default=max(2, (mp.cpu_count() or 4) - 2))
    ap.add_argument("--mongo", default="mongodb://mongo:27017")
    ap.add_argument("--postgres", default="", help="postgresql+asyncpg:// URL of the stress database to seed accounts and cases into")
    ap.add_argument("--keep", action="store_true", help="do not drop the existing corpus first")
    a = ap.parse_args()
    manifest = build_mongo(a.mongo, a.profile, a.seed, a.workers, drop=not a.keep, users=a.users)
    print(json.dumps({k: v for k, v in manifest.items() if k != "_id"}, indent=1))
    if a.postgres:
        print(asyncio.run(seed_postgres(a.mongo, a.postgres)))


if __name__ == "__main__":
    main()
