"""Week plan 5.5: the reply to the insurer's answer says what changed and repeats no unsupported claim."""

import re

import pytest
from pydantic import ValidationError

from bimanyay.follow_up import FollowUpInput, draft_follow_up

BASE = dict(
    policy_number="SYN-100", insurer_name="Synthetic Insurer", policy_age_years=6, claimed_amount=100000,
    denied_or_deducted_amount=60000, denial_category="PED_NON_DISCLOSURE", denial_reason_raw="Pre-existing disease not disclosed.",
    diagnosis="synthetic condition", fraud_alleged=False, policy_clause_cited=True, claim_number="CLM-1",
    insurer_letter_date="2026-11-04",
)


def follow(now_over=None, kind="REJECTED_AGAIN", **kw):
    return FollowUpInput(earlier=BASE, now={**BASE, **(now_over or {})}, reply_kind=kind, **kw)


def test_the_first_audit_found_a_ground_so_the_baseline_is_a_real_one():
    r = draft_follow_up(follow())
    assert r.outcome == "GROUNDS_FOUND" and "continuous coverage" in r.grounds_now
    assert r.no_longer_relied_on == []


def test_a_ground_the_new_facts_no_longer_support_is_dropped_and_said_so_not_repeated():
    r = draft_follow_up(follow({"fraud_alleged": True, "denial_reason_raw": "The insurer alleges fraud."}))
    assert r.outcome != "GROUNDS_FOUND"
    assert any("paragraph 13" in x for x in r.no_longer_relied_on)
    letter = r.letter
    assert "GROUNDS FOR REVIEW" not in letter and "PROVISIONS RELIED ON" not in letter
    assert "I am not relying on it now" in letter
    assert "Your letter now alleges fraud." in r.changes


def test_a_ground_that_still_holds_is_kept_and_nothing_is_retired():
    r = draft_follow_up(follow({"denial_reason_raw": "Declined again for non-disclosure."}))
    assert r.outcome == "GROUNDS_FOUND" and r.no_longer_relied_on == []
    assert "GROUNDS FOR REVIEW" in r.letter
    assert any("Declined again" in c for c in r.changes)


def test_changes_are_stated_from_the_facts_only():
    r = draft_follow_up(follow({"denied_or_deducted_amount": 20000, "policy_clause_cited": False}, kind="PART_PAID", reply_date="2026-12-10"))
    assert any("INR 20,000.00 (it was INR 60,000.00)" in c for c in r.changes)
    assert "Your letter no longer points to specific policy terms." in r.changes
    assert "You replied on 2026-12-10 and paid part of the claim." in r.letter


def test_a_naming_of_the_policy_term_where_there_was_none_is_a_change_and_ends_the_unnamed_term_ground():
    earlier = {**BASE, "policy_clause_cited": False, "fraud_alleged": None}
    now = {**BASE, "policy_clause_cited": True, "fraud_alleged": None}
    r = draft_follow_up(FollowUpInput(earlier=earlier, now=now, reply_kind="NEW_REASON"))
    assert "Your letter now points to specific policy terms." in r.changes
    assert any("17(b)" in x for x in r.no_longer_relied_on)


@pytest.mark.parametrize("language, words", [("en", "were not in my earlier letter"), ("hi", "पिछले पत्र में नहीं"), ("mr", "आधीच्या पत्रात नव्हती")])
def test_a_new_answer_that_brings_a_ground_is_never_called_no_change(language, words):
    earlier = {**BASE, "denial_category": "WAITING_PERIOD", "waiting_period_kind": "SPECIFIC_DISEASE", "policy_age_years": 1}
    r = draft_follow_up(FollowUpInput(earlier=earlier, now={**earlier, "treatment_after_accident": True}, reply_kind="REJECTED_AGAIN"), language)
    assert r.outcome == "GROUNDS_FOUND"
    assert len(r.changes) == 1 and words in r.changes[0] and r.changes[0] in r.letter
    same = draft_follow_up(FollowUpInput(earlier=earlier, now=earlier, reply_kind="REJECTED_AGAIN"), language)
    assert same.changes == []


ACCIDENT = {**BASE, "denial_category": "WAITING_PERIOD", "waiting_period_kind": "SPECIFIC_DISEASE", "policy_age_years": 1, "treatment_after_accident": True}
NEW_TYPE = {**BASE, "denial_category": "MISSING_DOCUMENTS", "policy_age_years": 1, "missing_papers_from_hospital": True}


@pytest.mark.parametrize("language, words", [("en", "answers your earlier reason"), ("hi", "पहले कारण का उत्तर"), ("mr", "आधीच्या कारणाला उत्तर")])
def test_a_new_reason_does_not_give_up_a_ground_that_still_answers_the_old_one(language, words):
    r = draft_follow_up(FollowUpInput(earlier=ACCIDENT, now=NEW_TYPE, reply_kind="NEW_REASON"), language)
    assert r.no_longer_relied_on == []
    before, _, after = r.letter.partition(words)
    assert "17(c)" in before and "Excl02" in after and "Excl02" not in before


def test_a_new_reason_with_facts_that_end_the_old_ground_still_drops_it():
    r = draft_follow_up(FollowUpInput(earlier=ACCIDENT, now={**NEW_TYPE, "treatment_after_accident": False}, reply_kind="NEW_REASON"))
    assert any("Excl02" in x for x in r.no_longer_relied_on) and "answers your earlier reason" not in r.letter
    r = draft_follow_up(FollowUpInput(earlier=BASE, now={**NEW_TYPE, "policy_age_years": 6, "fraud_alleged": True}, reply_kind="NEW_REASON"))
    assert any("paragraph 13" in x for x in r.no_longer_relied_on)


def test_an_answer_that_belongs_to_the_old_reason_is_not_reported_when_it_goes():
    earlier = {**BASE, "denial_category": "WAITING_PERIOD", "waiting_period_kind": "INITIAL", "treatment_after_accident": True}
    r = draft_follow_up(FollowUpInput(earlier=earlier, now={**BASE, "denial_category": "ROOM_RENT_CAPPING"}, reply_kind="NEW_REASON"))
    assert not any("were not in my earlier letter" in c for c in r.changes)


def test_with_no_reply_nothing_is_said_to_have_changed_and_no_deadline_is_called_missed():
    r = draft_follow_up(follow(kind="NO_REPLY", first_appeal_date="2026-11-20"))
    assert r.changes == []
    assert "Nothing in the facts I gave has changed." in r.letter
    assert "I have not received a reply to that letter." in r.letter
    assert "My earlier letter: 2026-11-20" in r.letter
    for word in ("breach", "failed to", "overdue", "violat", "interest", "late"):
        assert word not in r.letter.lower().replace("relate", "").replace("latest", ""), word


@pytest.mark.parametrize("language, reminder, reply", [("en", "Reminder", "Reply"), ("hi", "स्मरण", "जवाब"), ("mr", "स्मरणपत्र", "प्रतिसाद")])
def test_a_letter_after_silence_is_a_reminder_and_not_a_reply(language, reminder, reply):
    def subject(kind):
        letter = draft_follow_up(follow(kind=kind), language=language).letter
        return next(line for line in letter.splitlines() if line.startswith(("SUBJECT:", "विषय:")))

    assert reminder in subject("NO_REPLY") and reply not in subject("NO_REPLY")
    assert reply in subject("REJECTED_AGAIN")


def test_the_claim_number_is_a_placeholder_when_never_given():
    e = {k: v for k, v in BASE.items() if k != "claim_number"}
    r = draft_follow_up(FollowUpInput(earlier=e, now=e, reply_kind="NO_REPLY"))
    assert "[CLAIM NUMBER]" in r.letter


@pytest.mark.parametrize("language", ["hi", "mr"])
def test_hindi_and_marathi_letters_have_the_same_parts_and_no_stray_english(language):
    en = draft_follow_up(follow({"fraud_alleged": True}))
    other = draft_follow_up(follow({"fraud_alleged": True}), language=language)
    assert len(other.changes) == len(en.changes) and len(other.no_longer_relied_on) == len(en.no_longer_relied_on)
    assert other.outcome == en.outcome
    allowed = {"i", "a", "c", "irdai", "gro", "clm", "syn", "inr", "g", "s", "r", "e", "b", "ii", "nl", "cir", "misc", "pro", "hlt", "icu", "irda", "synthetic", "insurer", "condition", "pre", "existing", "disease", "not", "disclosed", "paragraph"}
    for line in other.letter.splitlines():
        if re.search(r"[\u0900-\u097F]", line):
            left = [w for w in re.findall(r"[A-Za-z]+", line) if w.lower() not in allowed]
            assert left == [], (language, line, left)


def test_facts_for_a_different_policy_or_insurer_are_refused():
    with pytest.raises(ValidationError):
        FollowUpInput(earlier=BASE, now={**BASE, "policy_number": "OTHER"}, reply_kind="REJECTED_AGAIN")
    with pytest.raises(ValidationError):
        FollowUpInput(earlier=BASE, now={**BASE, "insurer_name": "Another"}, reply_kind="REJECTED_AGAIN")


def test_dates_must_be_real_and_in_the_past():
    for bad in ("2026-02-30", "soon", "2999-01-01"):
        with pytest.raises(ValidationError):
            follow(reply_date=bad)
    assert follow(reply_date="").reply_date is None


def test_a_reason_ending_in_a_full_stop_does_not_read_quote_stop_quote_stop():
    r = draft_follow_up(follow({"denial_reason_raw": "Declined for a waiting period."}))
    line = next(c for c in r.changes if "Declined for a waiting period" in c)
    assert '."."' not in line and '.".' not in line


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_a_reply_to_a_request_for_papers_lists_what_is_enclosed_and_what_is_not_and_asks_for_a_decision(language):
    letter = draft_follow_up(follow(kind="ASKED_FOR_PAPERS", papers_enclosed=["Bill 7"], papers_to_follow=["Indoor papers"]), language=language).letter
    assert letter.index("Bill 7") < letter.index("Indoor papers")
    without = draft_follow_up(follow(kind="ASKED_FOR_PAPERS", papers_enclosed=["Bill 7"]), language=language).letter
    assert "Indoor papers" not in without and len(without) < len(letter)
    # Papers belong to this kind of answer only.
    assert "Bill 7" not in draft_follow_up(follow(kind="REJECTED_AGAIN", papers_enclosed=["Bill 7"]), language=language).letter
