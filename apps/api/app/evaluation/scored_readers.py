"""
Has a reader changed since it was scored? (ADR-071)

``scored_readers.json`` keeps, for each score, the files of the reader as git stored them at the scored commit (the first twelve
characters of git's file id). ``changed_files`` compares them with the files of today, so a score cannot go on looking like the score
of the present reader. Any difference counts, also a comment. The ids of one entry come from:

    git ls-tree -r <commit> -- <paths>      # .py and .json files, without tests

The list holds the reader's own files, not everything they import.
"""

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[4]
RECORD = Path(__file__).resolve().parent / "scored_readers.json"


def scored_readers() -> Dict[str, Dict[str, Any]]:
    """``{"<reader>@<commit>": {"paths": [...], "files": {path: id}}}``"""
    return json.loads(RECORD.read_text(encoding="utf-8"))


def git_blob_id(content: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(content) + content, usedforsecurity=False).hexdigest()


def _files_now(paths: List[str], root: Path) -> Dict[str, str]:
    found: Dict[str, str] = {}
    for name in paths:
        place = root / name
        for path in [place] if place.is_file() else sorted(place.rglob("*")):
            if path.suffix in (".py", ".json") and "tests" not in path.relative_to(root).parts:
                # git keeps line ends as LF; a Windows checkout has CRLF
                found[path.relative_to(root).as_posix()] = git_blob_id(path.read_bytes().replace(b"\r\n", b"\n"))[:12]
    return found


def changed_files(record: Dict[str, Any], root: Path = ROOT) -> List[str]:
    """The files that were changed, added or removed since the score."""
    then, now = record["files"], _files_now(record["paths"], root)
    return sorted(name for name in then.keys() | now.keys() if then.get(name) != now.get(name))
