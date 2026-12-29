"""
BimaNyay Appeal & Grievance Package Drafter.

Drafts for the three escalation steps: the insurer's grievance officer (GRO), IRDAI's Bima Bharosa
portal and the Insurance Ombudsman. A draft states a ground only when the audit found one. Otherwise
it asks for a review and for the information the insurer owes, and alleges nothing. No draft claims a
deadline was missed or asks for interest: neither is established from what the user entered. A refused cashless
request has its own words, because it is not a refused claim (ADR-046).
"""

from bimanyay import catalogue
from bimanyay.clause_auditor import Finding, category_key
from bimanyay.models import ClaimDenialInput

_TEXT = {
    "en": {
        "claim_ref": "Claim No: {claim}",
        "letter_date": "Date of the insurer's letter: {date}",
        "claim_placeholder": "[CLAIM NUMBER]",
        "portal_claim": "Claim No: {claim}.",
        "portal_date": "The insurer's letter is dated {date}.",
        "to": "TO:\nThe Grievance Redressal Officer (GRO)",
        "subject": "SUBJECT: Request for review of the decision on a claim under Policy No. {policy}",
        "hello": "Dear Sir / Madam,",
        "opening": "I ask you to review the decision on my health insurance claim for the treatment of {diagnosis}: INR {denied} out of claimed expenses of INR {claimed} was refused or deducted.",
        "reason": "REASON GIVEN BY THE INSURER:",
        "grounds": "GROUNDS FOR REVIEW:",
        "rules": "PROVISIONS RELIED ON:",
        "no_grounds": "I would like to understand the basis of this decision before taking it further.",
        "ask": "PLEASE PROVIDE:",
        "request": "I request you to reassess the claim and pay the admissible part of INR {denied}.",
        "closing": "Please reply in writing and include the contact details of the Insurance Ombudsman for my area ({circular}, Chapter I, paragraph 19). If I am not satisfied with the reply, I may take this to the IRDAI Bima Bharosa portal and the Insurance Ombudsman.",
        "sign": "Yours faithfully,\n[POLICYHOLDER NAME]\nPolicy No: {policy}",
        "portal": "Request for review of a health insurance claim decision by {insurer}. Policy No: {policy}. Amount refused or deducted: INR {denied}. Reason given by the insurer: '{reason_text}'.",
        "portal_grounds": "Grounds: {grounds}",
        "portal_ask": f"Please ask the insurer to give its decision with reference to the specific policy terms ({catalogue.CIRCULAR}, paragraph 17(b)).",
        "statement": "STATEMENT OF FACTS FOR COMPLAINT TO INSURANCE OMBUDSMAN\n(Under Rule 13(1)(b) of Insurance Ombudsman Rules, 2017)",
        "fields": "1. Complainant Name & Details: [POLICYHOLDER NAME]\n2. Insurer Name: {insurer}\n3. Policy Number: {policy}\n4. Continuous coverage: {years} years\n5. Total Claim Amount: INR {claimed}\n6. Disallowed / Repudiated Amount: INR {denied}\n7. Nature of Disease / Treatment: {diagnosis}\n8. Grounds for Relief:",
        "own_grounds": "[Write why you disagree with the decision]",
        "relief": "9. Relief Sought:\nA direction to {insurer} to review the decision and pay the admissible amount.",
    },
    "hi": {
        "claim_ref": "दावा संख्या: {claim}",
        "letter_date": "बीमाकर्ता के पत्र की तारीख़: {date}",
        "claim_placeholder": "[दावा संख्या]",
        "portal_claim": "दावा संख्या: {claim}।",
        "portal_date": "बीमाकर्ता का पत्र {date} का है।",
        "to": "प्रति:\nशिकायत निवारण अधिकारी (GRO)",
        "subject": "विषय: पॉलिसी संख्या {policy} के अंतर्गत दावे के निर्णय की समीक्षा का अनुरोध",
        "hello": "महोदय / महोदया,",
        "opening": "{diagnosis} के उपचार के मेरे स्वास्थ्य बीमा दावे के निर्णय की समीक्षा का अनुरोध है: दावा किए गए ₹{claimed} में से ₹{denied} अस्वीकार किए गए या काटे गए।",
        "reason": "बीमाकर्ता द्वारा दिया गया कारण:",
        "grounds": "समीक्षा के आधार:",
        "rules": "जिन प्रावधानों पर निर्भरता है:",
        "no_grounds": "आगे बढ़ने से पहले मैं इस निर्णय का आधार समझना चाहता/चाहती हूँ।",
        "ask": "कृपया उपलब्ध कराएँ:",
        "request": "कृपया दावे का पुनर्मूल्यांकन कर ₹{denied} का देय भाग चुकाएँ।",
        "closing": "कृपया लिखित उत्तर दें और मेरे क्षेत्र के बीमा लोकपाल का संपर्क विवरण भी दें ({circular}, अध्याय I, पैरा 19)। उत्तर से संतुष्ट न होने पर मैं यह मामला IRDAI बीमा भरोसा पोर्टल और बीमा लोकपाल के पास ले जा सकता/सकती हूँ।",
        "sign": "भवदीय,\n[पॉलिसीधारक का नाम]\nपॉलिसी संख्या: {policy}",
        "portal": "{insurer} के स्वास्थ्य बीमा दावा निर्णय की समीक्षा का अनुरोध। पॉलिसी संख्या: {policy}। अस्वीकृत या काटी गई राशि: ₹{denied}। बीमाकर्ता का कारण: '{reason_text}'।",
        "portal_grounds": "आधार: {grounds}",
        "portal_ask": f"कृपया बीमाकर्ता से पॉलिसी की विशिष्ट शर्तों के संदर्भ के साथ निर्णय देने को कहें ({catalogue.CIRCULAR}, पैरा 17(b))।",
        "statement": "बीमा लोकपाल के समक्ष शिकायत हेतु तथ्यों का विवरण\n(बीमा लोकपाल नियम, २०१७ के नियम १३(१)(बी) के अंतर्गत)",
        "fields": "१. शिकायतकर्ता का नाम एवं विवरण: [पॉलिसीधारक का नाम]\n२. बीमाकर्ता कंपनी का नाम: {insurer}\n३. पॉलिसी संख्या: {policy}\n४. निरंतर बीमा अवधि: {years} वर्ष\n५. कुल दावा राशि: ₹{claimed}\n६. अस्वीकृत / विवादित राशि: ₹{denied}\n७. बीमारी / उपचार का विवरण: {diagnosis}\n८. अनुतोष के आधार:",
        "own_grounds": "[लिखें कि आप निर्णय से असहमत क्यों हैं]",
        "relief": "९. प्रार्थित अनुतोष:\n{insurer} को निर्णय की समीक्षा कर देय राशि चुकाने का निर्देश।",
    },
    "mr": {
        "claim_ref": "दावा क्रमांक: {claim}",
        "letter_date": "विमा कंपनीच्या पत्राची तारीख: {date}",
        "claim_placeholder": "[दावा क्रमांक]",
        "portal_claim": "दावा क्रमांक: {claim}.",
        "portal_date": "विमा कंपनीचे पत्र {date} चे आहे.",
        "to": "प्रति:\nतक्रार निवारण अधिकारी (GRO)",
        "subject": "विषय: पॉलिसी क्र. {policy} अंतर्गत दाव्यावरील निर्णयाच्या पुनर्विचाराची विनंती",
        "hello": "महोदय / महोदया,",
        "opening": "{diagnosis} च्या उपचारासाठीच्या माझ्या आरोग्य विमा दाव्यावरील निर्णयाचा पुनर्विचार करावा: दावा केलेल्या ₹{claimed} पैकी ₹{denied} नाकारले किंवा कापले गेले.",
        "reason": "विमा कंपनीने दिलेले कारण:",
        "grounds": "पुनर्विचाराची कारणे:",
        "rules": "ज्या तरतुदींचा आधार घेतला आहे:",
        "no_grounds": "पुढे जाण्यापूर्वी मला या निर्णयाचा आधार समजून घ्यायचा आहे.",
        "ask": "कृपया पुढील माहिती द्यावी:",
        "request": "कृपया दाव्याचे पुनर्मूल्यांकन करून ₹{denied} पैकी देय रक्कम द्यावी.",
        "closing": "कृपया लेखी उत्तर द्यावे आणि माझ्या विभागातील विमा लोकपालाचा संपर्क तपशील द्यावा ({circular}, प्रकरण I, परिच्छेद 19). उत्तराने समाधान न झाल्यास मी हे प्रकरण IRDAI विमा भरोसा पोर्टल व विमा लोकपाल यांच्याकडे नेऊ शकतो/शकते.",
        "sign": "आपला नम्र,\n[पॉलिसीधारकाचे नाव]\nपॉलिसी क्र: {policy}",
        "portal": "{insurer} च्या आरोग्य विमा दावा निर्णयाच्या पुनर्विचाराची विनंती. पॉलिसी क्र: {policy}. नाकारलेली किंवा कापलेली रक्कम: ₹{denied}. विमा कंपनीचे कारण: '{reason_text}'.",
        "portal_grounds": "कारणे: {grounds}",
        "portal_ask": f"कृपया विमा कंपनीला पॉलिसीच्या विशिष्ट अटींच्या संदर्भासह निर्णय देण्यास सांगावे ({catalogue.CIRCULAR}, परिच्छेद 17(b)).",
        "statement": "विमा लोकपाल यांच्याकडे तक्रारीसाठी वस्तुस्थितीचे विवरण\n(विमा लोकपाल नियम, २०१७ च्या नियम १३(१)(बी) अन्वये)",
        "fields": "१. तक्रारदाराचे नाव व तपशील: [पॉलिसीधारकाचे नाव]\n२. विमा कंपनीचे नाव: {insurer}\n३. पॉलिसी क्रमांक: {policy}\n४. सलग विमा कालावधी: {years} वर्षे\n५. एकूण दावा रक्कम: ₹{claimed}\n६. नाकारलेली / कपात रक्कम: ₹{denied}\n७. आजार / उपचाराचे स्वरूप: {diagnosis}\n८. दाव्याची कारणे:",
        "own_grounds": "[तुम्ही निर्णयाशी असहमत का आहात ते लिहा]",
        "relief": "९. मागितलेले निवारण:\n{insurer} यांना निर्णयाचा पुनर्विचार करून देय रक्कम देण्याचे निर्देश द्यावेत.",
    },
}


# What replaces the text above when the insurer refused cashless treatment and no claim has been decided. Rule 13(1)(b)
# is about refused claims, so the statement names only rule 13(1).
_CASHLESS = {
    "en": {
        "subject": "SUBJECT: Request for review of the refusal of cashless treatment under Policy No. {policy}",
        "opening": "I ask you to review the refusal of cashless treatment for {diagnosis}: INR {denied} of the INR {claimed} asked for was not approved.",
        "portal": "Request for review of a refusal of cashless treatment by {insurer}. Policy No: {policy}. Amount not approved: INR {denied}. Reason given by the insurer: '{reason_text}'.",
        "portal_ask": "Please ask the insurer to give its reason in writing and to say how a claim for repayment can be sent.",
        "statement": "STATEMENT OF FACTS FOR COMPLAINT TO INSURANCE OMBUDSMAN\n(Under Rule 13(1) of Insurance Ombudsman Rules, 2017)",
        "fields": "1. Complainant Name & Details: [POLICYHOLDER NAME]\n2. Insurer Name: {insurer}\n3. Policy Number: {policy}\n4. Continuous coverage: {years} years\n5. Amount asked for as cashless treatment: INR {claimed}\n6. Amount not approved: INR {denied}\n7. Nature of Disease / Treatment: {diagnosis}\n8. Grounds for Relief:",
        "relief": "9. Relief Sought:\nA direction to {insurer} to review the refusal of cashless treatment, or to decide a claim for repayment on its merits.",
    },
    "hi": {
        "subject": "विषय: पॉलिसी संख्या {policy} के अंतर्गत कैशलेस उपचार की मनाही की समीक्षा का अनुरोध",
        "opening": "{diagnosis} के कैशलेस उपचार की मनाही की समीक्षा का अनुरोध है: माँगे गए ₹{claimed} में से ₹{denied} मंज़ूर नहीं किए गए।",
        "portal": "{insurer} द्वारा कैशलेस उपचार की मनाही की समीक्षा का अनुरोध। पॉलिसी संख्या: {policy}। मंज़ूर न की गई राशि: ₹{denied}। बीमाकर्ता का कारण: '{reason_text}'।",
        "portal_ask": "कृपया बीमाकर्ता से कहें कि वह कारण लिखित में दे और बताए कि पैसे वापस पाने का दावा कैसे भेजा जा सकता है।",
        "statement": "बीमा लोकपाल के समक्ष शिकायत हेतु तथ्यों का विवरण\n(बीमा लोकपाल नियम, २०१७ के नियम १३(१) के अंतर्गत)",
        "fields": "१. शिकायतकर्ता का नाम एवं विवरण: [पॉलिसीधारक का नाम]\n२. बीमाकर्ता कंपनी का नाम: {insurer}\n३. पॉलिसी संख्या: {policy}\n४. निरंतर बीमा अवधि: {years} वर्ष\n५. कैशलेस उपचार के लिए माँगी गई राशि: ₹{claimed}\n६. मंज़ूर न की गई राशि: ₹{denied}\n७. बीमारी / उपचार का विवरण: {diagnosis}\n८. अनुतोष के आधार:",
        "relief": "९. प्रार्थित अनुतोष:\n{insurer} को कैशलेस उपचार की मनाही की समीक्षा करने, या पैसे वापस पाने के दावे पर गुण-दोष के आधार पर निर्णय देने का निर्देश।",
    },
    "mr": {
        "subject": "विषय: पॉलिसी क्र. {policy} अंतर्गत कॅशलेस उपचार नाकारल्याच्या पुनर्विचाराची विनंती",
        "opening": "{diagnosis} साठी कॅशलेस उपचार नाकारल्याचा पुनर्विचार करावा: मागितलेल्या ₹{claimed} पैकी ₹{denied} मंजूर केले गेले नाहीत.",
        "portal": "{insurer} ने कॅशलेस उपचार नाकारल्याच्या पुनर्विचाराची विनंती. पॉलिसी क्र: {policy}. मंजूर न केलेली रक्कम: ₹{denied}. विमा कंपनीचे कारण: '{reason_text}'.",
        "portal_ask": "कृपया विमा कंपनीला कारण लेखी देण्यास आणि पैसे परत मिळवण्याचा दावा कसा पाठवता येईल ते सांगण्यास सांगावे.",
        "statement": "विमा लोकपाल यांच्याकडे तक्रारीसाठी वस्तुस्थितीचे विवरण\n(विमा लोकपाल नियम, २०१७ च्या नियम १३(१) अन्वये)",
        "fields": "१. तक्रारदाराचे नाव व तपशील: [पॉलिसीधारकाचे नाव]\n२. विमा कंपनीचे नाव: {insurer}\n३. पॉलिसी क्रमांक: {policy}\n४. सलग विमा कालावधी: {years} वर्षे\n५. कॅशलेस उपचारासाठी मागितलेली रक्कम: ₹{claimed}\n६. मंजूर न केलेली रक्कम: ₹{denied}\n७. आजार / उपचाराचे स्वरूप: {diagnosis}\n८. दाव्याची कारणे:",
        "relief": "९. मागितलेले निवारण:\n{insurer} यांना कॅशलेस उपचार नाकारल्याचा पुनर्विचार करण्याचे, किंवा पैसे परत मिळवण्याच्या दाव्यावर गुणवत्तेनुसार निर्णय देण्याचे निर्देश द्यावेत.",
    },
}


def _text(data: ClaimDenialInput, language: str) -> dict:
    lang = catalogue.normalise_language(language)
    return {**_TEXT[lang], **_CASHLESS[lang]} if category_key(data.denial_category) == "CASHLESS_REFUSED" else _TEXT[lang]


def _values(data: ClaimDenialInput) -> dict:
    return dict(
        insurer=data.insurer_name, policy=data.policy_number, diagnosis=data.diagnosis,
        claimed=f"{data.claimed_amount:,.2f}", denied=f"{data.denied_or_deducted_amount:,.2f}",
        years=data.policy_age_years, reason_text=data.denial_reason_raw,
    )


def _reference_lines(data: ClaimDenialInput, t: dict, placeholder: bool) -> list[str]:
    """The claim reference and letter date, only as given. `placeholder` asks the person for a missing claim
    number in the two letters that are completed by hand; the portal text never carries a placeholder."""
    lines = []
    if data.claim_number:
        lines.append(t["claim_ref"].format(claim=data.claim_number))
    elif placeholder:
        lines.append(t["claim_ref"].format(claim=t["claim_placeholder"]))
    if data.insurer_letter_date:
        lines.append(t["letter_date"].format(date=data.insurer_letter_date))
    return lines


def _reason(data: ClaimDenialInput, t: dict, language: str) -> str:
    text = f'{t["reason"]}\n"{data.denial_reason_raw}"'
    return f"{text}\n{catalogue.clause_line(data.policy_clause_text, language)}" if data.policy_clause_text else text


def draft_gro_appeal_letter(input_data: ClaimDenialInput, finding: Finding, language: str = "en") -> str:
    """The letter to the insurer's Grievance Redressal Officer."""
    t = _text(input_data, language)
    v = _values(input_data)
    parts = [
        t["to"] + "\n" + input_data.insurer_name,
        t["subject"].format(**v),
        *(["\n".join(_reference_lines(input_data, t, placeholder=True))]),
        t["hello"],
        t["opening"].format(**v),
        _reason(input_data, t, language),
    ]
    if finding.outcome == "GROUNDS_FOUND":
        parts.append(f'{t["grounds"]}\n{finding.grounds}')
        rules = "\n".join(f"- {r.clause_reference} ({r.statute_or_circular}): {r.violation_summary}" for r in finding.violations)
        parts.append(f'{t["rules"]}\n{rules}')
        parts.append(t["request"].format(**v))
    else:
        parts.append(t["no_grounds"])
    parts.append(t["ask"] + "\n" + "\n".join(f"- {q}" for q in finding.questions_for_insurer))
    parts.append(t["closing"].format(circular=catalogue.circular_name(language)))
    parts.append(t["sign"].format(**v))
    return "\n\n".join(parts) + "\n"


_PORTAL_LIMIT = 2000  # characters accepted by the Bima Bharosa web form


def draft_bimabharosa_summary(input_data: ClaimDenialInput, finding: Finding, language: str = "en", happened: str = "") -> str:
    """Short text within the 2,000-character limit of the Bima Bharosa web form. `happened`: what followed the first letter."""
    t = _text(input_data, language)
    values = _values(input_data)
    tail = []
    if input_data.claim_number:
        tail.append(t["portal_claim"].format(claim=input_data.claim_number))
    if input_data.insurer_letter_date:
        tail.append(t["portal_date"].format(date=input_data.insurer_letter_date))
    if happened:
        tail.append(happened)
    if finding.outcome == "GROUNDS_FOUND":
        tail.append(t["portal_grounds"].format(grounds=finding.grounds))
    tail.append(t["portal_ask"])

    def build(reason: str) -> str:
        return " ".join([t["portal"].format(**{**values, "reason_text": reason}), *tail])

    text = build(values["reason_text"])
    if len(text) > _PORTAL_LIMIT:
        # Shorten the quoted insurer reason, never the request (audit 2026-12-11, RT-07):
        # cutting the end dropped the request line. The quote is marked as shortened.
        room = max(0, len(values["reason_text"]) - (len(text) - _PORTAL_LIMIT) - 1)
        text = build(values["reason_text"][:room].rstrip() + "…")
    return text[:_PORTAL_LIMIT]


def draft_ombudsman_statement(input_data: ClaimDenialInput, finding: Finding, language: str = "en") -> str:
    """Statement of facts for the Insurance Ombudsman complaint."""
    t = _text(input_data, language)
    v = _values(input_data)
    grounds = finding.grounds if finding.outcome == "GROUNDS_FOUND" else t["own_grounds"]
    ref = "\n".join(_reference_lines(input_data, t, placeholder=True))
    return "\n\n".join([t["statement"], ref, t["fields"].format(**v) + "\n" + grounds, t["relief"].format(**v)]) + "\n"
