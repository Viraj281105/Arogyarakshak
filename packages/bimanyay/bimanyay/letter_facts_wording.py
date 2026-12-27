"""
Wording for what the letter's own facts lead to (ADR-059), merged into ``bimanyay.catalogue``. The rules at the top of the
catalogue apply. Hindi and Marathi are UNREVIEWED engineering-team text (NEEDS NATIVE-SPEAKER QA, #37).

Fields: ``{claimed}``, ``{denied}``, ``{paid}`` the three amounts; ``{types}`` names of rejection types.
"""

from typing import Dict

from bimanyay.rejection_wording import Texts

INFORMATION: Texts = {
    "amounts_disagree": {
        "en": (
            "The amounts do not add up: INR {claimed} was claimed, INR {paid} paid and INR {denied} refused. Check all three against "
            "the letter and the settlement sheet. A discount from the hospital can also explain the difference."
        ),
        "hi": (
            "राशियाँ आपस में मेल नहीं खातीं: दावा ₹{claimed}, चुकाए गए ₹{paid} और अस्वीकार ₹{denied}। तीनों को पत्र और निपटान विवरण से मिलाएँ। "
            "अस्पताल की छूट से भी यह अंतर आ सकता है।"
        ),
        "mr": (
            "रकमांचा मेळ बसत नाही: दावा ₹{claimed}, दिलेले ₹{paid} आणि नाकारलेले ₹{denied}. तिन्ही रकमा पत्राशी आणि सेटलमेंट तपशिलाशी ताडून पाहा. "
            "रुग्णालयाच्या सवलतीमुळेही हा फरक असू शकतो."
        ),
    },
    "waiting_clause_differs": {
        "en": (
            "The clause you confirmed is about another waiting period than the one you chose. Look at the letter again: Excl01 is a "
            "disease the patient already had, Excl02 a listed disease or operation, Excl03 the first 30 days."
        ),
        "hi": (
            "आपने जिस खंड की पुष्टि की है, वह आपकी चुनी हुई प्रतीक्षा अवधि से अलग प्रतीक्षा अवधि के बारे में है। पत्र फिर से देखें: Excl01 यानी वह बीमारी जो मरीज़ को पहले "
            "से थी, Excl02 यानी सूची में दी गई बीमारी या ऑपरेशन, Excl03 यानी पहले 30 दिन।"
        ),
        "mr": (
            "तुम्ही खात्री केलेले कलम तुम्ही निवडलेल्या प्रतीक्षा कालावधीपेक्षा वेगळ्या प्रतीक्षा कालावधीबद्दल आहे. पत्र पुन्हा पाहा: Excl01 म्हणजे रुग्णाला आधीपासून असलेला "
            "आजार, Excl02 म्हणजे यादीतील आजार किंवा शस्त्रक्रिया, Excl03 म्हणजे पहिले 30 दिवस."
        ),
    },
    "reason_type": {
        "en": (
            "Check the type of rejection. The insurer's reason, as you confirmed it, reads more like: {types}. If that fits the letter "
            "better, choose it and check again, because each type has its own rules."
        ),
        "hi": (
            "अस्वीकृति का प्रकार जाँचें। आपने बीमाकर्ता के जिस कारण की पुष्टि की है, वह इससे ज़्यादा मेल खाता है: {types}। अगर यह पत्र से बेहतर मेल खाता है, तो इसे चुनकर "
            "फिर से जाँचें, क्योंकि हर प्रकार के अपने नियम हैं।"
        ),
        "mr": (
            "नाकारण्याचा प्रकार तपासा. तुम्ही खात्री केलेले विमा कंपनीचे कारण याच्याशी अधिक जुळते: {types}. ते पत्राशी अधिक जुळत असेल तर ते निवडून पुन्हा तपासा, "
            "कारण प्रत्येक प्रकाराचे स्वतःचे नियम आहेत."
        ),
    },
}

CLAUSE_LINE: Dict[str, str] = {
    "en": "Clause named in the insurer's letter: {clause}",
    "hi": "बीमाकर्ता के पत्र में बताया गया खंड: {clause}",
    "mr": "विमा कंपनीच्या पत्रात सांगितलेले कलम: {clause}",
}

# As the forms name them, so the person can find the type in the list. A test compares them with the apps' names.
TYPE_NAMES: Dict[str, Dict[str, str]] = {
    "PED_NON_DISCLOSURE": {"en": "Pre-Existing Disease Non-Disclosure", "hi": "पूर्व-मौजूदा बीमारी की जानकारी न देना", "mr": "आधीच्या आजाराची माहिती न दिल्याने नकार"},
    "WAITING_PERIOD": {"en": "Waiting period not over yet", "hi": "प्रतीक्षा अवधि अभी पूरी नहीं हुई", "mr": "प्रतीक्षा कालावधी अजून संपलेला नाही"},
    "ROOM_RENT_CAPPING": {"en": "Room Rent Proportionate Deduction", "hi": "कमरे के किराए की आनुपातिक कटौती", "mr": "खोलीच्या भाड्याची प्रमाणशीर कपात"},
    "NON_PAYABLE_ITEMS": {"en": "Items the insurer calls non-payable", "hi": "वे चीज़ें जिनका भुगतान बीमाकर्ता नहीं करता", "mr": "विमा कंपनी ज्यांचे पैसे देत नाही अशा वस्तू"},
    "MISSING_DOCUMENTS": {"en": "Documents missing or not sent", "hi": "दस्तावेज़ नहीं मिले या नहीं भेजे गए", "mr": "कागदपत्रे मिळाली नाहीत किंवा पाठवली नाहीत"},
    "DELAYED_INTIMATION": {"en": "Delayed Claim Intimation / Submission", "hi": "दावे की देर से सूचना / प्रस्तुति", "mr": "दाव्याची उशिरा सूचना / सादरीकरण"},
    "INVESTIGATION_ONLY": {"en": "Observation / Diagnostic Hospitalization Only", "hi": "केवल जांच / निदान हेतु अस्पताल में भर्ती", "mr": "केवळ तपासणी / निदानासाठी रुग्णालयात दाखल"},
    "NOT_MEDICALLY_NECESSARY": {"en": "Treatment said not to be medically necessary", "hi": "उपचार चिकित्सकीय रूप से आवश्यक न बताया गया", "mr": "उपचार वैद्यकीयदृष्ट्या आवश्यक नव्हता असे सांगितले"},
    "EXCLUSION_CLAUSE": {"en": "Policy exclusion", "hi": "पॉलिसी का अपवर्जन", "mr": "पॉलिसीतील अपवर्जन"},
    "SUB_LIMIT_OR_COPAY": {"en": "Sub-limit or co-payment in the policy", "hi": "पॉलिसी में उप-सीमा या सह-भुगतान", "mr": "पॉलिसीतील उप-मर्यादा किंवा सह-पेमेंट"},
    "REASONABLE_CHARGES": {"en": "Charges said to be too high (reasonable and customary)", "hi": "शुल्क ज़्यादा बताए गए (उचित और प्रचलित शुल्क)", "mr": "शुल्क जास्त असल्याचे सांगितले (वाजवी आणि प्रचलित शुल्क)"},
    "CASHLESS_REFUSED": {"en": "Cashless treatment refused", "hi": "कैशलेस उपचार मना किया गया", "mr": "कॅशलेस उपचार नाकारला"},
}
