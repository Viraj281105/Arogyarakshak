"""
Wording for high charges, a refused cashless request, and a sub-limit or co-payment (ADR-046), merged into
``bimanyay.catalogue``. The rules at the top of the catalogue apply. Hindi and Marathi are UNREVIEWED engineering-team
text (NEEDS NATIVE-SPEAKER QA, #37).

Fields: ``{limit}`` the policy's limit, ``{claimed}``, ``{denied}``, ``{most}`` the largest deduction that limit alone
allows, ``{beyond}`` the rest of the deduction.
"""

from typing import Dict

from bimanyay.rejection_wording import MASTER_CIRCULAR, Texts, provision

GROUNDS: Texts = {
    "beyond_co_payment": {
        "en": (
            "As I read the insurer's letter, its only reason for the deduction is the co-payment, which my policy sets at {limit}%. "
            "On the INR {claimed} claimed, that is at most INR {most}, but INR {denied} was deducted. No policy term has been given "
            "for the other INR {beyond}."
        ),
        "hi": (
            "मेरी समझ में बीमा कंपनी के पत्र में कटौती का एकमात्र कारण सह-भुगतान है, जो मेरी पॉलिसी में {limit}% है। दावा किए गए ₹{claimed} पर यह "
            "अधिकतम ₹{most} होता है, लेकिन ₹{denied} काटे गए। बाकी ₹{beyond} के लिए पॉलिसी की कोई शर्त नहीं बताई गई है।"
        ),
        "mr": (
            "माझ्या समजुतीनुसार विमा कंपनीच्या पत्रात कपातीचे एकमेव कारण सह-पेमेंट आहे, जे माझ्या पॉलिसीत {limit}% आहे. दावा केलेल्या ₹{claimed} वर ते "
            "जास्तीत जास्त ₹{most} होते, पण ₹{denied} कापले गेले. उरलेल्या ₹{beyond} साठी पॉलिसीची कोणतीही अट दिलेली नाही."
        ),
    },
    "beyond_sub_limit": {
        "en": (
            "As I read the insurer's letter, its only reason for the deduction is a sub-limit, which my policy sets at INR {limit}. "
            "Of the INR {claimed} claimed, at most INR {most} is above that limit, but INR {denied} was deducted. No policy term has "
            "been given for the other INR {beyond}."
        ),
        "hi": (
            "मेरी समझ में बीमा कंपनी के पत्र में कटौती का एकमात्र कारण उप-सीमा है, जो मेरी पॉलिसी में ₹{limit} है। दावा किए गए ₹{claimed} में से "
            "अधिकतम ₹{most} उस सीमा से ऊपर है, लेकिन ₹{denied} काटे गए। बाकी ₹{beyond} के लिए पॉलिसी की कोई शर्त नहीं बताई गई है।"
        ),
        "mr": (
            "माझ्या समजुतीनुसार विमा कंपनीच्या पत्रात कपातीचे एकमेव कारण उप-मर्यादा आहे, जी माझ्या पॉलिसीत ₹{limit} आहे. दावा केलेल्या ₹{claimed} पैकी "
            "जास्तीत जास्त ₹{most} त्या मर्यादेच्या वर आहे, पण ₹{denied} कापले गेले. उरलेल्या ₹{beyond} साठी पॉलिसीची कोणतीही अट दिलेली नाही."
        ),
    },
}

INFORMATION: Texts = {
    "charges_compared": {
        "en": (
            "Which charges were cut as too high, by how much each, and what were they compared with? Ask the hospital for its printed "
            "tariff, which shows whether you were charged its normal rates. Your policy should say what it means by reasonable and "
            "customary charges."
        ),
        "hi": (
            "कौन-से शुल्क ज़्यादा बताकर काटे गए, हर एक में कितना, और उनकी तुलना किससे की गई? अस्पताल से उसकी छपी दर-सूची माँगें; उससे पता चलता है कि आपसे "
            "उसकी सामान्य दरें ली गईं या नहीं। आपकी पॉलिसी में लिखा होना चाहिए कि उचित और प्रचलित शुल्क का क्या अर्थ है।"
        ),
        "mr": (
            "कोणते शुल्क जास्त असल्याचे सांगून कापले, प्रत्येकी किती, आणि त्यांची तुलना कशाशी केली? रुग्णालयाकडे त्याची छापील दरपत्रिका मागा; तुमच्याकडून "
            "त्याचे नेहमीचे दर घेतले का ते त्यातून कळते. वाजवी आणि प्रचलित शुल्क म्हणजे काय ते तुमच्या पॉलिसीत लिहिलेले असायला हवे."
        ),
    },
    "charges_agreed": {
        "en": (
            "Is the hospital in the insurer's network? If it is, ask both whether the bill follows the rates they agreed. Do not send "
            "the CGHS comparison from the bill check with this letter: those government rates do not bind a private hospital, are often "
            "lower, and could support the insurer's side."
        ),
        "hi": (
            "क्या अस्पताल बीमा कंपनी के नेटवर्क में है? यदि है, तो दोनों से पूछें कि बिल उनकी तय दरों के अनुसार है या नहीं। बिल की जाँच वाली CGHS तुलना इस पत्र के "
            "साथ न भेजें: वे सरकारी दरें निजी अस्पताल पर लागू नहीं होतीं, अक्सर कम होती हैं, और बीमा कंपनी के पक्ष में जा सकती हैं।"
        ),
        "mr": (
            "रुग्णालय विमा कंपनीच्या नेटवर्कमध्ये आहे का? असल्यास, बिल त्यांच्यात ठरलेल्या दरांनुसार आहे का ते दोघांना विचारा. बिल तपासणीतील CGHS तुलना या "
            "पत्रासोबत पाठवू नका: ते सरकारी दर खासगी रुग्णालयावर बंधनकारक नसतात, अनेकदा कमी असतात, आणि विमा कंपनीच्या बाजूने जाऊ शकतात."
        ),
    },
    "repay_claim": {
        "en": (
            "Have you sent the insurer a claim for repayment? This check covers only the refusal of cashless treatment, not a claim. "
            "Read in your policy how to pay the hospital first and claim the money back, and the last date for sending the papers. Keep "
            "every original bill, receipt and report. The Insurance Ombudsman deals with claims that were refused in part or in full."
        ),
        "hi": (
            "क्या आपने बीमा कंपनी को पैसे वापस पाने का दावा भेजा है? यह जाँच केवल कैशलेस उपचार की मनाही के बारे में है, दावे के बारे में नहीं। अपनी पॉलिसी में पढ़ें कि "
            "पहले अस्पताल को भुगतान करके बाद में पैसे कैसे माँगें, और कागज़ भेजने की आखिरी तारीख क्या है। हर मूल बिल, रसीद और रिपोर्ट सँभालकर रखें। बीमा "
            "लोकपाल उन दावों को देखता है जो आंशिक या पूरी तरह अस्वीकार हुए हों।"
        ),
        "mr": (
            "तुम्ही विमा कंपनीकडे पैसे परत मिळवण्याचा दावा पाठवला आहे का? ही तपासणी फक्त कॅशलेस उपचार नाकारण्याबद्दल आहे, दाव्याबद्दल नाही. आधी रुग्णालयाला पैसे "
            "देऊन नंतर ते कसे मागायचे, आणि कागदपत्रे पाठवण्याची शेवटची तारीख कोणती, ते तुमच्या पॉलिसीत वाचा. प्रत्येक मूळ बिल, पावती आणि अहवाल जपून ठेवा. विमा "
            "लोकपाल अंशतः किंवा पूर्ण नाकारलेल्या दाव्यांकडे पाहतो."
        ),
    },
    "repay_answer": {
        "en": (
            "What did the insurer answer to your claim for repayment? If it refused the claim or paid only part, use that letter here "
            "and choose the reason it gives, because the rules about refused claims apply to it. If there is no answer yet, ask for one "
            "in writing."
        ),
        "hi": (
            "पैसे वापस पाने के आपके दावे पर बीमा कंपनी ने क्या उत्तर दिया? यदि उसने दावा अस्वीकार किया या केवल कुछ भाग चुकाया, तो यहाँ वही पत्र इस्तेमाल करें और उसमें "
            "दिया कारण चुनें, क्योंकि अस्वीकृत दावों के नियम उस पर लागू होते हैं। यदि अभी उत्तर नहीं मिला, तो लिखित उत्तर माँगें।"
        ),
        "mr": (
            "पैसे परत मिळवण्याच्या तुमच्या दाव्यावर विमा कंपनीने काय उत्तर दिले? तिने दावा नाकारला किंवा काही भागच दिला असेल, तर इथे ते पत्र वापरा आणि त्यात दिलेले कारण "
            "निवडा, कारण नाकारलेल्या दाव्यांचे नियम त्याला लागू होतात. अजून उत्तर नसेल, तर लेखी उत्तर मागा."
        ),
    },
    "cashless_network": {
        "en": (
            "What reason did the insurer give, and is the hospital on its cashless list? If the letter names another reason, such as a "
            "waiting period, you can also check that type here."
        ),
        "hi": (
            "बीमा कंपनी ने क्या कारण बताया, और क्या अस्पताल उसकी कैशलेस सूची में है? यदि पत्र में कोई और कारण है, जैसे प्रतीक्षा अवधि, तो आप यहाँ उस प्रकार की भी "
            "जाँच कर सकते हैं।"
        ),
        "mr": (
            "विमा कंपनीने कोणते कारण दिले, आणि रुग्णालय तिच्या कॅशलेस यादीत आहे का? पत्रात दुसरे कारण असेल, उदा. प्रतीक्षा कालावधी, तर तुम्ही इथे तो प्रकारही "
            "तपासू शकता."
        ),
    },
    "limit_terms": {
        "en": (
            "What does your policy say: which sub-limit in rupees, or which co-payment in percent, and in which clause? The Customer "
            "Information Sheet that comes with the policy lists both."
        ),
        "hi": (
            "आपकी पॉलिसी में क्या लिखा है: कितने रुपये की उप-सीमा, या कितने प्रतिशत का सह-भुगतान, और किस खंड में? पॉलिसी के साथ मिलने वाले ग्राहक सूचना पत्रक "
            "(Customer Information Sheet) में दोनों लिखे होते हैं।"
        ),
        "mr": (
            "तुमच्या पॉलिसीत काय लिहिले आहे: किती रुपयांची उप-मर्यादा, किंवा किती टक्के सह-पेमेंट, आणि कोणत्या कलमात? पॉलिसीसोबत मिळणाऱ्या ग्राहक माहिती "
            "पत्रकात (Customer Information Sheet) दोन्ही लिहिलेले असतात."
        ),
    },
    "limit_fits": {
        "en": (
            "The deduction is not more than this limit can explain. Check that the limit is in your policy for this treatment, and that "
            "it was applied to the right amount."
        ),
        "hi": "कटौती उतनी ही या उससे कम है जितनी यह सीमा समझा सकती है। जाँचें कि यह सीमा आपकी पॉलिसी में इस उपचार के लिए लिखी है, और सही राशि पर लगाई गई है।",
        "mr": "कपात या मर्यादेने समजू शकते तितकीच किंवा कमी आहे. ही मर्यादा तुमच्या पॉलिसीत या उपचारासाठी आहे का, आणि ती योग्य रकमेवर लावली आहे का ते तपासा.",
    },
    "limit_beyond": {
        "en": "This limit alone explains at most INR {most} of the INR {denied} deducted. What explains the other INR {beyond}?",
        "hi": "काटे गए ₹{denied} में से यह सीमा अकेले अधिकतम ₹{most} समझाती है। बाकी ₹{beyond} का कारण क्या है?",
        "mr": "कापलेल्या ₹{denied} पैकी ही मर्यादा एकटी जास्तीत जास्त ₹{most} समजावते. उरलेल्या ₹{beyond} चे कारण काय?",
    },
    "limit_only": {
        "en": "Is this limit the only reason the letter gives for the deduction? Look also at the settlement sheet that came with it.",
        "hi": "क्या पत्र में कटौती का एकमात्र कारण यही सीमा है? उसके साथ आया भुगतान विवरण भी देखें।",
        "mr": "पत्रात कपातीचे एकमेव कारण हीच मर्यादा आहे का? त्यासोबत आलेला भरपाईचा तपशीलही पाहा.",
    },
    "limit_other_reasons": {
        "en": "How much was deducted for each reason in the letter? You can check each of the other reasons here as its own type.",
        "hi": "पत्र में दिए हर कारण के लिए कितनी राशि काटी गई? बाकी हर कारण की जाँच आप यहाँ उसके अपने प्रकार से कर सकते हैं।",
        "mr": "पत्रातील प्रत्येक कारणासाठी किती रक्कम कापली? उरलेले प्रत्येक कारण तुम्ही इथे त्याच्या स्वतःच्या प्रकाराने तपासू शकता.",
    },
    "limit_checks": {
        "en": (
            "Check three things about the limit before you send this. An earlier claim in the same policy year may have used part of it. "
            "A limit per day must be multiplied by the days. And a co-payment can be taken after other deductions, which the settlement "
            "sheet would list."
        ),
        "hi": (
            "इसे भेजने से पहले सीमा के बारे में तीन बातें जाँचें। उसी पॉलिसी वर्ष के पहले के किसी दावे में उसका कुछ भाग खर्च हो चुका हो सकता है। प्रति दिन की सीमा को "
            "दिनों से गुणा करना होता है। और सह-भुगतान दूसरी कटौतियों के बाद लिया जा सकता है, जो भुगतान विवरण में लिखी होंगी।"
        ),
        "mr": (
            "हे पाठवण्यापूर्वी मर्यादेबाबत तीन गोष्टी तपासा. त्याच पॉलिसी वर्षातील आधीच्या दाव्यात तिचा काही भाग वापरला गेला असू शकतो. प्रति दिवस मर्यादेला "
            "दिवसांनी गुणावे लागते. आणि सह-पेमेंट इतर कपातींनंतर घेतले जाऊ शकते, ज्या भरपाईच्या तपशिलात लिहिलेल्या असतील."
        ),
    },
}

QUESTIONS: Texts = {
    "charges_basis": {
        "en": (
            "Please list each charge you reduced, the amount you accept, and the charges you compared it with: which hospitals, which "
            "area and which dates."
        ),
        "hi": "कृपया हर वह शुल्क बताएँ जो आपने घटाया, कितनी राशि आप मानते हैं, और उसकी तुलना किन शुल्कों से की: कौन-से अस्पताल, कौन-सा क्षेत्र और कौन-सी तारीखें।",
        "mr": "तुम्ही कमी केलेला प्रत्येक शुल्क, तुम्हाला मान्य असलेली रक्कम, आणि त्याची तुलना कोणत्या शुल्कांशी केली ते कृपया सांगा: कोणती रुग्णालये, कोणता भाग आणि कोणत्या तारखा.",
    },
    "cashless_reason": {
        "en": "Please state in writing why cashless treatment was refused, the policy term relied on, and what would allow you to approve it.",
        "hi": "कृपया लिखित में बताएँ कि कैशलेस उपचार क्यों मना किया गया, पॉलिसी की किस शर्त पर निर्भरता है, और किस बात से आप उसे मंज़ूर कर सकेंगे।",
        "mr": "कॅशलेस उपचार का नाकारला, पॉलिसीच्या कोणत्या अटीवर अवलंबून आहात, आणि कशामुळे तुम्ही तो मंजूर करू शकाल ते कृपया लेखी सांगा.",
    },
    "cashless_repay": {
        "en": "Please confirm how and by when I can send a claim for repayment of the hospital bill, and which papers you need.",
        "hi": "कृपया बताएँ कि मैं अस्पताल के बिल के पैसे वापस पाने का दावा कैसे और कब तक भेज सकता/सकती हूँ, और आपको कौन-से कागज़ चाहिए।",
        "mr": "रुग्णालयाच्या बिलाचे पैसे परत मिळवण्याचा दावा मी कसा आणि कधीपर्यंत पाठवू शकतो/शकते, आणि तुम्हाला कोणती कागदपत्रे हवीत ते कृपया सांगा.",
    },
    "cashless_times": {
        "en": (
            "Please state the time at which you received the request and the time at which you decided it. The decision is due within one "
            f"hour of receipt ({MASTER_CIRCULAR}, Chapter I, paragraph 15(b))."
        ),
        "hi": (
            "कृपया बताएँ कि अनुरोध आपको किस समय मिला और आपने किस समय निर्णय लिया। निर्णय अनुरोध मिलने के एक घंटे के भीतर देना होता है "
            f"({MASTER_CIRCULAR}, अध्याय I, पैरा 15(b))।"
        ),
        "mr": (
            "विनंती तुम्हाला कोणत्या वेळी मिळाली आणि तुम्ही कोणत्या वेळी निर्णय घेतला ते कृपया सांगा. विनंती मिळाल्यापासून एका तासाच्या आत निर्णय द्यायचा असतो "
            f"({MASTER_CIRCULAR}, प्रकरण I, परिच्छेद 15(b))."
        ),
    },
    "limit_working": {
        "en": "Please state the limit or co-payment you used, its clause, the amount it was applied to, and the working for the whole deduction.",
        "hi": "कृपया बताएँ कि आपने कौन-सी सीमा या सह-भुगतान लगाया, उसका खंड, वह किस राशि पर लगाया गया, और पूरी कटौती की गणना।",
        "mr": "तुम्ही कोणती मर्यादा किंवा सह-पेमेंट लावले, त्याचे कलम, ते कोणत्या रकमेवर लावले, आणि संपूर्ण कपातीची गणना कृपया सांगा.",
    },
}

_BEYOND = provision(
    {"en": "Chapter I, paragraph 17(b) (Settlement of Claims)", "hi": "अध्याय I, पैरा 17(b) (दावों का निपटान)",
     "mr": "प्रकरण I, परिच्छेद 17(b) (दाव्यांचा निपटारा)"},
    {"en": "Part of the deduction was made without naming the policy term it rests on.",
     "hi": "कटौती का एक भाग पॉलिसी की वह शर्त बताए बिना किया गया जिस पर वह आधारित है।",
     "mr": "कपातीचा काही भाग तो ज्या पॉलिसी अटीवर आधारित आहे ती न सांगता केला गेला."},
    remedy={"en": "Ask the insurer to name the policy term for the rest of the deduction, or to pay that part.",
            "hi": "बीमाकर्ता से कहें कि बाकी कटौती के लिए पॉलिसी की शर्त बताए, या वह भाग चुकाए।",
            "mr": "विमा कंपनीला उरलेल्या कपातीसाठी पॉलिसीची अट सांगण्यास, किंवा तो भाग देण्यास सांगा."},
)
VIOLATIONS: Dict[str, Texts] = {"beyond_co_payment": _BEYOND, "beyond_sub_limit": _BEYOND}
