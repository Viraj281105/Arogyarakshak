"""Loads the invented policy documents of ``fixtures/policies``."""

from pathlib import Path
from typing import List

from kadi.policy_document import PolicyPage

_FOLDER = Path(__file__).parent / "fixtures" / "policies"


def sample(name: str) -> List[PolicyPage]:
    pages = (_FOLDER / f"{name}.txt").read_text(encoding="utf-8").split("<<<page>>>\n")
    return [PolicyPage(number=n, text=text) for n, text in enumerate(pages, start=1)]


def one_page(text: str) -> List[PolicyPage]:
    return [PolicyPage(number=None, text=text)]
