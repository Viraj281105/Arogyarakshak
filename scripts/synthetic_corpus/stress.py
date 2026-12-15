"""Use-case and stress harness over the synthetic corpus (docs: scripts/synthetic_corpus/README.md).

Drives a RUNNING API (use the load-test API of docker-compose.testdata.yml, never one holding real data) with
synthetic users and synthetic documents read from MongoDB. Every scenario is one user journey; each is timed and its
status codes counted. The letter scenario also scores the rule-based reader against the ground truth stored with each
letter, so a stress run doubles as an accuracy run over thousands of letters.

    python -m scripts.synthetic_corpus.stress --base-url http://stress-api:47101 --mongo mongodb://mongo:27017 \
        --users 300 --concurrency 24 --duration 120 --report docs/evaluation/stress-run.md

``--mode smoke`` runs each scenario once (a use-case coverage check); ``--mode load`` runs a weighted mix for
``--duration`` seconds. Nothing here is real: accounts are ``synthetic.user<N>@example.test``.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import random
import re
import statistics
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict, List, Optional

import httpx
from pymongo import MongoClient

PASSWORD = "SyntheticPass!2026"
LETTER_FIELDS = ("insurer_name", "policy_number", "claim_number", "letter_date", "claimed_amount", "paid_amount", "denied_amount")
_DEV = str.maketrans("०१२३४५६७८९", "0123456789")


def norm(value: Any) -> str:
    return re.sub(r"[\s,.₹/-]|rs|inr", "", str(value).translate(_DEV).lower())


def same(truth: Any, got: Optional[str], field: str) -> bool:
    if truth is None or got is None:
        return False
    if field.endswith("_amount"):
        digits = re.sub(r"[^0-9.]", "", str(got).translate(_DEV))
        try:
            return abs(float(digits) - float(truth)) < 0.5
        except ValueError:
            return False
    if field == "letter_date":
        return norm(truth) in norm(got) or norm(got) in norm(truth)
    return norm(truth) == norm(got) or (field == "insurer_name" and (norm(truth) in norm(got) or norm(got) in norm(truth)))


class Stats:
    def __init__(self) -> None:
        self.lat: Dict[str, List[float]] = defaultdict(list)
        self.codes: Dict[str, Counter] = defaultdict(Counter)
        self.errors: Dict[str, Counter] = defaultdict(Counter)
        self.accuracy = Counter()
        self.by_reason: Dict[str, Counter] = defaultdict(Counter)
        self.by_variant: Dict[str, Counter] = defaultdict(Counter)
        self.by_language: Dict[str, Counter] = defaultdict(Counter)
        self.read_status: Counter = Counter()
        self.scenario_ok: Counter = Counter()
        self.scenario_fail: Counter = Counter()

    def record(self, name: str, started: float, code: Any) -> None:
        self.lat[name].append(time.perf_counter() - started)
        self.codes[name][str(code)] += 1


class Client:
    """One signed-in synthetic user."""

    def __init__(self, base: str, http: httpx.AsyncClient, user: dict, stats: Stats):
        self.base, self.http, self.user, self.stats = base, http, user, stats
        self.token: Optional[str] = None

    async def call(self, name: str, method: str, path: str, **kw) -> Optional[httpx.Response]:
        headers = dict(kw.pop("headers", {}))
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        started = time.perf_counter()
        try:
            r = await self.http.request(method, self.base + path, headers=headers, timeout=kw.pop("timeout", 120), **kw)
        except Exception as exc:  # a transport failure is a result, not a crash
            self.stats.record(name, started, "transport")
            self.stats.errors[name][type(exc).__name__] += 1
            return None
        self.stats.record(name, started, r.status_code)
        return r

    async def login(self) -> bool:
        r = await self.call("auth.login", "POST", "/api/v1/kadi/auth/login",
                            json={"email": self.user["email"], "password": PASSWORD, "session_transport": "bearer"})
        if r is not None and r.status_code == 200:
            self.token = r.json().get("token")
        return bool(self.token)


class Corpus:
    def __init__(self, mongo: str, n_users: int, seed: int):
        self.db = MongoClient(mongo)["arogya_corpus"]
        rnd = random.Random(seed)
        total = self.db.users.estimated_document_count()
        ids = rnd.sample(range(total), min(n_users, total))
        self.users = list(self.db.users.find({"_id": {"$in": [f"USR-SYN-{i:07d}" for i in ids]}}))
        self.cases: Dict[str, List[dict]] = defaultdict(list)
        for c in self.db.cases.find({"user_id": {"$in": [u["_id"] for u in self.users]}}):
            self.cases[c["user_id"]].append(c)
        self.rnd = rnd

    def docs(self, case: dict, kind: Optional[str] = None) -> List[dict]:
        q: dict = {"_id": {"$in": case["document_ids"]}}
        if kind:
            q["kind"] = kind
        return list(self.db.documents.find(q))

    def letters(self, n: int) -> List[dict]:
        pipe = [{"$match": {"kind": "rejection_letter"}}, {"$sample": {"size": n}}]
        return list(self.db.documents.aggregate(pipe))


def body_of(doc: dict) -> bytes:
    if doc.get("data") is not None:
        return bytes(doc["data"])
    return (doc.get("text") or "").encode("utf-8")


async def s_session(c: Client, k: Corpus, st: Stats) -> None:
    await c.call("auth.me", "GET", "/api/v1/kadi/auth/me")
    await c.call("cases.list", "GET", "/api/v1/kadi/cases")


async def s_read_letters(c: Client, k: Corpus, st: Stats) -> None:
    """Every letter of the user's rejected-claim cases through the reader, scored against the truth."""
    for case in k.cases[c.user["_id"]]:
        for doc in k.docs(case, "rejection_letter"):
            r = await c.call("letter.read", "POST", "/api/v1/bimanyay/denial-letter/read",
                             files={"file": (f"letter.{doc['ext']}", body_of(doc), doc["mime"])})
            if r is None or r.status_code != 200:
                continue
            out = r.json()
            st.read_status[out["status"]] += 1
            truth = doc.get("truth") or {}
            reason = truth.get("denial_reason") or "?"
            for f in LETTER_FIELDS:
                fact = out["facts"].get(f) or {}
                state, tv = fact.get("state"), truth.get(f)
                if tv is None:
                    verdict = "spurious" if state == "found" else "ok_absent"
                elif state == "found":
                    verdict = "correct" if same(tv, fact.get("value"), f) else "wrong"
                else:
                    verdict = "missed"
                st.accuracy[verdict] += 1
                for bucket, key in ((st.by_reason, reason), (st.by_variant, doc["variant"]), (st.by_language, doc["language"])):
                    bucket[key][verdict] += 1
            cat = (out.get("category_suggestion") or {}).get("category")
            if truth.get("denial_category") and cat:
                st.accuracy["category_match" if cat == truth["denial_category"] else "category_differs"] += 1


async def s_rejected_claim(c: Client, k: Corpus, st: Stats) -> None:
    for case in k.cases[c.user["_id"]]:
        if case["journey"] != "rejected_claim":
            continue
        letters = k.docs(case, "rejection_letter")
        if not letters:
            continue
        t = letters[0].get("truth") or {}
        claimed = float(t.get("claimed_amount") or 50000)
        paid = float(t.get("paid_amount") or 0)
        facts = {"policy_number": t.get("policy_number") or "SYN-0", "insurer_name": t.get("insurer_name") or case["insurer"],
                 "policy_age_years": 3.0, "claimed_amount": claimed, "denied_or_deducted_amount": max(claimed - paid, 1.0),
                 "denial_category": t.get("denial_category") or "OTHER", "denial_reason_raw": t.get("reason_sentence") or "not stated",
                 "diagnosis": "synthetic", "claim_number": t.get("claim_number")}
        await c.call("bimanyay.analyze", "POST", "/api/v1/bimanyay/analyze", params={"case_id": case["_id"]}, json=facts,
                     headers={"X-Case-Access-Token": case.get("token", "")})
        await c.call("bimanyay.timeline", "POST", "/api/v1/bimanyay/timeline", json={
            "insurer_name": facts["insurer_name"], "date_initiated": t.get("letter_date") or "2026-10-01",
            "claim_number": t.get("claim_number"), "language": c.user["language"]})
        for kind in ("NO_REPLY", "REJECTED_AGAIN", "PART_PAID", "NEW_REASON"):
            now = dict(facts, denial_category="EXCLUSION_CLAUSE" if kind == "NEW_REASON" else facts["denial_category"])
            await c.call("bimanyay.follow_up", "POST", "/api/v1/bimanyay/follow-up", params={"language": c.user["language"]},
                         json={"reply_kind": kind, "earlier": facts, "now": now, "first_appeal_date": "2026-10-25", "reply_date": "2026-11-20"})
        await c.call("billnyay.outcome", "POST", "/api/v1/billnyay/outcome-estimate", json={"dispute_category": t.get("denial_category") or "OTHER"})
        return


async def s_deductions(c: Client, k: Corpus, st: Stats) -> None:
    for case in k.cases[c.user["_id"]]:
        for doc in k.docs(case, "hospital_bill"):
            items = (doc.get("truth") or {}).get("lines") or []
            if len(items) < 2:
                continue
            lines = [{"description": i.get("description", "item"), "amount": float(i.get("amount", 0))} for i in items][:500]
            pick = k.rnd.choice(lines)
            await c.call("deductions.match", "POST", "/api/v1/bimanyay/deductions/match", json={"deducted_amount": pick["amount"], "lines": lines})
            await c.call("deductions.no_match", "POST", "/api/v1/bimanyay/deductions/match", json={"deducted_amount": 1234567.89, "lines": lines})
            return


async def s_upload_all_kinds(c: Client, k: Corpus, st: Stats) -> None:
    case = k.rnd.choice(k.cases[c.user["_id"]])
    r = await c.call("cases.create", "POST", "/api/v1/kadi/cases", json={"consent_opt_in": True})
    if r is None or r.status_code not in (200, 201):
        return
    cid = r.json()["id"]
    for doc in k.rnd.sample(k.docs(case), min(4, len(case["document_ids"]))):
        await c.call(f"upload.{doc['variant']}", "POST", f"/api/v1/kadi/cases/{cid}/upload",
                     files={"file": (f"{doc['kind']}.{doc['ext']}", body_of(doc), doc["mime"])})
    await c.call("cases.get", "GET", f"/api/v1/kadi/cases/{cid}")
    await c.call("cases.timeline", "GET", f"/api/v1/kadi/cases/{cid}/timeline")
    await c.call("cases.claim_pack", "GET", f"/api/v1/kadi/cases/{cid}/claim-pack")
    await c.call("cases.delete", "DELETE", f"/api/v1/kadi/cases/{cid}")


async def s_bill_audit(c: Client, k: Corpus, st: Stats) -> None:
    for case in k.cases[c.user["_id"]]:
        if case["journey"] != "bill_audit":
            continue
        await c.call("billnyay.audit", "POST", f"/api/v1/billnyay/cases/{case['_id']}/audit", timeout=180)
        await c.call("billnyay.icd_audit", "GET", f"/api/v1/billnyay/cases/{case['_id']}/icd-audit")
        await c.call("billnyay.appeal", "POST", f"/api/v1/billnyay/cases/{case['_id']}/appeal", timeout=180)
        return


async def s_preauth(c: Client, k: Corpus, st: Stats) -> None:
    for case in k.cases[c.user["_id"]]:
        if case["journey"] != "preauth":
            continue
        await c.call("daavisetu.readiness", "POST", f"/api/v1/daavisetu/cases/{case['_id']}/readiness", json={})
        await c.call("daavisetu.claim", "POST", f"/api/v1/daavisetu/cases/{case['_id']}/claim",
                     json={"patient_name": c.user["name"], "policy_number": "SYN-POL-1", "hospital_name": "Synthetic Hospital",
                           "diagnosis": "Dengue fever", "treatment_plan": "Inpatient care", "estimated_cost": 85000.0})
        await c.call("daavisetu.claim_pdf", "GET", f"/api/v1/daavisetu/cases/{case['_id']}/claim/pdf")
        return


async def s_scheme(c: Client, k: Corpus, st: Stats) -> None:
    await c.call("schemesetu.eligibility", "POST", "/api/v1/schemesetu/eligibility", json={
        "income": float(k.rnd.choice([60000, 150000, 300000, 900000])), "location_state": c.user["state"],
        "medical_need": "Cardiology", "category": k.rnd.choice(["General", "SC", "ST", "OBC"])})


async def s_pharmacy(c: Client, k: Corpus, st: Stats) -> None:
    for brand, mrp in (("Dolo 650", 30.0), ("Pan 40", 155.0), ("Augmentin 625", 220.0)):
        await c.call("dawacheck.benchmark", "POST", "/api/v1/dawacheck/benchmark", json={"brand_name": brand, "mrp": mrp})
    await c.call("dawacheck.translate", "POST", "/api/v1/dawacheck/translate-instructions",
                 json={"instructions": "Tab Pan 40 1-0-0 before food x 5 days", "language": c.user["language"]})


async def s_health(c: Client, k: Corpus, st: Stats) -> None:
    for p in ("/health", "/health/live", "/health/ready"):
        await c.call("health", "GET", p)


SCENARIOS: Dict[str, tuple] = {
    # name: (weight in load mode, coroutine)
    "session": (10, s_session), "read_letters": (22, s_read_letters), "rejected_claim": (16, s_rejected_claim),
    "deductions": (6, s_deductions), "upload_all_kinds": (14, s_upload_all_kinds), "bill_audit": (8, s_bill_audit),
    "preauth": (8, s_preauth), "scheme": (8, s_scheme), "pharmacy": (6, s_pharmacy), "health": (2, s_health),
}


async def run_one(name: str, fn: Callable[..., Awaitable[None]], c: Client, k: Corpus, st: Stats) -> None:
    try:
        await fn(c, k, st)
        st.scenario_ok[name] += 1
    except Exception as exc:
        st.scenario_fail[name] += 1
        st.errors[name][f"harness:{type(exc).__name__}"] += 1


async def run(args) -> dict:
    corpus = Corpus(args.mongo, args.users, args.seed)
    st = Stats()
    limits = httpx.Limits(max_connections=args.concurrency * 2, max_keepalive_connections=args.concurrency)
    async with httpx.AsyncClient(limits=limits) as http:
        clients = [Client(args.base_url, http, u, st) for u in corpus.users]
        sem = asyncio.Semaphore(args.concurrency)

        async def sign_in(c: Client) -> None:
            async with sem:
                await c.login()

        t0 = time.perf_counter()
        await asyncio.gather(*(sign_in(c) for c in clients))
        live = [c for c in clients if c.token]
        if not live:
            raise SystemExit("no account could sign in; is the stress API on the arogya_stress database?")
        started = time.perf_counter()
        if args.mode == "smoke":
            # every scenario for every sampled user, so each journey is met by users who have it
            async def one(n: str, fn, c: Client) -> None:
                async with sem:
                    await run_one(n, fn, c, corpus, st)

            await asyncio.gather(*(one(n, fn, c) for c in live for n, (_, fn) in SCENARIOS.items()))
        else:
            names = [n for n in SCENARIOS if not args.only or n in args.only.split(",")]
            weights = [SCENARIOS[n][0] for n in names]
            deadline = time.perf_counter() + args.duration

            async def worker(i: int) -> None:
                rnd = random.Random(args.seed + i)
                while time.perf_counter() < deadline:
                    name = rnd.choices(names, weights)[0]
                    await run_one(name, SCENARIOS[name][1], rnd.choice(live), corpus, st)

            await asyncio.gather(*(worker(i) for i in range(args.concurrency)))
        wall = time.perf_counter() - started

    def pct(xs: List[float], p: float) -> float:
        xs = sorted(xs)
        return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else 0.0

    ops = {}
    for name, xs in sorted(st.lat.items()):
        codes = st.codes[name]
        ops[name] = {"count": len(xs), "p50_ms": round(pct(xs, .5) * 1000, 1), "p95_ms": round(pct(xs, .95) * 1000, 1),
                     "p99_ms": round(pct(xs, .99) * 1000, 1), "max_ms": round(max(xs) * 1000, 1), "mean_ms": round(statistics.mean(xs) * 1000, 1),
                     "codes": dict(codes), "server_errors": sum(v for k_, v in codes.items() if k_.startswith("5") or k_ == "transport")}
    total = sum(o["count"] for o in ops.values())
    return {"mode": args.mode, "base_url": args.base_url, "users_sampled": len(corpus.users), "users_signed_in": len(live),
            "concurrency": args.concurrency, "duration_s": round(wall, 1), "sign_in_s": round(started - t0, 1),
            "requests": total, "requests_per_s": round(total / wall, 1) if wall else 0,
            "server_errors": sum(o["server_errors"] for o in ops.values()), "operations": ops,
            "scenarios_ok": dict(st.scenario_ok), "scenarios_failed": dict(st.scenario_fail),
            "errors": {k_: dict(v) for k_, v in st.errors.items()},
            "letter_reader": {"status": dict(st.read_status), "accuracy": dict(st.accuracy),
                              "by_reason": {k_: dict(v) for k_, v in st.by_reason.items()},
                              "by_variant": {k_: dict(v) for k_, v in st.by_variant.items()},
                              "by_language": {k_: dict(v) for k_, v in st.by_language.items()}}}


def rate(c: Counter) -> str:
    asserted = c.get("correct", 0) + c.get("wrong", 0) + c.get("spurious", 0)
    truth_present = c.get("correct", 0) + c.get("wrong", 0) + c.get("missed", 0)
    return (f"wrong-value rate {100 * (c.get('wrong', 0) + c.get('spurious', 0)) / asserted:.1f}% , recall {100 * c.get('correct', 0) / truth_present:.1f}%"
            if asserted and truth_present else "n/a")


def markdown(r: dict) -> str:
    L = [f"# Stress and use-case run ({r['mode']})", "",
         "Synthetic users and documents only (scripts/synthetic_corpus). Numbers are from one machine and one run: a measurement, not a guarantee.", "",
         f"- Target: `{r['base_url']}`; {r['users_signed_in']}/{r['users_sampled']} accounts signed in ({r['sign_in_s']} s)",
         f"- Concurrency {r['concurrency']}, {r['duration_s']} s of traffic, {r['requests']} requests, {r['requests_per_s']}/s",
         f"- Server errors (5xx or transport): **{r['server_errors']}**", "",
         "## Operations", "", "| Operation | Count | p50 ms | p95 ms | p99 ms | max ms | Status codes |", "|---|---:|---:|---:|---:|---:|---|"]
    for n, o in r["operations"].items():
        L.append(f"| {n} | {o['count']} | {o['p50_ms']} | {o['p95_ms']} | {o['p99_ms']} | {o['max_ms']} | {', '.join(f'{k}×{v}' for k, v in sorted(o['codes'].items()))} |")
    L += ["", "## Scenarios", "", f"Completed: {r['scenarios_ok']}", "", f"Failed in the harness: {r['scenarios_failed'] or 'none'}", ""]
    if r["errors"]:
        L += ["Errors:", "", "```", json.dumps(r["errors"], indent=1), "```", ""]
    lr = r["letter_reader"]
    if lr["accuracy"]:
        a = Counter(lr["accuracy"])
        L += ["## Letter reader against the stored truth", "", f"Overall: {rate(a)}. Counts: {dict(a)}. Statuses: {lr['status']}", "",
              "| Group | Value | Result |", "|---|---|---|"]
        for group in ("by_reason", "by_variant", "by_language"):
            for k_, v in sorted(lr[group].items()):
                L.append(f"| {group[3:]} | {k_} | {rate(Counter(v))} |")
        L += ["", "These letters are synthetic and the reader was tuned on a different set, so this is a regression and load signal, not a claim about real letters."]
    return "\n".join(L) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--mongo", default="mongodb://mongo:27017")
    ap.add_argument("--users", type=int, default=200)
    ap.add_argument("--concurrency", type=int, default=16)
    ap.add_argument("--duration", type=int, default=60)
    ap.add_argument("--mode", choices=["smoke", "load"], default="load")
    ap.add_argument("--only", help="comma-separated scenario names (load mode), e.g. preauth,read_letters")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--report", help="Markdown report path; a .json with the same stem is written next to it")
    args = ap.parse_args()
    result = asyncio.run(run(args))
    text = markdown(result)
    if args.report:
        p = Path(args.report)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        p.with_suffix(".json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
