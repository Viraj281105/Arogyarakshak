"""The papers that go with a step of the dispute, and who has them (plan item I6, ADR-076)."""

from typing import List

from bimanyay import catalogue, evidence
from bimanyay.dispute_letters import is_new_reason, newest_facts
from bimanyay.dispute_models import DisputeInput, PaperItem, StepKind
from bimanyay.dispute_wording import HOW_TO_GET, PAPERS, WHOEVER_ISSUED, say


def papers_for(step: StepKind, data: DisputeInput, language: str = "en") -> List[PaperItem]:
    """What goes with this step, in the order to put it in. `held` is only what the person said."""
    answered = data.answer != "NOTHING_YET"
    of_type = evidence.items_for(newest_facts(data).denial_category)
    mine = [("my_complaint", "you"), ("proof_sent", "you")]
    answer = [("insurer_answer", "you")] if answered else []
    if step == "SEND_COMPLAINT":
        pairs = of_type
    elif step == "WAIT_FOR_INSURER":
        pairs = mine
    elif step == "BIMA_BHAROSA":
        pairs = [("letter", "you"), *mine, ("policy", "insurer")]
    elif step == "SEND_PAPERS":
        pairs = [*answer, *(of_type if not data.papers_asked_for else [])]
    elif step in ("CHECK_PAYMENT", "OTHER_CASE_RUNNING"):
        pairs = answer
    else:
        first = evidence.items_for(data.earlier.denial_category) if is_new_reason(data) else []
        pairs = [("letter", "you"), *mine, *answer, *of_type, *first]

    lang = catalogue.normalise_language(language)
    held = set(data.papers_held)
    papers = [
        PaperItem(
            key=key, what=PAPERS[key][lang] if key in PAPERS else evidence.item_text(key, lang), from_whom=evidence.WHO[who][lang],
            how_to_get=say(HOW_TO_GET, who, lang), held=key in held,
        )
        for key, who in dict.fromkeys(pairs)
    ]
    if step == "SEND_PAPERS":
        papers += [
            PaperItem(key=f"asked:{name}", what=name, from_whom=WHOEVER_ISSUED[lang], how_to_get=say(HOW_TO_GET, "named_by_insurer", lang), held=f"asked:{name}" in held)
            for name in data.papers_asked_for
        ]
    return papers
