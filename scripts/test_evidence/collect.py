#!/usr/bin/env python3
"""Run every automated test layer and write machine-readable evidence to test-results/.

    python scripts/test_evidence/collect.py                 # everything except the browser tests
    python scripts/test_evidence/collect.py --only python web
    python scripts/test_evidence/collect.py --only e2e      # needs the local stack (scripts/stack.ps1 up)

Hermetic by design: the Python suite runs with the mail transport disabled and no Groq key, so a developer's
local .env can never make a test send an e-mail or call a live service. Output files:

    junit-python.xml  coverage-python.json  coverage-python.xml  pytest-run.log
    junit-web.xml     web-spec.txt          junit-mobile.xml     mobile-spec.txt
    junit-root.xml    root-spec.txt         e2e.json             static-checks.json
    environment.json  suites.json (one record per layer: command, exit code, seconds)

Nothing here uploads anything. Build the report afterwards with build_report.py.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable
NPX = shutil.which("npx") or "npx"
NPM = shutil.which("npm") or "npm"
NODE = shutil.which("node") or "node"


def hermetic_env() -> dict:
    env = dict(os.environ)
    env.update({"MAIL_TRANSPORT": "disabled", "GROQ_API_KEY": "", "GMAIL_SENDER": "", "GMAIL_CLIENT_ID": "",
                "GMAIL_CLIENT_SECRET": "", "GMAIL_REFRESH_TOKEN": "", "PYTHONPATH": str(ROOT / "apps" / "api"), "PYTHONUTF8": "1"})
    return env


def run(name: str, cmd: list, cwd: Path, out: Path, log: str, env: dict | None = None, timeout: int = 7200) -> dict:
    start = time.time()
    with open(out / log, "w", encoding="utf-8", errors="replace") as fh:
        try:
            done = subprocess.run(cmd, cwd=cwd, env=env or dict(os.environ), stdout=fh, stderr=subprocess.STDOUT,
                                  timeout=timeout)
            code = done.returncode
        except subprocess.TimeoutExpired:
            code = -9
    record = {"suite": name, "command": " ".join(str(c) for c in cmd), "cwd": str(cwd.relative_to(ROOT)) or ".",
              "exit_code": code, "seconds": round(time.time() - start, 1), "log": log}
    print(f"[{name}] exit {code} in {record['seconds']} s", flush=True)
    return record


def python_suite(out: Path) -> dict:
    cmd = [PY, "-m", "pytest", "--cov=packages", "--cov=apps/api/app", "--cov-branch",
           f"--cov-report=json:{out / 'coverage-python.json'}", f"--cov-report=xml:{out / 'coverage-python.xml'}",
           f"--junitxml={out / 'junit-python.xml'}", "-o", "junit_family=xunit2", "-q", "-p", "no:cacheprovider"]
    return run("python", cmd, ROOT, out, "pytest-run.log", hermetic_env())


def node_suite(name: str, cwd: Path, out: Path, files: list, include: list, exclude: list) -> dict:
    cmd = [NODE, "--import", "tsx", "--test", "--experimental-test-coverage",
           "--test-reporter=junit", f"--test-reporter-destination={out / f'junit-{name}.xml'}",
           "--test-reporter=spec", f"--test-reporter-destination={out / f'{name}-spec.txt'}"]
    cmd += [f"--test-coverage-include={p}" for p in include] + [f"--test-coverage-exclude={p}" for p in exclude]
    cmd += files
    return run(name, cmd, cwd, out, f"{name}-run.log")


def list_tests(directory: Path, base: Path) -> list:
    """Test files under `directory`, as paths relative to `base` (the working directory of the run)."""
    return sorted(str(p.relative_to(base)).replace("\\", "/") for p in directory.rglob("*.test.[tj]s*")
                  if "node_modules" not in p.parts)


def static_checks(out: Path) -> dict:
    checks = {}

    def one(key, cmd, cwd=ROOT, env=None):
        started = time.time()
        done = subprocess.run(cmd, cwd=cwd, env=env or dict(os.environ), capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=1800)
        tail = (done.stdout + done.stderr).strip().splitlines()[-6:]
        checks[key] = {"exit_code": done.returncode, "seconds": round(time.time() - started, 1),
                       "command": " ".join(str(c) for c in cmd), "tail": tail}
        print(f"[static:{key}] exit {done.returncode}", flush=True)

    one("ruff", [PY, "-m", "ruff", "check", "apps/api", "packages", "--select=E9,F63,F7,F82", "--target-version=py311"])
    one("import-linter", [str(Path(PY).with_name("lint-imports"))], env=hermetic_env())
    one("ci-guardrails", [PY, "scripts/ci_guardrails.py"], env=hermetic_env())
    one("web-lint", [NPM, "run", "lint"], cwd=ROOT / "apps" / "web")
    one("web-types", [NPX, "tsc", "--noEmit"], cwd=ROOT / "apps" / "web")
    one("mobile-types", [NPM, "run", "type-check"], cwd=ROOT / "apps" / "mobile")
    one("generated-files-fresh", [NPM, "run", "check:generated"])
    one("evaluation-regression-gate", [PY, "scripts/check_eval_regression.py"], env=hermetic_env())
    (out / "static-checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    return {"suite": "static", "exit_code": max(c["exit_code"] for c in checks.values()), "log": "static-checks.json"}


def environment(out: Path) -> None:
    def version(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip().splitlines()[0]
        except Exception:
            return "unavailable"
    pkgs = {}
    listing = subprocess.run([PY, "-m", "pip", "list", "--format=json"], capture_output=True, text=True).stdout
    for p in json.loads(listing or "[]"):
        if p["name"].lower() in {"pytest", "pytest-cov", "pytest-asyncio", "coverage", "hypothesis", "fastapi", "pydantic",
                                 "sqlalchemy", "easyocr", "torch", "schemathesis", "mutmut", "ruff", "import-linter"}:
            pkgs[p["name"]] = p["version"]
    info = {"python": platform.python_version(), "node": version([NODE, "--version"]), "npm": version([NPM, "--version"]),
            "os": f"{platform.system()} {platform.release()} ({platform.version()})", "machine": platform.machine(),
            "logical_processors": os.cpu_count(), "git_commit": version(["git", "rev-parse", "--short", "HEAD"]),
            "git_branch": version(["git", "branch", "--show-current"]), "packages": pkgs,
            "collected_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    (out / "environment.json").write_text(json.dumps(info, indent=2), encoding="utf-8")


def e2e_suite(out: Path) -> dict:
    env = dict(os.environ)
    env["PLAYWRIGHT_JSON_OUTPUT_NAME"] = str(out / "e2e.json")
    cmd = [NPX, "playwright", "test", "--reporter=json"]
    return run("e2e", cmd, ROOT / "tests" / "e2e", out, "e2e-run.log", env)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", choices=["python", "web", "mobile", "root", "static", "e2e", "env"])
    ap.add_argument("--out", default=str(ROOT / "test-results"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    wanted = set(args.only or ["env", "python", "web", "mobile", "root", "static"])
    records = []
    if "env" in wanted:
        environment(out)
    if "python" in wanted:
        records.append(python_suite(out))
    if "web" in wanted:
        records.append(node_suite("web", ROOT / "apps" / "web", out, list_tests(ROOT / "apps" / "web" / "tests", ROOT / "apps" / "web"),
                                  ["app/**/*.ts", "app/**/*.tsx"], ["app/generated/**", "tests/**"]))
    if "mobile" in wanted:
        records.append(node_suite("mobile", ROOT / "apps" / "mobile", out, list_tests(ROOT / "apps" / "mobile" / "tests", ROOT / "apps" / "mobile"),
                                  ["src/**/*.ts", "src/**/*.tsx"], ["src/generated/**", "tests/**"]))
    if "root" in wanted:
        files = [str(p.relative_to(ROOT)).replace("\\", "/") for p in sorted((ROOT / "scripts" / "tests").glob("*.test.*"))]
        for pkg in sorted((ROOT / "packages").iterdir()):
            files += [str(p.relative_to(ROOT)).replace("\\", "/") for p in sorted((pkg / "tests").glob("*.test.*"))] \
                if (pkg / "tests").is_dir() else []
        records.append(node_suite("root", ROOT, out, files, ["packages/*/src/**", "scripts/**"], ["**/tests/**", "scripts/tests/**"]))
    if "static" in wanted:
        records.append(static_checks(out))
    if "e2e" in wanted:
        records.append(e2e_suite(out))
    path = out / "suites.json"
    existing = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for r in records:
        existing[r["suite"]] = r
    path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
