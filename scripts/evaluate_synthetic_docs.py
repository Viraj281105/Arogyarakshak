#!/usr/bin/env python3
"""Scores the RUNNING stack on the synthetic documents, variant against variant.

For every bill in tests/e2e/fixtures/generated/manifest.json and every variant (pdf, scan,
photo): sign in with a throwaway account, create a consented case, upload through the real
pipeline, run the audit, and compare with the ground truth. The account (and with it every
case) is deleted at the end. Standard library only.

    python scripts/synthetic_docs.py
    python scripts/evaluate_synthetic_docs.py --out docs/evaluation/synthetic-e2e.md

Synthetic, clean-font documents: the figures say nothing about accuracy on real ones.
"""

import argparse
import json
import secrets
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "tests" / "e2e" / "fixtures" / "generated"
VARIANTS = ("plain", "pdf", "scan", "photo")


def call(base, method, path, token=None, body=None, file=None, timeout=300):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    data = None
    if file:
        boundary = uuid.uuid4().hex
        data = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{file.name}"\r\n'
                "Content-Type: application/octet-stream\r\n\r\n").encode()
        data += file.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    for _ in range(4):
        request = urllib.request.Request(base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.status, json.loads(response.read() or b"null")
        except urllib.error.HTTPError as error:
            if error.code != 429:
                return error.code, error.read().decode(errors="replace")
            time.sleep(int(error.headers.get("Retry-After") or 20))
    return 429, "rate limited"


def wait_for_processing(base, token, case_id, timeout=300):
    """Reads the progress stream until the pipeline reports a terminal state."""
    request = urllib.request.Request(f"{base}/api/v1/kadi/cases/{case_id}/stream",
                                     headers={"Authorization": f"Bearer {token}"})
    deadline = time.time() + timeout
    with urllib.request.urlopen(request, timeout=timeout) as stream:
        for raw in stream:
            line = raw.decode(errors="replace").strip()
            if line.startswith("data:"):
                event = json.loads(line[5:])
                if event.get("status") in ("completed", "failed", "duplicate", "idle"):
                    return event
            if time.time() > deadline:
                break
    return {"status": "timeout"}


def key(name):
    return "".join(c for c in name.lower() if c.isalnum())


def score(truth, audit):
    """Matches extracted lines to true lines by amount, then by name containment."""
    left = list(audit["audit_items"])
    pairs = []
    for item in truth["items"]:
        same = [a for a in left if abs(a["charged"] - item["amount"]) < 0.01]
        named = [a for a in same if key(item["name"].replace(" (per day)", "")) in key(a["item_name"])]
        if same:
            found = (named or same)[0]
            left.remove(found)
            pairs.append((item, found, bool(named)))
    over = [i for i in truth["items"] if i["kind"] in ("over", "bundled")]
    flagged = {"overcharged", "bundled"}
    return {
        "lines": len(truth["items"]),
        "amounts": len(pairs),
        "names": sum(named for _, _, named in pairs),
        "spurious": len(left),
        "should_flag": len(over),
        "flagged": sum(1 for i, a, _ in pairs if i["kind"] in ("over", "bundled") and a["status"] in flagged),
        "wrongly_flagged": sum(1 for i, a, _ in pairs if i["kind"] not in ("over", "bundled") and a["status"] in flagged)
        + sum(1 for a in left if a["status"] in flagged),
        "total_ok": abs(audit["total_charged"] - truth["total"]) < 0.01,
        "reported_total": audit["total_charged"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--api", default="http://localhost:47101")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    manifest = json.loads((DOCS / "manifest.json").read_text(encoding="utf-8"))
    bills = [d for d in manifest["documents"] if d["kind"] == "bill"]

    auth = "/api/v1/kadi/auth"
    email = f"eval-{secrets.token_hex(6)}@example.test"
    password = secrets.token_urlsafe(24)
    call(args.api, "POST", f"{auth}/register", body={"email": email, "password": password})
    status, session = call(args.api, "POST", f"{auth}/login",
                           body={"email": email, "password": password, "session_transport": "bearer"})
    if status != 200:
        sys.exit(f"sign-in failed: {status} {session}")
    token = session["token"]

    rows = []
    try:
        for bill in bills:
            for variant in VARIANTS:
                _, case = call(args.api, "POST", "/api/v1/kadi/cases", token, {"consent_opt_in": True})
                case_id = case.get("case_id") or case.get("id")
                started = time.time()
                status, reply = call(args.api, "POST", f"/api/v1/kadi/cases/{case_id}/upload", token,
                                     file=DOCS / bill["variants"][variant])
                if status >= 300:
                    rows.append((bill["case"], variant, None, f"upload {status}: {reply}"[:160], 0))
                    continue
                event = wait_for_processing(args.api, token, case_id)
                seconds = time.time() - started
                status, audit = call(args.api, "POST", f"/api/v1/billnyay/cases/{case_id}/audit", token)
                if status != 200:
                    rows.append((bill["case"], variant, None, f"audit {status} after {event.get('status')}", seconds))
                    continue
                rows.append((bill["case"], variant, score(bill["truth"], audit), event.get("status"), seconds))
                print(bill["case"], variant, rows[-1][2], f"{seconds:.1f}s")
    finally:
        status, _ = call(args.api, "DELETE", f"{auth}/me", token, {"password": password})
        print("throwaway account deleted" if status == 200 else f"account NOT deleted: {status}")

    lines = [f"# Synthetic document run, {date.today().isoformat()}", "",
             "Generated by `scripts/evaluate_synthetic_docs.py` against the running local stack. Documents come",
             "from `scripts/synthetic_docs.py`: invented, clean fonts, one page. **Not a measure of accuracy on",
             "real documents.** Lines are matched by amount; `names` also requires the true description.", "",
             "| Case | Variant | Amounts found | Names found | Spurious lines | Problems flagged | Wrong flags | Total right | Seconds |",
             "|---|---|---|---|---|---|---|---|---|"]
    for case_name, variant, result, note, seconds in rows:
        if result is None:
            lines.append(f"| {case_name} | {variant} | failed: {note} | | | | | | {seconds:.1f} |")
            continue
        total = "yes" if result["total_ok"] else f"no ({result['reported_total']:,.0f})"
        lines.append(f"| {case_name} | {variant} | {result['amounts']}/{result['lines']} | {result['names']}/{result['lines']} "
                     f"| {result['spurious']} | {result['flagged']}/{result['should_flag']} | {result['wrongly_flagged']} "
                     f"| {total} | {seconds:.1f} |")
    lines += ["", "## By variant", "", "| Variant | Amounts found | Problems flagged | Wrong flags | Totals right |",
              "|---|---|---|---|---|"]
    for variant in VARIANTS:
        done = [r for _, v, r, _, _ in rows if v == variant and r]
        add = lambda field: sum(r[field] for r in done)
        lines.append(f"| {variant} | {add('amounts')}/{add('lines')} | {add('flagged')}/{add('should_flag')} "
                     f"| {add('wrongly_flagged')} | {add('total_ok')}/{len(done)} |")
    report = "\n".join(lines) + "\n"
    if args.out:
        args.out.write_text(report, encoding="utf-8", newline="\n")
    print(report)


if __name__ == "__main__":
    main()
