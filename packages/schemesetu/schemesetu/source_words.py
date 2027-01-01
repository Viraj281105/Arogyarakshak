"""
What each official source behind an answer says, in plain words and three languages (plan item S8, ADR-085).

The English follows `Citation.supports`; a test checks that no figure or scheme name was added. It is our summary, not a quotation.
NEEDS NATIVE-SPEAKER QA: the Hindi and Marathi were not written or reviewed by a native speaker (#37).
"""

from typing import Dict

from schemesetu.thresholds import MJPJAY, MJPJAY_ORDER_2023, MJPJAY_ORDER_2025, PMJAY, PMJAY_ANTYODAYA, SENIOR_CARD_FAQ, Citation

_LISTED, _AGED_70, _ = PMJAY.citations
_JALNA = MJPJAY.citations[2]


# By the recorded statement: one page of an order can hold two of them. A changed statement loses its words until they are written again.
IN_OUR_WORDS: Dict[str, Dict[str, str]] = {
    _LISTED.supports: {
        "en": "Families were chosen from the SECC survey of 2011 and from lists checked by the states. ASHA and Anganwadi families were added in "
              "March 2024, and everyone aged 70 or above in October 2024, whatever their income.",
        "hi": "परिवार 2011 के SECC सर्वेक्षण और राज्यों द्वारा जाँची गई सूचियों से चुने गए। मार्च 2024 में आशा और आंगनवाड़ी परिवार जोड़े गए, और अक्टूबर 2024 में "
              "70 वर्ष या उससे अधिक आयु के सभी लोग, आय चाहे जो हो।",
        "mr": "कुटुंबे 2011 च्या SECC सर्वेक्षणातून आणि राज्यांनी तपासलेल्या याद्यांमधून निवडली गेली. मार्च 2024 मध्ये आशा आणि अंगणवाडी कुटुंबे जोडली गेली, आणि ऑक्टोबर 2024 मध्ये "
              "70 वर्षे किंवा त्याहून अधिक वयाचे सर्वजण, उत्पन्न कितीही असो.",
    },
    _AGED_70.supports: {
        "en": "Everyone aged 70 or above can get this cover, whatever their income, with a card of their own. Families that are already covered get an extra amount.",
        "hi": "70 वर्ष या उससे अधिक आयु के सभी लोग यह कवर ले सकते हैं, आय चाहे जो हो, और उनका अपना अलग कार्ड बनता है। जो परिवार पहले से कवर में हैं, उन्हें अतिरिक्त राशि मिलती है।",
        "mr": "70 वर्षे किंवा त्याहून अधिक वयाच्या सर्वांना हे संरक्षण मिळू शकते, उत्पन्न कितीही असो, आणि त्यांचे स्वतःचे वेगळे कार्ड बनते. ज्या कुटुंबांना आधीच संरक्षण आहे, त्यांना वाढीव रक्कम मिळते.",
    },
    SENIOR_CARD_FAQ.supports: {
        "en": "Everyone aged 70 or above counts, by the age in Aadhaar and whatever their income. If Aadhaar has only the year of birth, 1 January of the "
              "next year counts. Aadhaar is the only paper needed.",
        "hi": "आधार में लिखी आयु के अनुसार 70 वर्ष या उससे अधिक आयु के सभी लोग पात्र हैं, आय चाहे जो हो। अगर आधार में केवल जन्म का वर्ष है, तो अगले वर्ष की 1 जनवरी मानी जाती है। "
              "केवल आधार कार्ड चाहिए।",
        "mr": "आधारमधील वयानुसार 70 वर्षे किंवा त्याहून अधिक वयाचे सर्वजण पात्र आहेत, उत्पन्न कितीही असो. आधारमध्ये फक्त जन्मवर्ष असेल, तर पुढील वर्षाची 1 जानेवारी धरली जाते. "
              "फक्त आधार कार्ड लागते.",
    },
    PMJAY_ANTYODAYA.supports: {
        "en": "In Maharashtra, AB PM-JAY covers the families on the SECC list, the families of the Antyodaya food scheme, and others that the central government "
              "adds on the state's advice.",
        "hi": "महाराष्ट्र में AB PM-JAY में SECC सूची के परिवार, अंत्योदय अन्न योजना के परिवार, और राज्य की सिफ़ारिश पर केंद्र सरकार द्वारा जोड़े गए अन्य परिवार आते हैं।",
        "mr": "महाराष्ट्रात AB PM-JAY मध्ये SECC यादीतील कुटुंबे, अंत्योदय अन्न योजनेतील कुटुंबे, आणि राज्याच्या शिफारशीवरून केंद्र सरकारने जोडलेली इतर कुटुंबे येतात.",
    },
    MJPJAY_ORDER_2023.supports: {
        "en": "All families in Maharashtra with a ration card are covered, and families with a domicile certificate. The cover is up to Rs 5 lakh for a family in a "
              "year. Some special groups are covered too.",
        "hi": "महाराष्ट्र के सभी राशन कार्ड वाले परिवार और अधिवास प्रमाणपत्र वाले परिवार इसमें आते हैं। हर परिवार को साल में 5 लाख रुपये तक का कवर है। कुछ विशेष समूह भी इसमें आते हैं।",
        "mr": "महाराष्ट्रातील शिधापत्रिका असलेली सर्व कुटुंबे आणि अधिवास प्रमाणपत्र असलेली कुटुंबे यात येतात. प्रत्येक कुटुंबाला वर्षाला 5 लाख रुपयांपर्यंत संरक्षण आहे. काही विशेष गटही यात येतात.",
    },
    MJPJAY_ORDER_2025.supports: {
        "en": "The joint scheme has run since 1 July 2024 and includes all families domiciled in the state. This order lists 2399 treatments; 223 of them are only "
              "for government hospitals.",
        "hi": "संयुक्त योजना 1 जुलाई 2024 से चल रही है और इसमें राज्य के सभी अधिवासी परिवार आते हैं। इस आदेश में 2399 उपचारों की सूची है; इनमें से 223 केवल सरकारी अस्पतालों के लिए हैं।",
        "mr": "एकत्रित योजना 1 जुलै 2024 पासून सुरू आहे आणि तिच्यात राज्यातील सर्व अधिवासी कुटुंबे येतात. या आदेशात 2399 उपचारांची यादी आहे; त्यांपैकी 223 फक्त सरकारी रुग्णालयांसाठी आहेत.",
    },
    _JALNA.supports: {
        "en": "The order of 28 July 2023 covers all families in the state. Since 1 July 2024 the joint scheme covers everyone in Maharashtra, with Rs 5 lakh for a "
              "family in a year.",
        "hi": "28 जुलाई 2023 का आदेश राज्य के सभी परिवारों पर लागू है। 1 जुलाई 2024 से संयुक्त योजना में महाराष्ट्र के सभी लोग आते हैं, हर परिवार को साल में 5 लाख रुपये का कवर है।",
        "mr": "28 जुलै 2023 चा आदेश राज्यातील सर्व कुटुंबांना लागू आहे. 1 जुलै 2024 पासून एकत्रित योजनेत महाराष्ट्रातील सर्वजण येतात, प्रत्येक कुटुंबाला वर्षाला 5 लाख रुपयांचे संरक्षण आहे.",
    },
}


def with_words(citation: Citation) -> Citation:
    return citation.model_copy(update={"in_our_words": IN_OUR_WORDS.get(citation.supports)})
