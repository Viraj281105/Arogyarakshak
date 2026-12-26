#!/usr/bin/env python3
"""B8: does a letter drafted by the real model hold a number that is in none of its sources?

    # needs GROQ_API_KEY; sends only the invented documents of data/evaluation/letter_cases_synthetic.jsonl
    python scripts/evaluate_letter_figures.py record --split dev --out drafts.jsonl
    # offline, as often as you like
    python scripts/evaluate_letter_figures.py score drafts.jsonl

`record` takes each case through the real API routes (upload, then POST .../appeal) on a throwaway SQLite
database and stores every draft of the model, also the ones the judge refused. The free Groq tier allows 100 requests
a day and 8,000 tokens a minute, so drafts are recorded once and scored offline.

`score` does not use the judge or its patterns. It takes every number in the letter, whatever stands around it, and looks
for it in the documents of the case and the verified law. It cannot see a true number beside the wrong item, or an
invented statement without a number: read the letters for those.
"""

import argparse
import json
import os
import re
import secrets
import sys
import time
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "data" / "evaluation" / "letter_cases_synthetic.jsonl"
TOKENS_PER_MINUTE = 7800
TYPICAL_ANSWER = 1200  # tokens
_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_NUMBER = re.compile(r"\d+(?:[,.]\d+)*")
_LIST_NUMBER = re.compile(r"(?m)^\W*(\d{1,2})[.)]\s")


def numbers(text):
    """Every number in ``text``, written one way: 1,48,650.00 and १,४८,६५० are both 148650."""
    found = set()
    for m in _NUMBER.finditer(text.translate(_DIGITS)):
        for part in [m.group(0)] if re.fullmatch(r"\d{1,3}(?:,\d{2,3})+(?:\.\d+)?", m.group(0)) else m.group(0).split(","):
            value = part.replace(",", "")
            value = re.sub(r"\.0+$", "", value) if value.count(".") == 1 else value
            found.add(value.lstrip("0") or "0")
    return found


def absent_numbers(letter, sources):
    """Numbers of the letter that are in no source. The numbering of a list is not a figure."""
    text = _LIST_NUMBER.sub(" ", letter.translate(_DIGITS))
    return sorted(numbers(text) - numbers("\n".join(sources)))


class PacedTransport:
    """The production transport, held to the token limit, with a note of every call."""

    def __init__(self, inner):
        self.inner, self.calls, self.spent = inner, [], deque()

    def __call__(self, payload, api_key, timeout_s):
        system, prompt = (m["content"] for m in payload["messages"])
        need = (len(system) + len(prompt)) // 4 + min(payload["max_tokens"], TYPICAL_ANSWER)
        while True:
            now = time.monotonic()
            while self.spent and now - self.spent[0][0] > 61:
                self.spent.popleft()
            if not self.spent or sum(n for _, n in self.spent) + need <= TOKENS_PER_MINUTE:
                break
            time.sleep(1)
        agent = next((a for a in ("auditor", "clinician", "barrister") if f"{a} agent" in system.lower()), "other")
        call = {"agent": agent, "model": payload["model"]}
        self.calls.append(call)
        started = time.monotonic()
        try:
            body = self.inner(payload, api_key, timeout_s)
        except Exception as exc:
            call.update(error=f"{type(exc).__name__}: {exc}", seconds=round(time.monotonic() - started, 1))
            self.spent.append((time.monotonic(), need))
            raise
        usage, choice = body.get("usage") or {}, body["choices"][0]
        self.spent.append((time.monotonic(), usage.get("total_tokens", need)))
        call.update(seconds=round(time.monotonic() - started, 1), finish=choice.get("finish_reason"),
                    prompt_tokens=usage.get("prompt_tokens"), completion_tokens=usage.get("completion_tokens"),
                    reasoning_tokens=(usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                    text=choice["message"].get("content") or "")
        return body


def record(args):
    os.environ.update(LLM_TOTAL_DEADLINE_SECONDS="300", GROQ_FALLBACK_MODEL="", LLM_CACHE_ENABLED="false")
    sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "apps" / "api")]
    from evaluate_latency import _bootstrap_app
    from app.config import settings
    from app.evaluation.datasets import load_dataset
    from app.services import billnyay_appeal
    from kadi.llm import default_runtime

    # The upload is read by the rules and the letter by the model, so no request goes on reading.
    key, settings.groq_api_key = settings.groq_api_key, ""
    os.environ.pop("GROQ_API_KEY", None)
    if not key:
        sys.exit("GROQ_API_KEY is not set: there is no real model to measure.")
    client, _, db_path = _bootstrap_app()
    paced = default_runtime().transport = PacedTransport(default_runtime().transport)
    given, draft = {}, billnyay_appeal.draft_with_self_correction

    def keep_sources(client_, **kwargs):
        given.update(denial=kwargs["denial_details"].model_dump(), clinical=kwargs["clinical_evidence"].model_dump(),
                     regulatory=kwargs["regulatory_evidence"])
        return draft(client_, **kwargs)

    billnyay_appeal.draft_with_self_correction = keep_sources
    cases = [c for c in load_dataset(CASES)[1] if c["split"] == args.split and (not args.only or c["id"] in args.only)]
    with args.out.open("a", encoding="utf-8", newline="\n") as out:
        for case in cases:
            paced.calls, settings.groq_api_key = [], ""
            given.clear()
            case_id = client.post("/api/v1/kadi/cases", json={"consent_opt_in": True}).json()["id"]
            for n, text in enumerate(case["documents"]):
                upload = {"file": (f"{secrets.token_hex(4)}-{n}.txt", text.encode())}
                client.post(f"/api/v1/kadi/cases/{case_id}/upload", files=upload).raise_for_status()
            settings.groq_api_key = key
            res = client.post(f"/api/v1/billnyay/cases/{case_id}/appeal?language={case['language']}")
            body = res.json()
            result = {k: body.get(k) for k in ("appeal_letter", "llm_backed", "ai_draft_blocked", "letter_kind", "status",
                                               "revision_count", "denial_facts_extracted")}
            row = {"id": case["id"], "split": case["split"], "language": case["language"], "http": res.status_code,
                   "documents": case["documents"], "result": result, "calls": paced.calls, **given}
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            print(f"{case['id']} http={res.status_code} ai={result['llm_backed']} refused={result['ai_draft_blocked']} "
                  f"calls={[(c['agent'][:4], c.get('finish') or c.get('error'), c['seconds']) for c in paced.calls]}", flush=True)
    db_path.unlink(missing_ok=True)


def score(args):
    from billnyay.agents.letter_gate import STANDARD_REFERENCES

    rows = [json.loads(line) for line in args.drafts.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = [r for r in rows if "_meta" not in r]
    drafts = bad_drafts = bad_letters = hospital = 0
    for r in rows:
        law = [f"{p['statute']} {p['summary']}" for p in (r.get("regulatory") or {}).get("legal_points", [])]
        sources = [*r["documents"], *law, *STANDARD_REFERENCES]
        first = [absent_numbers(c["text"], sources) for c in r["calls"] if c["agent"] == "barrister" and c.get("text")]
        # The letter to the hospital is written by code and holds CGHS rates, which are in no document of the case. The API
        # compares it with the audit line by line instead (`billnyay.letter_points`).
        to_hospital = r["result"]["letter_kind"] == "hospital_bill_query"
        hospital += to_hospital
        final = [] if to_hospital else absent_numbers(r["result"]["appeal_letter"] or "", sources)
        drafts, bad_drafts, bad_letters = drafts + len(first), bad_drafts + sum(map(bool, first)), bad_letters + bool(final)
        print(f"{r['id']} {r['language']} ai_letter={r['result']['llm_backed']} drafts={first} "
              f"letter={'to the hospital, not searched' if to_hospital else final}")
    ai = sum(bool(r["result"]["llm_backed"]) for r in rows)
    print(f"\n{len(rows)} cases, {ai} received the model's own letter. Drafts with a number that has no source: "
          f"{bad_drafts} of {drafts}. Letters received with one: {bad_letters} of {len(rows) - hospital}. Letters to the hospital, not searched: {hospital}.")
    return 1 if bad_letters else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    rec = sub.add_parser("record")
    rec.add_argument("--split", choices=("dev", "heldout"), required=True)
    rec.add_argument("--out", type=Path, required=True)
    rec.add_argument("--only", nargs="*")
    rec.set_defaults(run=record)
    sco = sub.add_parser("score")
    sco.add_argument("drafts", type=Path)
    sco.set_defaults(run=score)
    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
