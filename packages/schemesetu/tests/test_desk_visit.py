"""What to carry, what to ask, and what to do when refused (plan item S7, ADR-068, ADR-073)."""

from itertools import product

from schemesetu.household import HouseholdAnswers, check_household
from schemesetu.source_gaps import SOURCE_GAPS
from schemesetu.thresholds import MJPJAY, PMJAY


def visit(**answers):
    return check_household(HouseholdAnswers(**answers))


def carry(**answers):
    return [i.key for i in visit(**answers).carry]


def every_visit():
    for state, *facts in product(("Maharashtra", "Goa", "West Bengal", None), *[(True, False, None)] * 6):
        yield visit(
            location_state=state, has_maharashtra_ration_card=facts[0], has_member_aged_70_or_above=facts[1],
            is_asha_or_anganwadi_family=facts[2], on_pmjay_list=facts[3], in_maharashtra_special_group=facts[4],
            has_antyodaya_ration_card=facts[5],
        )


def test_the_ration_card_is_listed_only_for_someone_who_has_one():
    assert "RATION_CARD" in carry(location_state="Maharashtra", has_maharashtra_ration_card=True)
    assert "RATION_CARD" not in carry(location_state="Maharashtra", has_maharashtra_ration_card=False)
    assert "RATION_CARD" not in carry(location_state="Maharashtra")


def test_the_card_for_people_of_70_is_listed_with_its_source():
    item = next(i for i in visit(has_member_aged_70_or_above=True).carry if i.key == "PMJAY_CARD_AGED_70")
    assert "2053883" in item.source.url
    assert "PMJAY_CARD_AGED_70" not in carry(has_member_aged_70_or_above=False)


def test_a_listed_family_brings_what_shows_it():
    assert "LIST_RESULT" in carry(on_pmjay_list=True)
    assert "LIST_RESULT" not in carry(on_pmjay_list=False)


def test_without_a_ration_card_the_certificate_the_order_names_is_listed():
    papers = carry(location_state="Maharashtra", has_maharashtra_ration_card=False)
    assert papers == ["DOMICILE_CERTIFICATE", "PHOTO_ID", "GOVERNMENT_EMPLOYEE_DECLARATION"]
    assert "DOMICILE_CERTIFICATE" not in carry(location_state="Maharashtra", has_maharashtra_ration_card=True)


def test_someone_in_a_special_group_brings_the_card_of_the_institution():
    assert carry(location_state="Goa", has_maharashtra_ration_card=False, in_maharashtra_special_group=True) == ["INSTITUTION_CARD", "PHOTO_ID"]
    # The card of the institution covers that person; the rest of the family still needs the certificate.
    assert "DOMICILE_CERTIFICATE" in carry(location_state="Maharashtra", has_maharashtra_ration_card=False, in_maharashtra_special_group=True)


def test_aadhaar_is_asked_for_only_from_the_member_of_70():
    item = next(i for i in visit(has_member_aged_70_or_above=True).carry if i.key == "AADHAAR_AGED_70")
    assert item.source.publisher.startswith("National Health Authority")
    assert not any(key.startswith("AADHAAR") for key in carry(location_state="Maharashtra", has_maharashtra_ration_card=True))


def test_every_paper_from_the_order_names_its_page():
    for v in every_visit():
        for item in v.carry:
            assert "gr.maharashtra.gov.in" not in item.source.url or item.source.pages, item


def test_everything_to_carry_and_every_place_has_a_source_in_the_criteria():
    known = {c.url for c in PMJAY.citations + MJPJAY.citations} | {"https://beneficiary.nha.gov.in"}
    for v in every_visit():
        for item in v.carry:
            assert item.source.url in known
        for place in v.if_refused.where_to_go:
            assert place.link is None or place.link.url in known


def test_the_desk_is_always_asked_what_else_it_needs_unless_no_scheme_is_left():
    for v in every_visit():
        left = any(s.outcome != "DOES_NOT_QUALIFY" for s in v.schemes)
        assert ("OTHER_PAPERS" in v.ask_at_desk) == left


def test_questions_follow_the_answers():
    asha = visit(location_state="Bihar", has_maharashtra_ration_card=False, is_asha_or_anganwadi_family=True, on_pmjay_list=False)
    assert {"HEALTH_WORKER_PROOF", "WHY_NOT_LISTED"} <= set(asha.ask_at_desk)
    assert "WITHOUT_RATION_CARD" in visit(location_state="Maharashtra", has_maharashtra_ration_card=False).ask_at_desk
    assert "CARD_FROM_MAHARASHTRA" in visit(location_state="Goa", has_maharashtra_ration_card=True).ask_at_desk
    assert "CARD_AGED_70" in visit(has_member_aged_70_or_above=True).ask_at_desk
    assert "ARE_WE_LISTED" in visit().ask_at_desk
    assert "ARE_WE_LISTED" not in visit(on_pmjay_list=True).ask_at_desk


def test_a_family_with_no_route_left_is_told_to_have_a_list_mistake_looked_at():
    v = visit(location_state="Goa", has_maharashtra_ration_card=False, has_member_aged_70_or_above=False,
              in_maharashtra_special_group=False, is_asha_or_anganwadi_family=False, on_pmjay_list=False)
    assert v.carry == []
    assert v.ask_at_desk == ["CHECK_LIST_AGAIN"]


def test_the_arogyamitra_is_named_only_where_the_maharashtra_scheme_can_apply():
    def places(**a):
        return [p.key for p in visit(**a).if_refused.where_to_go]
    assert "AROGYAMITRA" in places(location_state="Maharashtra")
    elsewhere = places(location_state="Goa", has_maharashtra_ration_card=False, in_maharashtra_special_group=False)
    assert not {"AROGYAMITRA", "DISTRICT_COMMITTEE", "STATE_COMMITTEE"} & set(elsewhere)
    assert {"DISTRICT_COMMITTEE", "STATE_COMMITTEE"} <= set(places(location_state="Maharashtra"))
    assert "OFFICIAL_LIST" in places(location_state="Goa")


def test_when_refused_the_rule_to_show_is_the_one_that_covers_the_person():
    v = visit(has_member_aged_70_or_above=True, location_state="Goa", has_maharashtra_ration_card=False)
    assert [r.scheme for r in v.if_refused.rules_to_show] == ["PMJAY_AGED_70"]
    assert "2053883" in v.if_refused.rules_to_show[0].source.url
    mjpjay = visit(location_state="Maharashtra", has_maharashtra_ration_card=True).if_refused.rules_to_show[0].source
    assert mjpjay.url.startswith("https://gr.maharashtra.gov.in/") and mjpjay.pages == "1-3"
    assert visit().if_refused.rules_to_show == []
    assert v.if_refused.ask_in_writing == ["REASON", "RULE_OR_LIST_USED", "WHAT_IS_MISSING", "WHERE_TO_COMPLAIN", "DATE"]


def test_what_has_no_official_source_stays_out_of_the_result():
    """The gaps are for the maintainer. Each names the document that would settle it."""
    assert all(g.missing and g.settled_by for g in SOURCE_GAPS)
    for v in every_visit():
        text = v.model_dump_json().lower()
        for word in ("155388", "18002332200", "within 30 days", "october 2026"):  # numbers and limits no saved source gives
            assert word not in text
