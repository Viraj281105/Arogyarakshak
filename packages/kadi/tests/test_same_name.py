"""K7 (ADR-086): what two names must have in common before they are joined without asking."""

import json
from pathlib import Path

import pytest

from kadi.resolution.evaluation import evaluate_pairs, joined_names, load_labeled_pairs
from kadi.resolution.resolver import CandidateEntity, EntityMention, resolve_mention
from kadi.resolution.similarity import tokenize

ROOT = Path(__file__).resolve().parents[3]


def decide(mention, *candidates, kind="procedure"):
    """Each candidate is a name, or a list: the name and the spellings already joined to it."""
    forms = [[c] if isinstance(c, str) else c for c in candidates]
    return resolve_mention(
        EntityMention(name=mention, entity_type=kind),
        [CandidateEntity(id=str(n), name=f[0], aliases=f[1:], entity_type=kind) for n, f in enumerate(forms)],
    )


@pytest.mark.parametrize("kind, a, b", [
    # one consonant apart: a typing error or another word, only the person knows
    ("diagnosis", "Dysphagia", "Dysphasia"),
    ("procedure", "Colostomy", "Colotomy"),
    ("procedure", "Ectropion surgery- both lids", "Entropion surgery- both lids"),
    ("medicine", "Medroxyprogesterone", "Hydroxyprogesterone"),
    # one vowel apart, and two real words
    ("diagnosis", "Perineal abscess", "Peroneal abscess"),
    ("diagnosis", "Nephritic syndrome", "Nephrotic syndrome"),
    ("diagnosis", "Aseptic arthritis", "Septic arthritis"),
    # the same consonants, but too far apart for a typing error
    ("diagnosis", "Arteritis", "Arthritis"),
    ("hospital", "Patil Hospital", "Patel Hospital"),
    ("hospital", "Krishna Hospital", "Krishnan Hospital"),
    ("hospital", "पाटील हॉस्पिटल", "Patel Hospital"),
    # a long name that differs in one short word
    ("procedure", "Cataract surgery OD", "Cataract surgery OS"),
    ("procedure", "Operations for Incontinence of Urine - Female -Open", "Operations for Incontinence of Urine - Male -Open"),
    ("procedure", "Sinus of Valsalva aneurysm repair with aortic valve procedure",
     "Sinus of Valsalva aneurysm repair without aortic valve procedure"),
    ("procedure", "Anti HAV IgM", "Anti HEV IgM"),
    # numbers
    ("procedure", "131-Iodine Therapy 15-50mCi", "131-Iodine Therapy <15mCi"),
    ("procedure", "Iodine therapy >100 mCi", "Iodine therapy <100 mCi"),
    ("procedure", "Cisplatin 75 mg/m2 D1 D8 every 21 days", "Cisplatin 75 mg/m2 D1 every 21 days"),
    # kinds of facility
    ("hospital", "Apollo Hospital", "Apollo Clinic"),
    ("hospital", "City Hospital", "City Care Hospital"),
])
def test_a_doubt_is_asked_and_never_joined(kind, a, b):
    for x, y in ((a, b), (b, a)):
        decision = decide(x, y, kind=kind)
        assert decision.action == "ASK", (x, y, decision.confidence, decision.reasons)
        assert decision.reasons


@pytest.mark.parametrize("kind, a, b", [
    ("medicine", "Clopidogral", "Clopidogrel"),
    ("medicine", "Crosin", "Crocin"),
    ("diagnosis", "Pnuemonia", "Pneumonia"),
    ("medicine", "Vitamin D3 60000 IU", "Vitamin D3"),
    ("medicine", "ॲमलोडिपिन", "Amlodipine"),
    ("diagnosis", "Haemorrhoids", "Hemorrhoids"),
    ("diagnosis", "Oesophageal varices", "Esophageal varices"),
    ("procedure", "Caesarean section", "Cesarean section"),
    ("procedure", "Appendicectomy", "Appendectomy"),
    ("hospital", "Deenanath Mangeshkar Hospital", "Dinanath Mangeshkar Hospital"),
    ("hospital", "Lifeline Multi Speciality Hospital", "Lifeline Multispeciality Hospital"),
    ("hospital", "Noble Hospitals Pvt. Ltd.", "Noble Hospital"),
    ("hospital", "Hospital", "Hospital."),
])
def test_another_spelling_of_the_same_name_is_still_joined(kind, a, b):
    decision = decide(a, b, kind=kind)
    assert decision.action == "MERGE", (decision.confidence, decision.reasons)


def test_roman_and_ordinary_numbers_of_a_type_or_grade_are_the_same():
    assert tokenize("Type II diabetes") == ["type", "2", "diabetes"]
    assert tokenize("Hepatitis A, vitamin C, IV fluids") == ["hepatitis", "a", "vitamin", "c", "iv", "fluids"]
    assert decide("Type 2 diabetes mellitus", "Type II diabetes mellitus", kind="diagnosis").action == "MERGE"
    other = decide("Type 1 diabetes mellitus", "Type II diabetes mellitus", kind="diagnosis")
    assert other.action == "NEW" and "quantity_conflict" in other.conflicts


@pytest.mark.parametrize("order", [1, -1])
def test_a_different_strength_does_not_hide_the_right_one(order):
    decision = decide("Dolo 650", *["Dolo 500", "Dolo 650 mg"][::order], kind="medicine")
    assert (decision.action, decision.matched_text) == ("MERGE", "Dolo 650 mg")


@pytest.mark.parametrize("order", [1, -1])
def test_a_look_alike_does_not_hide_the_right_one(order):
    decision = decide("Colostomy", *["Colotomy", "Colostomy"][::order])
    assert (decision.action, decision.matched_text) == ("MERGE", "Colostomy")


@pytest.mark.parametrize("forms", [["Paracetamol", "Paracetamol 650 mg"], ["Paracetamol 650 mg", "Paracetamol"]])
def test_a_name_without_a_strength_does_not_join_two_strengths(forms):
    decision = decide("Paracetamol 500 mg", forms, kind="medicine")
    assert decision.action == "NEW" and "quantity_conflict" in decision.conflicts


@pytest.mark.parametrize("part", ["dev", "heldout", "heldout2"])
def test_no_hard_pair_is_joined_and_no_true_pair_is_lost(part):
    """A floor for later changes. The first scores are in docs/evaluation/entity-resolution.md."""
    meta, pairs = load_labeled_pairs(ROOT / "data" / "evaluation" / f"entity_pairs_hard_{part}_synthetic.jsonl")
    report = evaluate_pairs(pairs, meta, enabled_signals=frozenset({"lexical", "phonetic"}))
    assert report.false_merges == 0, report.false_merge_ids
    assert report.silent_misses == 0, report.silent_miss_ids
    assert report.merge_recall >= 0.89


def test_no_two_medicines_of_the_national_price_list_are_joined():
    rows = json.loads((ROOT / "packages/dawacheck/dawacheck/data/nppa_ceilings.json").read_text(encoding="utf-8"))["rows"]
    names = sorted({r.get("ingredient") or r["name"] for r in rows})
    assert len(names) > 300
    assert joined_names(names, "medicine") == []


def test_the_search_for_joined_names_leaves_none_out():
    names = ["Crocin", "Crosin", "Dolo", "Torsion Testis Operation", "Operation for Torsion of Testis", "Biopsy"]
    everything = [(a, b) for i, a in enumerate(names) for b in names[i + 1:] if decide(a, b).action == "MERGE"]
    assert joined_names(names, "procedure") == everything and len(everything) == 2
