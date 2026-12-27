"""
BimaNyay message catalogue: outcome wording, missing facts, questions for the insurer and the
provisions relied on, in English, Hindi and Marathi.

Rules:

* A provision is listed under ``_VIOLATIONS`` only when its text was read from the regulator's own
  publication (see ``docs/architecture/decisions/ADR-033-denial-outcomes.md``). Paragraph numbers are
  those of IRDAI/HLT/CIR/PRO/84/5/2024, Chapter I.
* Hindi and Marathi entries are UNREVIEWED engineering-team text. NEEDS NATIVE-SPEAKER QA (#37).
  Nothing here claims they are correct, idiomatic or legally precise.
* Official identifiers and the acronyms IRDAI, GRO, ICU are kept in Latin script where that is
  how they are cited.
* Text that asserts a fact (a date, a paragraph number, a period) must be true of the English entry;
  the grounding harness checks that a letter makes no claim that is not in its source. Do not write a
  clinician word (डॉक्टर / डॉ.) into a ground: the harness treats it as a clinician opinion that can
  never be grounded (ADR-011).
* Parameters are ``str.format`` fields: ``{policy_age_years}``.
"""

from typing import Dict, List

from bimanyay import charges_and_limits_wording, letter_facts_wording, rejection_wording

LANGUAGES = ("en", "hi", "mr")

CIRCULAR = rejection_wording.MASTER_CIRCULAR
DELAY_CIRCULAR = "IRDA/NL/CIR/MISC/149/06/2017"

# The summary shown for an outcome, or the ground itself when one applies.
_GROUNDS: Dict[str, Dict[str, str]] = {
    "moratorium": {
        "en": (
            "As I read the policy records, it has {policy_age_years} years of continuous coverage, and as I read the "
            "insurer's letter, it does not allege fraud. After 60 months "
            "of continuous coverage a health policy or claim cannot be contested for non-disclosure or "
            "misrepresentation, except for established fraud."
        ),
        "hi": (
            "मेरी समझ के अनुसार पॉलिसी में {policy_age_years} वर्षों का निरंतर बीमा है, और मेरी समझ में बीमा कंपनी के पत्र में "
            "धोखाधड़ी का आरोप नहीं है। 60 महीनों के निरंतर "
            "बीमा के बाद, सिद्ध धोखाधड़ी को छोड़कर, किसी स्वास्थ्य पॉलिसी या दावे को जानकारी न देने या गलत जानकारी देने के "
            "आधार पर चुनौती नहीं दी जा सकती।"
        ),
        "mr": (
            "माझ्या समजुतीनुसार पॉलिसीला {policy_age_years} वर्षांचे सलग विमा संरक्षण आहे, आणि माझ्या समजुतीनुसार विमा "
            "कंपनीच्या पत्रात फसवणुकीचा आरोप नाही. 60 महिन्यांच्या सलग "
            "विमा संरक्षणानंतर, सिद्ध फसवणूक वगळता, माहिती न दिल्याच्या किंवा चुकीची माहिती दिल्याच्या कारणावरून आरोग्य "
            "पॉलिसी किंवा दावा आव्हानित करता येत नाही."
        ),
    },
    "unnamed_terms": {
        "en": (
            "The insurer's letter does not point to specific policy terms. A rejected or part-paid claim must be "
            "communicated to the claimant with reference to the specific terms and conditions of the policy."
        ),
        "hi": (
            "बीमाकर्ता के पत्र में पॉलिसी की किसी विशिष्ट शर्त का उल्लेख नहीं है। अस्वीकृत या आंशिक रूप से चुकाए गए दावे की "
            "सूचना दावेदार को पॉलिसी की विशिष्ट शर्तों के संदर्भ के साथ दी जानी चाहिए।"
        ),
        "mr": (
            "विमा कंपनीच्या पत्रात पॉलिसीच्या कोणत्याही विशिष्ट अटीचा उल्लेख नाही. नाकारलेल्या किंवा अंशतः दिलेल्या दाव्याची "
            "माहिती दावेदाराला पॉलिसीच्या विशिष्ट अटींच्या संदर्भासह दिली पाहिजे."
        ),
    },
    "needs_information": {
        "en": "These rules cannot yet say whether there is a ground to contest this decision. The points listed would change the answer.",
        "hi": "ये नियम अभी नहीं बता सकते कि इस निर्णय को चुनौती देने का आधार है या नहीं। सूची में दी गई बातें उत्तर बदल सकती हैं।",
        "mr": "या निर्णयाला आव्हान देण्याचे कारण आहे की नाही हे हे नियम अजून सांगू शकत नाहीत. यादीतील बाबी उत्तर बदलू शकतात.",
    },
    "none_found": {
        "en": (
            "These rules do not cover this kind of rejection, so they cannot say whether you have a ground to contest it. "
            "That does not mean the decision is correct. Only a few situations are covered, and no insurance lawyer has "
            "reviewed the rules."
        ),
        "hi": (
            "ये नियम इस प्रकार की अस्वीकृति पर लागू नहीं हैं, इसलिए वे नहीं बता सकते कि इसे चुनौती देने का आधार है या नहीं। "
            "इसका अर्थ यह नहीं कि निर्णय सही है। केवल कुछ स्थितियाँ शामिल हैं, और किसी बीमा वकील ने नियमों की समीक्षा नहीं की है।"
        ),
        "mr": (
            "हे नियम या प्रकारच्या नकारासाठी नाहीत, त्यामुळे त्याला आव्हान देण्याचे कारण आहे की नाही हे ते सांगू शकत नाहीत. "
            "याचा अर्थ निर्णय योग्य आहे असा नाही. फक्त काही परिस्थिती समाविष्ट आहेत, आणि कोणत्याही विमा वकिलाने नियमांचे पुनरावलोकन केलेले नाही."
        ),
    },
}

# Facts the user still has to find out.
_INFORMATION: Dict[str, Dict[str, str]] = {
    "fraud": {
        "en": "Does the insurer's letter allege fraud, and what does it say establishes it? The 60-month protection does not cover established fraud.",
        "hi": "क्या बीमाकर्ता के पत्र में धोखाधड़ी का आरोप है, और वह उसे किस आधार पर सिद्ध बताता है? 60 महीनों का संरक्षण सिद्ध धोखाधड़ी पर लागू नहीं होता।",
        "mr": "विमा कंपनीच्या पत्रात फसवणुकीचा आरोप आहे का, आणि ती कशाच्या आधारे सिद्ध असल्याचे म्हटले आहे? 60 महिन्यांचे संरक्षण सिद्ध फसवणुकीला लागू होत नाही.",
    },
    "pre_existing": {
        "en": (
            "Coverage is under 60 months, so the moratorium does not apply. Check the policy's waiting period for pre-existing "
            "diseases, what the proposal form recorded, and what evidence the insurer relies on."
        ),
        "hi": (
            "निरंतर बीमा 60 महीनों से कम है, इसलिए मोरेटोरियम लागू नहीं होता। पॉलिसी में पहले से मौजूद रोगों की प्रतीक्षा अवधि, "
            "प्रस्ताव फ़ॉर्म में दर्ज जानकारी और बीमाकर्ता का आधार बना प्रमाण जाँचें।"
        ),
        "mr": (
            "सलग विमा संरक्षण 60 महिन्यांपेक्षा कमी आहे, म्हणून मोरेटोरियम लागू होत नाही. पॉलिसीतील पूर्वीपासूनच्या आजारांचा प्रतीक्षा "
            "कालावधी, प्रस्ताव अर्जातील नोंद आणि विमा कंपनी कोणत्या पुराव्यावर अवलंबून आहे ते तपासा."
        ),
    },
    "coverage_unknown": {
        "en": "How many months of continuous coverage does the policy have, counting ported or migrated years?",
        "hi": "पोर्ट या माइग्रेट किए गए वर्षों सहित पॉलिसी में कितने महीनों का निरंतर बीमा है?",
        "mr": "पोर्ट किंवा स्थलांतरित वर्षांसह पॉलिसीला किती महिन्यांचे सलग विमा संरक्षण आहे?",
    },
    "investigation": {
        "en": (
            "Was treatment given during the admission, beyond tests? Check the exact wording of any diagnostics-only exclusion "
            "in the policy, and ask the treating doctor to record why admission was needed."
        ),
        "hi": (
            "भर्ती के दौरान जाँचों के अलावा क्या उपचार हुआ? पॉलिसी में केवल जाँच वाली भर्ती के अपवर्जन के सटीक शब्द देखें, और "
            "उपचार करने वाले चिकित्सक से भर्ती का कारण लिखवाएँ।"
        ),
        "mr": (
            "दाखल असताना तपासण्यांव्यतिरिक्त कोणते उपचार झाले? पॉलिसीतील फक्त तपासणीसाठी दाखल होण्याच्या अपवादाचे नेमके शब्द "
            "पाहा आणि उपचार करणाऱ्या वैद्यकीय व्यावसायिकाकडून दाखल होण्याचे कारण लिहून घ्या."
        ),
    },
    "room_rent": {
        "en": "What room limit does the policy state, which clause allows deductions from other charges, and how was the deduction calculated?",
        "hi": "पॉलिसी में कमरे की क्या सीमा है, कौन-सा खंड अन्य शुल्कों से कटौती की अनुमति देता है, और कटौती की गणना कैसे हुई?",
        "mr": "पॉलिसीत खोलीची कोणती मर्यादा आहे, कोणते कलम इतर शुल्कांतून कपातीस परवानगी देते, आणि कपातीची गणना कशी केली?",
    },
    "delay": {
        "en": "Why was the claim intimated or the documents submitted late, and what shows that?",
        "hi": "दावे की सूचना या दस्तावेज़ देर से क्यों दिए गए, और इसका क्या प्रमाण है?",
        "mr": "दाव्याची सूचना किंवा कागदपत्रे उशिरा का दिली, आणि त्याचा पुरावा काय आहे?",
    },
    "medical_necessity": {
        "en": (
            "What clinical reason does the insurer give for saying the treatment was not medically necessary, and which records did it "
            "rely on? Ask the treating doctor to record, in their own words, why the treatment was needed."
        ),
        "hi": (
            "बीमा कंपनी उपचार को चिकित्सकीय रूप से आवश्यक न बताने का क्या चिकित्सीय कारण देती है, और उसने किन रिकॉर्ड पर भरोसा किया? "
            "उपचार करने वाले चिकित्सक से कहें कि वे अपने शब्दों में लिखें कि उपचार क्यों ज़रूरी था।"
        ),
        "mr": (
            "उपचार वैद्यकीयदृष्ट्या आवश्यक नव्हता असे म्हणण्यासाठी विमा कंपनी कोणते वैद्यकीय कारण देते, आणि तिने कोणत्या नोंदींवर "
            "अवलंबून राहिले? उपचार करणाऱ्या वैद्यकीय व्यावसायिकाला त्यांच्या स्वतःच्या शब्दांत उपचार का आवश्यक होता ते लिहायला सांगा."
        ),
    },
    "exclusion": {
        "en": (
            "What is the clause number and the exact wording of the exclusion the insurer relies on, and does that wording actually "
            "describe this treatment? Compare the wording with the diagnosis and procedure in the discharge summary; how it applies "
            "is the insurer's to explain."
        ),
        "hi": (
            "बीमा कंपनी जिस अपवर्जन पर निर्भर है उसकी खंड संख्या और सटीक शब्द क्या हैं, और क्या वे शब्द वास्तव में इस उपचार का वर्णन "
            "करते हैं? शब्दों की तुलना डिस्चार्ज सारांश के निदान और प्रक्रिया से करें; वह कैसे लागू होता है, यह बताना बीमा कंपनी का काम है।"
        ),
        "mr": (
            "विमा कंपनी ज्या अपवर्जनावर अवलंबून आहे त्याचा कलम क्रमांक आणि नेमके शब्द कोणते, आणि ते शब्द खरोखर या उपचाराचे वर्णन "
            "करतात का? शब्दांची तुलना डिस्चार्ज सारांशातील निदान आणि प्रक्रियेशी करा; ते कसे लागू होते हे सांगणे विमा कंपनीचे काम आहे."
        ),
    },
    "letter_date": {
        "en": "What is the date on the insurer's letter? These rules have start dates, so they cannot say whether you have a ground without it.",
        "hi": "बीमा कंपनी के पत्र पर कौन-सी तारीख है? ये नियम तय तारीखों से लागू हुए हैं, इसलिए इसके बिना वे नहीं बता सकते कि आपके पास आधार है या नहीं।",
        "mr": "विमा कंपनीच्या पत्रावर कोणती तारीख आहे? हे नियम ठरावीक तारखांपासून लागू झाले आहेत, त्यामुळे ती नसल्यास तुमच्याकडे कारण आहे की नाही हे ते सांगू शकत नाहीत.",
    },
    "older_moratorium": {
        "en": (
            "Which moratorium period does your policy state? The letter is from before October 2024. The 60-month rule began on "
            "1 April 2024, and existing products had until 30 September 2024 to change. IRDAI's earlier guidelines used eight years "
            "(IRDAI/HLT/REG/CIR/177/09/2019, Chapter VI, clause 3)."
        ),
        "hi": (
            "आपकी पॉलिसी में मोरेटोरियम की कौन-सी अवधि लिखी है? पत्र अक्टूबर 2024 से पहले का है। 60 महीनों का नियम 1 अप्रैल 2024 से शुरू हुआ, "
            "और पुराने उत्पादों को बदलने के लिए 30 सितंबर 2024 तक का समय था। IRDAI के पहले के दिशानिर्देशों में यह अवधि आठ वर्ष थी "
            "(IRDAI/HLT/REG/CIR/177/09/2019, अध्याय VI, खंड 3)।"
        ),
        "mr": (
            "तुमच्या पॉलिसीत मोरेटोरियमचा कोणता कालावधी लिहिला आहे? पत्र ऑक्टोबर 2024 पूर्वीचे आहे. 60 महिन्यांचा नियम 1 एप्रिल 2024 पासून सुरू "
            "झाला, आणि जुन्या उत्पादनांना बदलण्यासाठी 30 सप्टेंबर 2024 पर्यंत वेळ होता. IRDAI च्या आधीच्या मार्गदर्शक तत्त्वांत हा कालावधी आठ वर्षे "
            "होता (IRDAI/HLT/REG/CIR/177/09/2019, प्रकरण VI, कलम 3)."
        ),
    },
    "moratorium_limits": {
        "en": (
            "Check two things about the 60 months. If the sum insured was raised, the increase has its own 60 months from that day. "
            "And a policy that has not been renewed since September 2024 may still state eight years."
        ),
        "hi": (
            "60 महीनों के बारे में दो बातें जाँचें। यदि बीमा राशि बढ़ाई गई थी, तो बढ़ी हुई राशि के 60 महीने उस दिन से अलग गिने जाते हैं। और जो पॉलिसी "
            "सितंबर 2024 के बाद नवीनीकृत नहीं हुई, उसमें अब भी आठ वर्ष लिखे हो सकते हैं।"
        ),
        "mr": (
            "60 महिन्यांबाबत दोन गोष्टी तपासा. विमा रक्कम वाढवली असेल, तर वाढीव रकमेचे 60 महिने त्या दिवसापासून वेगळे मोजले जातात. आणि सप्टेंबर 2024 "
            "नंतर नूतनीकरण न झालेल्या पॉलिसीत अजूनही आठ वर्षे लिहिलेली असू शकतात."
        ),
    },
    "policy_terms": {
        "en": "Does the letter point to specific policy terms? Find the exact policy wording it relies on.",
        "hi": "क्या पत्र में पॉलिसी की विशिष्ट शर्तों का उल्लेख है? वह जिन शब्दों पर निर्भर है, उन्हें पॉलिसी में खोजें।",
        "mr": "पत्रात पॉलिसीच्या विशिष्ट अटींचा उल्लेख आहे का? ते ज्या शब्दांवर अवलंबून आहे ते पॉलिसीत शोधा.",
    },
}

# What to ask the insurer in writing. These are requests, not findings.
_QUESTIONS: Dict[str, Dict[str, str]] = {
    "committee": {
        "en": (
            "Please confirm that the Product Management Committee, or its three-member Claims Review Committee, approved any "
            f"repudiation ({CIRCULAR}, Chapter I, paragraph 17(a))."
        ),
        "hi": (
            "कृपया पुष्टि करें कि किसी भी निरस्तीकरण को पीएमसी या उसकी तीन-सदस्यीय दावा समीक्षा समिति ने अनुमोदित किया "
            f"({CIRCULAR}, अध्याय I, पैरा 17(a))।"
        ),
        "mr": (
            "कोणताही नकार पीएमसी किंवा तिच्या तीन-सदस्यीय दावा पुनरावलोकन समितीने मंजूर केल्याची कृपया पुष्टी करा "
            f"({CIRCULAR}, प्रकरण I, परिच्छेद 17(a))."
        ),
    },
    "terms": {
        "en": f"Please state in writing the specific policy terms and conditions relied on ({CIRCULAR}, Chapter I, paragraph 17(b)).",
        "hi": f"कृपया जिन विशिष्ट पॉलिसी शर्तों पर निर्णय आधारित है, उन्हें लिखित में बताएँ ({CIRCULAR}, अध्याय I, पैरा 17(b))।",
        "mr": f"निर्णय ज्या विशिष्ट पॉलिसी अटींवर आधारित आहे त्या कृपया लेखी कळवा ({CIRCULAR}, प्रकरण I, परिच्छेद 17(b)).",
    },
    "terms_before_2024": {
        "en": "Please state in writing the specific policy terms and conditions relied on.",
        "hi": "कृपया जिन विशिष्ट पॉलिसी शर्तों पर निर्णय आधारित है, उन्हें लिखित में बताएँ।",
        "mr": "निर्णय ज्या विशिष्ट पॉलिसी अटींवर आधारित आहे त्या कृपया लेखी कळवा.",
    },
    "delay_guidance": {
        "en": (
            f"IRDAI circular {DELAY_CIRCULAR} tells insurers to follow its 20 September 2011 guidance on delayed intimation and "
            "documents. Please explain how that guidance was applied."
        ),
        "hi": (
            f"IRDAI परिपत्र {DELAY_CIRCULAR} बीमाकर्ताओं को देर से सूचना और दस्तावेज़ों पर 20 सितंबर 2011 के मार्गदर्शन का पालन "
            "करने को कहता है। कृपया बताएँ कि वह मार्गदर्शन कैसे लागू किया गया।"
        ),
        "mr": (
            f"IRDAI परिपत्रक {DELAY_CIRCULAR} विमा कंपन्यांना उशिरा सूचना व कागदपत्रांबाबत 20 सप्टेंबर 2011 च्या मार्गदर्शनाचे पालन "
            "करण्यास सांगते. ते मार्गदर्शन कसे लागू केले ते कृपया सांगा."
        ),
    },
    "necessity_basis": {
        "en": "Please state the clinical criteria you applied and the records you relied on to conclude that the treatment was not medically necessary, and who reviewed them.",
        "hi": "कृपया बताएँ कि उपचार को चिकित्सकीय रूप से आवश्यक न मानने के लिए आपने कौन-से चिकित्सीय मानदंड लागू किए, किन रिकॉर्ड पर भरोसा किया, और उन्हें किसने जाँचा।",
        "mr": "उपचार वैद्यकीयदृष्ट्या आवश्यक नव्हता या निष्कर्षासाठी तुम्ही कोणते वैद्यकीय निकष लावले, कोणत्या नोंदींवर अवलंबून राहिलात, आणि त्या कोणी तपासल्या ते कृपया सांगा.",
    },
    "exclusion_text": {
        "en": "Please quote the number and exact wording of the exclusion relied on, and explain how it applies to this treatment.",
        "hi": "कृपया जिस अपवर्जन पर निर्भरता है उसकी संख्या और सटीक शब्द उद्धृत करें, और बताएँ कि वह इस उपचार पर कैसे लागू होता है।",
        "mr": "ज्या अपवर्जनावर अवलंबून आहात त्याचा क्रमांक आणि नेमके शब्द उद्धृत करा, आणि ते या उपचाराला कसे लागू होते ते सांगा.",
    },
    "documents": {
        "en": f"Please say which documents were requested from the hospital ({CIRCULAR}, Chapter I, paragraph 17(c)).",
        "hi": f"कृपया बताएँ कि अस्पताल से कौन-से दस्तावेज़ माँगे गए ({CIRCULAR}, अध्याय I, पैरा 17(c))।",
        "mr": f"रुग्णालयाकडून कोणती कागदपत्रे मागितली ते कृपया सांगा ({CIRCULAR}, प्रकरण I, परिच्छेद 17(c)).",
    },
}

_CIRCULAR_NAME = {
    "en": f"IRDAI Master Circular on Health Insurance Business, {CIRCULAR} (29 May 2024)",
    "hi": f"IRDAI स्वास्थ्य बीमा व्यवसाय मास्टर परिपत्र, {CIRCULAR} (29 मई 2024)",
    "mr": f"IRDAI आरोग्य विमा व्यवसाय मास्टर परिपत्रक, {CIRCULAR} (29 मे 2024)",
}

# Provisions a ground may rest on: language -> the RegulatoryViolation fields.
_VIOLATIONS: Dict[str, Dict[str, Dict[str, str]]] = {
    "moratorium": {
        "en": {
            "clause_reference": "Chapter I, paragraph 13 (Moratorium Period)",
            "violation_summary": "The claim is contested for non-disclosure after 60 months of continuous coverage, and as I read the insurer's letter it alleges no fraud.",
            "legal_remedy": "Ask the insurer to withdraw this ground and reassess the claim.",
        },
        "hi": {
            "clause_reference": "अध्याय I, पैरा 13 (मोरेटोरियम अवधि)",
            "violation_summary": "60 महीनों के निरंतर बीमा के बाद, जानकारी न देने के आधार पर दावे का विरोध किया गया है, और मेरी समझ में बीमा कंपनी के पत्र में धोखाधड़ी का आरोप नहीं है।",
            "legal_remedy": "बीमाकर्ता से यह आधार वापस लेने और दावे का पुनर्मूल्यांकन करने को कहें।",
        },
        "mr": {
            "clause_reference": "प्रकरण I, परिच्छेद 13 (मोरेटोरियम कालावधी)",
            "violation_summary": "60 महिन्यांच्या सलग विमा संरक्षणानंतर माहिती न दिल्याच्या कारणावरून दाव्याला विरोध केला आहे, आणि माझ्या समजुतीनुसार विमा कंपनीच्या पत्रात फसवणुकीचा आरोप नाही.",
            "legal_remedy": "विमा कंपनीला हे कारण मागे घेऊन दाव्याचे पुनर्मूल्यांकन करण्यास सांगा.",
        },
    },
    "unnamed_terms": {
        "en": {
            "clause_reference": "Chapter I, paragraph 17(b) (Settlement of Claims)",
            "violation_summary": "The decision was communicated without reference to specific policy terms.",
            "legal_remedy": "Ask for the specific terms and conditions relied on and a fresh written decision.",
        },
        "hi": {
            "clause_reference": "अध्याय I, पैरा 17(b) (दावों का निपटान)",
            "violation_summary": "निर्णय पॉलिसी की विशिष्ट शर्तों के संदर्भ के बिना बताया गया।",
            "legal_remedy": "जिन विशिष्ट शर्तों पर निर्भरता है वे और नया लिखित निर्णय माँगें।",
        },
        "mr": {
            "clause_reference": "प्रकरण I, परिच्छेद 17(b) (दाव्यांचा निपटारा)",
            "violation_summary": "पॉलिसीच्या विशिष्ट अटींचा संदर्भ न देता निर्णय कळवला.",
            "legal_remedy": "ज्या विशिष्ट अटींवर अवलंबून आहात त्या आणि नवीन लेखी निर्णय मागा.",
        },
    },
}

for _words in (rejection_wording, charges_and_limits_wording):
    _GROUNDS.update(_words.GROUNDS)
    _INFORMATION.update(_words.INFORMATION)
    _QUESTIONS.update(_words.QUESTIONS)
    _VIOLATIONS.update(_words.VIOLATIONS)
_INFORMATION.update(letter_facts_wording.INFORMATION)

GROUND_KEYS = tuple(_GROUNDS)
INFORMATION_KEYS = tuple(_INFORMATION)
QUESTION_KEYS = tuple(_QUESTIONS)
VIOLATION_KEYS = tuple(_VIOLATIONS)


def normalise_language(language: str) -> str:
    """``"hi"``/``"mr"`` when asked (any case), otherwise English, like the drafters."""
    lang = (language or "en").lower()
    return lang if lang in LANGUAGES else "en"


def grounds(key: str, language: str, **params: object) -> str:
    return _GROUNDS[key][normalise_language(language)].format(**params)


def information(key: str, language: str, **params: object) -> str:
    text = _INFORMATION[key][normalise_language(language)]
    return text.format(**params) if params else text


def question(key: str, language: str) -> str:
    return _QUESTIONS[key][normalise_language(language)]


def type_names(categories: List[str], language: str) -> str:
    """The forms' names of these rejection types, one after another."""
    return "; ".join(letter_facts_wording.TYPE_NAMES[c][normalise_language(language)] for c in categories)


def clause_line(clause: str, language: str) -> str:
    return letter_facts_wording.CLAUSE_LINE[normalise_language(language)].format(clause=clause)


def circular_name(language: str) -> str:
    return _CIRCULAR_NAME[normalise_language(language)]


def violation(key: str, language: str) -> Dict[str, str]:
    lang = normalise_language(language)
    return {"statute_or_circular": _CIRCULAR_NAME[lang], **_VIOLATIONS[key][lang]}
