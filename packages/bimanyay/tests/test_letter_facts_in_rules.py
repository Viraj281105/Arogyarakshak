"""The rules use the paid amount, the clause and the reason the person confirmed (ADR-059)."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from bimanyay import analyze_insurance_denial, categorise, letter_facts_wording
from bimanyay.follow_up import FollowUpInput, draft_follow_up
from bimanyay.models import ClaimDenialInput

FOUND, MORE = "GROUNDS_FOUND", "NEEDS_MORE_INFORMATION"
LANGUAGES = ["en", "hi", "mr"]


def facts(category="DELAYED_INTIMATION", **kw):
    base = dict(
        policy_number="SYN-1", insurer_name="Synthetic Insurer", policy_age_years=2.0, claimed_amount=100000.0,
        denied_or_deducted_amount=100000.0, denial_category=category, denial_reason_raw="Synthetic reason", diagnosis="Fever",
        policy_clause_cited=True, insurer_letter_date="2026-11-04")
    return ClaimDenialInput(**{**base, **kw})


def run(category="DELAYED_INTIMATION", language="en", **kw):
    return analyze_insurance_denial(facts(category, **kw), language=language)


def asks(result, words):
    return any(words in item for item in result.information_needed)


SUMS = "do not add up"
TYPE = "Check the type of rejection"
WAITING = "The clause you confirmed is about another waiting period"


# ---- the amount paid

@pytest.mark.parametrize("category", ["DELAYED_INTIMATION", "MISSING_DOCUMENTS"])
def test_a_claim_that_was_partly_paid_was_not_refused_in_full(category):
    assert run(category).outcome == FOUND
    assert run(category, paid_amount=0).outcome == FOUND
    paid = run(category, paid_amount=40000)
    assert paid.outcome == MORE and paid.regulatory_violations == [] and asks(paid, SUMS)


def test_amounts_that_add_up_ask_nothing():
    assert not asks(run(denied_or_deducted_amount=60000, paid_amount=40000), SUMS)
    assert not asks(run(denied_or_deducted_amount=60000, paid_amount=39999.5), SUMS)  # rounding
    assert not asks(run(denied_or_deducted_amount=60000), SUMS)  # not known, so nothing to compare


def test_the_person_sees_the_three_amounts_that_do_not_agree():
    item = next(i for i in run(denied_or_deducted_amount=60000, paid_amount=30000).information_needed if SUMS in i)
    assert "100,000.00" in item and "60,000.00" in item and "30,000.00" in item


def test_a_limit_ground_needs_amounts_that_agree():
    limit = dict(policy_limit_kind="CO_PAYMENT", policy_limit_value=10, limit_is_only_reason=True, denied_or_deducted_amount=30000)
    assert run("SUB_LIMIT_OR_COPAY", **limit, paid_amount=70000).outcome == FOUND
    differs = run("SUB_LIMIT_OR_COPAY", **limit, paid_amount=50000)
    assert differs.outcome == MORE and differs.regulatory_violations == [] and asks(differs, SUMS)


def test_a_refused_cashless_request_has_no_paid_amount_to_compare():
    assert not asks(run("CASHLESS_REFUSED", denied_or_deducted_amount=60000, paid_amount=10000), SUMS)


def test_a_ground_that_does_not_rest_on_the_amounts_stays():
    result = run("PED_NON_DISCLOSURE", policy_age_years=6, fraud_alleged=False, denied_or_deducted_amount=60000, paid_amount=30000)
    assert result.outcome == FOUND and asks(result, SUMS)


@pytest.mark.parametrize("paid", [-1, float("nan"), 100000.01])
def test_a_paid_amount_that_cannot_be_true_is_refused(paid):
    with pytest.raises(ValidationError):
        facts(paid_amount=paid)


# ---- the clause

@pytest.mark.parametrize("cited", [None, False])
def test_a_named_clause_means_the_letter_did_name_its_terms(cited):
    assert run("OTHER", policy_clause_cited=False).outcome == FOUND
    result = run("OTHER", policy_clause_cited=cited, policy_clause_text="Clause 4.2")
    assert result.regulatory_violations == []


@pytest.mark.parametrize("language", LANGUAGES)
def test_the_letter_to_the_insurer_names_the_clause(language):
    with_clause = run(language=language, policy_clause_text="Clause 4.2 (Notice of claim)").level_1_gro_appeal
    assert with_clause.count("Clause 4.2 (Notice of claim)") == 1
    assert "None" not in run(language=language).level_1_gro_appeal


def test_a_blank_clause_is_not_a_clause():
    assert facts(policy_clause_text="  ").policy_clause_text is None
    with pytest.raises(ValidationError):
        facts(policy_clause_text="x" * 301)


@pytest.mark.parametrize("clause", ["Code Excl02", "Exclusion Code-Excl 02", "code excl-02"])
def test_a_standard_code_says_which_waiting_period(clause):
    result = run("WAITING_PERIOD", policy_age_years=4, policy_clause_text=clause)
    assert result.outcome == FOUND
    assert result.regulatory_violations == run("WAITING_PERIOD", policy_age_years=4, waiting_period_kind="SPECIFIC_DISEASE").regulatory_violations


def test_a_clause_without_a_waiting_period_code_answers_nothing():
    for clause in ("Clause 4.2", "Code Excl04", "Code Excl021"):
        assert asks(run("WAITING_PERIOD", policy_age_years=4, policy_clause_text=clause), "waiting period")
        assert run("WAITING_PERIOD", policy_age_years=4, policy_clause_text=clause).outcome == MORE


def test_an_answer_that_contradicts_the_code_gives_no_ground():
    same = dict(policy_age_years=4, treatment_after_accident=True, waiting_period_kind="SPECIFIC_DISEASE")
    assert run("WAITING_PERIOD", **same, policy_clause_text="Code Excl02").outcome == FOUND
    result = run("WAITING_PERIOD", **same, policy_clause_text="Code Excl01")
    assert result.outcome == MORE and result.regulatory_violations == [] and asks(result, WAITING)


def test_a_code_is_read_only_for_a_waiting_period():
    assert not asks(run("EXCLUSION_CLAUSE", policy_clause_text="Code Excl02"), WAITING)


# ---- the reason

def test_a_reason_that_reads_like_another_type_is_pointed_out():
    result = run("EXCLUSION_CLAUSE", denial_reason_raw="Claim rejected as knee arthritis is a pre-existing disease.", policy_age_years=7)
    assert asks(result, TYPE) and asks(result, "Pre-Existing Disease Non-Disclosure") and result.outcome == MORE


def test_a_reason_that_fits_the_type_is_not():
    for reason in ("Rejected: pre-existing disease not disclosed.", "Synthetic reason",
                   "Pre-existing disease; the 24 month waiting period is not over."):
        assert not asks(run("PED_NON_DISCLOSURE", denial_reason_raw=reason), TYPE)


def test_the_reason_neither_gives_nor_takes_a_ground():
    kw = dict(policy_age_years=6, fraud_alleged=False)
    result = run("PED_NON_DISCLOSURE", denial_reason_raw="Room rent above the limit, proportionate deduction.", **kw)
    assert result.outcome == FOUND and asks(result, TYPE)
    other = run("OTHER", denial_reason_raw="Pre-existing disease not disclosed.", **kw)
    assert other.regulatory_violations == [] and asks(other, TYPE)


@pytest.mark.parametrize("language, words", [("hi", "अस्वीकृति का प्रकार"), ("mr", "नाकारण्याचा प्रकार")])
def test_the_new_questions_come_in_the_persons_language(language, words):
    result = run("EXCLUSION_CLAUSE", language=language, denial_reason_raw="Pre-existing disease.", denied_or_deducted_amount=50000, paid_amount=10000)
    assert asks(result, words) and asks(result, "₹10,000.00")


def test_the_types_are_named_as_the_forms_name_them():
    root = Path(__file__).resolve().parents[3]
    names = letter_facts_wording.TYPE_NAMES
    assert set(names) == set(categorise.CATEGORY_FOR_KIND.values())
    forms = (root / "packages/i18n/src/common.ts").read_text(encoding="utf-8")
    english = forms + (root / "apps/web/app/lib/rejectionWords.ts").read_text(encoding="utf-8")
    for by_language in names.values():
        assert f'"{by_language["en"]}"' in english
        for language in ("hi", "mr"):
            assert f'"{by_language[language]}"' in forms + (root / f"apps/web/app/i18n/locales/{language}.ts").read_text(encoding="utf-8")


# ---- a follow-up

def test_a_follow_up_names_the_clause_only_when_it_is_given():
    before = facts(policy_clause_text="Clause 4.2")
    assert "Clause 4.2" in draft_follow_up(FollowUpInput(earlier=before, now=before, reply_kind="REJECTED_AGAIN")).letter
    after = facts(denial_reason_raw="Another reason")
    assert "Clause 4.2" not in draft_follow_up(FollowUpInput(earlier=before, now=after, reply_kind="NEW_REASON")).letter


def test_a_follow_up_does_not_give_up_a_ground_that_came_from_the_first_letters_clause():
    from bimanyay.follow_up import FollowUpInput, draft_follow_up

    first = dict(
        policy_number="P", insurer_name="I", policy_age_years=4, claimed_amount=90000, denied_or_deducted_amount=90000,
        denial_category="WAITING_PERIOD", denial_reason_raw="Waiting period of 24 months", diagnosis="Hernia",
        policy_clause_cited=True, policy_clause_text="Code Excl02", insurer_letter_date="2026-11-04")
    now = {**first, "denial_category": "EXCLUSION_CLAUSE", "denial_reason_raw": "Excluded under the policy", "policy_clause_text": None}
    result = draft_follow_up(FollowUpInput(earlier=first, now=now, reply_kind="NEW_REASON"))
    assert result.no_longer_relied_on == []
    assert "Code Excl02" not in result.letter  # it was the first letter's clause, not the newest one's
