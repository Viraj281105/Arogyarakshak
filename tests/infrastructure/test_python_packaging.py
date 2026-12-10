"""The six domain packages are published to PyPI (docs/development/releasing.md). A wheel can
build cleanly and still break on `pip install`: a missing dependency, data files left out, or a
pin to a different Kadi release. These checks read each pyproject.toml and the package source,
so they run with the normal test suite and need no build."""

import ast
import re
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = ["kadi", "billnyay", "daavisetu", "bimanyay", "schemesetu", "dawacheck"]
# Import name -> distribution name, where they differ.
DIST = {"cv2": "opencv-python-headless", "fitz": "pymupdf", "PIL": "pillow", "sentence_transformers": "sentence-transformers"}


def project(p: str) -> dict:
    return tomllib.loads((ROOT / "packages" / p / "pyproject.toml").read_text(encoding="utf-8"))


def dist_name(requirement: str) -> str:
    return re.split(r"[<>=!~\[ ;]", requirement, maxsplit=1)[0].lower().replace("_", "-")


def module_level_imports(path: Path) -> set[str]:
    """Top-level names imported at module level. Imports inside functions or a try block are
    optional by design (e.g. torch thread tuning) and are not counted."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


@pytest.mark.parametrize("p", PACKAGES)
def test_published_name_licence_and_links(p):
    meta = project(p)["project"]
    assert meta["name"] == f"arogyarakshak-{p}"
    assert meta["license"] == "AGPL-3.0-only" and meta["license-files"] == ["LICENSE"]
    licence = ROOT / "packages" / p / "LICENSE"
    assert licence.read_text(encoding="utf-8") == (ROOT / "LICENSE").read_text(encoding="utf-8"), (
        f"{licence} differs from the root LICENSE; copy it again"
    )
    assert {"Homepage", "Source", "Issues", "Changelog"} <= set(meta["urls"])
    assert "authors" not in meta, "no personal details in published metadata"


@pytest.mark.parametrize("p", PACKAGES)
def test_every_module_level_import_is_declared(p):
    meta = project(p)["project"]
    declared = {dist_name(d) for d in meta.get("dependencies", [])}
    optional = {dist_name(d) for ds in meta.get("optional-dependencies", {}).values() for d in ds}
    missing = {}
    for f in (ROOT / "packages" / p / p).rglob("*.py"):
        if "tests" in f.parts:
            continue
        for name in module_level_imports(f):
            if name in sys.stdlib_module_names or name == p:
                continue
            dist = "arogyarakshak-kadi" if name == "kadi" else DIST.get(name, name).lower().replace("_", "-")
            if dist not in declared and dist not in optional:
                missing.setdefault(dist, f.relative_to(ROOT).as_posix())
    assert not missing, f"{p} imports packages its pyproject.toml does not declare: {missing}"


@pytest.mark.parametrize("p", [p for p in PACKAGES if p != "kadi"])
def test_kadi_is_pinned_to_the_same_release(p):
    meta = project(p)["project"]
    pins = [d for d in meta.get("dependencies", []) if dist_name(d) == "arogyarakshak-kadi"]
    if not pins:
        return  # this package does not import kadi (checked above)
    assert pins == [f"arogyarakshak-kadi=={meta['version']}"]


def test_billnyay_ships_its_reference_data():
    data_dir = ROOT / "packages" / "billnyay" / "billnyay" / "data"
    patterns = project("billnyay")["tool"]["setuptools"]["package-data"]["billnyay"]
    for f in data_dir.rglob("*"):
        if f.is_file():
            rel = f.relative_to(data_dir.parent).as_posix()
            assert any(Path(rel).match(pat) for pat in patterns), f"{rel} would be left out of the wheel"


def test_kadi_keeps_its_tests_out_of_the_wheel():
    find = project("kadi")["tool"]["setuptools"]["packages"]["find"]
    assert "kadi.ocr.tests" in find.get("exclude", [])
