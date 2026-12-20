"""
Wording of the grievance timeline in English, Hindi and Marathi (week plan task 5.4, first part of issue 189).

Covers the event titles, the step instructions and the visible parts of each deadline's "why am I seeing this" trail
(headline, what is assumed, the trust line). Rule names, source citations and evidence labels stay as recorded, in
English, because they are citations. Hindi and Marathi are MACHINE-WRITTEN and NOT reviewed by a native speaker;
nothing here claims they are idiomatic or legally precise. Dates are ISO (YYYY-MM-DD) in every language. Citations
(rule 14(3)(b), rule 17(8), G.S.R. 828(E)) and the acronyms IRDAI, GRO are kept in Latin script, as the
catalogue does.
"""

from typing import Dict

from bimanyay.catalogue import normalise_language

TEXT: Dict[str, Dict[str, str]] = {
    "title_gro": {
        "en": "Tier 1: Insurer GRO Representation ({insurer})",
        "hi": "चरण 1: बीमा कंपनी के GRO के पास अपील ({insurer})",
        "mr": "टप्पा 1: विमा कंपनीच्या GRO कडे अपील ({insurer})",
    },
    "title_bima": {
        "en": "Tier 2: IRDAI Bima Bharosa Portal Escalation",
        "hi": "चरण 2: IRDAI के बीमा भरोसा पोर्टल पर शिकायत",
        "mr": "टप्पा 2: IRDAI च्या बीमा भरोसा पोर्टलवर तक्रार",
    },
    "title_omb": {
        "en": "Tier 3: Insurance Ombudsman Complaint",
        "hi": "चरण 3: बीमा लोकपाल के पास शिकायत",
        "mr": "टप्पा 3: विमा लोकपालाकडे तक्रार",
    },
    "instr_gro": {
        "en": (
            "Submit the formal appeal to the Grievance Redressal Officer of the insurance company. "
            "IRDAI says the insurer must resolve a complaint within 14 days."
        ),
        "hi": (
            "बीमा कंपनी के शिकायत निवारण अधिकारी को औपचारिक अपील भेजें। IRDAI के अनुसार बीमा कंपनी को "
            "14 दिनों में शिकायत का समाधान करना होता है।"
        ),
        "mr": (
            "विमा कंपनीच्या तक्रार निवारण अधिकाऱ्याकडे औपचारिक अपील सादर करा. IRDAI नुसार विमा कंपनीने "
            "14 दिवसांत तक्रारीचे निराकरण करावे."
        ),
    },
    "instr_bima": {
        "en": (
            "If the insurer fails to resolve within 14 days or rejects the appeal, register an online "
            "complaint on the IRDAI Bima Bharosa portal (bimabharosa.irdai.gov.in) with the GRO token reference."
        ),
        "hi": (
            "यदि बीमा कंपनी 14 दिनों में समाधान नहीं करती या अपील अस्वीकार करती है, तो IRDAI के बीमा भरोसा पोर्टल "
            "(bimabharosa.irdai.gov.in) पर GRO के टोकन संदर्भ के साथ ऑनलाइन शिकायत दर्ज करें।"
        ),
        "mr": (
            "विमा कंपनीने 14 दिवसांत निराकरण केले नाही किंवा अपील नाकारली, तर IRDAI च्या बीमा भरोसा पोर्टलवर "
            "(bimabharosa.irdai.gov.in) GRO च्या टोकन संदर्भासह ऑनलाइन तक्रार नोंदवा."
        ),
    },
    "instr_omb": {
        "en": (
            "File a written or online complaint with the jurisdictional Insurance Ombudsman within one year "
            "of the insurer's rejection or unsatisfactory reply (Insurance Ombudsman Rules, 2017, rule 14(3)(b)). "
            "The award is binding on the insurer (rule 17(8)) and cannot exceed INR 50 lakh including relevant "
            "expenses (rule 17(3)(ii), as amended by G.S.R. 828(E) dated 09.11.2023)."
        ),
        "hi": (
            "बीमा कंपनी के अस्वीकार करने या असंतोषजनक उत्तर देने के एक वर्ष के भीतर, अपने क्षेत्र के बीमा लोकपाल के पास "
            "लिखित या ऑनलाइन शिकायत दर्ज करें (बीमा लोकपाल नियम, 2017, नियम 14(3)(b))। निर्णय बीमा कंपनी पर बाध्यकारी है "
            "(नियम 17(8)) और संबंधित खर्चों सहित ₹50 लाख से अधिक नहीं हो सकता (नियम 17(3)(ii), G.S.R. 828(E) दिनांक 09.11.2023 द्वारा संशोधित)।"
        ),
        "mr": (
            "विमा कंपनीने नाकारल्यापासून किंवा असमाधानकारक उत्तर दिल्यापासून एक वर्षाच्या आत, तुमच्या क्षेत्रातील विमा लोकपालाकडे "
            "लेखी किंवा ऑनलाइन तक्रार नोंदवा (विमा लोकपाल नियम, 2017, नियम 14(3)(b)). निवाडा विमा कंपनीवर बंधनकारक आहे "
            "(नियम 17(8)) आणि संबंधित खर्चासह ₹50 लाखांपेक्षा जास्त असू शकत नाही (नियम 17(3)(ii), G.S.R. 828(E) दिनांक 09.11.2023 नुसार सुधारित)."
        ),
    },
    "instr_omb_no_reply": {
        "en": (
            " The date above is counted from the dispute start date because the insurer's reply date was "
            "not given; if the insurer replied before that, your real deadline is earlier."
        ),
        "hi": (
            " ऊपर की तारीख विवाद की शुरुआत की तारीख से गिनी गई है क्योंकि बीमा कंपनी के उत्तर की तारीख नहीं दी गई; "
            "यदि बीमा कंपनी ने उससे पहले उत्तर दिया था, तो आपकी असली अंतिम तारीख पहले की है।"
        ),
        "mr": (
            " वरील तारीख वादाच्या सुरुवातीच्या तारखेपासून मोजली आहे कारण विमा कंपनीच्या उत्तराची तारीख दिलेली नाही; "
            "विमा कंपनीने त्याआधी उत्तर दिले असेल, तर तुमची खरी अंतिम तारीख आधीची आहे."
        ),
    },
    "instr_omb_earliest": {
        "en": (
            " You can complain once the insurer has rejected your appeal or sent a reply you do not accept, or "
            "if it has not replied for one month (rule 14(3)(a))."
        ),
        "hi": (
            " बीमा कंपनी के अपील अस्वीकार करने, असंतोषजनक उत्तर देने, या एक महीने तक उत्तर न देने पर आप शिकायत कर सकते हैं "
            "(नियम 14(3)(a))।"
        ),
        "mr": (
            " विमा कंपनीने अपील नाकारल्यास, असमाधानकारक उत्तर दिल्यास किंवा एक महिना उत्तर न दिल्यास तुम्ही तक्रार करू शकता "
            "(नियम 14(3)(a))."
        ),
    },
    "instr_omb_late": {
        "en": (
            " The year has passed, but the Ombudsman may still accept a late complaint after hearing the insurer's "
            "objections (rule 14(4)). File as soon as you can and explain in writing why it is late."
        ),
        "hi": (
            " एक वर्ष बीत चुका है, फिर भी बीमा कंपनी की आपत्तियाँ सुनने के बाद लोकपाल देर से की गई शिकायत स्वीकार कर सकते हैं "
            "(नियम 14(4))। जल्द से जल्द शिकायत करें और देरी का कारण लिखित में बताएँ।"
        ),
        "mr": (
            " एक वर्ष उलटून गेले आहे, तरी विमा कंपनीच्या हरकती ऐकल्यानंतर लोकपाल उशिरा केलेली तक्रार स्वीकारू शकतात "
            "(नियम 14(4)). शक्य तितक्या लवकर तक्रार करा आणि उशिराचे कारण लेखी सांगा."
        ),
    },
    "headline": {
        "en": "This deadline is {deadline} — {days} days {basis}.",
        "hi": "यह अंतिम तारीख {deadline} है — {basis} {days} दिन।",
        "mr": "ही अंतिम तारीख {deadline} आहे — {basis} {days} दिवस.",
    },
    "basis_reply": {
        "en": "after the insurer's reply of {reply}",
        "hi": "बीमा कंपनी के {reply} के उत्तर के बाद",
        "mr": "विमा कंपनीच्या {reply} च्या उत्तरानंतर",
    },
    "basis_gro": {
        "en": "after the GRO deadline",
        "hi": "GRO की अंतिम तारीख के बाद",
        "mr": "GRO च्या अंतिम तारखेनंतर",
    },
    "basis_start": {
        "en": "after the dispute start date",
        "hi": "विवाद की शुरुआत की तारीख के बाद",
        "mr": "वादाच्या सुरुवातीच्या तारखेनंतर",
    },
    "u_clock_start": {
        "en": (
            "The deadline is counted from the dispute start date given to the app. When the insurer actually "
            "received or acknowledged the dispute is not recorded."
        ),
        "hi": (
            "अंतिम तारीख ऐप को दी गई विवाद की शुरुआत की तारीख से गिनी गई है। बीमा कंपनी को विवाद असल में कब मिला या "
            "उसने कब पावती दी, यह दर्ज नहीं है।"
        ),
        "mr": (
            "अंतिम तारीख अॅपला दिलेल्या वादाच्या सुरुवातीच्या तारखेपासून मोजली आहे. विमा कंपनीला वाद प्रत्यक्षात कधी मिळाला "
            "किंवा तिने कधी पोच दिली हे नोंदलेले नाही."
        ),
    },
    "u_calendar_days": {
        "en": "Days are counted as calendar days; holidays and working-day rules are not applied.",
        "hi": "दिन कैलेंडर के दिनों के रूप में गिने गए हैं; छुट्टियाँ और कार्य-दिवस के नियम लागू नहीं किए गए।",
        "mr": "दिवस कॅलेंडरच्या दिवसांप्रमाणे मोजले आहेत; सुट्ट्या आणि कामकाजाच्या दिवसांचे नियम लावलेले नाहीत.",
    },
    "u_start_unreadable": {
        "en": "The start date given could not be read, so today's date was used. Check every date below.",
        "hi": "दी गई शुरुआत की तारीख पढ़ी नहीं जा सकी, इसलिए आज की तारीख ली गई। नीचे की हर तारीख जाँचें।",
        "mr": "दिलेली सुरुवातीची तारीख वाचता आली नाही, म्हणून आजची तारीख घेतली. खालील प्रत्येक तारीख तपासा.",
    },
    "u_escalation": {
        "en": (
            "This window is placed immediately after the 14-day GRO window; the date the complaint was "
            "actually escalated is not recorded."
        ),
        "hi": "यह अवधि 14 दिनों की GRO अवधि के तुरंत बाद रखी गई है; शिकायत असल में किस तारीख को आगे बढ़ाई गई, यह दर्ज नहीं है।",
        "mr": "हा कालावधी 14 दिवसांच्या GRO कालावधीनंतर लगेच धरला आहे; तक्रार प्रत्यक्षात कोणत्या तारखेला पुढे नेली ते नोंदलेले नाही.",
    },
    "u_rejection_not_used": {
        "en": (
            "The rule counts one year from the insurer's rejection or unsatisfactory reply. That date was "
            "not given, so the dispute start date is used instead: if the insurer replied before that, "
            "the real deadline is EARLIER than shown."
        ),
        "hi": (
            "नियम बीमा कंपनी के अस्वीकार करने या असंतोषजनक उत्तर से एक वर्ष गिनता है। वह तारीख नहीं दी गई, इसलिए विवाद की "
            "शुरुआत की तारीख ली गई है: यदि बीमा कंपनी ने उससे पहले उत्तर दिया था, तो असली अंतिम तारीख दिखाई गई तारीख से पहले की है।"
        ),
        "mr": (
            "नियम विमा कंपनीने नाकारल्यापासून किंवा असमाधानकारक उत्तर दिल्यापासून एक वर्ष मोजतो. ती तारीख दिलेली नाही, म्हणून वादाची "
            "सुरुवातीची तारीख घेतली आहे: विमा कंपनीने त्याआधी उत्तर दिले असेल, तर खरी अंतिम तारीख दाखवलेल्या तारखेपेक्षा आधीची आहे."
        ),
    },
    "trust_label": {
        "en": "Computed from the date you entered",
        "hi": "आपकी दी गई तारीख से गणना की गई",
        "mr": "तुम्ही दिलेल्या तारखेवरून मोजले",
    },
    "trust_detail": {
        "en": "Exact arithmetic on your date; the period itself is as cited, not independently re-checked at runtime.",
        "hi": "आपकी तारीख पर सटीक गणना; अवधि वही है जो उद्धृत है, चलते समय अलग से दोबारा जाँची नहीं गई।",
        "mr": "तुमच्या तारखेवर अचूक गणना; कालावधी उद्धृत केल्याप्रमाणे आहे, चालू असताना स्वतंत्रपणे पुन्हा तपासलेला नाही.",
    },
}


def t(key: str, language: str = "en", **params: object) -> str:
    """The wording for ``key`` in ``language`` ("hi", "mr"; anything else is English), with ``params`` filled in."""
    return TEXT[key][normalise_language(language)].format(**params)
