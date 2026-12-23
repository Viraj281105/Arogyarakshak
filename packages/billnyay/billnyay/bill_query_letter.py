"""
BillNyay — offline bill-query letter, built only from the CGHS audit.

Used when no language model is configured and the bill has lines above the CGHS reference. The
generic offline letter is an appeal against an insurer's claim rejection; for a hospital bill
with no denial (demo Scenario A) it spoke of a rejected claim and medical necessity, which the
case does not support. This letter states only what the audit computed: each line, the amount
billed, the reference it was compared with, and the rate list version.

CGHS rates are a public reference, not a cap on a private hospital's charges, and the letter
says so. The Hindi and Marathi texts are machine translated and have not been reviewed by a
native speaker.
"""

from dataclasses import dataclass
from typing import Iterable, List, Optional

from billnyay.hospital import OTHER_PLACE, OTHER_PLACE_TIER_II, Hospital


@dataclass(frozen=True)
class QueriedLine:
    item_name: str
    charged: float
    reference: float
    basis: Optional[str] = None
    row: Optional[str] = None  # "OR089, Total Knee Replacement": lets the hospital look the reference up
    # The bill does not state how many days or visits it covers; the patient said so.
    count_from_patient: bool = False


def _rupees(value: float) -> str:
    return f"₹{value:,.0f}"


_TEXT = {
    "en": {
        "subject": "SUBJECT: Request for an itemised explanation of hospital charges above CGHS reference rates",
        "to": "To the Billing Department / Patient Grievance Cell,",
        "intro": (
            "I request a written explanation of the charges listed below. Each was compared with the "
            "Central Government Health Scheme (CGHS) rate list {version}. CGHS rates are a public "
            "reference, not a cap on a private hospital's charges: the comparison is the reason for "
            "this request, not proof that any charge is wrong."
        ),
        "heading": "Lines billed above the reference:",
        "line": "- {item}: billed {charged}; CGHS reference {reference}{basis}",
        "count": "count given by the patient, not stated on the bill",
        "rates": "Rates used: {city}; {accreditation}; {ward}. Please tell me if any of these is wrong.",
        "city": "Tier {tier} city",
        "assumed": "assumed",
        "NABH": "NABH-accredited hospital",
        "NOT_ACCREDITED": "hospital without NABH accreditation",
        "SUPER_SPECIALITY": "super-speciality hospital",
        "GENERAL": "general ward (the semi-private rate is shown, without the 5% reduction)",
        "SEMI_PRIVATE": "semi-private ward",
        "PRIVATE": "private ward",
        "NO_ADMISSION": "no admission to a ward",
        "ask": (
            "For each line, please state what the charge covers, the quantity and unit rate used, and "
            "any package or tariff that applies, and reply in writing."
        ),
        "close": "Yours faithfully,\nThe patient or their representative",
    },
    "hi": {
        "subject": "विषय: CGHS संदर्भ दरों से अधिक अस्पताल शुल्कों का मदवार स्पष्टीकरण देने का अनुरोध",
        "to": "बिलिंग विभाग / रोगी शिकायत प्रकोष्ठ के नाम,",
        "intro": (
            "मैं नीचे दिए गए शुल्कों का लिखित स्पष्टीकरण चाहता/चाहती हूँ। प्रत्येक की तुलना केंद्रीय सरकार "
            "स्वास्थ्य योजना (CGHS) की दर सूची {version} से की गई है। CGHS दरें एक सार्वजनिक संदर्भ हैं, "
            "निजी अस्पताल के शुल्कों की सीमा नहीं: यह तुलना इस अनुरोध का कारण है, किसी शुल्क के गलत होने का प्रमाण नहीं।"
        ),
        "heading": "संदर्भ से अधिक बिल की गई मदें:",
        "line": "- {item}: बिल {charged}; CGHS संदर्भ {reference}{basis}",
        "count": "संख्या रोगी ने बताई, बिल में नहीं लिखी",
        "rates": "उपयोग की गई दरें: {city}; {accreditation}; {ward}। इनमें से कुछ गलत हो तो कृपया बताएँ।",
        "city": "टियर {tier} शहर",
        "assumed": "मान लिया गया",
        "NABH": "NABH मान्यता प्राप्त अस्पताल",
        "NOT_ACCREDITED": "NABH मान्यता के बिना अस्पताल",
        "SUPER_SPECIALITY": "सुपर-स्पेशलिटी अस्पताल",
        "GENERAL": "जनरल वार्ड (अर्ध-निजी वार्ड की दर दिखाई गई है, 5% की कमी के बिना)",
        "SEMI_PRIVATE": "अर्ध-निजी वार्ड",
        "PRIVATE": "निजी वार्ड",
        "NO_ADMISSION": "वार्ड में भर्ती नहीं",
        "ask": (
            "कृपया प्रत्येक मद के लिए बताएँ कि शुल्क में क्या शामिल है, कितनी मात्रा और किस इकाई दर पर, "
            "और कौन-सा पैकेज या टैरिफ लागू है, तथा लिखित उत्तर दें।"
        ),
        "close": "भवदीय,\nरोगी या उनके प्रतिनिधि",
    },
    "mr": {
        "subject": "विषय: CGHS संदर्भ दरांपेक्षा जास्त रुग्णालय शुल्कांचे बाबनिहाय स्पष्टीकरण देण्याची विनंती",
        "to": "बिलिंग विभाग / रुग्ण तक्रार कक्ष यांना,",
        "intro": (
            "खालील शुल्कांचे लेखी स्पष्टीकरण मिळावे अशी विनंती आहे. प्रत्येकाची तुलना केंद्र सरकार आरोग्य "
            "योजनेच्या (CGHS) दर सूची {version} शी केली आहे. CGHS दर हा सार्वजनिक संदर्भ आहे, खाजगी "
            "रुग्णालयाच्या शुल्कांची मर्यादा नाही: ही तुलना या विनंतीचे कारण आहे, कोणतेही शुल्क चुकीचे असल्याचा पुरावा नाही."
        ),
        "heading": "संदर्भापेक्षा जास्त बिल केलेल्या बाबी:",
        "line": "- {item}: बिल {charged}; CGHS संदर्भ {reference}{basis}",
        "count": "संख्या रुग्णाने सांगितली, बिलात नमूद नाही",
        "rates": "वापरलेले दर: {city}; {accreditation}; {ward}. यातील काही चुकीचे असल्यास कृपया कळवा.",
        "city": "टियर {tier} शहर",
        "assumed": "गृहीत धरले",
        "NABH": "NABH मान्यताप्राप्त रुग्णालय",
        "NOT_ACCREDITED": "NABH मान्यता नसलेले रुग्णालय",
        "SUPER_SPECIALITY": "सुपर-स्पेशालिटी रुग्णालय",
        "GENERAL": "जनरल वॉर्ड (निम-खाजगी वॉर्डचा दर दाखवला आहे, 5% कपात न करता)",
        "SEMI_PRIVATE": "निम-खाजगी वॉर्ड",
        "PRIVATE": "खाजगी वॉर्ड",
        "NO_ADMISSION": "वॉर्डमध्ये दाखल नाही",
        "ask": (
            "कृपया प्रत्येक बाबीसाठी शुल्कात काय समाविष्ट आहे, किती प्रमाण आणि कोणत्या एकक दराने, आणि कोणते "
            "पॅकेज किंवा टॅरिफ लागू आहे ते सांगा आणि लेखी उत्तर द्या."
        ),
        "close": "आपला/आपली विश्वासू,\nरुग्ण किंवा त्यांचे प्रतिनिधी",
    },
}


def _rates_used(t: dict, hospital: Hospital) -> str:
    """Which rates the lines were compared with, and which of the three details nobody has confirmed."""
    def said(answer: Optional[str], words: str) -> str:
        return words if answer else f"{words} ({t['assumed']})"

    city = t["city"].format(tier=hospital.tier)
    if hospital.city and hospital.city not in (OTHER_PLACE, OTHER_PLACE_TIER_II):
        city += f" ({hospital.city})"
    return t["rates"].format(
        city=said(hospital.city, city),
        accreditation=said(hospital.accreditation, t[hospital.accreditation or "NABH"]),
        ward=said(hospital.ward, t[hospital.ward or "SEMI_PRIVATE"]),
    )


def render_bill_query_letter(
    lines: Iterable[QueriedLine], rate_version: Optional[str], language: str = "en", hospital: Optional[Hospital] = None
) -> str:
    """The letter text. `lines` must be the audit's lines above the reference; at least one."""
    lines: List[QueriedLine] = list(lines)
    if not lines:
        raise ValueError("A bill-query letter needs at least one line above the reference.")
    t = _TEXT.get(language, _TEXT["en"])
    body = [
        t["subject"],
        "",
        t["to"],
        "",
        t["intro"].format(version=rate_version or "(version not recorded)"),
        *(["", _rates_used(t, hospital)] if hospital is not None else []),
        "",
        t["heading"],
    ]
    for line in lines:
        basis = "; ".join(
            part
            for part in (line.basis, t["count"] if line.count_from_patient else None, f"CGHS row {line.row}" if line.row else None)
            if part
        )
        basis = f" ({basis})" if basis else ""
        body.append(
            t["line"].format(
                item=line.item_name, charged=_rupees(line.charged), reference=_rupees(line.reference), basis=basis
            )
        )
    body += ["", t["ask"], "", t["close"], ""]
    return "\n".join(body)
