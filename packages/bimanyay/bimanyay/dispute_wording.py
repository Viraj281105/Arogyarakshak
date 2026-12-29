"""
Wording of the dispute after the first complaint: next steps, the Ombudsman's conditions, papers and offices (ADR-076).

Citations are to the Insurance Ombudsman Rules, 2017 as amended to 9 November 2023 and to IRDAI's circular 117/9/2024; the files
and pages are in data/legal_sources/README.md. Hindi and Marathi are UNREVIEWED engineering-team text (NEEDS NATIVE-SPEAKER QA,
#37). Dates stay in the form YYYY-MM-DD. Nothing here says how a case will end.
"""

from typing import Dict

from bimanyay.catalogue import normalise_language

Texts = Dict[str, Dict[str, str]]

STEPS: Texts = {
    "SEND_COMPLAINT": {
        "en": "Send your written complaint to the insurer's grievance officer",
        "hi": "बीमा कंपनी के शिकायत अधिकारी को अपनी लिखित शिकायत भेजें",
        "mr": "विमा कंपनीच्या तक्रार अधिकाऱ्याला तुमची लेखी तक्रार पाठवा",
    },
    "WAIT_FOR_INSURER": {
        "en": "Wait for the insurer's answer",
        "hi": "बीमा कंपनी के उत्तर की प्रतीक्षा करें",
        "mr": "विमा कंपनीच्या उत्तराची वाट पाहा",
    },
    "BIMA_BHAROSA": {
        "en": "Register the complaint on IRDAI's Bima Bharosa portal",
        "hi": "IRDAI के बीमा भरोसा पोर्टल पर शिकायत दर्ज करें",
        "mr": "IRDAI च्या बीमा भरोसा पोर्टलवर तक्रार नोंदवा",
    },
    "SEND_PAPERS": {
        "en": "Send the insurer the papers it asked for",
        "hi": "बीमा कंपनी को उसके माँगे हुए कागज़ भेजें",
        "mr": "विमा कंपनीने मागितलेली कागदपत्रे तिला पाठवा",
    },
    "SAY_IF_REASON_IS_NEW": {
        "en": "Say whether the insurer gave a new reason",
        "hi": "बताएँ कि क्या बीमा कंपनी ने नया कारण दिया है",
        "mr": "विमा कंपनीने नवीन कारण दिले आहे का ते सांगा",
    },
    "ANSWER_NEW_REASON": {
        "en": "Answer the insurer's new reason in writing",
        "hi": "बीमा कंपनी के नए कारण का लिखित उत्तर दें",
        "mr": "विमा कंपनीच्या नवीन कारणाला लेखी उत्तर द्या",
    },
    "ANSWER_QUESTIONS": {
        "en": "Answer the open questions about the Ombudsman",
        "hi": "लोकपाल के बारे में बाकी सवालों के उत्तर दें",
        "mr": "लोकपालाबद्दलच्या उरलेल्या प्रश्नांची उत्तरे द्या",
    },
    "OMBUDSMAN": {
        "en": "Complain to the Insurance Ombudsman",
        "hi": "बीमा लोकपाल के पास शिकायत करें",
        "mr": "विमा लोकपालाकडे तक्रार करा",
    },
    "OMBUDSMAN_LATE": {
        "en": "Complain to the Insurance Ombudsman now, and explain the delay",
        "hi": "बीमा लोकपाल के पास अभी शिकायत करें और देरी का कारण बताएँ",
        "mr": "विमा लोकपालाकडे आता तक्रार करा आणि उशिराचे कारण सांगा",
    },
    "SEND_REPAYMENT_CLAIM": {
        "en": "Send a claim for repayment, or ask the Ombudsman's office first",
        "hi": "पैसे वापस पाने का दावा भेजें, या पहले लोकपाल के कार्यालय से पूछें",
        "mr": "पैसे परत मिळवण्याचा दावा पाठवा, किंवा आधी लोकपालाच्या कार्यालयात विचारा",
    },
    "OTHER_CASE_RUNNING": {
        "en": "Continue where the case already is",
        "hi": "मामला जहाँ पहले से है, वहीं आगे बढ़ाएँ",
        "mr": "प्रकरण जिथे आधीच आहे तिथेच पुढे न्या",
    },
    "CHECK_PAYMENT": {
        "en": "Check that the full amount reached you",
        "hi": "जाँचें कि पूरी राशि आपको मिल गई है",
        "mr": "पूर्ण रक्कम तुम्हाला मिळाली का ते तपासा",
    },
}

WHY: Texts = {
    "SEND_COMPLAINT": {
        "en": "Every later step starts from this complaint. A phone call is not enough: write a letter, an email or use the insurer's website, and keep proof of the date.",
        "hi": "आगे का हर कदम इसी शिकायत से शुरू होता है। केवल फ़ोन करना काफ़ी नहीं: पत्र या ईमेल लिखें, या बीमा कंपनी की वेबसाइट से भेजें, और तारीख़ का प्रमाण रखें।",
        "mr": "पुढची प्रत्येक पायरी याच तक्रारीपासून सुरू होते. फक्त फोन करणे पुरेसे नाही: पत्र किंवा ईमेल लिहा, किंवा विमा कंपनीच्या वेबसाइटवरून पाठवा, आणि तारखेचा पुरावा ठेवा.",
    },
    "WAIT_FOR_INSURER": {
        "en": "IRDAI gives the insurer 14 days to resolve a complaint. They are counted here from the day you sent it.",
        "hi": "IRDAI शिकायत का समाधान करने के लिए बीमा कंपनी को 14 दिन देता है। यहाँ वे आपके भेजने के दिन से गिने गए हैं।",
        "mr": "तक्रारीचे निराकरण करण्यासाठी IRDAI विमा कंपनीला 14 दिवस देते. इथे ते तुम्ही पाठवलेल्या दिवसापासून मोजले आहेत.",
    },
    "BIMA_BHAROSA": {
        "en": "The insurer's 14 days are over and you have no answer. You can complain on the portal now. The Ombudsman can take the case only after one month without an answer.",
        "hi": "बीमा कंपनी के 14 दिन पूरे हो गए और आपको उत्तर नहीं मिला। आप अब पोर्टल पर शिकायत कर सकते हैं। लोकपाल मामला तभी ले सकते हैं जब एक महीने तक उत्तर न मिले।",
        "mr": "विमा कंपनीचे 14 दिवस संपले आणि तुम्हाला उत्तर मिळालेले नाही. तुम्ही आता पोर्टलवर तक्रार करू शकता. एक महिना उत्तर न मिळाल्यावरच लोकपाल प्रकरण घेऊ शकतात.",
    },
    "SEND_PAPERS": {
        "en": "A request for papers is not a decision. Send what you have, say what you are still getting, and ask for a decision in writing. IRDAI's circular of 5 September 2024 says no claim may be rejected because papers are missing.",
        "hi": "कागज़ माँगना निर्णय नहीं है। जो आपके पास है वह भेजें, जो अभी आना है वह बताएँ, और लिखित निर्णय माँगें। IRDAI के 5 सितंबर 2024 के परिपत्र के अनुसार कागज़ न होने के कारण कोई दावा अस्वीकार नहीं किया जा सकता।",
        "mr": "कागदपत्रे मागणे म्हणजे निर्णय नव्हे. तुमच्याकडे आहे ते पाठवा, काय अजून मिळवत आहात ते सांगा, आणि लेखी निर्णय मागा. IRDAI च्या 5 सप्टेंबर 2024 च्या परिपत्रकानुसार कागदपत्रे नाहीत म्हणून कोणताही दावा नाकारता येत नाही.",
    },
    "SAY_IF_REASON_IS_NEW": {
        "en": "The reason you typed now is not the one from the first letter. A new reason needs its own answer and its own papers, so we do not mix the two.",
        "hi": "आपने अब जो कारण लिखा है वह पहले पत्र वाला नहीं है। नए कारण का अपना उत्तर और अपने कागज़ चाहिए, इसलिए हम दोनों को नहीं मिलाते।",
        "mr": "तुम्ही आता लिहिलेले कारण पहिल्या पत्रातले नाही. नवीन कारणाला स्वतंत्र उत्तर आणि स्वतंत्र कागदपत्रे लागतात, म्हणून आम्ही दोन्ही एकत्र करत नाही.",
    },
    "ANSWER_NEW_REASON": {
        "en": "Your complaint did not answer this reason, because you did not know it. Answering it first is our suggestion, not a rule: the insurer has refused, so you may also go to the Ombudsman now.",
        "hi": "आपकी शिकायत में इस कारण का उत्तर नहीं था, क्योंकि आपको यह पता नहीं था। पहले इसका उत्तर देना हमारा सुझाव है, नियम नहीं: बीमा कंपनी मना कर चुकी है, इसलिए आप अभी लोकपाल के पास भी जा सकते हैं।",
        "mr": "तुमच्या तक्रारीत या कारणाचे उत्तर नव्हते, कारण ते तुम्हाला माहीत नव्हते. आधी याचे उत्तर देणे ही आमची सूचना आहे, नियम नाही: विमा कंपनीने नाकारले आहे, त्यामुळे तुम्ही आताच लोकपालाकडेही जाऊ शकता.",
    },
    "ANSWER_QUESTIONS": {
        "en": "Your answers decide whether the Ombudsman can take the case. Until then we do not say yes.",
        "hi": "आपके उत्तर तय करेंगे कि लोकपाल मामला ले सकते हैं या नहीं। तब तक हम हाँ नहीं कहते।",
        "mr": "लोकपाल प्रकरण घेऊ शकतात का हे तुमच्या उत्तरांवर ठरेल. तोपर्यंत आम्ही हो म्हणत नाही.",
    },
    "OMBUDSMAN": {
        "en": "On what you told us, the conditions in the Ombudsman Rules are met. The Ombudsman's office decides whether to take the case.",
        "hi": "आपने जो बताया उसके अनुसार लोकपाल नियमों की शर्तें पूरी हैं। मामला लेना है या नहीं, यह लोकपाल का कार्यालय तय करता है।",
        "mr": "तुम्ही सांगितलेल्यानुसार लोकपाल नियमांतील अटी पूर्ण होतात. प्रकरण घ्यायचे की नाही हे लोकपालाचे कार्यालय ठरवते.",
    },
    "OMBUDSMAN_LATE": {
        "en": "The one year in rule 14(3)(b) is over on the dates you gave. The Ombudsman may still accept a late complaint after hearing the insurer (rule 14(4)). Write down why it is late.",
        "hi": "आपकी दी तारीख़ों के अनुसार नियम 14(3)(b) का एक वर्ष पूरा हो चुका है। बीमा कंपनी की बात सुनकर लोकपाल देर से की गई शिकायत भी स्वीकार कर सकते हैं (नियम 14(4))। लिखें कि देरी क्यों हुई।",
        "mr": "तुम्ही दिलेल्या तारखांनुसार नियम 14(3)(b) मधील एक वर्ष संपले आहे. विमा कंपनीचे म्हणणे ऐकून लोकपाल उशिरा केलेली तक्रारही स्वीकारू शकतात (नियम 14(4)). उशीर का झाला ते लिहा.",
    },
    "SEND_REPAYMENT_CLAIM": {
        "en": "Only cashless treatment was refused so far. The Ombudsman Rules speak of refused claims, so a claim for repayment makes the path clear.",
        "hi": "अब तक केवल कैशलेस उपचार मना हुआ है। लोकपाल नियम दावे की अस्वीकृति की बात करते हैं, इसलिए पैसे वापस पाने का दावा भेजने से रास्ता साफ़ होता है।",
        "mr": "आतापर्यंत फक्त कॅशलेस उपचार नाकारला आहे. लोकपाल नियम नाकारलेल्या दाव्यांबद्दल बोलतात, म्हणून पैसे परत मिळवण्याचा दावा पाठवल्यास मार्ग स्पष्ट होतो.",
    },
    "OTHER_CASE_RUNNING": {
        "en": "The Ombudsman cannot take a matter that a court, consumer commission or arbitrator has or has decided (rule 14(5)). Ask there, or at a legal aid centre, what you can still do.",
        "hi": "जो मामला किसी अदालत, उपभोक्ता आयोग या मध्यस्थ के पास है या जिस पर वे निर्णय दे चुके हैं, उसे लोकपाल नहीं ले सकते (नियम 14(5))। आगे क्या हो सकता है, यह वहीं या किसी कानूनी सहायता केंद्र में पूछें।",
        "mr": "जे प्रकरण न्यायालय, ग्राहक आयोग किंवा लवादाकडे आहे किंवा ज्यावर त्यांनी निर्णय दिला आहे, ते लोकपाल घेऊ शकत नाहीत (नियम 14(5)). पुढे काय करता येईल ते तिथेच किंवा कायदेशीर मदत केंद्रात विचारा.",
    },
    "CHECK_PAYMENT": {
        "en": "Compare the money received with the amount that was refused, and keep the insurer's message. If something is missing, come back and choose \"paid part of it\".",
        "hi": "मिली हुई राशि की तुलना अस्वीकृत राशि से करें और बीमा कंपनी का संदेश संभालकर रखें। कुछ कम हो तो वापस आकर \"कुछ हिस्सा चुकाया\" चुनें।",
        "mr": "मिळालेल्या पैशांची नाकारलेल्या रकमेशी तुलना करा आणि विमा कंपनीचा संदेश जपून ठेवा. काही कमी असल्यास परत येऊन \"काही भाग दिला\" निवडा.",
    },
}

# What the date of a step is.
ON_MEANS: Texts = {
    "answer_due": {
        "en": "Last of the insurer's 14 days",
        "hi": "बीमा कंपनी के 14 दिनों का आख़िरी दिन",
        "mr": "विमा कंपनीच्या 14 दिवसांपैकी शेवटचा दिवस",
    },
    "ombudsman_opens": {
        "en": "First day the Ombudsman can take the case, if there is still no answer",
        "hi": "पहला दिन जब लोकपाल मामला ले सकते हैं, अगर तब भी उत्तर न मिले",
        "mr": "तोपर्यंत उत्तर न आल्यास लोकपाल प्रकरण घेऊ शकतील असा पहिला दिवस",
    },
    "file_by": {
        "en": "Last day of the one year for the Ombudsman",
        "hi": "लोकपाल के लिए एक वर्ष का आख़िरी दिन",
        "mr": "लोकपालासाठीच्या एका वर्षाचा शेवटचा दिवस",
    },
    "year_ended": {
        "en": "The one year ended on this day",
        "hi": "एक वर्ष इस दिन पूरा हुआ",
        "mr": "एक वर्ष या दिवशी संपले",
    },
    "papers_wanted_by": {
        "en": "Date you say the insurer gave for the papers",
        "hi": "आपके अनुसार कागज़ों के लिए बीमा कंपनी की दी हुई तारीख़",
        "mr": "तुमच्या म्हणण्यानुसार कागदपत्रांसाठी विमा कंपनीने दिलेली तारीख",
    },
}

# condition_state -> text. The rule numbers stand beside the text on the screen.
CONDITIONS: Texts = {
    "complaint_met": {
        "en": "You complained to the insurer in writing on {sent}.",
        "hi": "आपने {sent} को बीमा कंपनी से लिखित शिकायत की।",
        "mr": "तुम्ही {sent} रोजी विमा कंपनीकडे लेखी तक्रार केली.",
    },
    "complaint_unknown": {
        "en": "First you must complain to the insurer in writing. On which date did you send that complaint? If you have not, send it now.",
        "hi": "पहले बीमा कंपनी से लिखित शिकायत करना ज़रूरी है। आपने वह शिकायत किस तारीख़ को भेजी? नहीं भेजी है तो अभी भेजें।",
        "mr": "आधी विमा कंपनीकडे लेखी तक्रार करणे आवश्यक आहे. ती तक्रार तुम्ही कोणत्या तारखेला पाठवली? पाठवली नसल्यास आता पाठवा.",
    },
    "answer_met": {
        "en": "The insurer answered on {on} and you do not accept the answer.",
        "hi": "बीमा कंपनी ने {on} को उत्तर दिया और आप उससे सहमत नहीं हैं।",
        "mr": "विमा कंपनीने {on} रोजी उत्तर दिले आणि ते तुम्हाला मान्य नाही.",
    },
    "answer_silent_met": {
        "en": "One month has passed without an answer. It is counted from the day you sent the complaint; if it reached the insurer later, count from that day.",
        "hi": "बिना उत्तर के एक महीना बीत चुका है। यह आपके शिकायत भेजने के दिन से गिना गया है; बीमा कंपनी को बाद में मिली हो तो उस दिन से गिनें।",
        "mr": "उत्तराशिवाय एक महिना उलटला आहे. तो तुम्ही तक्रार पाठवलेल्या दिवसापासून मोजला आहे; विमा कंपनीला ती नंतर मिळाली असल्यास त्या दिवसापासून मोजा.",
    },
    "answer_not_met": {
        "en": "The insurer has not answered, and one month has not passed. A complaint is possible from {opens}, or as soon as the insurer refuses.",
        "hi": "बीमा कंपनी ने उत्तर नहीं दिया है और एक महीना पूरा नहीं हुआ है। शिकायत {opens} से हो सकती है, या बीमा कंपनी के मना करते ही।",
        "mr": "विमा कंपनीने उत्तर दिलेले नाही आणि एक महिना पूर्ण झालेला नाही. {opens} पासून, किंवा विमा कंपनीने नाकारताच तक्रार करता येते.",
    },
    "answer_none_not_met": {
        "en": "The insurer must first refuse, or stay silent for one month after your complaint.",
        "hi": "पहले बीमा कंपनी मना करे, या आपकी शिकायत के बाद एक महीने तक चुप रहे।",
        "mr": "आधी विमा कंपनीने नाकारले पाहिजे, किंवा तुमच्या तक्रारीनंतर एक महिना उत्तर दिले नाही पाहिजे.",
    },
    "answer_papers_not_met": {
        "en": "The insurer asked for papers and has not decided. The Rules do not say whether such a request counts as a reply. If the insurer still does not decide, ask the Ombudsman's office.",
        "hi": "बीमा कंपनी ने कागज़ माँगे हैं, निर्णय नहीं दिया। नियम यह नहीं बताते कि ऐसी माँग उत्तर मानी जाएगी या नहीं। बीमा कंपनी फिर भी निर्णय न दे तो लोकपाल के कार्यालय से पूछें।",
        "mr": "विमा कंपनीने कागदपत्रे मागितली आहेत, निर्णय दिलेला नाही. अशी मागणी उत्तर मानली जाते का हे नियमांत सांगितलेले नाही. विमा कंपनीने तरीही निर्णय न दिल्यास लोकपालाच्या कार्यालयात विचारा.",
    },
    "answer_paid_note": {
        "en": "You said the insurer paid everything, so nothing is left to decide.",
        "hi": "आपने बताया कि बीमा कंपनी ने पूरी राशि चुका दी, इसलिए तय करने को कुछ नहीं बचा।",
        "mr": "विमा कंपनीने सर्व रक्कम दिली असे तुम्ही सांगितले, त्यामुळे ठरवण्यासारखे काही उरले नाही.",
    },
    "year_met": {
        "en": "The one year is not over. The last day is {by}.",
        "hi": "एक वर्ष पूरा नहीं हुआ है। आख़िरी दिन {by} है।",
        "mr": "एक वर्ष संपलेले नाही. शेवटचा दिवस {by} आहे.",
    },
    "year_not_met": {
        "en": "The one year ended on {by}. The Ombudsman may still accept the complaint if the delay is explained.",
        "hi": "एक वर्ष {by} को पूरा हो गया। देरी का कारण बताने पर लोकपाल फिर भी शिकायत स्वीकार कर सकते हैं।",
        "mr": "एक वर्ष {by} रोजी संपले. उशिराचे कारण सांगितल्यास लोकपाल तरीही तक्रार स्वीकारू शकतात.",
    },
    "court_met": {
        "en": "You said no court, consumer commission or arbitrator has or had this matter.",
        "hi": "आपने बताया कि यह मामला किसी अदालत, उपभोक्ता आयोग या मध्यस्थ के पास न है, न था।",
        "mr": "हे प्रकरण कोणत्याही न्यायालय, ग्राहक आयोग किंवा लवादाकडे नाही व नव्हते असे तुम्ही सांगितले.",
    },
    "court_not_met": {
        "en": "You said a court, consumer commission or arbitrator has or had this matter. The Ombudsman cannot take it.",
        "hi": "आपने बताया कि यह मामला किसी अदालत, उपभोक्ता आयोग या मध्यस्थ के पास है या था। लोकपाल इसे नहीं ले सकते।",
        "mr": "हे प्रकरण न्यायालय, ग्राहक आयोग किंवा लवादाकडे आहे किंवा होते असे तुम्ही सांगितले. लोकपाल ते घेऊ शकत नाहीत.",
    },
    "court_unknown": {
        "en": "Is the same matter before a court, consumer commission or arbitrator, or was it decided there?",
        "hi": "क्या यही मामला किसी अदालत, उपभोक्ता आयोग या मध्यस्थ के पास है, या वहाँ इसका निर्णय हो चुका है?",
        "mr": "हेच प्रकरण न्यायालय, ग्राहक आयोग किंवा लवादाकडे आहे का, किंवा तिथे त्याचा निर्णय झाला आहे का?",
    },
    "kind_met": {
        "en": "A claim that was refused fully or partly is something the Ombudsman handles.",
        "hi": "पूरी तरह या आंशिक रूप से अस्वीकृत दावा ऐसा विषय है जिसे लोकपाल देखते हैं।",
        "mr": "पूर्ण किंवा अंशतः नाकारलेला दावा हा लोकपाल हाताळतात असा विषय आहे.",
    },
    "kind_unknown": {
        "en": "Cashless treatment was refused, which is not yet a refused claim. Did you send a claim for repayment? The Rules name refused claims.",
        "hi": "कैशलेस उपचार मना हुआ है, यह अभी दावे की अस्वीकृति नहीं है। क्या आपने पैसे वापस पाने का दावा भेजा? नियमों में दावे की अस्वीकृति का उल्लेख है।",
        "mr": "कॅशलेस उपचार नाकारला आहे, हा अजून नाकारलेला दावा नाही. तुम्ही पैसे परत मिळवण्याचा दावा पाठवला का? नियमांत नाकारलेल्या दाव्यांचा उल्लेख आहे.",
    },
    "kind_note": {
        "en": "Only cashless treatment was refused and no claim for repayment was sent. The Rules name refused claims, so ask the office first, or send the claim for repayment.",
        "hi": "केवल कैशलेस उपचार मना हुआ और पैसे वापस पाने का दावा नहीं भेजा गया। नियमों में दावे की अस्वीकृति का उल्लेख है, इसलिए पहले कार्यालय से पूछें, या पैसे वापस पाने का दावा भेजें।",
        "mr": "फक्त कॅशलेस उपचार नाकारला आणि पैसे परत मिळवण्याचा दावा पाठवलेला नाही. नियमांत नाकारलेल्या दाव्यांचा उल्लेख आहे, म्हणून आधी कार्यालयात विचारा, किंवा पैसे परत मिळवण्याचा दावा पाठवा.",
    },
    "amount_met": {
        "en": "INR {denied} is in dispute. The Ombudsman can award up to INR 50 lakh, with expenses.",
        "hi": "₹{denied} पर विवाद है। लोकपाल खर्चों सहित ₹50 लाख तक दिला सकते हैं।",
        "mr": "₹{denied} बाबत वाद आहे. लोकपाल खर्चासह ₹50 लाखांपर्यंत रक्कम देऊ शकतात.",
    },
    "amount_note": {
        "en": "INR {denied} is in dispute, more than the INR 50 lakh the Ombudsman can award with expenses. The rest cannot be awarded there. Get legal advice before you choose.",
        "hi": "₹{denied} पर विवाद है, जो खर्चों सहित ₹50 लाख की उस सीमा से ज़्यादा है जितना लोकपाल दिला सकते हैं। बाकी राशि वहाँ नहीं मिल सकती। चुनने से पहले कानूनी सलाह लें।",
        "mr": "₹{denied} बाबत वाद आहे, जो लोकपाल खर्चासह देऊ शकतात त्या ₹50 लाखांपेक्षा जास्त आहे. उरलेली रक्कम तिथे मिळू शकत नाही. निवडण्यापूर्वी कायदेशीर सल्ला घ्या.",
    },
}

SUMMARY: Texts = {
    "CONDITIONS_MET": {
        "en": "The conditions we can check are met. The office decides.",
        "hi": "जो शर्तें हम जाँच सकते हैं वे पूरी हैं। निर्णय कार्यालय का है।",
        "mr": "आम्ही तपासू शकतो त्या अटी पूर्ण आहेत. निर्णय कार्यालयाचा आहे.",
    },
    "NOT_YET": {
        "en": "Not yet. Something must happen first.",
        "hi": "अभी नहीं। पहले कुछ और होना ज़रूरी है।",
        "mr": "अजून नाही. आधी काही गोष्टी होणे आवश्यक आहे.",
    },
    "NEEDS_ANSWERS": {
        "en": "We cannot say yet. A question is open.",
        "hi": "अभी नहीं कह सकते। एक सवाल का उत्तर बाकी है।",
        "mr": "अजून सांगता येत नाही. एका प्रश्नाचे उत्तर बाकी आहे.",
    },
    "LATE": {
        "en": "The one year is over. A late complaint needs a reason, and the Ombudsman may refuse it.",
        "hi": "एक वर्ष पूरा हो चुका है। देर से की गई शिकायत के लिए कारण चाहिए, और लोकपाल उसे अस्वीकार भी कर सकते हैं।",
        "mr": "एक वर्ष संपले आहे. उशिराच्या तक्रारीसाठी कारण लागते, आणि लोकपाल ती नाकारूही शकतात.",
    },
    "CANNOT": {
        "en": "The Ombudsman cannot take this matter.",
        "hi": "लोकपाल यह मामला नहीं ले सकते।",
        "mr": "लोकपाल हे प्रकरण घेऊ शकत नाहीत.",
    },
    "NOTHING_LEFT": {
        "en": "Nothing is left for the Ombudsman to decide.",
        "hi": "लोकपाल के तय करने के लिए कुछ नहीं बचा।",
        "mr": "लोकपालांनी ठरवण्यासारखे काही उरले नाही.",
    },
}

SAFER: Texts = {
    "first_letter": {
        "en": "If the year is counted from the insurer's first letter instead, it ends on {day}.",
        "hi": "यदि वर्ष बीमा कंपनी के पहले पत्र से गिना जाए, तो वह {day} को पूरा होता है।",
        "mr": "वर्ष विमा कंपनीच्या पहिल्या पत्रापासून मोजल्यास ते {day} रोजी संपते.",
    },
    "complaint": {
        "en": "If the year is counted from the day of your complaint instead, it ends on {day}.",
        "hi": "यदि वर्ष आपकी शिकायत के दिन से गिना जाए, तो वह {day} को पूरा होता है।",
        "mr": "वर्ष तुमच्या तक्रारीच्या दिवसापासून मोजल्यास ते {day} रोजी संपते.",
    },
    "ahead": {"en": "Complain before that day to be safe.", "hi": "सुरक्षित रहने के लिए उस दिन से पहले शिकायत करें।", "mr": "सुरक्षित राहण्यासाठी त्या दिवसापूर्वी तक्रार करा."},
    "past": {
        "en": "That day has passed. Say in the complaint from which day you count, and do not wait.",
        "hi": "वह दिन बीत चुका है। शिकायत में लिखें कि आप किस दिन से गिन रहे हैं, और देर न करें।",
        "mr": "तो दिवस उलटून गेला आहे. तुम्ही कोणत्या दिवसापासून मोजता ते तक्रारीत लिहा, आणि थांबू नका.",
    },
}

# Papers that come from the dispute itself. The others are in bimanyay.evidence.
PAPERS: Texts = {
    "my_complaint": {
        "en": "A copy of your complaint to the insurer",
        "hi": "बीमा कंपनी को भेजी आपकी शिकायत की प्रति",
        "mr": "विमा कंपनीला पाठवलेल्या तुमच्या तक्रारीची प्रत",
    },
    "proof_sent": {
        "en": "Proof of the day you sent it (email, postal receipt or complaint number)",
        "hi": "भेजने के दिन का प्रमाण (ईमेल, डाक की रसीद या शिकायत संख्या)",
        "mr": "पाठवल्याच्या दिवसाचा पुरावा (ईमेल, टपालाची पावती किंवा तक्रार क्रमांक)",
    },
    "insurer_answer": {
        "en": "The insurer's answer to your complaint",
        "hi": "आपकी शिकायत पर बीमा कंपनी का उत्तर",
        "mr": "तुमच्या तक्रारीवरील विमा कंपनीचे उत्तर",
    },
}

HOW_TO_GET: Texts = {
    "hospital": {
        "en": "Ask the hospital's records or billing desk for a copy, in writing.",
        "hi": "अस्पताल के रिकॉर्ड या बिलिंग विभाग से लिखित में प्रति माँगें।",
        "mr": "रुग्णालयाच्या नोंदी किंवा बिलिंग विभागाकडे लेखी प्रत मागा.",
    },
    "insurer": {
        "en": "Ask the insurer's grievance officer for it by email or letter.",
        "hi": "बीमा कंपनी के शिकायत अधिकारी से ईमेल या पत्र से माँगें।",
        "mr": "विमा कंपनीच्या तक्रार अधिकाऱ्याकडे ईमेलने किंवा पत्राने मागा.",
    },
    "treating_doctor": {
        "en": "Ask the doctor who treated you. The doctor writes and signs it; we do not draft it.",
        "hi": "जिन चिकित्सक ने इलाज किया उनसे माँगें। वे इसे स्वयं लिखकर हस्ताक्षर करते हैं; हम इसका मसौदा नहीं बनाते।",
        "mr": "तुमच्यावर उपचार करणाऱ्या वैद्यकीय व्यावसायिकांकडे मागा. ते स्वतः लिहून सही करतात; आम्ही त्याचा मसुदा करत नाही.",
    },
    "you": {
        "en": "Look in your own papers, emails and messages.",
        "hi": "अपने कागज़ों, ईमेल और संदेशों में देखें।",
        "mr": "तुमची कागदपत्रे, ईमेल आणि संदेश यांत पाहा.",
    },
    "named_by_insurer": {
        "en": "Ask whoever issued it for a copy. If the hospital has it, tell the insurer so in writing.",
        "hi": "जिसने इसे जारी किया उससे प्रति माँगें। यह अस्पताल के पास हो तो बीमा कंपनी को लिखित में बताएँ।",
        "mr": "ज्यांनी ते दिले त्यांच्याकडे प्रत मागा. ते रुग्णालयाकडे असल्यास विमा कंपनीला लेखी कळवा.",
    },
}

WHOEVER_ISSUED: Dict[str, str] = {"en": "Whoever issued it", "hi": "जिसने जारी किया", "mr": "ज्यांनी दिले ते"}

OFFICE: Texts = {
    "NO_OFFICIAL_LIST": {
        "en": "We have not saved the official list of offices, so we name none. Look up your state on the Council for Insurance Ombudsmen's page.",
        "hi": "हमारे पास कार्यालयों की आधिकारिक सूची सहेजी हुई नहीं है, इसलिए हम कोई नाम नहीं देते। काउंसिल फ़ॉर इंश्योरेंस ओम्बड्समेन के पेज पर अपना राज्य देखें।",
        "mr": "कार्यालयांची अधिकृत यादी आमच्याकडे जतन केलेली नाही, म्हणून आम्ही कोणतेही नाव देत नाही. कौन्सिल फॉर इन्शुरन्स ओम्बड्समेनच्या पानावर तुमचे राज्य पाहा.",
    },
    "STATE_NOT_GIVEN": {
        "en": "Choose the state or union territory you live in.",
        "hi": "वह राज्य या केंद्र शासित प्रदेश चुनें जहाँ आप रहते हैं।",
        "mr": "तुम्ही राहता ते राज्य किंवा केंद्रशासित प्रदेश निवडा.",
    },
    "ONE_OFFICE": {
        "en": "The official list names one office for this state.",
        "hi": "आधिकारिक सूची में इस राज्य के लिए एक कार्यालय है।",
        "mr": "अधिकृत यादीत या राज्यासाठी एक कार्यालय आहे.",
    },
    "SPLIT": {
        "en": "Different parts of this state belong to different offices. Find your district below or on the official page. We do not choose for you.",
        "hi": "इस राज्य के अलग-अलग हिस्से अलग-अलग कार्यालयों में आते हैं। नीचे या आधिकारिक पेज पर अपना ज़िला देखें। हम आपके लिए नहीं चुनते।",
        "mr": "या राज्याचे वेगवेगळे भाग वेगवेगळ्या कार्यालयांकडे येतात. खाली किंवा अधिकृत पानावर तुमचा जिल्हा पाहा. आम्ही तुमच्यासाठी निवडत नाही.",
    },
    "NOT_ON_LIST": {
        "en": "The list we saved does not name this state. Look it up on the official page.",
        "hi": "हमारी सहेजी सूची में यह राज्य नहीं है। आधिकारिक पेज पर देखें।",
        "mr": "आम्ही जतन केलेल्या यादीत हे राज्य नाही. अधिकृत पानावर पाहा.",
    },
    "either_office": {
        "en": "The office for the place of the insurer's branch can also take the complaint (rule 14(1)).",
        "hi": "बीमा कंपनी की शाखा जहाँ है, वहाँ का कार्यालय भी शिकायत ले सकता है (नियम 14(1))।",
        "mr": "विमा कंपनीची शाखा जिथे आहे तिथले कार्यालयही तक्रार घेऊ शकते (नियम 14(1)).",
    },
}

# Added to the drafts of bimanyay.drafter once the dispute has a history.
HISTORY: Texts = {
    "complained": {"en": "{sent}: I sent my written complaint to the insurer.", "hi": "{sent}: मैंने बीमा कंपनी को लिखित शिकायत भेजी।", "mr": "{sent}: मी विमा कंपनीला लेखी तक्रार पाठवली."},
    "first_letter": {"en": "{day}: date of the insurer's first letter.", "hi": "{day}: बीमा कंपनी के पहले पत्र की तारीख़।", "mr": "{day}: विमा कंपनीच्या पहिल्या पत्राची तारीख."},
    "NOTHING_YET": {"en": "I have received no answer up to {today}.", "hi": "{today} तक मुझे कोई उत्तर नहीं मिला।", "mr": "{today} पर्यंत मला कोणतेही उत्तर मिळालेले नाही."},
    "REFUSED": {"en": "{on}: the insurer answered and still refused.", "hi": "{on}: बीमा कंपनी ने उत्तर दिया और फिर भी मना किया।", "mr": "{on}: विमा कंपनीने उत्तर दिले आणि तरीही नाकारले."},
    "REFUSED_NEW": {"en": "{on}: the insurer answered, still refused and gave a new reason.", "hi": "{on}: बीमा कंपनी ने उत्तर दिया, फिर भी मना किया और नया कारण दिया।", "mr": "{on}: विमा कंपनीने उत्तर दिले, तरीही नाकारले आणि नवीन कारण दिले."},
    "PART_PAID": {"en": "{on}: the insurer answered and paid part of the claim.", "hi": "{on}: बीमा कंपनी ने उत्तर दिया और दावे का कुछ हिस्सा चुकाया।", "mr": "{on}: विमा कंपनीने उत्तर दिले आणि दाव्याचा काही भाग दिला."},
    "PART_PAID_NEW": {"en": "{on}: the insurer answered, paid part of the claim and gave a new reason for the rest.", "hi": "{on}: बीमा कंपनी ने उत्तर दिया, कुछ हिस्सा चुकाया और बाकी के लिए नया कारण दिया।", "mr": "{on}: विमा कंपनीने उत्तर दिले, काही भाग दिला आणि उरलेल्यासाठी नवीन कारण दिले."},
    "PAID": {"en": "{on}: the insurer paid.", "hi": "{on}: बीमा कंपनी ने राशि चुकाई।", "mr": "{on}: विमा कंपनीने रक्कम दिली."},
    "ASKED_FOR_PAPERS": {"en": "{on}: the insurer asked for papers.", "hi": "{on}: बीमा कंपनी ने कागज़ माँगे।", "mr": "{on}: विमा कंपनीने कागदपत्रे मागितली."},
}

STATEMENT: Texts = {
    "reasons": {"en": "10. Reason given by the insurer:", "hi": "१०. बीमाकर्ता का दिया कारण:", "mr": "१०. विमा कंपनीने दिलेले कारण:"},
    "first_reason": {"en": "In its first letter: \"{reason}\"", "hi": "पहले पत्र में: \"{reason}\"", "mr": "पहिल्या पत्रात: \"{reason}\""},
    "new_reason": {"en": "In its answer to my complaint, a new reason: \"{reason}\"", "hi": "मेरी शिकायत के उत्तर में, नया कारण: \"{reason}\"", "mr": "माझ्या तक्रारीच्या उत्तरात, नवीन कारण: \"{reason}\""},
    "history": {"en": "11. What happened, in date order:", "hi": "११. घटनाक्रम, तारीख़ के अनुसार:", "mr": "११. घडलेल्या गोष्टी, तारखेनुसार:"},
    "places": {
        "en": "12. Address of the complainant: [YOUR ADDRESS]\n13. Branch or office of the insurer: [BRANCH OR OFFICE OF THE INSURER]",
        "hi": "१२. शिकायतकर्ता का पता: [आपका पता]\n१३. बीमाकर्ता की शाखा या कार्यालय: [बीमा कंपनी की शाखा या कार्यालय]",
        "mr": "१२. तक्रारदाराचा पत्ता: [तुमचा पत्ता]\n१३. विमा कंपनीची शाखा किंवा कार्यालय: [विमा कंपनीची शाखा किंवा कार्यालय]",
    },
    "no_court": {
        "en": "14. The same matter is not before any court, consumer commission or arbitrator, and none of them has decided it.",
        "hi": "१४. यही मामला किसी अदालत, उपभोक्ता आयोग या मध्यस्थ के पास नहीं है, और उनमें से किसी ने इसका निर्णय नहीं किया है।",
        "mr": "१४. हेच प्रकरण कोणत्याही न्यायालय, ग्राहक आयोग किंवा लवादाकडे नाही, आणि त्यांपैकी कोणीही त्याचा निर्णय केलेला नाही.",
    },
    "late": {
        "en": "15. The complaint is made after one year. Reason for the delay (rule 14(4)): [WHY THE COMPLAINT IS LATE]",
        "hi": "१५. शिकायत एक वर्ष के बाद की जा रही है। देरी का कारण (नियम 14(4)): [देरी क्यों हुई]",
        "mr": "१५. तक्रार एका वर्षानंतर केली आहे. उशिराचे कारण (नियम 14(4)): [उशीर का झाला]",
    },
    "enclosed": {"en": "Papers enclosed:", "hi": "संलग्न कागज़:", "mr": "सोबत जोडलेली कागदपत्रे:"},
    "sign": {
        "en": "Date: [DATE]\nSignature of the complainant: [SIGNATURE]",
        "hi": "तारीख़: [तारीख़]\nशिकायतकर्ता के हस्ताक्षर: [हस्ताक्षर]",
        "mr": "तारीख: [तारीख]\nतक्रारदाराची सही: [सही]",
    },
}


def say(table: Texts, key: str, language: str, **params: object) -> str:
    return table[key][normalise_language(language)].format(**params)
