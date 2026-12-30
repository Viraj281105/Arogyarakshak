"""
Scorer for the reader of medicine strips, boxes and bottles (plan item M4, ADR-078).

**The packs are invented.** Two ways to read each pack: its text as typed, and a picture drawn from that text (tilted, unevenly lit,
blurred, with noise, saved as JPEG) that goes through the real text recognition. A drawn picture is easier than a photo of shiny foil.

    python -m app.evaluation.medicine_packs dev typed
    python -m app.evaluation.medicine_packs dev drawn      # needs the text recognition of the API image

A value counts as in ``denial_extraction``: correct, wrong, spurious (a value where the pack gives none or two), missed or abstained.
``wrong_medicine`` counts packs with a wrong name or strength filled in: the fault that would compare another medicine.
"""

import io
import json
import re
import sys
from pathlib import Path
from random import Random
from typing import Any, Callable, Dict, List

from app.evaluation.denial_extraction import _ratio
from dawacheck.photo_line import line_from_photo
from kadi.medicine_pack import read_pack

DATA_DIR = Path(__file__).resolve().parents[4] / "data" / "evaluation"
SPLIT_FILES = {
    "dev": "medicine_packs_dev_synthetic.jsonl",
    # Written 2026-12-30 by the author of the reader after it was frozen, and scored once. The author knew the rules.
    "test1": "medicine_packs_test_synthetic.jsonl",
    # Written the same day by the same author, after what test1 showed was fixed and the reader was frozen again. Scored once.
    "test2": "medicine_packs_test2_synthetic.jsonl",
}
FIELDS = ("name", "strength", "form", "contents", "price")
OUTCOMES = ("correct", "wrong", "spurious", "missed", "abstained")


def load_packs(split: str = "dev") -> List[Dict[str, Any]]:
    path = DATA_DIR / SPLIT_FILES[split]
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _norm(field: str, value: Any) -> str:
    text = re.sub(r"\s+", " ", str(value)).strip().casefold()
    if field == "contents":  # "15 TABS" is "15 tablets"
        number, unit = re.match(r"([0-9]+) ?([a-z]*)", text).groups()
        return f"{number} {unit[:3] if len(unit) > 3 else unit}"
    return re.sub(r"[ .]", "", text) if field == "strength" else text


def read_values(text: str) -> Dict[str, Any]:
    """The five values the person gets to see. None: not read, or read in two ways."""
    got = read_pack(text)
    line = line_from_photo(got.name.value, got.strength.value, got.form_words, got.contents.value, got.price.value)
    return {"name": got.name.value, "strength": got.strength.value, "form": line.form, "contents": got.contents.value, "price": got.price.value}


def score_packs(packs: List[Dict[str, Any]], text_of: Callable[[Dict[str, Any]], str] = lambda pack: pack["text"]) -> Dict[str, Any]:
    counts = {field: dict.fromkeys(OUTCOMES, 0) for field in FIELDS}
    misses: List[Dict[str, Any]] = []
    wrong_medicine = []
    for pack in packs:
        text = text_of(pack)
        read = read_values(text)
        for field in FIELDS:
            gold, value = pack["gold"].get(field), read[field]
            if gold is None:
                outcome = "abstained" if value is None else "spurious"
            else:
                outcome = "missed" if value is None else "correct" if _norm(field, value) == _norm(field, gold) else "wrong"
            counts[field][outcome] += 1
            if outcome not in ("correct", "abstained"):
                misses.append({"id": pack["id"], "field": field, "outcome": outcome, "gold": gold, "read": value})
            if field in ("name", "strength") and outcome in ("wrong", "spurious") and pack["id"] not in wrong_medicine:
                wrong_medicine.append(pack["id"])
    total = {outcome: sum(counts[field][outcome] for field in FIELDS) for outcome in OUTCOMES}
    stated = total["correct"] + total["wrong"] + total["missed"]
    return {
        "packs": len(packs), "stated": stated, "counts": total, "by_field": counts, "recall": _ratio(total["correct"], stated),
        "wrong_value_rate": _ratio(total["wrong"] + total["spurious"], sum(total.values())), "wrong_medicine": wrong_medicine, "misses": misses}


def draw(pack: Dict[str, Any]) -> bytes:
    """A picture of the print, the same one every time."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    chance = Random(pack["id"])
    size, gap = chance.choice((22, 26, 30)), 1.45
    font = ImageFont.load_default(size)
    lines = pack["text"].split("\n")
    probe = ImageDraw.Draw(Image.new("L", (1, 1)))
    wide = int(max(probe.textlength(line, font=font) for line in lines)) + 160
    high = int(len(lines) * size * gap) + 160
    ground = chance.choice((235, 214, 196))
    page = Image.new("L", (wide, high), ground)
    pen = ImageDraw.Draw(page)
    for number, line in enumerate(lines):
        pen.text((80, 80 + number * size * gap), line, font=font, fill=chance.choice((20, 45, 70)))
    light = Image.linear_gradient("L").resize(page.size).point(lambda v: 205 + v // 5)
    from PIL import ImageChops

    page = ImageChops.multiply(page, light)
    page = page.rotate(chance.uniform(-2.5, 2.5), resample=Image.Resampling.BICUBIC, expand=True, fillcolor=90)
    page = page.filter(ImageFilter.GaussianBlur(chance.choice((0.4, 0.8, 1.1))))
    grain = Image.effect_noise(page.size, 18).point(lambda v: 112 + v // 8)
    page = ImageChops.overlay(page, grain)
    out = io.BytesIO()
    page.convert("RGB").save(out, "JPEG", quality=chance.choice((60, 75, 88)))
    return out.getvalue()


def recognised(pack: Dict[str, Any]) -> str:
    from kadi import parse_document

    got = parse_document(file_bytes=draw(pack), filename="pack.jpg")
    return "\n".join(got.get("page_texts") or [got.get("full_text_content") or ""])


if __name__ == "__main__":
    split, how = sys.argv[1], sys.argv[2]
    share, of = (int(n) for n in (sys.argv[3] if len(sys.argv) > 3 else "0/1").split("/"))
    chosen = load_packs(split)[share::of]
    texts = {pack["id"]: recognised(pack) if how == "drawn" else pack["text"] for pack in chosen}
    print(json.dumps({"texts": texts, "result": score_packs(chosen, lambda pack: texts[pack["id"]])}, ensure_ascii=False, indent=1))
