"""Week plan Thursday 4.2, 4.3 and 4.5.

No new ground is added: the rule for the day is that a ground needs a quoted, dated official source, and none has been
read for medical necessity or for exclusion wording. These categories therefore ask for the facts that would settle the
question, route a necessity dispute to a named clinician, and list the evidence worth gathering.
"""

import pytest

from bimanyay import analyze_insurance_denial
from bimanyay.categorise import CATEGORY_FOR_KIND, UNSUPPORTED_KINDS, suggest_category
from bimanyay.evidence import CATEGORIES, WHO, checklist_for
from bimanyay.models import ClaimDenialInput

FOUND, MORE, NONE = "GROUNDS_FOUND", "NEEDS_MORE_INFORMATION", "NO_GROUNDS_FOUND"


def run(category, language="en", **facts):
    return analyze_insurance_denial(ClaimDenialInput(
        policy_number="SYN-1", insurer_name="Synthetic Insurer", policy_age_years=3.0, claimed_amount=100000.0,
        denied_or_deducted_amount=60000.0, denial_category=category, denial_reason_raw="Synthetic reason",
        diagnosis="Fever", insurer_letter_date="2026-11-04", **facts), language=language)


# ---- 4.2 NOT_MEDICALLY_NECESSARY -------------------------------------------------------------------------------

def test_a_necessity_dispute_asks_for_the_clinical_basis_and_claims_no_ground():
    r = run("NOT_MEDICALLY_NECESSARY", policy_clause_cited=True)
    assert r.outcome == MORE and r.regulatory_violations == []
    assert any("clinical" in i.lower() for i in r.information_needed)
    assert any("criteria" in q.lower() and "records" in q.lower() for q in r.questions_for_insurer)


def test_a_necessity_dispute_is_routed_to_a_named_clinician_and_writes_no_opinion():
    r = run("NOT_MEDICALLY_NECESSARY", policy_clause_cited=True)
    assert r.clinical_review.requires_clinical_interpretation is True
    assert any("medical necessity" in x.lower() for x in r.clinical_review.reasons)
    for text in (r.primary_dispute_grounds, r.level_1_gro_appeal, r.level_3_ombudsman_grounds):
        assert "was medically necessary" not in text.lower() and "was necessary" not in text.lower()


def test_a_letter_that_names_no_term_is_still_the_one_ground_there_is():
    r = run("NOT_MEDICALLY_NECESSARY", policy_clause_cited=False)
    assert r.outcome == FOUND
    assert [v.clause_reference for v in r.regulatory_violations] == ["Chapter I, paragraph 17(b) (Settlement of Claims)"]


def test_the_category_can_now_be_suggested_from_the_reason():
    assert CATEGORY_FOR_KIND["not_medically_necessary"] == "NOT_MEDICALLY_NECESSARY"
    assert "not_medically_necessary" not in UNSUPPORTED_KINDS
    got = suggest_category("The stay was not medically necessary.")
    assert got.state == "suggested" and got.category == "NOT_MEDICALLY_NECESSARY"


# ---- 4.3 EXCLUSION_CLAUSE ---------------------------------------------------------------------------------------

def test_an_exclusion_with_a_cited_clause_asks_for_its_number_wording_and_how_it_applies():
    r = run("EXCLUSION_CLAUSE", policy_clause_cited=True)
    assert r.outcome == MORE and r.regulatory_violations == []
    asked = " ".join(r.information_needed).lower()
    assert "clause number" in asked and "wording" in asked and "applies" in asked


def test_an_exclusion_with_no_clause_named_is_a_ground():
    r = run("EXCLUSION_CLAUSE", policy_clause_cited=False)
    assert r.outcome == FOUND
    assert [v.clause_reference for v in r.regulatory_violations] == ["Chapter I, paragraph 17(b) (Settlement of Claims)"]


def test_an_exclusion_with_unknown_wording_asks_for_the_clause():
    r = run("EXCLUSION_CLAUSE")
    assert r.outcome == MORE and any("clause number" in i.lower() for i in r.information_needed)


def test_the_rules_never_say_no_ground_for_an_exclusion_because_they_cannot_read_the_wording():
    for cited in (True, False, None):
        assert run("EXCLUSION_CLAUSE", policy_clause_cited=cited).outcome != NONE


def test_a_category_no_rule_speaks_to_still_reports_no_ground_without_calling_the_decision_right():
    r = run("OTHER", policy_clause_cited=True)
    assert r.outcome == NONE and "does not mean" in r.primary_dispute_grounds


# ---- 4.5 evidence checklist ------------------------------------------------------------------------------------

SUPPORTED = ["PED_NON_DISCLOSURE", "INVESTIGATION_ONLY", "ROOM_RENT_CAPPING", "DELAYED_INTIMATION",
             "EXCLUSION_CLAUSE", "NOT_MEDICALLY_NECESSARY", "WAITING_PERIOD", "MISSING_DOCUMENTS", "NON_PAYABLE_ITEMS",
             "REASONABLE_CHARGES", "CASHLESS_REFUSED", "SUB_LIMIT_OR_COPAY"]


@pytest.mark.parametrize("category", SUPPORTED)
@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_every_supported_type_has_a_checklist_in_each_language(category, language):
    items = checklist_for(category, language)
    assert len(items) >= 4
    for it in items:
        assert it.what.strip() and it.from_whom.strip()
    assert len({it.what for it in items}) == len(items)
    assert run(category, language=language).evidence_checklist == items


def test_each_item_names_who_can_supply_it_from_a_fixed_list():
    assert set(WHO) == {"hospital", "insurer", "treating_doctor", "you"}
    for category in SUPPORTED:
        for it in checklist_for(category, "en"):
            assert it.from_whom in {WHO[k]["en"] for k in WHO}


def test_a_clinical_type_asks_for_a_note_from_the_treating_doctor_without_writing_it():
    for category in ("PED_NON_DISCLOSURE", "INVESTIGATION_ONLY", "NOT_MEDICALLY_NECESSARY"):
        assert any(it.from_whom == WHO["treating_doctor"]["en"] for it in checklist_for(category, "en"))


def test_the_checklist_claims_no_legal_requirement():
    for category in SUPPORTED:
        for it in checklist_for(category, "en"):
            assert not any(w in it.what.lower() for w in ("required by", "must provide", "law requires", "mandatory"))


def test_an_unknown_type_still_gets_the_common_documents_and_the_set_is_whole():
    items = checklist_for("OTHER", "en")
    assert 2 <= len(items) <= len(checklist_for("EXCLUSION_CLAUSE", "en"))
    assert set(CATEGORIES) == set(SUPPORTED)
