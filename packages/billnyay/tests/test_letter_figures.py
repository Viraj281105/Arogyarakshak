"""B8: every figure in a letter has a source, and stands on the line it belongs to.

The wordings of the drafts are taken from what the real model (openai/gpt-oss-120b) wrote on 2026-12-26 for invented cases."""

import pytest

from billnyay.agents.auditor import StructuredDenial
from billnyay.agents.barrister import run_barrister_agent, tidy_draft
from billnyay.agents.clinician import run_clinician_agent
from billnyay.agents.judge import run_judge_agent
from billnyay.agents.letter_gate import find_unsupported_claims
from billnyay.agents.regulatory import run_regulatory_agent
from billnyay.bill_checks import BillFinding, FindingLine
from billnyay.bill_query_letter import QueriedLine, letter_points, render_bill_query_letter

UNKNOWN = "Not specified in the supplied documents"
DENIAL = StructuredDenial(
    denial_code=UNKNOWN, policy_clause_text=UNKNOWN, procedure_denied="Laparoscopic Cholecystectomy", confidence_score=0.9,
    insurer_reason_snippet="deductions made as per Clause 3.2 room rent limit and Clause 5.7 non-payable items.",
    raw_evidence_chunks=["Consumables not payable: Rs 12,350 deducted"],
)
LAW = run_regulatory_agent(denial_data=DENIAL.model_dump())
BODY = """**Subject:** Formal Notice of Representation & Appeal for Claim / Bill Audit\u202f\u202f

Dear Sir/Madam,

The insurer\u2019s stated reason is \u201cdeductions made as per Clause\u202f3.2 room rent limit and Clause\u202f5.7 non\u2011payable items.\u201d

**Section I \u2013 Clinical Justification & Medical Necessity**\u202f\u202f
Laparoscopic Cholecystectomy is an accepted treatment for symptomatic gallstone disease.

**Section II \u2013 Statutory & IRDAI Regulatory Grounds**
Wordings must be specific and unambiguous (IRDAI/HLT/REG/CIR/177/09/2019, Chapter\u202fVI, Clause\u202f4).

**Section III \u2013 Formal Demand & Timeline for Reversal**

1. Reassess the claim.
2. Reply in writing within thirty (30) days of this letter.
"""


# --- the end of the letter is written by code ----------------------------------------------------

@pytest.mark.parametrize("ending", [
    "\nRespectfully,\u202f\u202f\n\n[Name of the Insured / Representative]\u202f\u202f\n[Contact Information]",
    "\nYours faithfully,\n\n[Your Name]  \n[Your Address]  \n[Contact Information]",
    "\nSincerely,\n\n**[Policyholder Name]**\nDate: [Date]",
    "",
])
def test_the_signature_block_is_written_by_code(ending):
    letter = tidy_draft(BODY + ending, "en")
    assert letter.endswith("Yours faithfully,\nThe Insured")
    assert "[" not in letter and "**" not in letter and "\u202f" not in letter and "\u2011" not in letter
    card = run_judge_agent(letter, denial_details=DENIAL, regulatory_evidence=LAW)
    assert card.status == "approve", card.issues


@pytest.mark.parametrize("language,ending,closing", [
    ("hi", "\nभवदीय,\n[आपका नाम]", "भवदीय,\nपॉलिसीधारक"),
    ("mr", "\nआपला विश्वासू,\n[तुमचे नाव]", "आपला विश्वासू,\nपॉलिसीधारक"),
])
def test_the_closing_follows_the_language(language, ending, closing):
    assert tidy_draft(BODY + ending, language).endswith(closing)


def test_a_closing_word_inside_the_letter_does_not_cut_it():
    text = BODY.replace("Reassess the claim.", "Sincerely, reassess the claim.\n" + "This is argued in detail. \n" * 15)
    assert "Reply in writing" in tidy_draft(text, "en")


def test_a_blank_in_the_body_still_blocks_the_letter():
    letter = tidy_draft(BODY.replace("Dear Sir/Madam,", "To: [Name of Insurer]\n\nDear Sir/Madam,"), "en")
    assert run_judge_agent(letter, denial_details=DENIAL, regulatory_evidence=LAW).blocking


def test_the_barrister_returns_the_tidied_letter():
    class Client:
        def generate(self, **kwargs):
            return BODY + "\nRespectfully,\n[Your Name]"

    assert run_barrister_agent(Client(), denial_details=DENIAL).endswith("The Insured")


HINDI = """विषय: औपचारिक अपील

माननीय महोदय/महोदया,

बीमा कंपनी का कारण: “deductions made as per Clause 3.2 room rent limit and Clause 5.7 non-payable items.”

सेक्शन I: क्लिनिकल जस्टिफिकेशन एवं मेडिकल नेसेसिटी
Laparoscopic Cholecystectomy इस स्थिति का स्वीकृत उपचार है।

सेक्शन II: वैधानिक एवं IRDAI नियामक आधार
शब्दावली स्पष्ट होनी चाहिए (IRDAI/HLT/REG/CIR/177/09/2019, Chapter VI, Clause 4)।

सेक्शन III: औपचारिक मांग एवं समयसीमा
कृपया लिखित उत्तर 30 (तीस) दिनों के भीतर प्रदान करें।

सादर,

Yours faithfully"""


def test_a_correct_hindi_letter_is_approved():
    card = run_judge_agent(tidy_draft(HINDI, "hi"), denial_details=DENIAL, regulatory_evidence=LAW)
    assert card.status == "approve" and not card.issues, card.issues


# --- medical reasoning carries no figure of its own ----------------------------------------------

def _clinician(*findings):
    import json

    class Client:
        def generate(self, **kwargs):
            return json.dumps({"root": [{"article_title": "Point", "summary_of_finding": f, "pubmed_id": None} for f in findings]})

    return [i.summary_of_finding for i in run_clinician_agent(Client(), DENIAL).root]


def test_a_medical_sentence_with_an_invented_figure_is_dropped():
    assert _clinician("Early surgery shortens the stay. Surgery within 72 hours lowers infection. Pain is lower.") == [
        "Early surgery shortens the stay. Pain is lower."]


@pytest.mark.parametrize("sentence", [
    "Mortality falls by 30%.", "A stay of two to three days is usual.", "Seventy-two hours is the usual window.", "Risk halves in 1.5 days."])
def test_figures_in_words_count_too(sentence):
    assert _clinician("It is accepted care. " + sentence) == ["It is accepted care."]


def test_a_point_left_with_nothing_is_dropped_and_no_point_left_gives_the_neutral_text():
    assert _clinician("Within 72 hours.", "It is accepted care.") == ["It is accepted care."]
    assert "No specific literature" in _clinician("Within 72 hours.")[0]


# --- every number needs a source, whatever stands around it --------------------------------------

@pytest.mark.parametrize("sentence", [
    "The sum of 45,500 remains unpaid.", "The platelet count was 18,000.", "He stayed in bed 12.", "एकूण ७५,००० बाकी आहे."])
def test_a_bare_number_without_a_source_is_found(sentence):
    assert find_unsupported_claims(BODY + sentence, DENIAL, LAW)


def test_the_numbering_of_a_list_is_not_a_figure():
    assert find_unsupported_claims(BODY, DENIAL, LAW) == []


def test_a_number_from_the_document_is_allowed_with_or_without_its_commas():
    assert find_unsupported_claims(BODY + "12350 was deducted for consumables, that is 12,350.00.", DENIAL, LAW) == []


def test_a_period_is_the_same_with_a_hyphen_or_in_the_plural():
    denial = DENIAL.model_copy(update={"policy_clause_text": "Section 6.3 requires intimation within 24 hours."})
    assert find_unsupported_claims("Denial Code DEN-1: the 24-hour rule of Section 6.3.",
                                   denial.model_copy(update={"denial_code": "DEN-1"}), LAW) == []
    assert find_unsupported_claims("The 24-day rule. The 48-hour rule.", denial, LAW)


@pytest.mark.parametrize("sentence", [
    "Clinical evidence is annexed hereto as Annexure A.", "The attached clinical evidence substantiates this.",
    "संबंधित चिकित्सीय प्रमाणपत्र इस अपील के साथ संलग्न हैं।", "वैद्यकीय पुरावे सोबत जोडले आहेत.",
    "Peer-reviewed evidence demonstrates therapeutic benefit.", "Studies on hospital admission timing reveal longer stays.",
    "Current surgical guidelines recommend prompt repair.", "राष्ट्रीय एवं अंतर्राष्ट्रीय उपचार प्रोटोकॉल के अनुसार भर्ती आवश्यक है।",
])
def test_an_attachment_or_an_unnamed_study_is_found(sentence):
    """All but the Marathi one are the real model's own sentences. Two of them reached an approved letter."""
    assert find_unsupported_claims(BODY + sentence, DENIAL, LAW)


@pytest.mark.parametrize("sentence, wrong", [
    ("अपवर्जन एवं प्रतीक्षा अवधि के शब्दावली को स्पष्ट एवं अनिर्दिष्ट नहीं होना चाहिए।", True),
    ("प्रतीक्षा कालावधीच्या शब्दरचना स्पष्ट व अनिर्दिष्ट नसाव्यात.", True),
    ("शर्तें स्पष्ट एवं अस्पष्ट नहीं होनी चाहिए।", True),
    ("अपवर्जन एवं प्रतीक्षा अवधि की शब्दावली स्पष्ट और विशिष्ट होनी चाहिए।", False),
])
def test_the_rule_on_clear_wordings_is_not_turned_into_its_opposite(sentence, wrong):
    """The real model's own sentences; the first two reached an approved letter."""
    assert bool(find_unsupported_claims(BODY + sentence, DENIAL, LAW)) is wrong


@pytest.mark.parametrize("sentence, wrong", [
    ("रिडक्शन के बाद कम से कम एक रात की अस्पताल में भर्ती आवश्यक मानी जाती है।", True),
    ("रुग्णाला दोन दिवस दाखल ठेवणे आवश्यक होते.", True),
    ("कृपया तीस (30) दिनों के भीतर उत्तर दें।", False),
    ("कृपया तीस दिवसांच्या आत उत्तर द्यावे.", False),
    ("यह एक स्वीकृत उपचार है।", False),
])
def test_a_period_in_hindi_or_marathi_words_needs_a_source_too(sentence, wrong):
    """The first sentence is the real model's and reached an approved letter."""
    assert bool(find_unsupported_claims(BODY + sentence, DENIAL, LAW)) is wrong


def test_the_internal_words_for_a_missing_fact_reach_neither_the_model_nor_the_insurer():
    class Client:
        def generate(self, prompt, system="", **kwargs):
            assert UNKNOWN not in prompt and "DENIAL_CODE" not in prompt and "INSURER_REASON" in prompt
            return "x" * 200

    run_barrister_agent(Client(), denial_details=DENIAL)
    card = run_judge_agent(f"{BODY}Denial Code: {UNKNOWN}", denial_details=DENIAL, regulatory_evidence=LAW)
    assert card.blocking and "TONE-1" in [i.id for i in card.issues]


def test_an_annexure_the_insurer_named_may_be_quoted():
    denial = DENIAL.model_copy(update={"insurer_reason_snippet": "Items disallowed under Annexure 1 List 2 of the policy."})
    assert find_unsupported_claims("Items disallowed under Annexure 1 List 2 of the policy.", denial, LAW) == []


# --- the letter to the hospital, line by line ----------------------------------------------------

LINES = [
    QueriedLine("Pharmacy", 1234.5, 1000.0),
    QueriedLine("Room rent private ward 3 days", 12000.0, 4500.0, basis="₹1,500 per day × 3 days", row="RM01, Private ward"),
]
FINDINGS = [
    BillFinding(kind="repeated_line", lines=[FindingLine(item_name="CBC", charged=350)] * 2, lines_total=700),
    BillFinding(kind="total_differs", lines_total=14784.5, stated_total=15000, difference=215.5),
]
EXTRA = {"findings": FINDINGS, "separate": [FindingLine(item_name="Dressing", charged=450)],
         "unexplained": [FindingLine(item_name="Miscellaneous", charged=999.99)]}


def _bill_letter(language="en"):
    return render_bill_query_letter(LINES, "2026 v1", language, **EXTRA), letter_points(LINES, **EXTRA)


@pytest.mark.parametrize("language", ["en", "hi", "mr"])
def test_a_correct_hospital_letter_passes_line_by_line(language):
    letter, points = _bill_letter(language)
    card = run_judge_agent(letter, letter_kind="hospital_bill_query", points=points)
    assert card.status == "approve" and not card.blocking, card.issues


def test_paise_are_not_rounded_away():
    assert "₹1,234.50" in _bill_letter()[0]


@pytest.mark.parametrize("old,new", [
    ("₹1,234.50", "₹1,234"),  # rounded
    ("₹12,000", "₹21,000"),  # not on the bill
    ("₹1,234.50; CGHS reference ₹1,000", "₹12,000; CGHS reference ₹4,500"),  # on the bill, beside another item
    ("₹215.50", "₹216"),
])
def test_a_figure_on_the_wrong_line_or_on_no_line_blocks_the_letter(old, new):
    letter, points = _bill_letter()
    assert old in letter
    card = run_judge_agent(letter.replace(old, new), letter_kind="hospital_bill_query", points=points)
    assert card.blocking and card.status == "needs_revision"
    assert any(i.id == "BQ-FIGURE" for i in card.issues)


def test_a_point_missing_from_the_letter_is_reported():
    letter, points = _bill_letter()
    short = "\n".join(line for line in letter.splitlines() if "Dressing" not in line)
    assert run_judge_agent(short, letter_kind="hospital_bill_query", points=points).blocking
