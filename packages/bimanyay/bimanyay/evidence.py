"""
Evidence checklist per denial type (week plan task 4.5): what to attach to the appeal and who can supply it.

These are suggestions, not legal requirements: no rule here says a document must be provided, and none predicts
that a document will change the decision. Where a clinician's view helps, the item asks the treating doctor to write
and sign their own note; ArogyaRakshak never writes it (ADR-011). Hindi and Marathi wording is machine-written and
NEEDS NATIVE-SPEAKER QA, like the rest of the catalogue.
"""

import re
from typing import Dict, List, Tuple

from pydantic import BaseModel

from bimanyay.catalogue import normalise_language

# Who can supply an item: a fixed list, so a screen can group by it.
WHO: Dict[str, Dict[str, str]] = {
    "hospital": {"en": "The hospital", "hi": "अस्पताल", "mr": "रुग्णालय"},
    "insurer": {"en": "The insurer", "hi": "बीमा कंपनी", "mr": "विमा कंपनी"},
    "treating_doctor": {"en": "The treating doctor", "hi": "उपचार करने वाले चिकित्सक", "mr": "उपचार करणारे वैद्यकीय व्यावसायिक"},
    "you": {"en": "You", "hi": "आप", "mr": "तुम्ही"},
}


class AppealEvidenceItem(BaseModel):
    what: str
    from_whom: str


_ITEMS: Dict[str, Dict[str, str]] = {
    "letter": {
        "en": "The insurer's rejection or part-payment letter",
        "hi": "बीमा कंपनी का अस्वीकृति या आंशिक भुगतान का पत्र",
        "mr": "विमा कंपनीचे नाकारल्याचे किंवा अंशतः भरपाईचे पत्र",
    },
    "policy": {
        "en": "The policy document with its schedule and full terms and conditions",
        "hi": "शेड्यूल और पूरी शर्तों सहित पॉलिसी दस्तावेज़",
        "mr": "शेड्यूल आणि संपूर्ण अटींसह पॉलिसी दस्तऐवज",
    },
    "discharge": {
        "en": "The discharge summary",
        "hi": "डिस्चार्ज सारांश",
        "mr": "डिस्चार्ज सारांश",
    },
    "bills": {
        "en": "The itemised final bill and payment receipts",
        "hi": "मदवार अंतिम बिल और भुगतान की रसीदें",
        "mr": "बाबनिहाय अंतिम बिल आणि भरणा पावत्या",
    },
    "proposal": {
        "en": "The proposal form filled in when the policy was bought",
        "hi": "पॉलिसी लेते समय भरा गया प्रस्ताव फ़ॉर्म",
        "mr": "पॉलिसी घेताना भरलेला प्रस्ताव अर्ज",
    },
    "earlier_records": {
        "en": "Earlier prescriptions or reports that show when the condition was first diagnosed, or that it was not",
        "hi": "पहले के पर्चे या रिपोर्ट जो दिखाएँ कि रोग पहली बार कब पकड़ा गया, या कि पहले नहीं पकड़ा गया था",
        "mr": "आधीची औषध चिठ्ठी किंवा अहवाल, ज्यावरून आजार पहिल्यांदा कधी निदान झाला, किंवा आधी झाला नव्हता हे दिसते",
    },
    "note_onset": {
        "en": "A signed note, in their own words, on when the condition began and what the records show",
        "hi": "एक हस्ताक्षरित टिप्पणी, उनके अपने शब्दों में, कि रोग कब शुरू हुआ और रिकॉर्ड क्या दिखाते हैं",
        "mr": "सही केलेली टिप्पणी, त्यांच्या स्वतःच्या शब्दांत, की आजार कधी सुरू झाला आणि नोंदी काय दाखवतात",
    },
    "case_papers": {
        "en": "The indoor case papers and treatment chart for the admission",
        "hi": "भर्ती के इनडोर केस पेपर और उपचार चार्ट",
        "mr": "दाखलतेचे इनडोअर केस पेपर्स आणि उपचार तक्ता",
    },
    "note_admission": {
        "en": "A signed note, in their own words, on why admission was needed",
        "hi": "एक हस्ताक्षरित टिप्पणी, उनके अपने शब्दों में, कि भर्ती क्यों ज़रूरी थी",
        "mr": "सही केलेली टिप्पणी, त्यांच्या स्वतःच्या शब्दांत, की दाखल होणे का आवश्यक होते",
    },
    "tariff": {
        "en": "The hospital's room tariff for the room you stayed in",
        "hi": "जिस कमरे में आप रहे उसका अस्पताल का कमरा-शुल्क पत्रक",
        "mr": "तुम्ही ज्या खोलीत राहिलात तिचे रुग्णालयाचे खोली-शुल्क पत्रक",
    },
    "deduction_calc": {
        "en": "The insurer's working showing how each deduction was calculated",
        "hi": "बीमा कंपनी की गणना, जो दिखाए कि हर कटौती कैसे निकाली गई",
        "mr": "विमा कंपनीची गणना, ज्यातून प्रत्येक कपात कशी काढली ते दिसते",
    },
    "intimation_proof": {
        "en": "Proof of when and how the insurer was told (email, call reference, message)",
        "hi": "इसका प्रमाण कि बीमा कंपनी को कब और कैसे बताया गया (ईमेल, कॉल संदर्भ, संदेश)",
        "mr": "विमा कंपनीला कधी आणि कसे कळवले याचा पुरावा (ईमेल, कॉल संदर्भ, संदेश)",
    },
    "delay_reason": {
        "en": "Anything that shows why the intimation or documents were late, for example an emergency admission",
        "hi": "कुछ भी जो दिखाए कि सूचना या दस्तावेज़ देर से क्यों दिए गए, जैसे आपातकालीन भर्ती",
        "mr": "सूचना किंवा कागदपत्रे उशिरा का दिली हे दाखवणारे काहीही, उदा. आणीबाणीची दाखल",
    },
    "admission_record": {
        "en": "The record of the date and time of admission",
        "hi": "भर्ती की तारीख और समय का रिकॉर्ड",
        "mr": "दाखल होण्याची तारीख आणि वेळेची नोंद",
    },
    "clause_text": {
        "en": "The exact exclusion clause the insurer relies on, with its clause number",
        "hi": "बीमा कंपनी जिस अपवर्जन खंड पर निर्भर है, खंड संख्या सहित उसके सटीक शब्द",
        "mr": "विमा कंपनी ज्या अपवर्जन कलमावर अवलंबून आहे त्याचे, कलम क्रमांकासह, नेमके शब्द",
    },
    "diagnosis_procedure": {
        "en": "The diagnosis and procedure details, as written by the hospital",
        "hi": "निदान और प्रक्रिया का विवरण, जैसा अस्पताल ने लिखा है",
        "mr": "निदान आणि प्रक्रियेचा तपशील, रुग्णालयाने लिहिल्याप्रमाणे",
    },
    "note_purpose": {
        "en": "A signed note, in their own words, on the cause and purpose of the treatment",
        "hi": "एक हस्ताक्षरित टिप्पणी, उनके अपने शब्दों में, कि उपचार का कारण और उद्देश्य क्या था",
        "mr": "सही केलेली टिप्पणी, त्यांच्या स्वतःच्या शब्दांत, की उपचाराचे कारण आणि उद्देश काय होता",
    },
    "reports": {
        "en": "The investigation reports and the treatment chart",
        "hi": "जाँच रिपोर्ट और उपचार चार्ट",
        "mr": "तपासणी अहवाल आणि उपचार तक्ता",
    },
    "note_need": {
        "en": "A signed note, in their own words, on why the treatment was needed",
        "hi": "एक हस्ताक्षरित टिप्पणी, उनके अपने शब्दों में, कि उपचार क्यों ज़रूरी था",
        "mr": "सही केलेली टिप्पणी, त्यांच्या स्वतःच्या शब्दांत, की उपचार का आवश्यक होता",
    },
    "insurer_reasons": {
        "en": "The insurer's written reasons and the records its reviewer relied on",
        "hi": "बीमा कंपनी के लिखित कारण और वे रिकॉर्ड जिन पर उसके समीक्षक ने भरोसा किया",
        "mr": "विमा कंपनीची लेखी कारणे आणि तिच्या पुनरावलोकनकर्त्याने ज्या नोंदींवर अवलंबून राहिले त्या",
    },
    "earlier_policies": {
        "en": "Earlier policies and renewal receipts that show how long you were covered without a break",
        "hi": "पहले की पॉलिसियाँ और नवीनीकरण की रसीदें, जो दिखाएँ कि आप बिना रुकावट कितने समय से बीमित थे",
        "mr": "आधीच्या पॉलिसी आणि नूतनीकरणाच्या पावत्या, ज्यावरून खंड न पडता तुमचे संरक्षण किती काळ होते ते दिसते",
    },
    "accident_note": {
        "en": "If it was an accident: the casualty note or police report that records it",
        "hi": "यदि दुर्घटना थी: उसे दर्ज करने वाला आपातकालीन नोट या पुलिस रिपोर्ट",
        "mr": "अपघात असल्यास: त्याची नोंद असलेली अपघात विभागाची नोंद किंवा पोलीस अहवाल",
    },
    "missing_list": {
        "en": "The insurer's written list of the papers it says are missing",
        "hi": "बीमा कंपनी की लिखित सूची, जिसमें वे कागज़ हों जो उसके अनुसार नहीं मिले",
        "mr": "विमा कंपनीच्या मते न मिळालेल्या कागदपत्रांची तिची लेखी यादी",
    },
    "submission_proof": {
        "en": "Proof of what you sent and when (email, courier receipt, upload message)",
        "hi": "इसका प्रमाण कि आपने क्या और कब भेजा (ईमेल, कूरियर की रसीद, अपलोड का संदेश)",
        "mr": "तुम्ही काय आणि कधी पाठवले याचा पुरावा (ईमेल, कुरिअरची पावती, अपलोडचा संदेश)",
    },
    "hospital_copies": {
        "en": "Copies of the missing papers that the hospital holds",
        "hi": "न मिले उन कागज़ों की प्रतियाँ जो अस्पताल के पास हैं",
        "mr": "न मिळालेल्या कागदपत्रांपैकी रुग्णालयाकडे असलेल्यांच्या प्रती",
    },
    "items_list": {
        "en": "A list of every item deducted, with its amount and the policy term used",
        "hi": "काटी गई हर मद की सूची, उसकी राशि और इस्तेमाल की गई पॉलिसी शर्त सहित",
        "mr": "कापलेल्या प्रत्येक बाबीची यादी, तिची रक्कम आणि वापरलेल्या पॉलिसी अटीसह",
    },
    "items_use": {
        "en": "A note on what the deducted items were used for during the treatment",
        "hi": "एक टिप्पणी कि काटी गई मदें उपचार के दौरान किस काम आईं",
        "mr": "कापलेल्या बाबी उपचारादरम्यान कशासाठी वापरल्या याची टिप्पणी",
    },
    "charges_basis": {
        "en": "The insurer's list of the charges it reduced and what it compared them with",
        "hi": "बीमा कंपनी की सूची कि उसने कौन-से शुल्क घटाए और उनकी तुलना किससे की",
        "mr": "विमा कंपनीने कमी केलेल्या शुल्कांची यादी आणि त्यांची तुलना कशाशी केली",
    },
    "price_list": {
        "en": "The hospital's printed tariff for the services billed",
        "hi": "बिल की सेवाओं के लिए अस्पताल की छपी दर-सूची",
        "mr": "बिलातील सेवांसाठी रुग्णालयाची छापील दरपत्रिका",
    },
    "cashless_refusal": {
        "en": "The message or letter that refused cashless treatment, with its date and time",
        "hi": "कैशलेस उपचार मना करने वाला संदेश या पत्र, तारीख और समय सहित",
        "mr": "कॅशलेस उपचार नाकारणारा संदेश किंवा पत्र, तारीख आणि वेळेसह",
    },
    "cashless_request": {
        "en": "A copy of the cashless request the hospital sent, and any questions the insurer asked",
        "hi": "अस्पताल द्वारा भेजे गए कैशलेस अनुरोध की प्रति, और बीमा कंपनी ने जो सवाल पूछे",
        "mr": "रुग्णालयाने पाठवलेल्या कॅशलेस विनंतीची प्रत, आणि विमा कंपनीने विचारलेले प्रश्न",
    },
    "originals": {
        "en": "Every original bill, receipt, prescription and report, for a claim for repayment",
        "hi": "पैसे वापस पाने के दावे के लिए हर मूल बिल, रसीद, पर्चा और रिपोर्ट",
        "mr": "पैसे परत मिळवण्याच्या दाव्यासाठी प्रत्येक मूळ बिल, पावती, प्रिस्क्रिप्शन आणि अहवाल",
    },
    "limit_page": {
        "en": "The page of the policy or its Customer Information Sheet that states the sub-limit or co-payment",
        "hi": "पॉलिसी या उसके ग्राहक सूचना पत्रक का वह पन्ना जिसमें उप-सीमा या सह-भुगतान लिखा है",
        "mr": "पॉलिसीचे किंवा तिच्या ग्राहक माहिती पत्रकाचे ते पान ज्यावर उप-मर्यादा किंवा सह-पेमेंट लिहिले आहे",
    },
}

_COMMON: List[Tuple[str, str]] = [
    ("letter", "you"), ("policy", "insurer"), ("discharge", "hospital"), ("bills", "hospital"),
]

# category -> items beyond the common documents: (item key, who supplies it)
_EXTRA: Dict[str, List[Tuple[str, str]]] = {
    "PED_NON_DISCLOSURE": [("proposal", "insurer"), ("earlier_records", "you"), ("note_onset", "treating_doctor")],
    "INVESTIGATION_ONLY": [("case_papers", "hospital"), ("note_admission", "treating_doctor")],
    "ROOM_RENT_CAPPING": [("tariff", "hospital"), ("deduction_calc", "insurer")],
    "DELAYED_INTIMATION": [("intimation_proof", "you"), ("delay_reason", "you"), ("admission_record", "hospital")],
    "EXCLUSION_CLAUSE": [("clause_text", "insurer"), ("diagnosis_procedure", "hospital"), ("note_purpose", "treating_doctor")],
    "NOT_MEDICALLY_NECESSARY": [("reports", "hospital"), ("note_need", "treating_doctor"), ("insurer_reasons", "insurer")],
    "WAITING_PERIOD": [("earlier_policies", "you"), ("proposal", "insurer"), ("accident_note", "hospital")],
    "MISSING_DOCUMENTS": [("missing_list", "insurer"), ("submission_proof", "you"), ("hospital_copies", "hospital")],
    "NON_PAYABLE_ITEMS": [("items_list", "insurer"), ("items_use", "hospital")],
    "REASONABLE_CHARGES": [("charges_basis", "insurer"), ("price_list", "hospital")],
    "CASHLESS_REFUSED": [("cashless_refusal", "insurer"), ("cashless_request", "hospital"), ("originals", "you")],
    "SUB_LIMIT_OR_COPAY": [("limit_page", "you"), ("deduction_calc", "insurer")],
}
CATEGORIES = tuple(_EXTRA)


def _key(category: str) -> str:
    return re.sub(r"[\s\-]+", "_", (category or "").strip().upper())


def checklist_for(category: str, language: str = "en") -> List[AppealEvidenceItem]:
    """The documents worth attaching for this denial type, and who can supply each. Unknown types get the common ones."""
    lang = normalise_language(language)
    pairs = _COMMON + _EXTRA.get(_key(category), [])
    return [AppealEvidenceItem(what=_ITEMS[item][lang], from_whom=WHO[who][lang]) for item, who in pairs]


def items_for(category: str) -> List[Tuple[str, str]]:
    """The same checklist as keys: (item, who supplies it)."""
    return _COMMON + _EXTRA.get(_key(category), [])


def item_text(item: str, language: str = "en") -> str:
    return _ITEMS[item][normalise_language(language)]
