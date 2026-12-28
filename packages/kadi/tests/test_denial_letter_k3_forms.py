"""Insurer name, letter date and clause in the forms Indian insurers and TPAs use (plan item K3). All lines are invented."""

import pytest

from kadi.denial_letter import quote_appears_in, read_letter

HEAD = "Example Insurance Co. Ltd.\n"


def read(text, field):
    fact = getattr(read_letter(text), field)
    if fact.state.value == "found":
        assert quote_appears_in(fact.quote, text)
    return fact.state.value, fact.value


# ------------------------------------------------------------------------------------------------ letter date


@pytest.mark.parametrize(
    "line",
    [
        "तिथि : १४ नवंबर २०२६",
        "पत्र की तिथि  : 14-11-2026",
        "पत्र दिनांक: 14-11-2026",
        "सूचना की तिथि : 14.11.2026",
        "सूचना की तारीख       : 14.11.2026",
        "सूचनेची तारीख : 14.11.2026",
        "जारी करने की तिथि: 14/11/2026",
        "दि. १४ नोव्हेंबर, २०२६",
        "दि. १४/११/२०२६",
        "दिनांकः 14.11.2026",
        "दिनाँक: 14.11.2026",
        "Sent: 14 November 2026 18:41",
        "Date: Sat, 14 Nov 2026 10:22 +0530",
        "Sent: Saturday, November 14, 2026 9:05 AM",
        "Dt. 14/11/2026",
        "Dtd: 14-11-2026",
        "Letter dated : 14-11-2026",
        "Advice date : 14-Nov-2026",
        "Notice Date: 14.11.2026",
        "Date: 14/11/26",
        "Ref: EX/HC/2026/77   Date: 14/11/2026",
        "Ref: EX/HC/2026/77 Date: 14/11/2026",
        "संदर्भ: EX/77 | दिनांक: 14/11/2026",
        "Claim settlement note                         तिथि : 14/11/2026",
    ],
)
def test_more_ways_to_label_the_letter_date(line):
    assert read(HEAD + line + "\nYour claim is rejected.", "letter_date") == ("found", "2026-11-14")


@pytest.mark.parametrize(
    "sentence",
    [
        "आपके द्वारा दिनांक २० अक्टूबर २०२६ को भेजे गए दावे की जाँच पूरी हो गई है।",
        "दिनांक 20.10.2026 को आपका दावा मिला।",
        "आपण दिनांक 20/10/2026 रोजी दावा सादर केला होता.",
        "The hospital's reply, dated 20/10/2026, did not help.",
        "We received the claim form\ndated 20/10/2026 from the hospital.",
        "कागदपत्रे मिळाल्याची तारीख: 20-10-2026",
        "दस्तावेज़ प्राप्ति तिथि: 20-10-2026",
        "Payment date: 20/10/2026",
        "Paid by      : NEFT, dated 20-10-2026",
        "भुगतान का तरीका   : एनईएफटी, दिनांक 20-10-2026",
        "Policy start date : 20/10/2026",
        "जन्म तिथि: 20/10/1986",
        "Date of birth: 20/10/1986",
        "उपचार कालावधी दि. 20/10/2026 ते 22/10/2026",
    ],
)
@pytest.mark.parametrize("own", ["14 November 2026", "Date: 14/11/2026"])
def test_a_date_inside_a_sentence_or_of_another_event_does_not_compete(own, sentence):
    assert read(f"{HEAD}{own}\n\nDear Sir,\n{sentence}\nYour claim is rejected.", "letter_date") == ("found", "2026-11-14")


@pytest.mark.parametrize("sentence", ["दिनांक 20.10.2026 को आपका दावा मिला।", "Payment date: 20/10/2026", "Your request dated 20/10/2026."])
def test_without_a_date_of_its_own_the_letter_gets_none(sentence):
    assert read(HEAD + "Dear Sir,\n" + sentence, "letter_date") == ("not_found", None)


def test_a_date_alone_under_the_signature_counts_when_there_is_no_other():
    body = "\n".join(f"Line {n} of the letter says something about the claim." for n in "abcdefghijklm")
    assert read(f"{HEAD}{body}\nYours faithfully,\nClaims Manager\nPune, 14 November 2026", "letter_date") == ("found", "2026-11-14")


# ------------------------------------------------------------------------------------------------ insurer name


@pytest.mark.parametrize(
    "opening, name",
    [
        ("EXAMPLE CARE TPA SERVICES PVT LTD\nInsurer : Specimen General Insurance Limited", "Specimen General Insurance Limited"),
        ("MEDISAMPLE ASSURE TPA LTD\nInsurance Company: Specimen General Insurance Co. Ltd.", "Specimen General Insurance Co. Ltd."),
        ("नमूना टीपीए प्राइवेट लिमिटेड\nबीमाकर्ता: नमूना हेल्थ इंश्योरेंस लिमिटेड", "नमूना हेल्थ इंश्योरेंस लिमिटेड"),
        ("नमुना टीपीए सर्व्हिसेस\nविमा कंपनी : नमुना जनरल इन्शुरन्स लि.", "नमुना जनरल इन्शुरन्स लि."),
        ("EXAMPLE TPA PVT. LTD.\n(on behalf of Specimen National Insurance Co. Ltd.)", "Specimen National Insurance Co. Ltd."),
        ("EXAMPLE TPA PVT. LTD.\n(Third Party Administrator for Specimen United Assurance Co. Ltd.)", "Specimen United Assurance Co. Ltd."),
        ("नमुना टीपीए सर्व्हिसेस\n(नमुना जनरल इन्शुरन्स लिमिटेड यांच्या वतीने)", "नमुना जनरल इन्शुरन्स लिमिटेड"),
        ("नमूना टीपीए सेवाएँ\n(नमूना जनरल इंश्योरेंस लिमिटेड की ओर से)", "नमूना जनरल इंश्योरेंस लिमिटेड"),
        ("SPECIMEN HEALTH INSURANCE LTD. / नमूना हेल्थ इंश्योरेंस लिमिटेड", "SPECIMEN HEALTH INSURANCE LTD."),
        ("Specimen Health Insurance Ltd.\nनमूना हेल्थ इंश्योरेंस लि.", "Specimen Health Insurance Ltd."),
        ("SPECIMEN HEALTH INSURANCE LTD.\nस्वास्थ्य बीमा दावा सूचना / Health Insurance Claim Notice", "SPECIMEN HEALTH INSURANCE LTD."),
        ("नमुना विमा कंपनी लि.\nविमाधारक     : श्री. नमुना पाटील", "नमुना विमा कंपनी लि."),
        ("नमूना बीमा कंपनी लि.\nबीमाधारक     : श्री नमूना वर्मा", "नमूना बीमा कंपनी लि."),
        ("Specimen Insurance Co. Ltd., 4th Floor, Sample Road, Pune 411004", "Specimen Insurance Co. Ltd."),
        ("Specimen Insurance Company Limited (IRDAI Regn. No. 999)", "Specimen Insurance Company Limited"),
        ("From: claims@specimen.example\nSubject: Your claim\nDear Asha,\nGreetings from Specimen Health lnsurance!", "Specimen Health lnsurance"),
        ("प्रेषक: claims@namuna.example\nनमूना जनरल इन्श्योरेन्स क० लि० की ओर से नमस्कार।", "नमूना जनरल इन्श्योरेन्स क० लि०"),
    ],
)
def test_the_insurer_in_the_opening_lines(opening, name):
    assert read(opening + "\nYour claim is rejected.", "insurer_name") == ("found", name)


@pytest.mark.parametrize(
    "signature, name",
    [
        ("For Specimen General Insurance Co. Ltd.", "Specimen General Insurance Co. Ltd."),
        ("Yours faithfully,\nClaims Department\nSpecimen General Insurance Co. Ltd.", "Specimen General Insurance Co. Ltd."),
        ("आपला विश्वासू,\nदावा विभाग\nनमुना जनरल इन्शुरन्स कंपनी", "नमुना जनरल इन्शुरन्स कंपनी"),
        ("कृते नमूना जनरल इंश्योरेंस लिमिटेड", "नमूना जनरल इंश्योरेंस लिमिटेड"),
    ],
)
def test_the_insurer_under_the_signature_when_there_is_no_letterhead(signature, name):
    body = "\n".join(["Dear Asha,"] + ["We looked at the papers of the claim."] * 9)
    assert read(f"{body}\n{signature}", "insurer_name") == ("found", name)


@pytest.mark.parametrize(
    "text",
    [
        "EXAMPLE CARE TPA SERVICES PVT LTD\nPolicy No: A-1\nYour claim is rejected.",
        "MEDISAMPLE ASSURE TPA LTD\nPolicy No: A-1",
        "Dear Sir,\nYou may write to the Insurance Ombudsman, Pune.\nOffice of the Insurance Ombudsman",
        "Dear Sir,\nWrite to the Insurance Regulatory and Development Authority of India.",
        "आपला दावा\nविमा लोकपाल कार्यालय, पुणे",
        "Insurer : as per the policy schedule\nDear Sir,",
    ],
)
def test_a_tpa_an_ombudsman_or_the_regulator_is_not_the_insurer(text):
    assert read(text, "insurer_name") == ("not_found", None)


# ------------------------------------------------------------------------------------------------ clause


@pytest.mark.parametrize(
    "line, clause",
    [
        ("Rejected under Cl. 3.2(b) of your policy.", "Cl. 3.2(b)"),
        ("Rejected under Section III(c) of the policy.", "Section III(c)"),
        ("Rejected under Section III, Clause 3.4(b).", "Section III, Clause 3.4(b)"),
        ("Rejected under Section C, Clause 4.2.", "Section C, Clause 4.2"),
        ("Rejected under Annexure I, Clause 6.3.", "Annexure I, Clause 6.3"),
        ("Rejected under Clause C.4.2 of the policy.", "Clause C.4.2"),
        ("Rejected under Clause 4.2.b.ii of the policy.", "Clause 4.2.b.ii"),
        ("Rejected under Clause 4.2 (b)(ii).", "Clause 4.2 (b)(ii)"),
        ("Rejected under Exclusion No. 17.", "Exclusion No. 17"),
        ("Rejected under Excl. 4.3.", "Excl. 4.3"),
        ("अपवर्जन ९(ग) के अनुसार दावा अस्वीकार है।", "अपवर्जन ९(ग)"),
        ("अपवर्जन क्रमांक Excl06 के अनुसार दावा अस्वीकार है।", "अपवर्जन क्रमांक Excl06"),
        ("पॉलिसी की शर्त संख्या ६.२ के अनुसार दावा अस्वीकार है।", "शर्त संख्या ६.२"),
        ("अट क्र. ८.१ नुसार दावा नाकारला आहे.", "अट क्र. ८.१"),
        ("वगळणूक क्र. ९ नुसार दावा नाकारला आहे.", "वगळणूक क्र. ९"),
        ("अपवाद क्र. ११ नुसार दावा नाकारला आहे.", "अपवाद क्र. ११"),
        ("परिच्छेद ४.२ के अनुसार दावा अस्वीकार है।", "परिच्छेद ४.२"),
        ("These items are listed in Annexure II (List of Non-Payable Items).", "Annexure II (List of Non-Payable Items)"),
        ("ये मदें अनुलग्नक-२ में दी गई हैं।", "अनुलग्नक-२"),
    ],
)
def test_more_ways_to_write_a_clause(line, clause):
    assert read(HEAD + line, "clause_cited") == ("found", clause)


@pytest.mark.parametrize(
    "tail",
    [
        "बीमा अधिनियम, 1938 की धारा 45 लागू है।",
        "विमा कायदा 1938 च्या कलम 45 नुसार हक्क अबाधित आहेत.",
        "Under the Insurance Act, 1938, Section 45 also applies.",
        "If you disagree, write to the Grievance Officer under Clause 9.1 of the policy.",
        "The bill copies are in Annexure A.",
        "Section 4 of the claim form was left blank.",
    ],
)
def test_a_law_an_appeal_route_or_an_enclosure_does_not_compete(tail):
    assert read(HEAD + "Rejected under Clause 4.2 of the policy.\n" + tail, "clause_cited") == ("found", "Clause 4.2")


@pytest.mark.parametrize(
    "line",
    [
        "बीमा अधिनियम, 1938 की धारा 45 लागू है।",
        "Please see the enclosed Annexure A for the bill copies.",
        "In that condition 2 doctors saw the patient.",
        "रुग्णाची अट 2 दिवसांत सुधारली.",
        "The claim form (Section B) was not signed.",
        "Admitted in Section 4 of the ward.",
    ],
)
def test_no_policy_clause_means_none(line):
    assert read(HEAD + line, "clause_cited") == ("not_found", None)


def test_two_policy_clauses_stay_a_choice():
    fact = read_letter(HEAD + "Rejected under Clause 4.2 and Exclusion 7.1 of the policy.").clause_cited
    assert fact.state.value == "unclear" and fact.candidates == ["Clause 4.2", "Exclusion 7.1"]


@pytest.mark.parametrize("piece", ["दिनांक ", "Date: ", "Clause ", "(on behalf of ", "अट क्र. ", "Section III, ", "a, ", "For ", " | ", "1.", "I"])
def test_a_long_odd_text_is_read_quickly(piece):
    import time

    start = time.perf_counter()
    read_letter(piece * (40_000 // len(piece)))
    assert time.perf_counter() - start < 3


# ------------------------------------------------------------------------------- a second batch, written after the rules


@pytest.mark.parametrize(
    "line",
    [
        "DATE :- 14/11/2026",
        "Dated: 14th November, 2026",
        "Dated the 14th November 2026",
        "| Date | 14/11/2026 |",
        "Date of Letter      14/11/2026",
        "Issued on: 14 November 2026",
        "Issue Date: 14/11/2026",
        "Place: Pune  Date: 14/11/2026",
        "पुणे, दि. १४/११/२०२६",
        "दिनांक :- १४ नोव्हें. २०२६",
        "दिनांक: 14 नव. 2026",
        "दि. 14 नोव्हेम्बर 2026",
        "पत्र जारी तिथि: 14/11/2026",
        "पत्र दि. : १४/११/२०२६",
        "Saturday, 14 November 2026",
        "14/11/2026",
        "14.11.2026, Pune",
    ],
)
def test_other_common_date_lines(line):
    assert read(HEAD + line + "\nYour claim is rejected.", "letter_date") == ("found", "2026-11-14")


@pytest.mark.parametrize(
    "text, name",
    [
        ("SPECIMEN GENERAL INSURANCE\nCOMPANY LIMITED\nClaims Department", "SPECIMEN GENERAL INSURANCE COMPANY LIMITED"),
        ("EXAMPLE TPA PVT LTD\nDear Asha,\nWe write on behalf of your insurer, Specimen General Insurance Co. Ltd., about your claim.", "Specimen General Insurance Co. Ltd."),
        ("EXAMPLE TPA PVT LTD\nDear Asha,\nYour policy is issued by M/s Specimen General Insurance Company Limited and we look after claims.", "Specimen General Insurance Company Limited"),
        ("EXAMPLE TPA PVT LTD\nDear Asha,\nYou are insured with Specimen Health Insurance Limited.", "Specimen Health Insurance Limited"),
        ("Specimen Health Insurance\nHealth Claims\nDate: 14/11/2026", "Specimen Health Insurance"),
        ("Specimen General Insurance Co. Ltd. Regd. Office: Sample Road, Pune", "Specimen General Insurance Co. Ltd."),
        ("SPECIMEN INSURANCE CO. LTD.\nInsurance made simple", "SPECIMEN INSURANCE CO. LTD."),
        ("नमुना आरोग्य विमा कंपनी मर्यादित\nदावा विभाग", "नमुना आरोग्य विमा कंपनी मर्यादित"),
    ],
)
def test_other_common_places_for_the_insurer(text, name):
    assert read(text + "\nYour claim is rejected.", "insurer_name") == ("found", name)


@pytest.mark.parametrize(
    "line, clause",
    [
        ("Rejected under Clause No: 4.2.", "Clause No: 4.2"),
        ("Rejected under C1ause 4.2.", "C1ause 4.2"),
        ("Rejected under Code – Excl04.", "Code – Excl04"),
        ("Rejected: Investigation and evaluation (Excl04).", "Excl04"),
        ("Rejected under Exclusion Clause No. 4(b).", "Exclusion Clause No. 4(b)"),
        ("Deducted as per Annexure II, item 14.", "Annexure II, item 14"),
        ("परिशिष्ट II मधील अनुक्रमांक १४ नुसार वजावट केली.", "परिशिष्ट II मधील अनुक्रमांक १४"),
        ("पॉलिसी के क्लॉज 4.2 के अनुसार दावा अस्वीकार है।", "क्लॉज 4.2"),
        ("खण्ड 4.2 के अनुसार दावा अस्वीकार है।", "खण्ड 4.2"),
        ("पॉलिसीच्या सेक्शन 4.2 नुसार दावा नाकारला.", "सेक्शन 4.2"),
        ("पैरा 4.2 के अनुसार दावा अस्वीकार है।", "पैरा 4.2"),
        ("Rejected under clause 4.2 of the policy. Clause 4.21 is not used.", None),
    ],
)
def test_other_common_clause_forms(line, clause):
    assert read(HEAD + line, "clause_cited") == (("found", clause) if clause else ("unclear", None))


@pytest.mark.parametrize(
    "line",
    [
        "As per para 8 of the IRDAI Master Circular you may complain.",
        "IRDAI के परिपत्र के पैरा 8 के अनुसार आप शिकायत कर सकते हैं।",
        "You stayed in Section B, 2 days.",
        "The claim form has 4 sections.",
    ],
)
def test_other_numbers_are_not_a_clause(line):
    assert read(HEAD + line, "clause_cited") == ("not_found", None)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Claim No: CL 778/12\nYour claim is rejected.", ("not_found", None)),
        ("Ref: CL 778\nYour claim is rejected.", ("not_found", None)),
        ("Rejected under Section 3A of the policy.", ("found", "Section 3A")),
        ("Rejected under Clause 4.2b of the policy.", ("found", "Clause 4.2b")),
        ("परिशिष्ट II मधील\nअनुक्रमांक १४ नुसार वजावट केली.", ("found", "परिशिष्ट II मधील अनुक्रमांक १४")),
        ("Rejected under Clause 4.2. The hospital wrote on 3 May that para 2 of your letter is right.", ("found", "Clause 4.2")),
        ("Rejected.\nExcluded items are 04 in number.", ("not_found", None)),
    ],
)
def test_a_clause_is_neither_a_claim_number_nor_cut_short(text, expected):
    assert read(HEAD + text, "clause_cited") == expected


@pytest.mark.parametrize(
    "text",
    [
        "Specimen Insurance Co. Ltd.\nWe have paid on behalf of Other Hospital Ltd. already.",
        "Specimen Insurance Co. Ltd.\nThe bill says it is issued by Sample Medical Store.",
        "Specimen Insurance Co. Ltd.\n" + "The claim is not payable.\n" * 12 + "Office of the Insurance Ombudsman, Pune",
    ],
)
def test_other_names_do_not_replace_the_letterhead(text):
    assert read(text, "insurer_name") == ("found", "Specimen Insurance Co. Ltd.")


# ------------------------------------------ faults seen in the ninth held-out set after it was scored; lines invented


@pytest.mark.parametrize(
    "line",
    [
        "दिनांक: शनि, 14 नोव्हें 2026, दुपारी 3:26",
        "दिनांक: शनि, 14 नोव्हेंबर 2026, 11:08",
        "Ref: EX/REP/77/2026                    14th November, 2026",
    ],
)
def test_a_short_weekday_or_a_date_at_the_right_edge(line):
    assert read(HEAD + line + "\nYour claim is rejected.", "letter_date") == ("found", "2026-11-14")


@pytest.mark.parametrize("row", ["From: Specimen Health Insurance Ltd. - Cashless Desk", "प्रेषक: Specimen Health Insurance Ltd. - कॅशलेस कक्ष"])
def test_the_insurer_in_a_sender_row(row):
    assert read(row + "\nTo: Asha\nYour request is refused.", "insurer_name") == ("found", "Specimen Health Insurance Ltd.")


@pytest.mark.parametrize(
    "text, clause",
    [
        ("Rejected under Clause 5.4 (Hazardous or\nadventure sports) of the policy.", "Clause 5.4 (Hazardous or adventure sports)"),
        ("Rejected under Clause 5.4\n(Hazardous sports) of the policy.", "Clause 5.4 (Hazardous sports)"),
        ("दावा नाकारला आहे . ( अट क्र . 6.3 )", "अट क्र . 6.3"),
    ],
)
def test_a_clause_title_over_two_lines_and_a_spaced_dot(text, clause):
    assert read(HEAD + text, "clause_cited") == ("found", clause)
