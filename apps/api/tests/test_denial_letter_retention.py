"""Zero document retention for the rejection-letter reader (week plan task 2.6, ADR-038, AGENTS.md).

After a letter is read, no database row, no file under the scratch or working directories, and no log
line may hold its text, its quotes, its values or its file name. The check is by content, not by
trusting the code: it plants distinctive markers in the letter and searches everything for them.
"""

import asyncio
import logging
import os
import pathlib
import tempfile
import time

from sqlalchemy import text

from app.background import get_background_session
from app.database import Base
from app.main import app
from tests.auth_test_client import AuthAwareTestClient

URL = "/api/v1/bimanyay/denial-letter/read"
client = AuthAwareTestClient(app)

POLICY = "ZQXPOL-7731"
CLAIM = "ZQXCLM-2288"
NAME = "ZQXpatient-name.txt"
REASON = "the stay was for investigations only and no active treatment was given"
LETTER = (
    "Sample Insurer Ltd\n"
    "Date: 12/03/2026\n"
    f"Policy No: {POLICY}\n"
    f"Claim No: {CLAIM}\n"
    "Amount claimed: Rs. 85,000\n"
    "Amount paid: Rs. 0\n"
    f"We regret to inform you that your claim is repudiated because {REASON}.\n"
    "Clause 4.2 of the policy applies.\n"
)
MARKERS = (POLICY, CLAIM, "ZQXpatient", "investigations only", "Sample Insurer")


def _dump_database() -> str:
    """Every cell of every table, as one string."""

    async def dump(session):
        out = []
        for table in Base.metadata.sorted_tables:
            rows = (await session.execute(text(f'SELECT * FROM "{table.name}"'))).fetchall()
            out.extend(" ".join(str(c) for c in row) for row in rows)
        return "\n".join(out)

    async def runner():
        async with get_background_session() as session:
            return await dump(session)

    return asyncio.run(runner())


def _scan_dirs():
    return {pathlib.Path(tempfile.gettempdir()), pathlib.Path.cwd()}


def _files_containing_markers(directories, since=0.0):
    """Files holding a marker. Only files written or changed at or after `since` (epoch seconds) are read: a read that
    leaks leaves a new or changed file, and walking and reading a whole repository checkout made this test run for
    over five minutes in CI (2026-12-14)."""
    hits = []
    for root in directories:
        for dirpath, _dirs, files in os.walk(root):
            # The tests contain the markers as literals; they are the one place allowed to.
            parts = pathlib.Path(dirpath).parts
            if {"node_modules", ".git", "tests", "__pycache__"} & set(parts):
                continue
            for name in files:
                path = pathlib.Path(dirpath, name)
                if any(m in name for m in MARKERS) or "ZQXpatient" in name:
                    hits.append(str(path))
                    continue
                try:
                    info = path.stat()
                    if info.st_mtime < since or info.st_size > 5_000_000:
                        continue
                    data = path.read_bytes()
                except OSError:
                    continue
                if any(m.encode() in data for m in MARKERS):
                    hits.append(str(path))
    return hits


def test_a_read_leaves_no_row_file_or_log_line_holding_the_letter(caplog):
    client.auth_headers()  # sign in first so the account's own rows are in place before the "before" snapshot
    before_db = _dump_database()
    assert not any(m in before_db for m in MARKERS)
    started = time.time() - 2  # a little slack for coarse file-system timestamps

    with caplog.at_level(logging.DEBUG):
        response = client.post(URL, files={"file": (NAME, LETTER.encode(), "text/plain")})
    assert response.status_code == 200
    assert response.json()["facts"]["policy_number"]["value"] == POLICY  # the read really happened

    after_db = _dump_database()
    leaked_db = [m for m in MARKERS if m in after_db]
    assert not leaked_db, f"database rows hold: {leaked_db}"

    leaked_logs = [m for m in MARKERS if m in caplog.text]
    assert not leaked_logs, f"log lines hold: {leaked_logs}"

    leaked_files = _files_containing_markers(_scan_dirs(), since=started)
    assert not leaked_files, f"files hold the letter: {leaked_files}"


def test_a_failed_read_leaves_nothing_either(caplog, monkeypatch):
    from app.services import denial_letter as service

    def explode(**_):
        raise RuntimeError(f"boom {POLICY}")

    monkeypatch.setattr(service, "parse_document", explode)
    client.auth_headers()
    started = time.time() - 2
    with caplog.at_level(logging.DEBUG):
        try:
            response = client.post(URL, files={"file": (NAME, LETTER.encode(), "text/plain")})
            status = response.status_code
            body = response.text
        except RuntimeError:
            status, body = 500, ""
    assert status >= 500
    assert POLICY not in body
    assert POLICY not in caplog.text, "the failure log line quotes the letter"
    assert not any(m in _dump_database() for m in MARKERS)
    assert not _files_containing_markers(_scan_dirs(), since=started)


def test_the_file_scan_still_finds_a_planted_file_and_ignores_an_old_one(tmp_path):
    """Control for the scan itself, so a faster scan cannot quietly stop finding anything."""
    old = tmp_path / "old.txt"
    old.write_text(f"policy {POLICY}")
    os.utime(old, (1_000_000_000, 1_000_000_000))
    started = time.time() - 2
    new = tmp_path / "new.txt"
    new.write_text(f"policy {POLICY}")
    assert _files_containing_markers({tmp_path}, since=started) == [str(new)]
    assert str(old) in _files_containing_markers({tmp_path}, since=0.0)
