"""High charges, a refused cashless request, and a sub-limit or co-payment (plan item I2, ADR-046).

Only one ground exists here: a deduction larger than the limit the policy sets, when the letter gives no other reason.
A refused cashless request is not a refused claim, so nothing written about refused claims is used for it.
"""

import pytest

from bimanyay import FollowUpInput, analyze_insurance_denial, draft_follow_up
from bimanyay.models import ClaimDenialInput

FOUND, MORE = "GROUNDS_FOUND", "NEEDS_MORE_INFORMATION"
NOW, BEFORE_CIRCULAR = "2026-11-04", "2024-05-28"
CHARGES, CASHLESS, LIMIT = "REASONABLE_CHARGES", "CASHLESS_REFUSED", "SUB_LIMIT_OR_COPAY"


def facts(category, claimed=100000.0, denied=30000.0, letter=NOW, clause=True, **more):
    return ClaimDenialInput(
        policy_number="SYN-1", insurer_name="Synthetic Insurer", policy_age_years=2.0, claimed_amount=claimed,
        denied_or_deducted_amount=denied, denial_category=category, denial_reason_raw="Synthetic reason",
        diagnosis="Hernia", insurer_letter_date=letter, policy_clause_cited=clause, **more,
    )


def run(category, language="en", **more):
    return analyze_insurance_denial(facts(category, **more), language=language)


def copay(percent=10, only=True, **more):
    return run(LIMIT, policy_limit_kind="CO_PAYMENT", policy_limit_value=percent, limit_is_only_reason=only, **more)


def sub_limit(rupees=40000, only=True, **more):
    return run(LIMIT, policy_limit_kind="SUB_LIMIT", policy_limit_value=rupees, limit_is_only_reason=only, **more)


def cited(result):
    return [v.clause_reference for v in result.regulatory_violations]


def asked(result):
    return " ".join(result.information_needed).lower()


def to_insurer(result):
    return " ".join(result.questions_for_insurer).lower()


def letters(result):
    return [result.level_1_gro_appeal, result.level_2_bimabharosa_text, result.level_3_ombudsman_grounds]


# ---- sub-limit or co-payment -----------------------------------------------------------------------------------

def test_a_deduction_larger_than_the_co_payment_leaves_a_part_without_a_policy_term():
    result = copay(10)  # 10% of 1,00,000 is at most 10,000; 30,000 was deducted
    assert result.outcome == FOUND
    assert len(cited(result)) == 1 and "paragraph 17(b)" in cited(result)[0]
    assert "name the policy term" in result.regulatory_violations[0].legal_remedy, "no ground was given, so there is none to withdraw"
    for figure in ("10%", "10,000.00", "30,000.00", "20,000.00"):
        assert figure in result.primary_dispute_grounds and figure in result.level_1_gro_appeal


def test_a_deduction_larger_than_the_sub_limit_leaves_a_part_without_a_policy_term():
    result = sub_limit(80000)  # at most 20,000 lies above the limit; 30,000 was deducted
    assert result.outcome == FOUND and "17(b)" in cited(result)[0]
    for figure in ("80,000.00", "20,000.00", "10,000.00"):
        assert figure in result.primary_dispute_grounds
    assert "earlier claim" in asked(result) and "per day" in asked(result)


def test_a_limit_above_the_whole_claim_explains_none_of_the_deduction():
    result = sub_limit(150000)
    assert result.outcome == FOUND and "30,000.00" in result.primary_dispute_grounds


@pytest.mark.parametrize("result", [copay(30), copay(100), sub_limit(70000), sub_limit(1), copay(29.9995)])
def test_a_deduction_the_limit_can_explain_is_no_ground(result):
    assert result.outcome == MORE and cited(result) == []
    assert "not more than this limit can explain" in asked(result)


@pytest.mark.parametrize("only, words", [(None, "only reason"), (False, "each reason")])
def test_the_gap_is_shown_but_not_claimed_when_the_letter_may_give_another_reason(only, words):
    result = copay(10, only=only)
    assert result.outcome == MORE and cited(result) == []
    assert "20,000.00" in asked(result) and words in asked(result)


def test_the_gap_is_no_ground_without_a_letter_since_the_circular():
    undated, old = copay(10, letter=None), copay(10, letter=BEFORE_CIRCULAR)
    assert undated.outcome == MORE and "20,000.00" in asked(undated) and "date on the insurer's letter" in asked(undated)
    assert old.outcome == MORE and "20,000.00" in asked(old) and "84/5/2024" not in to_insurer(old)


@pytest.mark.parametrize("more", [
    {}, dict(policy_limit_kind="CO_PAYMENT"), dict(policy_limit_value=10), dict(policy_limit_kind="CO_PAYMENT", policy_limit_value=0),
    dict(policy_limit_kind="CO_PAYMENT", policy_limit_value=40000), dict(policy_limit_kind="SUB_LIMIT", policy_limit_value=0),
])
def test_without_a_usable_limit_the_policy_is_asked_for(more):
    result = run(LIMIT, limit_is_only_reason=True, **more)
    assert result.outcome == MORE and cited(result) == []
    assert "customer information sheet" in asked(result)


def test_the_insurer_is_asked_for_the_working():
    assert "working" in to_insurer(run(LIMIT)) and "amount it was applied to" in to_insurer(run(LIMIT))


@pytest.mark.parametrize("bad", [dict(policy_limit_kind="DEDUCTIBLE"), dict(policy_limit_value=-1), dict(policy_limit_value=float("nan"))])
def test_a_limit_that_cannot_be_true_is_refused(bad):
    with pytest.raises(ValueError):
        facts(LIMIT, **bad)


# ---- a refused cashless request --------------------------------------------------------------------------------

@pytest.mark.parametrize("clause", [None, True, False])
@pytest.mark.parametrize("sent", [None, True, False])
def test_a_refused_cashless_request_is_never_treated_as_a_refused_claim(clause, sent):
    result = run(CASHLESS, clause=clause, repayment_claim_sent=sent)
    assert result.outcome == MORE and cited(result) == []
    everything = " ".join([*letters(result), *result.questions_for_insurer])
    for only_for_claims in ("17(a)", "17(b)", "17(c)", "13(1)(b)", "Claims Review Committee"):
        assert only_for_claims not in everything


def test_the_letters_say_that_cashless_treatment_was_refused():
    gro, portal, ombudsman = letters(run(CASHLESS))
    assert "cashless treatment for Hernia" in gro and "refused or deducted" not in gro
    assert "cashless" in portal and "cashless" in ombudsman
    assert "INR 30,000.00" in gro and "INR 100,000.00" in gro


def test_the_person_is_told_that_the_money_can_still_be_claimed():
    before = run(CASHLESS)
    assert "repayment" in asked(before) and "last date" in asked(before) and "ombudsman" in asked(before)
    after = run(CASHLESS, repayment_claim_sent=True)
    assert "answer" in asked(after) and asked(after) != asked(before)


def test_the_one_hour_rule_is_a_question_and_only_for_letters_since_the_circular():
    assert "15(b)" in to_insurer(run(CASHLESS)) and "one hour" in to_insurer(run(CASHLESS))
    assert "15(b)" not in to_insurer(run(CASHLESS, letter=BEFORE_CIRCULAR))


# ---- charges called too high -----------------------------------------------------------------------------------

def test_high_charges_state_no_ground_because_no_definition_in_force_was_read():
    result = run(CHARGES)
    assert result.outcome == MORE and cited(result) == []
    assert "tariff" in asked(result) and "compared" in to_insurer(result)


def test_the_government_rates_are_kept_out_of_the_letter():
    result = run(CHARGES)
    assert "cghs" in asked(result)  # the person is warned
    assert all("cghs" not in text.lower() for text in [*letters(result), *result.questions_for_insurer])


# ---- all three -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("category", [CHARGES, LIMIT])
def test_a_letter_that_names_no_term_is_a_ground_for_a_claim(category):
    result = run(category, clause=False)
    assert result.outcome == FOUND and "17(b)" in cited(result)[0]


def test_an_answer_that_belongs_to_another_type_changes_nothing_here_either():
    answers = dict(policy_limit_kind="CO_PAYMENT", policy_limit_value=1, limit_is_only_reason=True, repayment_claim_sent=True)
    for category in (CHARGES, "ROOM_RENT_CAPPING", "NON_PAYABLE_ITEMS", "OTHER"):
        assert run(category, **answers) == run(category)
    assert run(CASHLESS, **{**answers, "repayment_claim_sent": None}) == run(CASHLESS)


LIMITS = dict(policy_limit_kind="CO_PAYMENT", policy_limit_value=10)
CASES = [
    (CHARGES, {}), (CASHLESS, {}), (CASHLESS, dict(repayment_claim_sent=True)), (LIMIT, {}), (LIMIT, LIMITS),
    (LIMIT, dict(LIMITS, limit_is_only_reason=True)), (LIMIT, dict(LIMITS, limit_is_only_reason=False)),
    (LIMIT, dict(LIMITS, denied=5000.0)), (LIMIT, dict(policy_limit_kind="SUB_LIMIT", policy_limit_value=90000, limit_is_only_reason=True)),
]


@pytest.mark.parametrize("language", ["hi", "mr"])
@pytest.mark.parametrize("category, more", CASES)
def test_the_language_changes_only_the_words(category, more, language):
    english, other = run(category, **more), run(category, language=language, **more)
    assert other.outcome == english.outcome and len(cited(other)) == len(cited(english))
    assert len(other.information_needed) == len(english.information_needed)
    assert not set(other.information_needed) & set(english.information_needed)
    assert not set(other.questions_for_insurer) & set(english.questions_for_insurer)
    assert "{" not in " ".join([*letters(other), *other.information_needed, *letters(english), *english.information_needed])


def test_no_letter_promises_a_result_or_alleges_a_missed_deadline():
    for category, more in CASES:
        text = " ".join(letters(run(category, **more))).lower()
        assert not any(word in text for word in ("guarantee", "will succeed", "interest at", "missed the deadline"))


# ---- the follow-up letter --------------------------------------------------------------------------------------

def follow_up(earlier, now, kind="REJECTED_AGAIN"):
    return draft_follow_up(FollowUpInput(earlier=earlier, now=now, reply_kind=kind))


GAP = dict(policy_limit_kind="CO_PAYMENT", policy_limit_value=10, limit_is_only_reason=True)


def test_a_corrected_limit_counts_as_a_change_and_ends_the_ground():
    result = follow_up(facts(LIMIT, **GAP), facts(LIMIT, **{**GAP, "policy_limit_value": 30}))
    assert result.changes and result.outcome == MORE
    assert len(result.no_longer_relied_on) == 1 and "17(b)" in result.no_longer_relied_on[0]


def test_one_of_two_grounds_on_the_same_paragraph_can_end_alone():
    # First the letter named no term and the sum did not fit. Now it names a term, and the sum still does not fit.
    result = follow_up(facts(LIMIT, clause=False, **GAP), facts(LIMIT, clause=True, **GAP))
    assert result.outcome == FOUND and "20,000.00" in result.grounds_now
    assert len(result.no_longer_relied_on) == 1


def test_a_refused_claim_after_a_refused_cashless_request_is_answered_on_its_own_reason():
    result = follow_up(facts(CASHLESS), facts(LIMIT, **GAP), kind="NEW_REASON")
    assert result.outcome == FOUND and "17(b)" in result.letter
