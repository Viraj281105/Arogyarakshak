"""Finding the cited clause in the person's own policy (plan item I5, ADR-066). All documents are invented."""

import time

import pytest

from kadi.policy_document import MAX_CLAUSE_CHARS, PolicyPage, find_clause
from policy_samples import one_page, sample

ASHA, NADI = sample("asha_health"), sample("nadi_care")


def text_of(clause):
    return " ".join(" ".join(p.text.split()) for p in clause.passages)


def found(pages, reference):
    result = find_clause(pages, reference)
    assert result.status == "found", (result.status, result.reason, [c.heading for c in result.clauses])
    return result.clauses[0]


def not_found(pages, reference):
    result = find_clause(pages, reference)
    assert result.status == "not_found" and result.clauses == [], [c.heading for c in result.clauses]
    return result


# ---- one clause

def test_a_clause_with_its_heading_page_and_whole_text():
    clause = found(ASHA, "Exclusion 4.3")
    assert clause.heading == "4.3 Dental treatment"
    assert [p.page for p in clause.passages] == [3]
    assert text_of(clause) == "4.3 Dental treatment Dental treatment is not paid for unless an accident made it necessary."
    assert clause.under == "4. Exclusions" and not clause.end_unsure and not clause.cut_short


def test_a_heading_over_two_lines_and_a_clause_over_two_pages():
    clause = found(ASHA, "Clause 7.1 (Disclosure of Information)")
    assert " ".join(clause.heading.split()) == "7.1 Disclosure of Information"
    assert [p.page for p in clause.passages] == [4, 5]
    assert text_of(clause).endswith("a fact you did not know and could not have known.")
    assert "UIN" not in text_of(clause) and "Page 4" not in text_of(clause) and "INVENTED" not in text_of(clause)
    assert set(clause.matched_by) == {"number", "title"}


def test_a_sub_clause_alone():
    clause = found(ASHA, "Section 3.1(b)")
    assert text_of(clause) == "(b) A cataract operation is limited to 2.5 lakh for both eyes together."
    assert clause.under == "3.1 Limits that apply to each stay"


def test_a_sub_clause_of_a_sub_clause():
    assert text_of(found(NADI, "Section C, Clause 1(b)(ii)")) == "(ii) it starts within one year;"
    assert text_of(found(NADI, "Section C, Clause 1(b)")).endswith("(ii) it starts within one year;")


def test_7_1_is_not_7_10_and_1_is_not_1_1():
    assert found(ASHA, "Clause 7.10").heading == "7.10 Cancellation"
    assert "Cancellation" not in text_of(found(ASHA, "Clause 7.1"))
    assert text_of(found(ASHA, "Clause 1")).startswith("1. Definitions 1.1 Hospital means")


def test_a_number_inside_a_sentence_is_not_a_clause():
    assert "2.5 lakh" in text_of(found(ASHA, "Clause 3.1"))
    assert not_found(ASHA, "Clause 2.5").reason == "only_mentioned"
    only = one_page("Rules\n6.1 Payment\nWe pay subject to clause\n6.4 and the schedule.\n6.2 Refund\nWe refund.\n")
    result = not_found(only, "Clause 6.4")
    assert result.reason == "only_mentioned"
    assert "6.4 and the schedule" in text_of(found(only, "Clause 6.1"))


@pytest.mark.parametrize("before", ["as stated in clause", "read with Sections 6.1,", "see", "under", "in 6.1 or", "खंड"])
def test_a_reference_broken_over_the_line_is_not_a_heading(before):
    pages = one_page(f"6.1 Payment\nWe pay {before}\n6.4 Waiting time of the plan.\n6.2 Refund\nWe refund.\n")
    assert not_found(pages, "Clause 6.4").reason == "only_mentioned"


# ---- exclusion codes

def test_a_code_finds_the_clause_that_carries_it():
    clause = found(ASHA, "Excl01")
    assert clause.heading == "4.1 Pre-existing conditions (Code-Excl01)"
    assert clause.matched_by == ["code"]
    assert found(ASHA, "Code Excl 03").number == "4.2"
    assert not_found(ASHA, "Excl02").reason == "not_there"


def test_a_code_without_a_clause_number():
    pages = one_page(
        "Standard exclusions\nEarly illness: Code-Excl03\na) Illness in the first days is not paid for.\nb) An accident is.\n"
        "Rest and care: Code-Excl05\nA stay only for rest is not paid for.\n")
    assert text_of(found(pages, "Excl03")).endswith("b) An accident is.")


def test_a_code_that_is_only_mentioned():
    pages = one_page("4.1 Early illness\nThis is not the exclusion under Code Excl01.\n4.2 Rest\nNot paid.\n")
    assert not_found(pages, "Excl01").reason == "only_mentioned"


# ---- several places

def test_the_same_number_in_several_sections_gives_every_place():
    result = find_clause(NADI, "Clause 2")
    assert result.status == "several" and len(result.clauses) == 4
    assert [c.under for c in result.clauses] == [
        "SECTION A: DEFINITIONS", "SECTION B: BENEFITS", "SECTION C: EXCLUSIONS", "SECTION D: CONDITIONS"]


def test_the_section_or_the_title_in_the_letter_settles_it():
    assert text_of(found(NADI, "Section C, Clause 2")) == "2. Dental treatment Teeth and gums are not covered."
    assert found(NADI, "Clause 2 (Dental Treatment)").under == "SECTION C: EXCLUSIONS"
    assert found(NADI, "Clause 1(c)").under == "1. Cosmetic treatment"


def test_a_whole_section():
    clause = found(NADI, "Section C")
    assert clause.heading == "SECTION C: EXCLUSIONS"
    assert text_of(clause).endswith("prescribes them during a stay.")


def test_a_list_inside_a_clause_does_not_end_it():
    assert text_of(found(NADI, "Section D, Clause 2")).endswith("3) the test reports")
    assert text_of(found(NADI, "Section D, Clause 3")).startswith("3. Complaints")
    assert found(NADI, "Section D, Clause 2(3)").heading.startswith("3) the test")


# ---- the title says another clause

def test_the_title_under_another_number_is_reported_and_neither_is_picked():
    result = find_clause(ASHA, "Clause 4.3 (Disclosure of Information)")
    assert result.status == "mismatch"
    assert [(c.number, c.matched_by) for c in result.clauses] == [("4.3", ["number"]), ("7.1", ["title"])]


def test_the_title_is_there_but_the_number_is_not():
    result = find_clause(ASHA, "Clause 5.6 (Disclosure of Information)")
    assert result.status == "mismatch"
    assert [(c.number, c.matched_by) for c in result.clauses] == [("7.1", ["title"])]


def test_the_number_is_there_with_another_title():
    result = find_clause(ASHA, "Clause 4.3 (Maternity expenses)")
    assert result.status == "mismatch" and [c.matched_by for c in result.clauses] == [["number"]]


def test_a_title_in_another_script_is_not_called_a_mismatch():
    clause = found(ASHA, "अपवर्जन खंड ४.३ (दंत उपचार)")
    assert clause.number == "4.3" and clause.matched_by == ["number"]
    assert find_clause(ASHA, "अपवर्जन खंड ४.३ (दंत उपचार)").title_not_compared


def test_a_title_alone():
    assert found(ASHA, "Notice of a claim").number == "7.2"


def test_a_code_and_a_number_that_disagree():
    result = find_clause(ASHA, "Clause 4.3 Code Excl01")
    assert result.status == "mismatch" and {c.number for c in result.clauses} == {"4.1", "4.3"}


# ---- not there

def test_what_is_only_in_the_contents_is_not_found():
    result = not_found(ASHA, "Clause 7.11")
    assert result.reason == "only_mentioned" and result.mentioned_on == [1]


def test_what_is_only_mentioned_gives_the_page_to_look_at():
    result = not_found(ASHA, "Clause 9.9")
    assert result.reason == "only_mentioned" and result.mentioned_on == [5]


def test_a_missing_clause_and_a_missing_part():
    assert not_found(ASHA, "Clause 6.4").reason == "not_there"
    missing = not_found(ASHA, "Section 3.1(f)")
    assert missing.reason == "part_not_found" and missing.mentioned_on == [3]
    assert not_found(ASHA, "clause").reason == "reference_not_understood"
    assert not_found([], "Clause 1.1").reason == "not_there"


# ---- Hindi and Marathi

HINDI = one_page("काल्पनिक पॉलिसी\nखंड ४ अपवर्जन\nनीचे लिखे खर्च नहीं दिए जाते।\n(११) विटामिन और टॉनिक\n(१२) दंत उपचार\n"
                 "४.१ प्रतीक्षा अवधि\nपहले तीस दिन।\nशर्त क्रमांक 6.3 जानकारी देना\nसही जानकारी दें।\nशर्त क्रमांक 6.4 सूचना\nसमय पर बताएं।\n")


def test_devanagari_numbers_and_labels():
    assert text_of(found(HINDI, "कलम ४ (१२)")) == "(१२) दंत उपचार"
    assert text_of(found(HINDI, "शर्त क्रमांक 6.3")) == "शर्त क्रमांक 6.3 जानकारी देना सही जानकारी दें।"
    assert text_of(found(HINDI, "Clause 4.1")).startswith("४.१ प्रतीक्षा अवधि")


@pytest.mark.parametrize("reference", ["कलम ४.३", "खंड ४.३", "अपवर्जन ४.३", "वगळणूक क्र. 4.3"])
def test_hindi_and_marathi_references_in_an_english_policy(reference):
    assert found(ASHA, reference).heading == "4.3 Dental treatment"


# ---- layout

def test_two_columns_of_prose_are_not_quoted():
    left = [f"7.{n} Left heading number {n}" if n % 2 else f"words of the left side {n}" for n in range(1, 11)]
    right = [f"9.{n} Right heading number {n}" if n % 2 else f"words of the right side {n}" for n in range(1, 11)]
    pages = [PolicyPage(number=3, text="\n".join(f"{a}  {b}" for a, b in zip(left, right)))]
    result = not_found(pages, "Clause 7.3")
    assert result.reason == "columns_mixed" and result.mentioned_on == [3]


def test_two_columns_read_line_by_line_in_turn_are_not_quoted():
    lines = []
    for n in range(1, 6):
        lines += [f"7.{n} Left heading", f"9.{n} Right heading", f"left words {n}", f"right words {n}"]
    result = not_found([PolicyPage(number=2, text="\n".join(lines))], "Clause 7.2")
    assert result.reason == "columns_mixed"


def test_a_gap_after_the_number_and_a_table_are_not_two_columns():
    rows = "\n".join(f"Item number {n}  {n},000  Not more than {n}" for n in range(1, 9))
    pages = one_page(f"5.1  Table of the limits\n{rows}\n5.2  Payment\nWe pay you.\n")
    assert "Item number 8" in text_of(found(pages, "Clause 5.1"))


def test_a_section_name_repeated_at_the_top_of_each_page():
    pages = [PolicyPage(number=n, text=f"Section {'C' if n < 4 else 'D'} Exclusions\n4.{n} Item {'abcd'[n - 1]} is listed\nNot paid for {n}.\nSample Plan {n}\n")
             for n in range(1, 5)]
    assert text_of(found(pages, "Clause 4.2")) == "4.2 Item b is listed Not paid for 2."


def test_an_ending_that_is_not_sure_is_said():
    pages = one_page("3.2 Papers\nSend these:\n1. the bill\n2. the summary\n3. the report\n4. Claims\nWe pay claims.\n")
    clause = found(pages, "Clause 3.2")
    assert clause.end_unsure and text_of(clause).endswith("3. the report")
    assert not found(one_page("3.2 Papers\nSend it.\n3.3 Bills\nPay it.\n"), "Clause 3.2").end_unsure


def test_a_long_clause_is_cut_at_a_line_and_said():
    body = "\n".join(f"line {n} of a long clause with words" for n in range(1000))
    clause = found(one_page(f"5.1 Long\n{body}\n5.2 Short\nEnd.\n"), "Clause 5.1")
    assert clause.cut_short and sum(len(p.text) for p in clause.passages) <= MAX_CLAUSE_CHARS
    assert clause.passages[-1].text.endswith("with words")


def test_a_very_long_line_is_cut_too():
    clause = found(one_page("5.1 Long " + "word " * 20_000), "Clause 5.1")
    assert clause.cut_short and sum(len(p.text) for p in clause.passages) <= MAX_CLAUSE_CHARS


# ---- speed

@pytest.mark.parametrize("odd", ["7.1 " * 10_000, "7." * 20_000, "(" * 40_000, "Clause " * 6_000, "\n7.1" * 10_000, "1\n" * 20_000,
                                 "Excl" * 10_000, "७.१ " * 10_000, " " * 40_000, "(a)\n" * 10_000, "Section C\n" * 4_000, "Excl01\n" * 5_700,
                                 "7.1 Title and\n" * 2_900, "1.\n2.\n3.\n" * 4_400, "4.1 (Code-Excl01) x\n" * 2_000])
def test_odd_text_is_read_quickly(odd):
    started = time.perf_counter()
    for reference in ("Clause 7.1 (Disclosure of Information)", "Excl01", "Section C, Clause 2(b)", "कलम ४ (१२)"):
        find_clause(one_page(odd), reference)
    assert time.perf_counter() - started < 4


@pytest.mark.parametrize("odd", ["7.1 " * 10_000, "(" * 40_000, "Clause " * 6_000, "7." * 20_000])
def test_an_odd_reference_is_read_quickly(odd):
    started = time.perf_counter()
    find_clause(ASHA, odd)
    assert time.perf_counter() - started < 1


@pytest.mark.parametrize("odd, reference", [
    ("4.2 First weeks\n" + "(b) xx\n" * 60_000, "Clause 4.2(b)"),
    ("4.2 First weeks\n" + "(b) xx\n(c) yy\n" * 30_000, "Clause 4.2(b)(c)"),
    ("Section D Things\n" + "2. Alpha beta\n1. Gamma delta\n" * 25_000, "Clause C.2"),
    ("2. Alpha beta\n1. Gamma delta\n" * 25_000, "Section C, Clause 2"),
])
def test_one_heading_repeated_many_times_is_read_quickly(odd, reference):
    """A pasted policy may hold a million characters, and the whole app is one process."""
    started = time.perf_counter()
    find_clause(one_page(odd), reference)
    assert time.perf_counter() - started < 10
