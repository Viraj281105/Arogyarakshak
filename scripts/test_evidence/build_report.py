#!/usr/bin/env python3
"""Turn the evidence in test-results/ into the test report (Markdown, CSV inventory and PDF).

    python scripts/test_evidence/build_report.py [--results test-results] [--out docs/testing] [--pdf]

Reads what collect.py, the Schemathesis runs and the mutation runs wrote; it never runs a test and it
never invents a number: a layer with no evidence file is reported as "not run". Names of people, roll
numbers, host names and credentials are deliberately not read or written.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NODE_LAYERS = {"web": "Web app (Next.js)", "mobile": "Mobile app (Expo)", "root": "Shared TypeScript packages and tooling"}


# ----------------------------------------------------------------------------------------- readers
def read_junit(path: Path) -> list[dict]:
    """One record per test case: classname, name, seconds, status (passed/failed/skipped), reason."""
    if not path.exists():
        return []
    cases = []
    for tc in ET.parse(path).getroot().iter("testcase"):
        status, reason = "passed", ""
        for child in tc:
            if child.tag in ("failure", "error"):
                status, reason = "failed", (child.get("message") or "")[:200]
            elif child.tag == "skipped":
                status, reason = "skipped", (child.get("message") or "")[:200]
        cases.append({"classname": tc.get("classname") or tc.get("file") or "", "name": tc.get("name") or "",
                      "seconds": float(tc.get("time") or 0), "status": status, "reason": reason, "file": tc.get("file") or ""})
    return cases


def py_module(classname: str) -> str:
    parts = classname.split(".")
    if parts[0] == "packages" and len(parts) > 1:
        return f"packages/{parts[1]}"
    if parts[:2] == ["apps", "api"]:
        return "apps/api"
    if parts[0] == "tests":
        return f"tests/{parts[1]}" if len(parts) > 2 and parts[1] in {"chaos", "infrastructure", "property", "privacy"} else "tests (root)"
    return parts[0]


def count(cases: list[dict]) -> dict:
    c = {"total": len(cases), "passed": 0, "failed": 0, "skipped": 0, "seconds": 0.0}
    for t in cases:
        c[t["status"]] += 1
        c["seconds"] += t["seconds"]
    return c


def pct(a: float, b: float) -> str:
    return f"{100 * a / b:.1f}%" if b else "n/a"


def node_coverage(spec: Path) -> dict | None:
    if not spec.exists():
        return None
    m = re.search(r"all files\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)", spec.read_text(encoding="utf-8", errors="replace"))
    return {"lines": float(m.group(1)), "branches": float(m.group(2)), "functions": float(m.group(3))} if m else None


def python_coverage(path: Path) -> dict | None:
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    groups: dict[str, list] = defaultdict(lambda: [0, 0, 0, 0])
    files = []
    for name, f in data["files"].items():
        name = name.replace("\\", "/")
        key = "/".join(name.split("/")[:2]) if name.startswith("packages/") else "apps/api/app"
        s = f["summary"]
        g = groups[key]
        g[0] += s["covered_lines"]; g[1] += s["num_statements"]; g[2] += s["covered_branches"]; g[3] += s["num_branches"]
        files.append((name, s["covered_lines"], s["num_statements"], s["percent_covered"]))
    return {"totals": data["totals"], "groups": dict(groups), "files": files}


def read_e2e(path: Path) -> list[dict]:
    if not path.exists():
        return []
    tests = []

    def walk(suite, spec_file=""):
        spec_file = suite.get("file") or spec_file
        for spec in suite.get("specs", []):
            for t in spec.get("tests", []):
                res = (t.get("results") or [{}])[-1]
                status = t.get("status") or res.get("status")
                status = {"expected": "passed", "unexpected": "failed", "flaky": "passed", "skipped": "skipped"}.get(status, status)
                tests.append({"file": spec_file, "title": spec.get("title", ""), "project": t.get("projectName", ""),
                              "status": status, "seconds": (res.get("duration") or 0) / 1000.0, "flaky": t.get("status") == "flaky"})
        for sub in suite.get("suites", []):
            walk(sub, spec_file)

    for s in json.loads(path.read_text(encoding="utf-8")).get("suites", []):
        walk(s)
    return tests


def schemathesis(path: Path) -> dict | None:
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    out = {"log": path.name}
    for key, pat in (("operations", r"Tested:\s*(\d+)"), ("cases", r"(\d+) generated, (\d+) found")):
        m = re.search(pat, text)
        if m:
            out[key] = m.groups()
    out["failures"] = re.findall(r"❌ (ST\d+) ([^:\n]+): (\d+)", text)
    out["http500"] = len(re.findall(r"^\[500\]", text, re.M))
    return out


def mutation(directory: Path) -> list[dict]:
    rows = []
    for xml in sorted(directory.glob("*.xml")):
        suite = ET.parse(xml).getroot()
        suite = suite if suite.tag == "testsuite" else next(suite.iter("testsuite"))
        total = int(suite.get("tests", 0))
        survived = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
        skipped = int(suite.get("skipped", 0))
        rows.append({"target": xml.stem, "total": total, "killed": total - survived - skipped, "survived": survived, "other": skipped})
    return rows


# ------------------------------------------------------------------------------------------ report
def build(results: Path, out: Path, make_pdf: bool) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    env = json.loads((results / "environment.json").read_text(encoding="utf-8")) if (results / "environment.json").exists() else {}
    static = json.loads((results / "static-checks.json").read_text(encoding="utf-8")) if (results / "static-checks.json").exists() else {}
    py = read_junit(results / "junit-python.xml")
    node = {k: read_junit(results / f"junit-{k}.xml") for k in NODE_LAYERS}
    e2e = read_e2e(results / "e2e.json")
    cov = python_coverage(results / "coverage-python.json")
    L: list[str] = []
    add = L.append

    layers = []
    by_mod: dict[str, list] = defaultdict(list)
    for t in py:
        by_mod[py_module(t["classname"])].append(t)
    layers.append(("Python: packages, API, chaos, infrastructure, property, privacy", py, "pytest"))
    for k, label in NODE_LAYERS.items():
        layers.append((label, node[k], "node:test"))
    layers.append(("Browser journeys (Playwright, Chrome)", [{"status": t["status"], "seconds": t["seconds"]} for t in e2e], "Playwright"))
    total = {"total": 0, "passed": 0, "failed": 0, "skipped": 0, "seconds": 0.0}
    for _, cases, _ in layers:
        for k, v in count(cases).items():
            total[k] += v

    add("# ArogyaRakshak — Test Report\n")
    add(f"Generated from the evidence in `test-results/` on {env.get('collected_at', 'unknown date')}, "
        f"commit `{env.get('git_commit', '?')}` on branch `{env.get('git_branch', '?')}`. "
        "Every number below is read from a result file written by a test run; nothing is estimated.\n")

    add("## 1. Summary\n")
    add("| Layer | Runner | Tests | Passed | Failed | Skipped | Pass rate | Time |")
    add("|---|---|---:|---:|---:|---:|---:|---:|")
    for label, cases, runner in layers:
        c = count(cases)
        add(f"| {label} | {runner} | {c['total']:,} | {c['passed']:,} | {c['failed']:,} | {c['skipped']:,} | "
            f"{pct(c['passed'], c['total'] - c['skipped'])} | {c['seconds']:.0f} s |")
    add(f"| **All automated tests** | | **{total['total']:,}** | **{total['passed']:,}** | **{total['failed']:,}** | **{total['skipped']:,}** | "
        f"**{pct(total['passed'], total['total'] - total['skipped'])}** | **{total['seconds']:.0f} s** |\n")
    add("Pass rate is passed ÷ (tests − skipped). Time is the sum of each test's own duration, not wall-clock.\n")
    if cov:
        t = cov["totals"]
        add(f"**Python code coverage:** {t['percent_covered']:.1f}% of statements and branches combined "
            f"({t['covered_lines']:,} of {t['num_statements']:,} statements; {t['covered_branches']:,} of {t['num_branches']:,} branches) "
            "across `packages/` and `apps/api/app`.\n")

    add("## 2. Test cases by module (Python)\n")
    add("| Module | Tests | Passed | Failed | Skipped | Time |")
    add("|---|---:|---:|---:|---:|---:|")
    for mod in sorted(by_mod):
        c = count(by_mod[mod])
        add(f"| `{mod}` | {c['total']:,} | {c['passed']:,} | {c['failed']:,} | {c['skipped']:,} | {c['seconds']:.1f} s |")
    add("")

    add("## 3. Code coverage\n")
    if cov:
        add("### 3.1 Python (line and branch)\n")
        add("| Area | Statements | Covered | Line coverage | Branches | Branch coverage |")
        add("|---|---:|---:|---:|---:|---:|")
        for key in sorted(cov["groups"]):
            cl, ns, cb, nb = cov["groups"][key]
            add(f"| `{key}` | {ns:,} | {cl:,} | {pct(cl, ns)} | {nb:,} | {pct(cb, nb)} |")
        t = cov["totals"]
        add(f"| **Total** | **{t['num_statements']:,}** | **{t['covered_lines']:,}** | **{pct(t['covered_lines'], t['num_statements'])}** | "
            f"**{t['num_branches']:,}** | **{pct(t['covered_branches'], t['num_branches'])}** |\n")
        weakest = sorted((f for f in cov["files"] if f[2] >= 20), key=lambda f: f[3])[:12]
        add("### 3.2 Least-covered Python files (files with 20 or more statements)\n")
        add("| File | Statements | Coverage |")
        add("|---|---:|---:|")
        for name, _, n, p in weakest:
            add(f"| `{name}` | {n} | {p:.1f}% |")
        add("")
    else:
        add("Python coverage: not run.\n")
    add("### 3.3 TypeScript (Node test runner, built-in coverage)\n")
    add("| Suite | Lines | Branches | Functions |")
    add("|---|---:|---:|---:|")
    for k, label in NODE_LAYERS.items():
        c = node_coverage(results / f"{k}-spec.txt")
        add(f"| {label} | {c['lines']:.1f}% | {c['branches']:.1f}% | {c['functions']:.1f}% |" if c else f"| {label} | not run | | |")
    add("\nTypeScript coverage counts only the source files that a test loads; a file no test imports is not in the denominator. "
        "React components are exercised through the browser journeys, which are not instrumented for coverage.\n")

    add("## 4. Browser walkthrough (Playwright)\n")
    if e2e:
        add("| Spec | Project | Tests | Passed | Failed | Skipped |")
        add("|---|---|---:|---:|---:|---:|")
        groups: dict[tuple, list] = defaultdict(list)
        for t in e2e:
            groups[(Path(t["file"]).name, t["project"])].append(t)
        for (f, p), ts in sorted(groups.items()):
            c = count(ts)
            add(f"| `{f}` | {p} | {c['total']} | {c['passed']} | {c['failed']} | {c['skipped']} |")
        flaky = [t for t in e2e if t["flaky"]]
        add(f"\nTests that passed only on a retry: {len(flaky)}.\n")
    else:
        add("Browser tests: not run.\n")

    add("## 5. Static and policy checks\n")
    if static:
        add("| Check | Result | Time |")
        add("|---|---|---:|")
        for k, v in static.items():
            add(f"| {k} | {'pass' if v['exit_code'] == 0 else 'FAIL (exit ' + str(v['exit_code']) + ')'} | {v['seconds']:.0f} s |")
        add("")
    else:
        add("Static checks: not run.\n")

    add("## 6. Deeper testing\n")
    for key, label in (("authed", "Schemathesis, signed-in routes"), ("auth", "Schemathesis, account routes")):
        s = schemathesis(results / f"schemathesis-{key}.log")
        if not s:
            continue
        add(f"### {label}\n")
        add(f"Operations tested: {s.get('operations', ('?',))[0]}; generated requests: {s.get('cases', ('?',))[0]}; "
            f"requests that exposed a problem: {s.get('cases', ('?', '?'))[1]}; **HTTP 500 responses: {s['http500']}**.\n")
        if s["failures"]:
            add("| Check | Meaning | Count |")
            add("|---|---|---:|")
            for code, meaning, n in s["failures"]:
                add(f"| {code} | {meaning.strip()} | {n} |")
            add("")
    mut = mutation(results / "mutation")
    if mut:
        add("### Mutation testing\n")
        add("| Target | Mutants | Killed | Survived | Other |")
        add("|---|---:|---:|---:|---:|")
        for m in mut:
            add(f"| `{m['target']}` | {m['total']} | {m['killed']} | {m['survived']} | {m['other']} |")
        add("\nA mutant is a deliberate small bug. *Killed* means a test failed because of it; *survived* means no test noticed.\n")

    skipped = [t for t in py if t["status"] == "skipped"]
    if skipped:
        add("## 7. Skipped tests\n")
        add("| Test | Reason |")
        add("|---|---|")
        for t in skipped:
            add(f"| `{t['classname'].split('.')[-1]}::{t['name']}` | {t['reason'] or 'no reason recorded'} |")
        add("")
    failed = [t for t in py + [x for v in node.values() for x in v] if t["status"] == "failed"]
    add(f"## {8 if skipped else 7}. Failing tests\n")
    if failed:
        add("| Test | Message |")
        add("|---|---|")
        for t in failed:
            add(f"| `{t['classname']}::{t['name']}` | {t['reason']} |")
    else:
        add("None in this run.")
    add("")

    findings = ROOT / "scripts" / "test_evidence" / "findings.md"
    if findings.exists():
        add(findings.read_text(encoding="utf-8").strip() + "\n")

    add("## Test environment\n")
    add("| Item | Value |")
    add("|---|---|")
    for k in ("python", "node", "npm", "os", "machine", "logical_processors"):
        if k in env:
            add(f"| {k.replace('_', ' ').capitalize()} | {env[k]} |")
    for k, v in sorted(env.get("packages", {}).items()):
        add(f"| {k} | {v} |")
    add("")

    md = out / "test-report.md"
    md.write_text("\n".join(L), encoding="utf-8")

    with open(out / "test-inventory.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["layer", "module_or_spec", "test", "status", "seconds", "reason"])
        for t in py:
            w.writerow(["python", py_module(t["classname"]), f"{t['classname']}::{t['name']}", t["status"], f"{t['seconds']:.3f}", t["reason"]])
        for k, cases in node.items():
            for t in cases:
                w.writerow([k, Path(t["file"]).name, t["name"], t["status"], f"{t['seconds']:.3f}", t["reason"]])
        for t in e2e:
            w.writerow(["e2e", f"{Path(t['file']).name} [{t['project']}]", t["title"], t["status"], f"{t['seconds']:.3f}", ""])

    if make_pdf:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "test_evidence" / "md_to_pdf.py"), str(md), str(out / "test-report.pdf"),
                        "--title", "ArogyaRakshak — Test Report", "--subtitle", "Test cases, results and code coverage",
                        "--meta", "Final-year project, Group C2", "--meta", f"Evidence collected {env.get('collected_at', '')}",
                        "--header", "ArogyaRakshak — Test Report"], check=True)
    return md


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(ROOT / "test-results"))
    ap.add_argument("--out", default=str(ROOT / "docs" / "testing"))
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args()
    print(build(Path(a.results), Path(a.out), a.pdf))
