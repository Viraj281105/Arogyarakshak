"""
Wording of the hearing sheet (plan item I6, ADR-076): headings, and questions the person may be asked.

The questions are the team's own list, not an official one, and the sheet says so. They ask; they never suggest an answer. Rule
numbers are those of the Insurance Ombudsman Rules, 2017 (data/legal_sources/README.md). Hindi and Marathi are UNREVIEWED
engineering-team text (NEEDS NATIVE-SPEAKER QA, #37).
"""

from typing import Dict

from bimanyay.dispute_wording import Texts

HEADINGS: Texts = {
    "title": {"en": "My notes for the Insurance Ombudsman hearing", "hi": "बीमा लोकपाल की सुनवाई के लिए मेरे नोट्स", "mr": "विमा लोकपालाच्या सुनावणीसाठी माझ्या नोंदी"},
    "about": {
        "en": "Made on {today} from facts I checked myself. For my own use. This is not legal advice and does not say how the case will end.",
        "hi": "{today} को उन तथ्यों से बनाया गया जिन्हें मैंने स्वयं जाँचा। केवल मेरे उपयोग के लिए। यह कानूनी सलाह नहीं है और यह नहीं बताता कि मामला कैसे समाप्त होगा।",
        "mr": "{today} रोजी मी स्वतः तपासलेल्या तथ्यांवरून तयार केले. फक्त माझ्या वापरासाठी. हा कायदेशीर सल्ला नाही आणि प्रकरणाचा शेवट कसा होईल हे यात सांगितलेले नाही.",
    },
    "case": {"en": "The case", "hi": "मामला", "mr": "प्रकरण"},
    "happened": {"en": "What happened", "hi": "क्या हुआ", "mr": "काय घडले"},
    "money": {"en": "The money", "hi": "राशि", "mr": "रक्कम"},
    "reason": {"en": "The insurer's reason", "hi": "बीमा कंपनी का कारण", "mr": "विमा कंपनीचे कारण"},
    "answer": {"en": "My answer", "hi": "मेरा उत्तर", "mr": "माझे उत्तर"},
    "papers": {"en": "My papers, in this order", "hi": "मेरे कागज़, इसी क्रम में", "mr": "माझी कागदपत्रे, याच क्रमाने"},
    "missing": {"en": "Not there yet: {papers}", "hi": "अभी नहीं मिले: {papers}", "mr": "अजून मिळाले नाहीत: {papers}"},
    "no_papers": {"en": "I have not ticked any paper yet.", "hi": "मैंने अभी कोई कागज़ नहीं चुना है।", "mr": "मी अजून कोणतेही कागदपत्र निवडलेले नाही."},
    "questions": {
        "en": "Questions I may be asked (a list by ArogyaRakshak, not an official one)",
        "hi": "मुझसे ये सवाल पूछे जा सकते हैं (यह सूची ArogyaRakshak की है, आधिकारिक नहीं)",
        "mr": "मला हे प्रश्न विचारले जाऊ शकतात (ही यादी ArogyaRakshak ची आहे, अधिकृत नाही)",
    },
    "hearing": {
        "en": "Both sides are heard before the decision (rule 15(4)). I can ask for a hearing by video (rule 15(5)). Rules: Insurance Ombudsman Rules, 2017.",
        "hi": "निर्णय से पहले दोनों पक्षों को सुना जाता है (नियम 15(4))। मैं वीडियो से सुनवाई माँग सकता/सकती हूँ (नियम 15(5))। नियम: बीमा लोकपाल नियम, 2017।",
        "mr": "निर्णयापूर्वी दोन्ही बाजू ऐकल्या जातात (नियम 15(4)). मी व्हिडिओद्वारे सुनावणी मागू शकतो/शकते (नियम 15(5)). नियम: विमा लोकपाल नियम, 2017.",
    },
}

LINES: Texts = {
    "insurer": {"en": "Insurer: {insurer}. Policy: {policy}.", "hi": "बीमा कंपनी: {insurer}। पॉलिसी: {policy}।", "mr": "विमा कंपनी: {insurer}. पॉलिसी: {policy}."},
    "claim": {"en": "Claim number: {claim}.", "hi": "दावा संख्या: {claim}।", "mr": "दावा क्रमांक: {claim}."},
    "treatment": {"en": "Treatment for: {diagnosis}.", "hi": "उपचार: {diagnosis}।", "mr": "उपचार: {diagnosis}."},
    "claimed": {"en": "Claimed: INR {amount}", "hi": "दावा: ₹{amount}", "mr": "दावा: ₹{amount}"},
    "paid": {"en": "Paid: INR {amount}", "hi": "चुकाया गया: ₹{amount}", "mr": "दिलेली रक्कम: ₹{amount}"},
    "disputed": {"en": "In dispute: INR {amount}", "hi": "विवादित: ₹{amount}", "mr": "वादातील रक्कम: ₹{amount}"},
    "first_reason": {"en": "First letter: \"{reason}\"", "hi": "पहला पत्र: \"{reason}\"", "mr": "पहिले पत्र: \"{reason}\""},
    "new_reason": {"en": "New reason, in its answer: \"{reason}\"", "hi": "उत्तर में नया कारण: \"{reason}\"", "mr": "उत्तरात नवीन कारण: \"{reason}\""},
    "one_reason": {"en": "\"{reason}\"", "hi": "\"{reason}\"", "mr": "\"{reason}\""},
    "shortened": {"en": " [the rest is in the letter]", "hi": " [बाकी पत्र में है]", "mr": " [उरलेले पत्रात आहे]"},
    "rule": {"en": "Rule: {rule}", "hi": "नियम: {rule}", "mr": "नियम: {rule}"},
    "no_ground": {
        "en": "Our rules found no ground for this reason. My own words: ______________________________________________",
        "hi": "हमारे नियमों में इस कारण के विरुद्ध कोई आधार नहीं मिला। मेरे अपने शब्द: ______________________________________",
        "mr": "आमच्या नियमांत या कारणाविरुद्ध कोणताही आधार सापडला नाही. माझे स्वतःचे शब्द: ____________________________________",
    },
    "earlier_answer": {"en": "To the first reason: {rule}", "hi": "पहले कारण पर: {rule}", "mr": "पहिल्या कारणाबाबत: {rule}"},
}

# Asked in any case, in this order.
COMMON: Dict[str, Dict[str, str]] = {
    "when": {
        "en": "When did you complain to the insurer, and which paper shows the date?",
        "hi": "आपने बीमा कंपनी से कब शिकायत की, और कौन-सा कागज़ तारीख़ दिखाता है?",
        "mr": "तुम्ही विमा कंपनीकडे कधी तक्रार केली, आणि कोणते कागदपत्र तारीख दाखवते?",
    },
    "disagree": {
        "en": "Which part of the insurer's answer do you not accept, and why?",
        "hi": "बीमा कंपनी के उत्तर का कौन-सा हिस्सा आपको स्वीकार नहीं है, और क्यों?",
        "mr": "विमा कंपनीच्या उत्तरातील कोणता भाग तुम्हाला मान्य नाही, आणि का?",
    },
    "amount": {
        "en": "How is the disputed amount made up? Which bills show it?",
        "hi": "विवादित राशि किन चीज़ों से बनी है? कौन-से बिल इसे दिखाते हैं?",
        "mr": "वादातील रक्कम कशाकशाची आहे? कोणती बिले ती दाखवतात?",
    },
    "elsewhere": {
        "en": "Is the same matter with a court, consumer commission or arbitrator?",
        "hi": "क्या यही मामला किसी अदालत, उपभोक्ता आयोग या मध्यस्थ के पास है?",
        "mr": "हेच प्रकरण न्यायालय, ग्राहक आयोग किंवा लवादाकडे आहे का?",
    },
}
SILENT: Dict[str, str] = {
    "en": "How do you know the insurer received your complaint?",
    "hi": "आपको कैसे पता कि बीमा कंपनी को आपकी शिकायत मिली?",
    "mr": "विमा कंपनीला तुमची तक्रार मिळाली हे तुम्हाला कसे माहीत?",
}

BY_TYPE: Texts = {
    "PED_NON_DISCLOSURE": {
        "en": "When was the condition first found, and what did you write about it on the proposal form?",
        "hi": "बीमारी का पहली बार पता कब चला, और प्रस्ताव फ़ॉर्म में आपने उसके बारे में क्या लिखा था?",
        "mr": "आजार पहिल्यांदा कधी आढळला, आणि प्रस्ताव अर्जात तुम्ही त्याबद्दल काय लिहिले होते?",
    },
    "WAITING_PERIOD": {
        "en": "When did the policy begin, was it renewed without a break, and what caused the treatment?",
        "hi": "पॉलिसी कब शुरू हुई, क्या वह बिना रुकावट नवीनीकृत हुई, और उपचार किस कारण से हुआ?",
        "mr": "पॉलिसी कधी सुरू झाली, ती खंड न पडता नूतनीकृत झाली का, आणि उपचार कशामुळे करावे लागले?",
    },
    "ROOM_RENT_CAPPING": {
        "en": "Which room did you stay in, what did it cost per day, and what limit does your policy state?",
        "hi": "आप किस कमरे में रहे, उसका रोज़ का शुल्क क्या था, और आपकी पॉलिसी में क्या सीमा लिखी है?",
        "mr": "तुम्ही कोणत्या खोलीत राहिलात, तिचे रोजचे शुल्क किती होते, आणि तुमच्या पॉलिसीत कोणती मर्यादा लिहिली आहे?",
    },
    "NON_PAYABLE_ITEMS": {
        "en": "Which items were deducted, and what were they used for?",
        "hi": "कौन-सी मदें काटी गईं, और वे किस काम आईं?",
        "mr": "कोणत्या बाबी कापल्या, आणि त्या कशासाठी वापरल्या?",
    },
    "MISSING_DOCUMENTS": {
        "en": "Which papers did the insurer say were missing, and when did you or the hospital send them?",
        "hi": "बीमा कंपनी ने कौन-से कागज़ न मिलने की बात कही, और आपने या अस्पताल ने वे कब भेजे?",
        "mr": "कोणती कागदपत्रे मिळाली नाहीत असे विमा कंपनीने सांगितले, आणि तुम्ही किंवा रुग्णालयाने ती कधी पाठवली?",
    },
    "DELAYED_INTIMATION": {
        "en": "When was the insurer told about the admission, by whom, and why not earlier?",
        "hi": "बीमा कंपनी को भर्ती की सूचना कब और किसने दी, और पहले क्यों नहीं दी गई?",
        "mr": "दाखल झाल्याची माहिती विमा कंपनीला कधी आणि कोणी दिली, आणि आधी का दिली नाही?",
    },
    "INVESTIGATION_ONLY": {
        "en": "Why were you admitted, and what treatment was given besides tests?",
        "hi": "आपको भर्ती क्यों किया गया, और जाँचों के अलावा क्या उपचार दिया गया?",
        "mr": "तुम्हाला दाखल का केले, आणि तपासण्यांशिवाय कोणते उपचार दिले?",
    },
    "NOT_MEDICALLY_NECESSARY": {
        "en": "What did the treating doctor write about the need for the treatment, and where?",
        "hi": "इलाज करने वाले चिकित्सक ने उपचार की ज़रूरत के बारे में क्या और कहाँ लिखा है?",
        "mr": "उपचार करणाऱ्या वैद्यकीय व्यावसायिकांनी उपचाराच्या गरजेबद्दल काय आणि कुठे लिहिले आहे?",
    },
    "EXCLUSION_CLAUSE": {
        "en": "Which clause does the insurer use, and what does it say in your policy?",
        "hi": "बीमा कंपनी किस खंड का उपयोग कर रही है, और आपकी पॉलिसी में उसके शब्द क्या हैं?",
        "mr": "विमा कंपनी कोणते कलम वापरत आहे, आणि तुमच्या पॉलिसीत ते काय सांगते?",
    },
    "SUB_LIMIT_OR_COPAY": {
        "en": "Which limit or co-payment does the policy state, and how did the insurer calculate the deduction?",
        "hi": "पॉलिसी में कौन-सी सीमा या सह-भुगतान लिखा है, और बीमा कंपनी ने कटौती कैसे निकाली?",
        "mr": "पॉलिसीत कोणती मर्यादा किंवा सह-पेमेंट लिहिले आहे, आणि विमा कंपनीने कपात कशी काढली?",
    },
    "REASONABLE_CHARGES": {
        "en": "Which charges were reduced, and what did the insurer compare them with?",
        "hi": "कौन-से शुल्क घटाए गए, और बीमा कंपनी ने उनकी तुलना किससे की?",
        "mr": "कोणते शुल्क कमी केले, आणि विमा कंपनीने त्यांची तुलना कशाशी केली?",
    },
    "CASHLESS_REFUSED": {
        "en": "When was cashless treatment refused, and when did you send the claim for repayment?",
        "hi": "कैशलेस उपचार कब मना किया गया, और पैसे वापस पाने का दावा आपने कब भेजा?",
        "mr": "कॅशलेस उपचार कधी नाकारले, आणि पैसे परत मिळवण्याचा दावा तुम्ही कधी पाठवला?",
    },
}
NEW_REASON: Dict[str, str] = {
    "en": "The insurer changed its reason. What do you say to the first one, and what to the new one?",
    "hi": "बीमा कंपनी ने कारण बदला है। पहले कारण पर आपका क्या कहना है, और नए पर क्या?",
    "mr": "विमा कंपनीने कारण बदलले आहे. पहिल्या कारणाबाबत तुमचे म्हणणे काय, आणि नवीन कारणाबाबत काय?",
}
