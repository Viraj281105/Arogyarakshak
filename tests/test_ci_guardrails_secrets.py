"""The secret scan must ignore gitignored local files (a developer's .env) but still catch tracked ones."""

import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "ci_guardrails.py"
FAKE_KEY = "gsk_" + "A1b2C3d4" * 5  # built at run time so this file never contains a key-shaped literal


def _load():
    spec = importlib.util.spec_from_file_location("ci_guardrails_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")
def test_gitignored_env_is_skipped_but_a_tracked_file_is_reported(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")
    (tmp_path / ".env").write_text(f"GROQ_API_KEY={FAKE_KEY}\n", encoding="utf-8")
    (tmp_path / "notes.md").write_text(f"key: {FAKE_KEY}\n", encoding="utf-8")
    guard = _load()
    monkeypatch.setattr(guard, "ROOT_DIR", tmp_path)
    errors = guard.check_secret_patterns()
    assert errors == ["Security: Potential real Groq API key detected in notes.md"]


def test_outside_a_git_repository_the_scan_stays_strict(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text(f"GROQ_API_KEY={FAKE_KEY}\n", encoding="utf-8")
    guard = _load()
    monkeypatch.setattr(guard, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(guard.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(OSError("no git")))
    assert guard.check_secret_patterns() == ["Security: Potential real Groq API key detected in .env"]
