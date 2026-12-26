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
from datetime import date
from typing import Iterable, List, Optional, Sequence

from billnyay.bill_checks import BillFinding, FindingLine
from billnyay.letter_points import LetterPoint, point
from billnyay.package_view import PackageView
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


def _exact(value: float) -> str:
    return f"₹{value:,.0f}" if float(value).is_integer() else f"₹{value:,.2f}"


_TEXT = {
    "en": {
        "subject": "SUBJECT: Request for an itemised explanation of hospital charges above CGHS reference rates",
        "to": "To the Billing Department / Patient Grievance Cell,",
        "intro": (
            "I request a written explanation of the charges listed below. Each one under “Lines billed above the reference” was compared with the "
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
        "q_subject": (
            "SUBJECT: Request for an explanation of the hospital bill"
        ),
        "q_intro": (
            "I request a written explanation of the points listed below. They are questions, not proof that any charge is wrong."
        ),
        "q_heading": (
            "Questions about the bill:"
        ),
        "repeated_line": (
            "- {item} is on the bill {count} times at {each} each, {total} in all. Please confirm that each one was done, and on which date."
        ),
        "total_differs": (
            "- By my reading, the lines add up to {total}, but the bill states {stated}. Please explain the difference of {difference}."
        ),
        "more_days_than_stay": (
            "- {items}: {billed} days are billed, but the stay from {admission} to {discharge} covers at most {possible}. Please say which days these are."
        ),
        "beside_package": (
            "- {package} is billed as a package, and these are billed separately: {items}. The CGHS rate list, a public reference and not a cap on a private hospital's charges, counts such items as part of a package. Please say what your package includes."
        ),
        "package": (
            "- {operations}, with {items}: {billed} in all. The CGHS rate list has one price for the operation and counts these items in it: {reference} ({rows}). "
            "It is a public reference, not a cap on a private hospital's charges. Please say what your price for the operation includes."
        ),
        "separate": (
            "- {item}: {charged} is billed separately. The CGHS rate list, a public reference and not a cap on a private hospital's charges, counts it in another charge. Please say why it is separate."
        ),
        "unexplained": (
            "- {item}: {charged} is billed. Please say what this covers, how many were given, and the price of each."
        ),
        "more": "and {count} more",
        "q_ask": (
            "Please reply in writing."
        ),
        "close": "Yours faithfully,\nThe patient or their representative",
    },
    "hi": {
        "subject": "विषय: CGHS संदर्भ दरों से अधिक अस्पताल शुल्कों का मदवार स्पष्टीकरण देने का अनुरोध",
        "to": "बिलिंग विभाग / रोगी शिकायत प्रकोष्ठ के नाम,",
        "intro": (
            "मैं नीचे दिए गए शुल्कों का लिखित स्पष्टीकरण चाहता/चाहती हूँ। “संदर्भ से अधिक बिल की गई मदें” के नीचे की प्रत्येक मद की तुलना केंद्रीय सरकार "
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
        "q_subject": (
            "विषय: अस्पताल के बिल के स्पष्टीकरण का अनुरोध"
        ),
        "q_intro": (
            "मैं नीचे दी गई बातों का लिखित स्पष्टीकरण चाहता/चाहती हूँ। ये प्रश्न हैं, किसी शुल्क के गलत होने का प्रमाण नहीं।"
        ),
        "q_heading": (
            "बिल के बारे में प्रश्न:"
        ),
        "repeated_line": (
            "- {item} बिल में {count} बार है, हर बार {each}, कुल {total}। कृपया पुष्टि करें कि यह हर बार किया गया और किस तारीख को।"
        ),
        "total_differs": (
            "- मेरे हिसाब से मदों का जोड़ {total} है, पर बिल में {stated} लिखा है। कृपया {difference} के अंतर का कारण बताएँ।"
        ),
        "more_days_than_stay": (
            "- {items}: {billed} दिनों का बिल है, पर {admission} से {discharge} तक भर्ती में अधिकतम {possible} दिन होते हैं। कृपया बताएँ कि ये कौन-से दिन हैं।"
        ),
        "beside_package": (
            "- {package} का बिल पैकेज के रूप में है, और ये मदें अलग से बिल की गई हैं: {items}। CGHS दर सूची ऐसी मदों को पैकेज का हिस्सा मानती है। वह एक सार्वजनिक संदर्भ है, निजी अस्पताल के शुल्कों की सीमा नहीं। कृपया बताएँ कि आपके पैकेज में क्या शामिल है।"
        ),
        "package": (
            "- {operations}, साथ में {items}: कुल {billed}। CGHS दर सूची में ऑपरेशन की एक ही दर है और ये मदें उसी में गिनी जाती हैं: {reference} ({rows})। "
            "यह एक सार्वजनिक संदर्भ है, निजी अस्पताल के शुल्कों की सीमा नहीं। कृपया बताएँ कि आपके ऑपरेशन के शुल्क में क्या-क्या शामिल है।"
        ),
        "separate": (
            "- {item}: {charged} का अलग से बिल है। CGHS दर सूची, जो एक सार्वजनिक संदर्भ है, निजी अस्पताल के शुल्कों की सीमा नहीं, इसे किसी दूसरे शुल्क में गिनती है। कृपया बताएँ कि यह अलग क्यों है।"
        ),
        "unexplained": (
            "- {item}: {charged} का बिल है। कृपया बताएँ कि इसमें क्या शामिल है, कितनी संख्या में दिया गया, और हर एक की कीमत क्या है।"
        ),
        "more": "और {count} अन्य",
        "q_ask": (
            "कृपया लिखित उत्तर दें।"
        ),
        "close": "भवदीय,\nरोगी या उनके प्रतिनिधि",
    },
    "mr": {
        "subject": "विषय: CGHS संदर्भ दरांपेक्षा जास्त रुग्णालय शुल्कांचे बाबनिहाय स्पष्टीकरण देण्याची विनंती",
        "to": "बिलिंग विभाग / रुग्ण तक्रार कक्ष यांना,",
        "intro": (
            "खालील शुल्कांचे लेखी स्पष्टीकरण मिळावे अशी विनंती आहे. “संदर्भापेक्षा जास्त बिल केलेल्या बाबी” या यादीतील प्रत्येक बाबीची तुलना केंद्र सरकार आरोग्य "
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
        "q_subject": (
            "विषय: रुग्णालयाच्या बिलाचे स्पष्टीकरण देण्याची विनंती"
        ),
        "q_intro": (
            "खालील मुद्द्यांचे लेखी स्पष्टीकरण मिळावे अशी विनंती आहे. हे प्रश्न आहेत, कोणतेही शुल्क चुकीचे असल्याचा पुरावा नाही."
        ),
        "q_heading": (
            "बिलाबद्दल प्रश्न:"
        ),
        "repeated_line": (
            "- {item} बिलात {count} वेळा आहे, प्रत्येक वेळी {each}, एकूण {total}. हे प्रत्येक वेळी केले का आणि कोणत्या तारखेला, ते कृपया कळवा."
        ),
        "total_differs": (
            "- माझ्या वाचनानुसार बाबींची बेरीज {total} आहे, पण बिलात {stated} लिहिले आहे. कृपया {difference} च्या फरकाचे कारण सांगा."
        ),
        "more_days_than_stay": (
            "- {items}: {billed} दिवसांचे बिल आहे, पण {admission} ते {discharge} या मुक्कामात जास्तीत जास्त {possible} दिवस होतात. हे कोणते दिवस आहेत ते कृपया सांगा."
        ),
        "beside_package": (
            "- {package} चे बिल पॅकेज म्हणून आहे, आणि या बाबी वेगळ्या बिल केल्या आहेत: {items}. CGHS दर सूची अशा बाबी पॅकेजचा भाग मानते. ती सार्वजनिक संदर्भ आहे, खाजगी रुग्णालयाच्या शुल्कांची मर्यादा नाही. तुमच्या पॅकेजमध्ये काय समाविष्ट आहे ते कृपया सांगा."
        ),
        "package": (
            "- {operations}, सोबत {items}: एकूण {billed}. CGHS दर सूचीत शस्त्रक्रियेचा एकच दर आहे आणि या बाबी त्यातच धरल्या जातात: {reference} ({rows}). "
            "हा सार्वजनिक संदर्भ आहे, खाजगी रुग्णालयाच्या शुल्कांची मर्यादा नाही. तुमच्या शस्त्रक्रियेच्या शुल्कात काय काय समाविष्ट आहे ते कृपया सांगा."
        ),
        "separate": (
            "- {item}: {charged} चे वेगळे बिल आहे. CGHS दर सूची, जी सार्वजनिक संदर्भ आहे, खाजगी रुग्णालयाच्या शुल्कांची मर्यादा नाही, हे दुसऱ्या शुल्कात मोजते. हे वेगळे का आहे ते कृपया सांगा."
        ),
        "unexplained": (
            "- {item}: {charged} चे बिल आहे. यात काय समाविष्ट आहे, किती दिले, आणि प्रत्येकाची किंमत किती ते कृपया सांगा."
        ),
        "more": "आणि आणखी {count}",
        "q_ask": (
            "कृपया लेखी उत्तर द्या."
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


def finding_question(finding: BillFinding, language: str = "en") -> str:
    """One finding of `billnyay.bill_checks` as the question a letter asks, with its lines and figures."""
    def named(line: FindingLine) -> str:
        return f"{line.item_name} ({_exact(line.charged)})"

    def day(iso: Optional[str]) -> str:
        return date.fromisoformat(iso).strftime("%d/%m/%Y") if iso else ""

    first = finding.lines[0] if finding.lines else None
    return _TEXT.get(language, _TEXT["en"])[finding.kind].format(
        item=first.item_name if first else "", count=len(finding.lines), each=_exact(first.charged if first else 0),
        items="; ".join(named(line) for line in finding.lines), total=_exact(finding.lines_total),
        stated=_exact(finding.stated_total or 0), difference=_exact(finding.difference or 0),
        billed=finding.days_billed, possible=finding.days_possible, admission=day(finding.admission), discharge=day(finding.discharge),
        package=named(finding.package) if finding.package else "",
    )


_MOST_NAMED = 8


def _included(view: PackageView) -> list:
    """The lines the package includes, largest first."""
    return sorted(next((g.lines for g in view.groups if g.place == "included"), []), key=lambda x: -x.charged)


def package_question(view: PackageView, language: str = "en") -> str:
    """An operation and the lines the CGHS package includes, as the question a letter asks. The largest lines are named."""
    t = _TEXT.get(language, _TEXT["en"])

    def named(line) -> str:
        return f"{line.item_name} ({_exact(line.charged)})"

    inside = _included(view)
    items = [named(line) for line in inside[:_MOST_NAMED]]
    if len(inside) > _MOST_NAMED:
        items.append(t["more"].format(count=len(inside) - _MOST_NAMED))
    return t["package"].format(
        operations="; ".join(named(o) for o in view.operations), items="; ".join(items), billed=_exact(view.billed),
        reference=_exact(view.reference or 0), rows="; ".join(f"{o.code}, {o.name}" for o in view.operations),
    )


def letter_points(
    lines: Iterable[QueriedLine], findings: Sequence[BillFinding] = (), packages: Sequence[PackageView] = (),
    separate: Sequence[FindingLine] = (), unexplained: Sequence[FindingLine] = (),
) -> List[LetterPoint]:
    """What each line of `render_bill_query_letter` must state, in the same order. The judge compares the text with it."""
    points = [point([line.item_name, line.row or ""], [line.charged, line.reference], [line.basis or ""]) for line in lines]
    for f in findings:
        named = [*f.lines, *([f.package] if f.package else [])]
        if f.kind == "repeated_line":
            points.append(point([f.lines[0].item_name], [f.lines[0].charged, f.lines_total], [str(len(f.lines))]))
        elif f.kind == "total_differs":
            points.append(point([], [f.lines_total, f.stated_total or 0, f.difference or 0]))
        elif f.kind == "more_days_than_stay":
            points.append(point([x.item_name for x in named], [x.charged for x in named],
                                [str(f.days_billed), str(f.days_possible), f.admission or "", f.discharge or ""]))
        else:
            points.append(point([x.item_name for x in named], [x.charged for x in named]))
    for view in packages:
        inside = _included(view)
        named = [*view.operations, *inside[:_MOST_NAMED]]
        more = [str(len(inside) - _MOST_NAMED)] if len(inside) > _MOST_NAMED else []
        points.append(point([*(x.item_name for x in named), *(f"{o.code}, {o.name}" for o in view.operations)],
                            [*(x.charged for x in named), view.billed, view.reference or 0], more))
    return points + [point([x.item_name], [x.charged]) for x in [*separate, *unexplained]]


def _questions_only(t: dict, questions: List[str], rates: Sequence[str]) -> str:
    return "\n".join([t["q_subject"], "", t["to"], "", t["q_intro"], "", *rates, t["q_heading"], *questions, "", t["q_ask"], "", t["close"], ""])


def render_bill_query_letter(
    lines: Iterable[QueriedLine], rate_version: Optional[str], language: str = "en", hospital: Optional[Hospital] = None,
    findings: Sequence[BillFinding] = (), packages: Sequence[PackageView] = (),
    separate: Sequence[FindingLine] = (), unexplained: Sequence[FindingLine] = (),
) -> str:
    """The letter text. `lines` are the audit's lines above the reference, `findings` the questions that need no rate,
    `packages` operations billed above their package rate, `separate` lines CGHS counts in another charge, and `unexplained`
    lines the person wants explained: at least one of the five. The rate list is named only when something was compared
    with it."""
    lines: List[QueriedLine] = list(lines)
    if not (lines or findings or packages or separate or unexplained):
        raise ValueError("A bill-query letter needs at least one line above the reference or one question.")
    t = _TEXT.get(language, _TEXT["en"])
    questions = [finding_question(finding, language) for finding in findings] + [package_question(p, language) for p in packages]
    questions += [
        t[kind].format(item=line.item_name, charged=_exact(line.charged))
        for kind, group in (("separate", separate), ("unexplained", unexplained)) for line in group
    ]
    if not lines:
        return _questions_only(t, questions, [_rates_used(t, hospital), ""] if packages and hospital is not None else [])
    body = [
        t["q_subject"] if questions else t["subject"],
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
                item=line.item_name, charged=_exact(line.charged), reference=_exact(line.reference), basis=basis
            )
        )
    if questions:
        body += ["", t["q_heading"], *questions]
    body += ["", t["ask"], "", t["close"], ""]
    return "\n".join(body)
