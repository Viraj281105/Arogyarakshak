"""
Wording for waiting periods, missing documents and non-payable items (ADR-045), merged into ``bimanyay.catalogue``.

The rules at the top of the catalogue apply here too: a provision is listed only when its text was read, and the Hindi
and Marathi entries are UNREVIEWED engineering-team text (NEEDS NATIVE-SPEAKER QA, #37). Exclusion codes stay in Latin
script, as policies print them.
"""

from typing import Dict

Texts = Dict[str, Dict[str, str]]

MASTER_CIRCULAR = "IRDAI/HLT/CIR/PRO/84/5/2024"
EXCLUSIONS_GUIDELINE = "IRDAI/HLT/REG/CIR/177/09/2019"
POLICYHOLDER_CIRCULAR = "IRDAI/PP&GR/CIR/MISC/117/9/2024"

GROUNDS: Texts = {
    "waiting_cap_disease": {
        "en": (
            "As I read the policy records, there were {policy_age_years} years of continuous coverage on the day of admission. "
            "A waiting period for a specific disease or treatment can last at most 36 months from the start of the policy, if it "
            "was renewed without a break."
        ),
        "hi": (
            "मेरी समझ के अनुसार भर्ती के दिन पॉलिसी में {policy_age_years} वर्षों का निरंतर बीमा था। किसी विशिष्ट रोग या उपचार की प्रतीक्षा अवधि "
            "पॉलिसी शुरू होने से अधिकतम 36 महीने हो सकती है, यदि उसका नवीनीकरण बिना रुकावट हुआ हो।"
        ),
        "mr": (
            "माझ्या समजुतीनुसार दाखल होण्याच्या दिवशी पॉलिसीत {policy_age_years} वर्षांचे सलग विमा संरक्षण होते. विशिष्ट आजार किंवा उपचाराचा प्रतीक्षा "
            "कालावधी पॉलिसी सुरू झाल्यापासून जास्तीत जास्त 36 महिने असू शकतो, जर तिचे नूतनीकरण खंड न पडता झाले असेल."
        ),
    },
    "waiting_cap_declared": {
        "en": (
            "As I read the policy records, there were {policy_age_years} years of continuous coverage on the day of admission, and "
            "this condition was declared when the policy was bought. The waiting period for a declared pre-existing disease can "
            "last at most 36 months of continuous coverage."
        ),
        "hi": (
            "मेरी समझ के अनुसार भर्ती के दिन पॉलिसी में {policy_age_years} वर्षों का निरंतर बीमा था, और यह रोग पॉलिसी लेते समय बताया गया था। बताए गए "
            "पहले से मौजूद रोग की प्रतीक्षा अवधि अधिकतम 36 महीनों के निरंतर बीमा तक हो सकती है।"
        ),
        "mr": (
            "माझ्या समजुतीनुसार दाखल होण्याच्या दिवशी पॉलिसीत {policy_age_years} वर्षांचे सलग विमा संरक्षण होते, आणि हा आजार पॉलिसी घेताना सांगितला होता. "
            "सांगितलेल्या पूर्वीपासूनच्या आजाराचा प्रतीक्षा कालावधी जास्तीत जास्त 36 महिन्यांच्या सलग विमा संरक्षणापर्यंत असू शकतो."
        ),
    },
    "waiting_accident_disease": {
        "en": (
            "The treatment was needed because of an accident. The waiting period for specific diseases and treatments does not "
            "apply to a claim that arises from an accident."
        ),
        "hi": "यह उपचार दुर्घटना के कारण ज़रूरी हुआ। विशिष्ट रोगों और उपचारों की प्रतीक्षा अवधि दुर्घटना से हुए दावे पर लागू नहीं होती।",
        "mr": "हा उपचार अपघातामुळे आवश्यक झाला. विशिष्ट आजार आणि उपचारांचा प्रतीक्षा कालावधी अपघातामुळे झालेल्या दाव्याला लागू होत नाही.",
    },
    "waiting_accident_initial": {
        "en": (
            "The treatment was needed because of an accident. The waiting period of the first 30 days does not apply to a claim "
            "that arises from an accident, if the policy covers accidents."
        ),
        "hi": "यह उपचार दुर्घटना के कारण ज़रूरी हुआ। पहले 30 दिनों की प्रतीक्षा अवधि दुर्घटना से हुए दावे पर लागू नहीं होती, यदि पॉलिसी में दुर्घटना शामिल है।",
        "mr": "हा उपचार अपघातामुळे आवश्यक झाला. पहिल्या 30 दिवसांचा प्रतीक्षा कालावधी अपघातामुळे झालेल्या दाव्याला लागू होत नाही, जर पॉलिसीत अपघात समाविष्ट असेल.",
    },
    "waiting_initial_over": {
        "en": (
            "As I read the policy records, there were {policy_age_years} years of continuous coverage on the day of admission. The "
            "waiting period of the first 30 days does not apply after more than twelve months of continuous coverage."
        ),
        "hi": (
            "मेरी समझ के अनुसार भर्ती के दिन पॉलिसी में {policy_age_years} वर्षों का निरंतर बीमा था। बारह महीनों से अधिक के निरंतर बीमा के बाद पहले 30 "
            "दिनों की प्रतीक्षा अवधि लागू नहीं होती।"
        ),
        "mr": (
            "माझ्या समजुतीनुसार दाखल होण्याच्या दिवशी पॉलिसीत {policy_age_years} वर्षांचे सलग विमा संरक्षण होते. बारा महिन्यांपेक्षा जास्त सलग विमा "
            "संरक्षणानंतर पहिल्या 30 दिवसांचा प्रतीक्षा कालावधी लागू होत नाही."
        ),
    },
    "hospital_papers": {
        "en": (
            "As I read the insurer's letter, the claim was refused for papers that the hospital holds. After a claim is reported, "
            "the insurer or its administrator must collect the required documents from the hospital, and the policyholder is not "
            "required to submit them."
        ),
        "hi": (
            "मेरी समझ में बीमा कंपनी के पत्र के अनुसार दावा उन कागज़ों के लिए अस्वीकार हुआ जो अस्पताल के पास हैं। दावे की सूचना के बाद ज़रूरी दस्तावेज़ "
            "अस्पताल से लेना बीमा कंपनी या उसके प्रशासक का काम है, और पॉलिसीधारक से वे जमा कराना आवश्यक नहीं है।"
        ),
        "mr": (
            "माझ्या समजुतीनुसार विमा कंपनीच्या पत्रानुसार दावा रुग्णालयाकडे असलेल्या कागदपत्रांसाठी नाकारला. दाव्याची सूचना मिळाल्यानंतर आवश्यक "
            "कागदपत्रे रुग्णालयाकडून घेणे हे विमा कंपनीचे किंवा तिच्या प्रशासकाचे काम आहे, आणि पॉलिसीधारकाने ती सादर करणे आवश्यक नाही."
        ),
    },
    # The Hindi of the rule itself follows IRDAI's own Hindi text of the circular.
    "late_claim": {
        "en": (
            "As I read the insurer's letter, the whole claim was refused because it was reported late or its papers came late. An insurer "
            "may not reject or close a claim for that reason."
        ),
        "hi": (
            "मेरी समझ में बीमा कंपनी के पत्र के अनुसार पूरा दावा इसलिए अस्वीकार हुआ कि उसकी सूचना या कागज़ देर से दिए गए। दस्तावेज़ों के अभाव में या दावे की "
            "सूचना देर से देने के कारण किसी भी दावे को अस्वीकार या बंद नहीं किया जा सकता।"
        ),
        "mr": (
            "माझ्या समजुतीनुसार विमा कंपनीच्या पत्रानुसार संपूर्ण दावा त्याची सूचना किंवा कागदपत्रे उशिरा दिल्यामुळे नाकारला. कागदपत्रांच्या अभावी किंवा दाव्याची "
            "सूचना उशिरा दिल्यामुळे कोणताही दावा नाकारता किंवा बंद करता येत नाही."
        ),
    },
    "missing_papers": {
        "en": (
            "As I read the insurer's letter, the whole claim was refused because papers are missing. An insurer may not reject or close a "
            "claim for that reason."
        ),
        "hi": (
            "मेरी समझ में बीमा कंपनी के पत्र के अनुसार पूरा दावा इसलिए अस्वीकार हुआ कि कागज़ नहीं मिले। दस्तावेज़ों के अभाव में किसी भी दावे को अस्वीकार या बंद "
            "नहीं किया जा सकता।"
        ),
        "mr": (
            "माझ्या समजुतीनुसार विमा कंपनीच्या पत्रानुसार संपूर्ण दावा कागदपत्रे न मिळाल्यामुळे नाकारला. कागदपत्रांच्या अभावी कोणताही दावा नाकारता किंवा बंद "
            "करता येत नाही."
        ),
    },
}

INFORMATION: Texts = {
    "waiting_kind": {
        "en": (
            "Which waiting period does the letter rely on: the first 30 days of the policy, the one for specific diseases or "
            "treatments, or the one for pre-existing diseases? Each has its own rules."
        ),
        "hi": (
            "पत्र किस प्रतीक्षा अवधि पर निर्भर है: पॉलिसी के पहले 30 दिन, विशिष्ट रोगों या उपचारों की अवधि, या पहले से मौजूद रोगों की अवधि? हर एक के "
            "नियम अलग हैं।"
        ),
        "mr": (
            "पत्र कोणत्या प्रतीक्षा कालावधीवर अवलंबून आहे: पॉलिसीचे पहिले 30 दिवस, विशिष्ट आजार किंवा उपचारांचा कालावधी, की पूर्वीपासूनच्या आजारांचा "
            "कालावधी? प्रत्येकाचे नियम वेगळे आहेत."
        ),
    },
    "accident": {
        "en": "Was the treatment needed because of an accident? This waiting period does not apply to accidents.",
        "hi": "क्या उपचार दुर्घटना के कारण ज़रूरी हुआ? यह प्रतीक्षा अवधि दुर्घटनाओं पर लागू नहीं होती।",
        "mr": "उपचार अपघातामुळे आवश्यक झाला का? हा प्रतीक्षा कालावधी अपघातांना लागू होत नाही.",
    },
    "accident_record": {
        "en": "Which record shows the accident, for example the hospital's casualty note or a police report? Keep a copy with the appeal.",
        "hi": "कौन-सा रिकॉर्ड दुर्घटना दिखाता है, जैसे अस्पताल का आपातकालीन नोट या पुलिस रिपोर्ट? उसकी प्रति अपील के साथ रखें।",
        "mr": "कोणती नोंद अपघात दाखवते, उदा. रुग्णालयाची अपघात विभागाची नोंद किंवा पोलीस अहवाल? तिची प्रत अपिलासोबत ठेवा.",
    },
    "condition_declared": {
        "en": "Was this condition written on the proposal form when the policy was bought? The 36-month limit covers only a pre-existing disease that was declared.",
        "hi": "क्या पॉलिसी लेते समय यह रोग प्रस्ताव फ़ॉर्म में लिखा गया था? 36 महीनों की सीमा केवल बताए गए पहले से मौजूद रोग पर लागू होती है।",
        "mr": "पॉलिसी घेताना हा आजार प्रस्ताव अर्जात लिहिला होता का? 36 महिन्यांची मर्यादा फक्त सांगितलेल्या पूर्वीपासूनच्या आजाराला लागू होते.",
    },
    "condition_not_declared": {
        "en": (
            "Does the letter really refuse the claim for a waiting period? For a condition that was not declared, insurers usually "
            "rely on non-disclosure. If the letter says that, choose that type of rejection, because other rules apply."
        ),
        "hi": (
            "क्या पत्र वास्तव में प्रतीक्षा अवधि के कारण दावा अस्वीकार करता है? जो रोग बताया नहीं गया, उस पर बीमा कंपनियाँ आम तौर पर जानकारी न देने को "
            "आधार बनाती हैं। यदि पत्र ऐसा कहता है, तो अस्वीकृति का वही प्रकार चुनें, क्योंकि उस पर दूसरे नियम लागू होते हैं।"
        ),
        "mr": (
            "पत्र खरोखर प्रतीक्षा कालावधीमुळे दावा नाकारते का? न सांगितलेल्या आजारासाठी विमा कंपन्या सहसा माहिती न दिल्याचे कारण देतात. पत्रात तसे "
            "असेल, तर नकाराचा तो प्रकार निवडा, कारण त्याला वेगळे नियम लागू होतात."
        ),
    },
    "waiting_running": {
        "en": (
            "How many months does your policy set for this disease or treatment, and is it on the policy's list? Count the months up "
            "to the day of admission, with the years carried over from an earlier policy or insurer."
        ),
        "hi": (
            "आपकी पॉलिसी इस रोग या उपचार के लिए कितने महीने तय करती है, और क्या यह पॉलिसी की सूची में है? भर्ती के दिन तक के महीने गिनें, पहले की पॉलिसी "
            "या बीमा कंपनी से जोड़े गए वर्षों सहित।"
        ),
        "mr": (
            "तुमची पॉलिसी या आजारासाठी किंवा उपचारासाठी किती महिने ठरवते, आणि तो पॉलिसीच्या यादीत आहे का? दाखल होण्याच्या दिवसापर्यंतचे महिने मोजा, "
            "आधीच्या पॉलिसीतून किंवा विमा कंपनीकडून आलेल्या वर्षांसह."
        ),
    },
    "waiting_initial": {
        "en": (
            "On which day did your first policy start, and on which day did treatment begin? This waiting period covers only illness "
            "treated within 30 days of the start of the first policy. An increase in the sum insured has its own 30 days."
        ),
        "hi": (
            "आपकी पहली पॉलिसी किस दिन शुरू हुई, और उपचार किस दिन शुरू हुआ? यह प्रतीक्षा अवधि केवल पहली पॉलिसी शुरू होने के 30 दिनों के भीतर हुए उपचार पर "
            "लागू होती है। बढ़ाई गई बीमा राशि के 30 दिन अलग होते हैं।"
        ),
        "mr": (
            "तुमची पहिली पॉलिसी कोणत्या दिवशी सुरू झाली, आणि उपचार कोणत्या दिवशी सुरू झाला? हा प्रतीक्षा कालावधी फक्त पहिली पॉलिसी सुरू झाल्यापासून 30 "
            "दिवसांच्या आत झालेल्या उपचारांना लागू होतो. वाढवलेल्या विमा रकमेचे 30 दिवस वेगळे असतात."
        ),
    },
    "waiting_initial_limits": {
        "en": "Check one thing about the 30 days: if the sum insured was raised, the increase has its own 30 days from that day.",
        "hi": "30 दिनों के बारे में एक बात जाँचें: यदि बीमा राशि बढ़ाई गई थी, तो बढ़ी हुई राशि के 30 दिन उस दिन से अलग गिने जाते हैं।",
        "mr": "30 दिवसांबाबत एक गोष्ट तपासा: विमा रक्कम वाढवली असेल, तर वाढीव रकमेचे 30 दिवस त्या दिवसापासून वेगळे मोजले जातात.",
    },
    "waiting_limits": {
        "en": (
            "Check three things about the 36 months. Count them up to the day of admission, not to today. If the sum insured was "
            "raised, the increase has its own waiting period. And a policy that has not been renewed since September 2024 may "
            "still state up to 48 months."
        ),
        "hi": (
            "36 महीनों के बारे में तीन बातें जाँचें। उन्हें आज तक नहीं, भर्ती के दिन तक गिनें। यदि बीमा राशि बढ़ाई गई थी, तो बढ़ी हुई राशि की प्रतीक्षा अवधि "
            "अलग होती है। और जो पॉलिसी सितंबर 2024 के बाद नवीनीकृत नहीं हुई, उसमें अब भी 48 महीने तक लिखे हो सकते हैं।"
        ),
        "mr": (
            "36 महिन्यांबाबत तीन गोष्टी तपासा. ते आजपर्यंत नव्हे, तर दाखल होण्याच्या दिवसापर्यंत मोजा. विमा रक्कम वाढवली असेल, तर वाढीव रकमेचा प्रतीक्षा "
            "कालावधी वेगळा असतो. आणि सप्टेंबर 2024 नंतर नूतनीकरण न झालेल्या पॉलिसीत अजूनही 48 महिन्यांपर्यंत लिहिलेले असू शकते."
        ),
    },
    "older_waiting": {
        "en": (
            "How many months of waiting does your policy state? The letter is from before October 2024. The 36-month limit began on "
            "1 April 2024, and existing products had until 30 September 2024 to change. IRDAI's earlier guidelines allowed up to "
            f"48 months ({EXCLUSIONS_GUIDELINE}, Chapter III)."
        ),
        "hi": (
            "आपकी पॉलिसी में प्रतीक्षा के कितने महीने लिखे हैं? पत्र अक्टूबर 2024 से पहले का है। 36 महीनों की सीमा 1 अप्रैल 2024 से शुरू हुई, और पुराने उत्पादों "
            f"को बदलने के लिए 30 सितंबर 2024 तक का समय था। IRDAI के पहले के दिशानिर्देश 48 महीने तक की अनुमति देते थे ({EXCLUSIONS_GUIDELINE}, अध्याय III)।"
        ),
        "mr": (
            "तुमच्या पॉलिसीत प्रतीक्षेचे किती महिने लिहिले आहेत? पत्र ऑक्टोबर 2024 पूर्वीचे आहे. 36 महिन्यांची मर्यादा 1 एप्रिल 2024 पासून सुरू झाली, आणि "
            "जुन्या उत्पादनांना बदलण्यासाठी 30 सप्टेंबर 2024 पर्यंत वेळ होता. IRDAI च्या आधीच्या मार्गदर्शक तत्त्वांत 48 महिन्यांपर्यंत परवानगी होती "
            f"({EXCLUSIONS_GUIDELINE}, प्रकरण III)."
        ),
    },
    "older_waiting_wording": {
        "en": (
            "What does your own policy say about when this waiting period does not apply? IRDAI's standard wording had to be used in "
            "every product only from 1 October 2020, and the letter is older."
        ),
        "hi": (
            "आपकी अपनी पॉलिसी के अनुसार यह प्रतीक्षा अवधि कब लागू नहीं होती? IRDAI के मानक शब्द हर उत्पाद में 1 अक्टूबर 2020 से ही ज़रूरी हुए, और पत्र "
            "उससे पुराना है।"
        ),
        "mr": (
            "तुमच्या स्वतःच्या पॉलिसीनुसार हा प्रतीक्षा कालावधी कधी लागू होत नाही? IRDAI चे प्रमाणित शब्द प्रत्येक उत्पादनात 1 ऑक्टोबर 2020 पासूनच आवश्यक "
            "झाले, आणि पत्र त्याआधीचे आहे."
        ),
    },
    "papers_which": {
        "en": (
            "Which papers does the insurer say are missing, and does the hospital hold them? Find anything that shows what you sent "
            "and when, such as an email, a courier receipt or an upload message."
        ),
        "hi": (
            "बीमा कंपनी के अनुसार कौन-से कागज़ नहीं मिले, और क्या वे अस्पताल के पास हैं? जो दिखाए कि आपने क्या और कब भेजा, उसे खोजें, जैसे ईमेल, कूरियर की "
            "रसीद या अपलोड का संदेश।"
        ),
        "mr": (
            "विमा कंपनीच्या मते कोणती कागदपत्रे मिळाली नाहीत, आणि ती रुग्णालयाकडे आहेत का? तुम्ही काय आणि कधी पाठवले हे दाखवणारे काही शोधा, उदा. ईमेल, "
            "कुरिअरची पावती किंवा अपलोडचा संदेश."
        ),
    },
    "papers_limits": {
        "en": (
            "Are any of the missing papers ones only you have, such as the signed claim form, an identity proof or bank details? The "
            "circular does not say who sends those, so send them even while you contest the rest."
        ),
        "hi": (
            "क्या न मिले कागज़ों में कुछ ऐसे हैं जो केवल आपके पास हैं, जैसे हस्ताक्षरित दावा फ़ॉर्म, पहचान प्रमाण या बैंक विवरण? परिपत्र नहीं बताता कि वे कौन "
            "भेजे, इसलिए बाकी को चुनौती देते हुए भी उन्हें भेज दें।"
        ),
        "mr": (
            "न मिळालेल्या कागदपत्रांत काही फक्त तुमच्याकडेच आहेत का, उदा. सही केलेला दावा अर्ज, ओळखपत्र किंवा बँक तपशील? ती कोणी पाठवायची हे परिपत्रक "
            "सांगत नाही, म्हणून उरलेल्याला आव्हान देत असतानाही ती पाठवा."
        ),
    },
    "other_reason": {
        "en": (
            "Does the letter give any other reason for refusing the claim? This rule answers only the late report or the missing papers, so "
            "any other reason needs its own answer."
        ),
        "hi": (
            "क्या पत्र में दावा अस्वीकार करने का कोई और कारण भी है? यह नियम केवल देर से दी गई सूचना या न मिले कागज़ों का उत्तर है, इसलिए किसी और कारण का उत्तर अलग से "
            "देना होगा।"
        ),
        "mr": (
            "पत्रात दावा नाकारण्याचे दुसरे काही कारण आहे का? हा नियम फक्त उशिरा दिलेल्या सूचनेला किंवा न मिळालेल्या कागदपत्रांना उत्तर देतो, म्हणून दुसऱ्या कारणाचे "
            "उत्तर वेगळे द्यावे लागेल."
        ),
    },
    "non_payable": {
        "en": (
            "Which items were deducted, how much for each, and where does your policy say each one is not payable? Check whether your "
            "policy has a cover for consumables, which some policies add."
        ),
        "hi": (
            "कौन-सी मदें काटी गईं, हर एक की कितनी राशि, और आपकी पॉलिसी में कहाँ लिखा है कि वह देय नहीं है? देखें कि आपकी पॉलिसी में उपभोग्य सामग्री का कवर है या "
            "नहीं, जो कुछ पॉलिसियों में जोड़ा जाता है।"
        ),
        "mr": (
            "कोणत्या बाबी कापल्या, प्रत्येकीची किती रक्कम, आणि ती देय नाही असे तुमच्या पॉलिसीत कुठे लिहिले आहे? तुमच्या पॉलिसीत उपभोग्य साहित्याचे संरक्षण आहे "
            "का ते पाहा; काही पॉलिसींमध्ये ते जोडलेले असते."
        ),
    },
}

QUESTIONS: Texts = {
    "waiting_terms": {
        "en": (
            "Please state the waiting period relied on, its clause and its length, the date it was counted from, and how coverage "
            "under earlier policies was counted."
        ),
        "hi": "कृपया बताएँ कि किस प्रतीक्षा अवधि पर निर्भरता है, उसका खंड और लंबाई, वह किस तारीख से गिनी गई, और पहले की पॉलिसियों का बीमा कैसे गिना गया।",
        "mr": "कोणत्या प्रतीक्षा कालावधीवर अवलंबून आहात, त्याचे कलम आणि लांबी, तो कोणत्या तारखेपासून मोजला, आणि आधीच्या पॉलिसींचे संरक्षण कसे मोजले ते कृपया सांगा.",
    },
    "papers_list": {
        "en": "Please list each paper that is missing, the date you asked for it, and whom you asked.",
        "hi": "कृपया हर उस कागज़ की सूची दें जो नहीं मिला, आपने उसे किस तारीख को माँगा, और किससे माँगा।",
        "mr": "न मिळालेल्या प्रत्येक कागदपत्राची यादी, ते कोणत्या तारखेला मागितले आणि कोणाकडे मागितले ते कृपया द्या.",
    },
    "late_or_papers": {
        "en": (
            "IRDAI says that no claim may be rejected or closed because papers are missing or it was reported late "
            f"({POLICYHOLDER_CIRCULAR}, Section I, Part B, item V.1(ii)). Please explain how your decision follows this."
        ),
        "hi": (
            "IRDAI के अनुसार दस्तावेज़ों के अभाव में या दावे की सूचना देर से देने के कारण किसी भी दावे को अस्वीकार या बंद नहीं किया जा सकता "
            f"({POLICYHOLDER_CIRCULAR}, खंड I, भाग B, मद V.1(ii))। कृपया बताएँ कि आपका निर्णय इसका पालन कैसे करता है।"
        ),
        "mr": (
            "IRDAI नुसार कागदपत्रांच्या अभावी किंवा दाव्याची सूचना उशिरा दिल्यामुळे कोणताही दावा नाकारता किंवा बंद करता येत नाही "
            f"({POLICYHOLDER_CIRCULAR}, विभाग I, भाग B, बाब V.1(ii)). तुमचा निर्णय याचे पालन कसे करतो ते कृपया सांगा."
        ),
    },
    "non_payable_list": {
        "en": "Please list each item deducted, its amount, and the policy term that makes it not payable.",
        "hi": "कृपया काटी गई हर मद, उसकी राशि, और पॉलिसी की वह शर्त बताएँ जिसके कारण वह देय नहीं है।",
        "mr": "कापलेली प्रत्येक बाब, तिची रक्कम, आणि ती देय नसल्याची पॉलिसीची अट कृपया सांगा.",
    },
}

_REGULATIONS = {
    "en": "IRDAI (Insurance Products) Regulations, 2024 (20 March 2024)",
    "hi": "IRDAI (बीमा उत्पाद) विनियम, 2024 (20 मार्च 2024)",
    "mr": "IRDAI (विमा उत्पादने) विनियम, 2024 (20 मार्च 2024)",
}
_GUIDELINE_NAME = {
    "en": f"IRDAI Guidelines on Standardization of Exclusions, {EXCLUSIONS_GUIDELINE} (September 2019)",
    "hi": f"IRDAI अपवर्जनों के मानकीकरण के दिशानिर्देश, {EXCLUSIONS_GUIDELINE} (सितंबर 2019)",
    "mr": f"IRDAI अपवर्जनांच्या प्रमाणीकरणाची मार्गदर्शक तत्त्वे, {EXCLUSIONS_GUIDELINE} (सप्टेंबर 2019)",
}
_POLICYHOLDER_NAME = {
    "en": f"IRDAI Master Circular on Protection of Policyholders' Interests, {POLICYHOLDER_CIRCULAR} (5 September 2024)",
    "hi": f"IRDAI पॉलिसीधारकों के हितों के संरक्षण पर मास्टर परिपत्र, {POLICYHOLDER_CIRCULAR} (5 सितंबर 2024)",
    "mr": f"IRDAI पॉलिसीधारकांच्या हितसंरक्षणाचे मास्टर परिपत्रक, {POLICYHOLDER_CIRCULAR} (5 सप्टेंबर 2024)",
}
_LATE_OR_PAPERS_CLAUSE = {
    "en": "Section I, Part B, item V.1(ii); Section II, Chapter V, item 22",
    "hi": "खंड I, भाग B, मद V.1(ii); खंड II, अध्याय V, मद 22",
    "mr": "विभाग I, भाग B, बाब V.1(ii); विभाग II, प्रकरण V, बाब 22",
}
_REASSESS = {
    "en": "Ask the insurer to withdraw this ground and reassess the claim.",
    "hi": "बीमाकर्ता से यह आधार वापस लेने और दावे का पुनर्मूल्यांकन करने को कहें।",
    "mr": "विमा कंपनीला हे कारण मागे घेऊन दाव्याचे पुनर्मूल्यांकन करण्यास सांगा.",
}


def provision(
    clause: Dict[str, str], summary: Dict[str, str], source: Dict[str, str] | None = None, remedy: Dict[str, str] = _REASSESS,
) -> Texts:
    """Without ``source`` the provision is in the 2024 circular, which the catalogue names itself."""
    return {
        lang: {
            **({"statute_or_circular": source[lang]} if source else {}),
            "clause_reference": clause[lang], "violation_summary": summary[lang], "legal_remedy": remedy[lang],
        }
        for lang in ("en", "hi", "mr")
    }


_CAP_SUMMARY = {
    "en": "The claim was refused for a waiting period after 36 months of continuous coverage.",
    "hi": "36 महीनों के निरंतर बीमा के बाद प्रतीक्षा अवधि के कारण दावा अस्वीकार किया गया।",
    "mr": "36 महिन्यांच्या सलग विमा संरक्षणानंतर प्रतीक्षा कालावधीमुळे दावा नाकारला.",
}
_ACCIDENT_SUMMARY = {
    "en": "A waiting period was applied to treatment after an accident.",
    "hi": "दुर्घटना के बाद के उपचार पर प्रतीक्षा अवधि लगाई गई।",
    "mr": "अपघातानंतरच्या उपचारांना प्रतीक्षा कालावधी लावला.",
}

# Same keys as the grounds: each ground rests on exactly one provision.
VIOLATIONS: Dict[str, Texts] = {
    "waiting_cap_disease": provision(
        {"en": "Schedule III, clause 1.7 (Specific waiting period)", "hi": "अनुसूची III, खंड 1.7 (विशिष्ट प्रतीक्षा अवधि)",
         "mr": "अनुसूची III, कलम 1.7 (विशिष्ट प्रतीक्षा कालावधी)"}, _CAP_SUMMARY, _REGULATIONS),
    "waiting_cap_declared": provision(
        {"en": "Schedule III, clause 7 (Pre-existing diseases)", "hi": "अनुसूची III, खंड 7 (पहले से मौजूद रोग)",
         "mr": "अनुसूची III, कलम 7 (पूर्वीपासूनचे आजार)"}, _CAP_SUMMARY, _REGULATIONS),
    "waiting_accident_disease": provision(
        {"en": "Chapter III, code Excl02, point (a)", "hi": "अध्याय III, कोड Excl02, बिंदु (a)", "mr": "प्रकरण III, कोड Excl02, मुद्दा (a)"},
        _ACCIDENT_SUMMARY, _GUIDELINE_NAME),
    "waiting_accident_initial": provision(
        {"en": "Chapter III, code Excl03, point (a)", "hi": "अध्याय III, कोड Excl03, बिंदु (a)", "mr": "प्रकरण III, कोड Excl03, मुद्दा (a)"},
        _ACCIDENT_SUMMARY, _GUIDELINE_NAME),
    "waiting_initial_over": provision(
        {"en": "Chapter III, code Excl03, point (b)", "hi": "अध्याय III, कोड Excl03, बिंदु (b)", "mr": "प्रकरण III, कोड Excl03, मुद्दा (b)"},
        {"en": "The waiting period of the first 30 days was applied after more than twelve months of continuous coverage.",
         "hi": "बारह महीनों से अधिक के निरंतर बीमा के बाद पहले 30 दिनों की प्रतीक्षा अवधि लगाई गई।",
         "mr": "बारा महिन्यांपेक्षा जास्त सलग विमा संरक्षणानंतर पहिल्या 30 दिवसांचा प्रतीक्षा कालावधी लावला."}, _GUIDELINE_NAME),
    "hospital_papers": provision(
        {"en": "Chapter I, paragraph 17(c) (Settlement of Claims)", "hi": "अध्याय I, पैरा 17(c) (दावों का निपटान)",
         "mr": "प्रकरण I, परिच्छेद 17(c) (दाव्यांचा निपटारा)"},
        {"en": "The claim was refused for documents that the insurer should have collected from the hospital.",
         "hi": "दावा उन दस्तावेज़ों के लिए अस्वीकार हुआ जो बीमा कंपनी को अस्पताल से लेने चाहिए थे।",
         "mr": "विमा कंपनीने रुग्णालयाकडून घ्यायला हव्या होत्या अशा कागदपत्रांसाठी दावा नाकारला."}),
    "late_claim": provision(
        _LATE_OR_PAPERS_CLAUSE,
        {"en": "The whole claim was refused because it was reported late or its papers came late.",
         "hi": "सूचना या कागज़ देर से देने के कारण पूरा दावा अस्वीकार किया गया।",
         "mr": "सूचना किंवा कागदपत्रे उशिरा दिल्यामुळे संपूर्ण दावा नाकारला."}, _POLICYHOLDER_NAME),
    "missing_papers": provision(
        _LATE_OR_PAPERS_CLAUSE,
        {"en": "The whole claim was refused because papers are missing.",
         "hi": "कागज़ न मिलने के कारण पूरा दावा अस्वीकार किया गया।",
         "mr": "कागदपत्रे न मिळाल्यामुळे संपूर्ण दावा नाकारला."}, _POLICYHOLDER_NAME),
}
