"""
BimaNyay message catalogue and localised letters.

The Hindi and Marathi strings in ``bimanyay.catalogue`` are UNREVIEWED engineering-team
text (NEEDS NATIVE-SPEAKER QA). These tests check structure and the absence of English
sentences, never that the wording is correct.
"""

import re
import string

import pytest

from bimanyay import ClaimDenialInput, analyze_insurance_denial, audit_claim_denial, catalogue

BASE = dict(insurer_letter_date="2026-11-04", policy_number="SYN-0001", insurer_name="Synthetic Insurer Ltd", claimed_amount=100000.0,
            denied_or_deducted_amount=60000.0, diagnosis="Hypertensive crisis",
            denial_reason_raw="Hypertension not disclosed at proposal stage")
CASES = {
    "moratorium": dict(policy_age_years=6.0, denial_category="PED_NON_DISCLOSURE", fraud_alleged=False),
    "fraud_unknown": dict(policy_age_years=6.0, denial_category="PED_NON_DISCLOSURE"),
    "under_60_months": dict(policy_age_years=4.99, denial_category="PRE_EXISTING"),
    "investigation": dict(policy_age_years=3.0, denial_category="INVESTIGATION_ONLY"),
    "room_rent": dict(policy_age_years=2.0, denial_category="ROOM_RENT_CAPPING", policy_clause_cited=False),
    "delay": dict(policy_age_years=1.0, denial_category="DELAYED_INTIMATION"),
    "nothing_found": dict(policy_age_years=4.0, denial_category="OTHER", policy_clause_cited=True),
    "older_letter": dict(policy_age_years=6.0, denial_category="PED_NON_DISCLOSURE", fraud_alleged=False, policy_clause_cited=False, insurer_letter_date="2023-06-01"),
    "no_letter_date": dict(policy_age_years=6.0, denial_category="PED_NON_DISCLOSURE", fraud_alleged=False, policy_clause_cited=False, insurer_letter_date=None),
    "no_coverage_figure": dict(policy_age_years=0.0, denial_category="ped_non_disclosure"),
}
# User-supplied fields are Devanagari so that any Latin word left in a hi/mr letter is
# system-generated text (same trick as scripts/terminology_audit.py).
DEVANAGARI_USER = dict(insurer_name="सिंथेटिक बीमा लिमिटेड", diagnosis="उच्च रक्तचाप संकट",
                       denial_reason_raw="प्रस्ताव के समय जानकारी छिपाई गई", policy_number="SYN-0001")
# Latin tokens that may legitimately remain: acronyms and the tokens of cited circular numbers.
ALLOWED_LATIN = {"irdai", "gro", "icu", "inr", "irda", "pp", "gr", "ii", "hlt", "cir", "pro", "nl", "misc", "reg", "vi", "iii", "excl01", "excl02", "excl03", "cghs",
                 "customer", "information", "sheet"}  # chapter numbers, exclusion codes, and the title a policy paper carries
LATIN = re.compile(r"[A-Za-z][A-Za-z0-9'\-]*")
TABLES = (catalogue._GROUNDS, catalogue._INFORMATION, catalogue._QUESTIONS)


def latin_words(text: str):
    text = text.replace("SYN-0001", "")  # the user-supplied policy number
    return [w for w in LATIN.findall(text) if w.lower() not in ALLOWED_LATIN and len(w) >= 2]


def _entries():
    for table in TABLES:
        for key, by_language in table.items():
            yield key, by_language
    for key, by_language in catalogue._VIOLATIONS.items():
        for field in by_language["en"]:
            yield f"{key}.{field}", {lang: by_language[lang][field] for lang in catalogue.LANGUAGES}


def test_every_entry_exists_in_every_language_and_hi_mr_are_translations():
    for key, texts in _entries():
        assert set(texts) == set(catalogue.LANGUAGES), key
        for lang in ("hi", "mr"):
            assert texts[lang] != texts["en"] and re.search("[ऀ-ॿ]", texts[lang]), (key, lang)
            assert latin_words(re.sub(r"\{\w+\}", "", texts[lang])) == [], (key, lang, latin_words(texts[lang]))
        assert texts["hi"] != texts["mr"], key


def test_placeholders_match_across_languages():
    names = lambda s: sorted(f for _, f, _, _ in string.Formatter().parse(s) if f)  # noqa: E731
    for key, texts in _entries():
        assert names(texts["hi"]) == names(texts["en"]) == names(texts["mr"]), key


@pytest.mark.parametrize("lang", ["hi", "mr"])
@pytest.mark.parametrize("name", sorted(CASES))
def test_hi_mr_letters_contain_no_english_sentences(name, lang):
    data = ClaimDenialInput(**{**BASE, **CASES[name]}).model_copy(update=DEVANAGARI_USER)
    result = analyze_insurance_denial(data, language=lang)
    for doc in (result.level_1_gro_appeal, result.level_2_bimabharosa_text, result.level_3_ombudsman_grounds):
        assert latin_words(doc) == [], (name, lang, latin_words(doc))
        assert len(result.level_2_bimabharosa_text) <= 2000


@pytest.mark.parametrize("lang", ["hi", "mr", "fr"])
def test_the_language_never_changes_the_outcome(lang):
    for name, case in CASES.items():
        data = ClaimDenialInput(**{**BASE, **case})
        en, other = audit_claim_denial(data), audit_claim_denial(data, language=lang)
        assert other.outcome == en.outcome, name
        assert (len(other.violations), len(other.information_needed), len(other.questions_for_insurer)) == (
            len(en.violations), len(en.information_needed), len(en.questions_for_insurer)), name


def test_unknown_language_falls_back_to_english():
    data = ClaimDenialInput(**BASE, **CASES["moratorium"])
    assert analyze_insurance_denial(data, language="fr").model_dump() == analyze_insurance_denial(data).model_dump()


def test_parameters_are_interpolated():
    data = ClaimDenialInput(**BASE, **CASES["moratorium"])
    for lang in catalogue.LANGUAGES:
        assert "6.0" in audit_claim_denial(data, language=lang).grounds


def test_no_clinician_opinion_words_in_localised_grounds_or_violation_fields():
    # The grounding harness treats "डॉ..." as a clinician claim that can never be grounded.
    for key, texts in _entries():
        if key in catalogue.INFORMATION_KEYS:
            continue
        assert "डॉ" not in texts["hi"] + texts["mr"], key


def test_normalise_language_handles_none_case_and_unknown():
    assert catalogue.normalise_language(None) == "en"
    assert catalogue.normalise_language("") == "en"
    assert catalogue.normalise_language("HI") == "hi"
    assert catalogue.normalise_language("Mr") == "mr"
    assert catalogue.normalise_language("fr") == "en"
