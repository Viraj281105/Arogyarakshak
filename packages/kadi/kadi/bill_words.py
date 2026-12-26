"""
Kadi: hospital bill wording in Hindi and Marathi, read as English bill wording (ADR-049).

The rules for bill lines (what is a charge, a total or a name; which kind it is; which CGHS row it may be) are written for
English. This turns "खोली भाडे ३ दिवस" into "room rent 3 days", so the same rules apply to all three languages. The line
itself is always kept and shown as the hospital printed it.

UNREVIEWED: the list was written by the engineering team, not by a translator or a native speaker. Three things keep a
wrong or missing word from doing harm:

  * ``complete`` is False as soon as one word is not in the list. Such a line is never compared with a rate;
  * a word that means two things on a bill is left out: "भूल" (anaesthesia in Marathi, a mistake in Hindi), "सुई" (needle or
    injection), "पैर" and "पाय" (leg or foot), "हात" (hand or arm), "रक्त संक्रमण" (transfusion or infection), "आकार" (charge or size);
  * the person is shown the English reading beside the line.
"""

import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional, Tuple

# English wording: the ways it is written, separated by "|". Spelling variants that `_fold` removes are not repeated.
_CHARGES = {
    # room and care
    "room": "कमरा|कमरे|कक्ष|रूम|खोली|खोलीचे|खोलीचा|खोलीची",
    "rent": "किराया|भाड़ा|भाडे|रेंट",
    "ward": "वार्ड|वॉर्ड",
    "bed": "बेड|बिस्तर|पलंग|खाट|खाटेचे",
    "icu": "आईसीयू|आयसीयू|आई सी यू|आय सी यू|अतिदक्षता विभाग|अतिदक्षता कक्ष|गहन चिकित्सा कक्ष|गहन चिकित्सा इकाई|सघन चिकित्सा कक्ष|सघन चिकित्सा इकाई",
    "nicu": "एनआईसीयू|एनआयसीयू",
    "nursing": "नर्सिंग|परिचर्या|परिचारिका|नर्स",
    "food": "भोजन|खाना|जेवण|आहार",
    "diet": "डाइट|डायट",
    # doctor
    "doctor consultation": "डॉक्टर जांच|डॉक्टर तपासणी|डॉक्टर सलाह|डॉक्टर सल्ला|चिकित्सक परामर्श|वैद्यकीय सल्ला",
    "doctor": "डॉक्टर|डाक्टर|डॉक्टरांची|डॉक्टरांचे|चिकित्सक",
    "consultation": "परामर्श|कंसल्टेशन|सल्ला|सलाह",
    "visit": "विजिट|व्हिजिट|भेट",
    "surgeon": "सर्जन|शल्यचिकित्सक|शल्य चिकित्सक",
    "anaesthetist": "भूलतज्ज्ञ|भूलतज्ञ|भूल तज्ज्ञ|भूल तज्ञ|निश्चेतक|एनेस्थेटिस्ट",
    "anaesthesia charges": "भूल शुल्क",
    # treatment
    "operation theatre": "ऑपरेशन थिएटर|ऑपरेशन थियेटर|ओटी|ओ टी|शल्यगृह|शल्य कक्ष|शस्त्रक्रियागृह|शस्त्रक्रिया गृह",
    "operation": "ऑपरेशन|आपरेशन",
    "surgery": "सर्जरी|शल्यक्रिया|शल्य क्रिया|शल्यचिकित्सा|शल्य चिकित्सा|शस्त्रक्रिया",
    "anaesthesia": "एनेस्थीसिया|अनेस्थेसिया|ऍनेस्थेशिया|निश्चेतना|संज्ञाहरण",
    "dialysis": "डायलिसिस|डायलेसिस|अपोहन",
    "blood transfusion": "रक्त चढ़ाना|रक्ताधान|ब्लड ट्रांसफ्यूजन",
    "normal delivery": "सामान्य प्रसव|सामान्य प्रसूति|सामान्य प्रसूती|नॉर्मल डिलीवरी|नॉर्मल डिलिव्हरी",
    "delivery": "प्रसव|प्रसूति|प्रसूती|डिलीवरी|डिलिव्हरी",
    "caesarean": "सिजेरियन|सीजेरियन|सिझेरियन|सीझर",
    "angioplasty": "एंजियोप्लास्टी|अँजिओप्लास्टी",
    "angiography": "एंजियोग्राफी|अँजिओग्राफी",
    "bypass": "बाईपास|बायपास",
    "physiotherapy": "फिजियोथेरेपी|फिजिओथेरपी|भौतिक चिकित्सा|भौतिकोपचार",
    "chemotherapy": "कीमोथेरेपी|केमोथेरेपी|केमोथेरपी",
    "yoga therapy": "योग चिकित्सा",
    "dressing": "ड्रेसिंग|मलमपट्टी|मरहम पट्टी",
    "plaster": "प्लास्टर|प्लॅस्टर",
    "suturing": "टांके|टाके",
    "nebulisation": "नेबुलाइजेशन|नेब्युलायझेशन",
    "package": "पैकेज|पॅकेज",
    "treatment": "उपचार|इलाज",
    # tests
    "test": "जांच|जांचें|तपासणी|तपासण्या|चाचणी|चाचण्या|परीक्षण|टेस्ट",
    "x-ray": "एक्स रे|एक्सरे|क्ष किरण",
    "sonography": "सोनोग्राफी",
    "ultrasound": "अल्ट्रासाउंड|अल्ट्रासाऊंड",
    "ct scan": "सीटी स्कैन|सीटी स्कॅन|सी टी स्कैन|सी टी स्कॅन",
    "mri": "एमआरआई|एमआरआय|एम आर आई|एम आर आय",
    "ecg": "ईसीजी|ई सी जी|इसीजी",
    "eeg": "ईईजी",
    "2d echo": "टूडी इको|टू डी इको",
    "echo": "इको",
    "cbc": "सीबीसी|सी बी सी",
    "lft": "एलएफटी",
    "kft": "केएफटी",
    "liver function test": "लिवर फंक्शन टेस्ट|लिव्हर फंक्शन टेस्ट",
    "kidney function test": "किडनी फंक्शन टेस्ट",
    "endoscopy": "एंडोस्कोपी",
    "biopsy": "बायोप्सी",
    "haemoglobin": "हीमोग्लोबिन|हिमोग्लोबिन",
    "blood sugar": "ब्लड शुगर|रक्त शर्करा|रक्तशर्करा|रक्तातील साखर",
    "pathology": "पैथोलॉजी|पॅथॉलॉजी",
    "laboratory": "प्रयोगशाला|लैब|लॅब",
    # medicines and things
    "medicine": "दवा|दवाई|दवाइयां|दवाईयां|दवाएं|दवाओं|औषध|औषधे|औषधि|औषधी|औषधियां|औषधांचा|औषधांचे|मेडिसिन",
    "injection": "इंजेक्शन",
    "tablet": "गोली|गोलियां|गोळी|गोळ्या|टैबलेट|टॅबलेट",
    "syrup": "सिरप",
    "capsule": "कैप्सूल|कॅप्सूल",
    "saline": "सलाइन|सलाईन",
    "oxygen": "ऑक्सीजन|ऑक्सिजन|प्राणवायु|प्राणवायू",
    "ventilator": "वेंटिलेटर|वेंटीलेटर|व्हेंटिलेटर",
    "consumables": "उपभोग्य सामग्री|उपभोग्य साहित्य|उपभोग्य वस्तू|कंज्यूमेबल्स",
    "syringe": "सिरिंज",
    "gloves": "दस्ताने|हातमोजे|ग्लव्स|ग्लोव्हज",
    "mask": "मास्क",
    "cotton": "रूई|रुई|कापूस",
    "bandage": "पट्टी|बैंडेज|बँडेज",
    "catheter": "कैथेटर|कॅथेटर",
    "cannula": "कैनुला|कॅन्युला",
    "ppe kit": "पीपीई किट",
    "kit": "किट",
    "implant": "इम्प्लांट",
    "stent": "स्टेंट",
    "lens": "लेंस|लेन्स",
    # paperwork
    "registration": "पंजीकरण|पंजीयन|नोंदणी|रजिस्ट्रेशन",
    "certificate": "प्रमाण पत्र|प्रमाणपत्र|दाखला",
    "ambulance": "एम्बुलेंस|अँब्युलन्स|ॲम्ब्युलन्स|रुग्णवाहिका|रोगी वाहन",
    "charges": "शुल्क|चार्ज|चार्जेस|चार्जेज|प्रभार|खर्च|फीस|फी",
}
_WORDS = {
    "3d": "थ्रीडी",
    "general": "सामान्य|जनरल|साधारण",
    "private": "निजी|खाजगी|खासगी|प्राइवेट|प्रायव्हेट",
    "semi private": "अर्ध निजी|अर्ध खाजगी|सेमी प्राइवेट|सेमी प्रायव्हेट",
    "emergency": "आपातकालीन|आपत्कालीन|इमरजेंसी",
    "special": "विशेष|स्पेशल",
    "major": "बड़ा|बड़ी|मोठी",
    "minor": "छोटा|छोटी|लहान",
    "attendant": "परिचर|नातेवाईक|सहायक",
    "service": "सेवा|सर्विस",
    "department": "विभाग",
    "admission": "भर्ती|भरती|दाखल|प्रवेश",
    "discharge": "डिस्चार्ज|छुट्टी|सुट्टी",
    "report": "रिपोर्ट|अहवाल",
    "blood": "रक्त|रक्ताची|रक्ताचे|ब्लड|खून",
    "urine": "मूत्र|पेशाब|लघवी|लघवीची",
    "stool": "मल|शौच",
    "chest": "छाती|छातीचा|छातीचे|छातीची|सीना|सीने",
    "abdomen": "पेट|पोट|पोटाची|पोटाचा|पोटाचे|उदर",
    "head": "सिर|डोके|डोक्याचा|डोक्याचे",
    "brain": "मस्तिष्क|दिमाग|मेंदू|मेंदूचा|मेंदूचे",
    "spine": "रीढ़|मणका|मणक्याचा|मणक्याचे",
    "knee": "घुटना|घुटने|गुडघा|गुडघ्याचा|गुडघ्याचे|गुडघ्याची",
    "hip": "कूल्हा|कूल्हे|खुबा|खुब्याचा",
    "shoulder": "कंधा|कंधे|खांदा|खांद्याचा",
    "eye": "आंख|आंखों|डोळा|डोळे|डोळ्याची|डोळ्यांची",
    "ear": "कान",
    "nose": "नाक",
    "throat": "गला|गले|घसा",
    "tooth": "दांत|दात",
    "heart": "हृदय|हृदयाची|हृदयाचे",
    "kidney": "किडनी|गुर्दा|गुर्दे|मूत्रपिंड",
    "liver": "लिवर|लिव्हर|यकृत",
    "thyroid": "थायरॉइड|थायरॉईड|थायराइड",
    "cataract": "मोतियाबिंद|मोतियाबिंदु|मोतीबिंदू",
    "sugar": "शुगर|शर्करा|साखर",
    "pressure": "प्रेशर|दाब",
    "right": "दायां|दाहिना|उजवा|उजवे",
    "left": "बायां|डावा|डावे",
    "both": "दोनों|दोन्ही",
    "days": "दिन|दिनों|दिवस|दिवसांचे|दिवसांचा",
    "nights": "रात|रातें|रात्र|रात्री",
    "hours": "घंटे|घंटा|तास",
    "per day": "प्रतिदिन|प्रति दिन|प्रतिदिवस|दररोज",
    "times": "बार|वेळा",
    "sessions": "सत्र|सत्रे",
    "bottles": "बोतल|बोतलें|बाटली|बाटल्या",
    "units": "यूनिट|युनिट",
    "nos": "नग",
    "quantity": "मात्रा",
    "mg": "मिग्रा|मि ग्रा|मिलीग्राम|मिलिग्रॅम|एमजी",
    "gm": "ग्राम|ग्रॅम",
    "ml": "मिली|मि ली|एमएल",
    "years": "वर्ष|वर्षे|साल",
    "extra": "अतिरिक्त|जादा|ज्यादा",
    "outside": "बाहर|बाहेर|बाहेरील",
    "not": "नहीं|नाही",
    "other": "अन्य|इतर",
    "miscellaneous": "विविध|फुटकर|किरकोळ",
    "and": "और|एवं|तथा|व|आणि",
}
# Words of a total, a heading or a reference number. A line made of these is never a charge.
_LABELS = {
    "grand total": "कुल योग|महायोग|सर्व एकूण",
    "subtotal": "उप योग|उप एकूण|उपएकूण",
    "total": "कुल|एकूण|टोटल|योग",
    "amount": "राशि|राशी|रकम|रक्कम",
    "bill": "बिल|देयक",
    "payable": "देय|देय्य",
    "balance": "शेष|बाकी|बकाया|उर्वरित",
    "net": "शुद्ध|निव्वळ",
    "price": "मूल्य|कीमत|किंमत",
    "rate": "दर",
    "rs": "रुपये|रुपए|रु|रू",
    "description": "विवरण|तपशील",
    "number": "क्रमांक|क्र|नंबर|नं|संख्या|सं",
    "receipt": "रसीद|पावती",
    "date": "दिनांक|तारीख|तिथि",
    "time": "समय|वेळ",
    "page": "पृष्ठ|पान",
    "diagnosis": "निदान",
    "claim": "दावा|क्लेम",
    "policy": "पॉलिसी|बीमा पॉलिसी|विमा पॉलिसी",
}
_ADJUSTMENTS = {
    "discount": "छूट|सूट|सवलत|डिस्काउंट",
    "advance": "अग्रिम|आगाऊ|एडवांस|ॲडव्हान्स",
    "deposit": "जमा|अनामत",
    "paid": "भुगतान|भरणा|अदा",
    "received": "प्राप्त",
    "refund": "वापसी|परतावा|परत|रिफंड",
    "approved": "स्वीकृत|मंजूर",
    "insurance": "बीमा|विमा",
    "tax": "कर|टैक्स",
    "gst": "जीएसटी",
}
_PEOPLE = {
    "name": "नाम|नाव",
    "patient": "रोगी|मरीज|रुग्ण|रुग्णाचे|रुग्णाची|पेशंट",
    "age": "आयु|उम्र|वय",
    "gender": "लिंग",
    "address": "पता|पत्ता",
    "mobile": "मोबाइल|मोबाईल",
    "phone": "फोन|दूरभाष|दूरध्वनी",
    "contact": "संपर्क",
    "email": "ईमेल",
    "aadhaar": "आधार",
    "mr": "श्री|श्रीमती|सौ|कुमारी",
}
_PLACES = {
    "hospital": "हॉस्पिटल|अस्पताल|चिकित्सालय|रुग्णालय|दवाखाना|क्लिनिक",
    "city": "सिटी|शहर",
    "road": "रोड|मार्ग|रस्ता",
    "nagar": "नगर",
    "chowk": "चौक",
    "district": "जिला|जिल्हा",
    "pin": "पिन|पिनकोड",
    "pune": "पुणे",
    "mumbai": "मुंबई",
    "nagpur": "नागपुर|नागपूर",
    "nashik": "नासिक|नाशिक",
    "delhi": "दिल्ली",
}
_FILLERS = "का|के|की|को|से|में|पर|हेतु|लिए|चा|चे|ची|च्या|साठी|येथे"
# These follow what they are about ("भोजन सहित"), where English puts them in front ("including food").
_COMES_FIRST = {"including": "सहित|समेत|सह", "excluding": "बिना|विना|रहित|छोड़कर|वगळून|सोडून|शिवाय"}

_MAX_CHARS = 300
_ANY = re.compile("[\u0900-\u097f]")
_WORD = re.compile("[\u0900-\u0963\u0971-\u097f\u200c\u200d]+")  # no digits, no danda, no abbreviation sign
_JOINT = re.compile(r"[\s.\-॰]{1,3}")
_LATIN = re.compile(r"[a-z]+")
_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_NASAL = re.compile("[ङञणनम]\u094d(?=[क-म])")


@dataclass(frozen=True)
class EnglishReading:
    text: str
    complete: bool = True  # every Hindi or Marathi word was understood
    translated: bool = False
    has_latin: bool = True  # the line itself has words in Latin letters
    known: int = 0
    unknown: int = 0
    names_a_charge: bool = False
    is_label: bool = False
    is_adjustment: bool = False
    names_a_person: bool = False
    names_a_place: bool = False


def has_devanagari(text: str) -> bool:
    return bool(_ANY.search(text or ""))


def _fold(word: str) -> str:
    """One spelling for the usual variants: जाँच and जांच, इन्जेक्शन and इंजेक्शन, रीढ़ with and without its dot."""
    word = unicodedata.normalize("NFD", word).replace("\u200c", "").replace("\u200d", "").replace("\u093c", "")
    return _NASAL.sub("\u0902", word.replace("\u0901", "\u0902")).rstrip("\u0903")


@lru_cache(maxsize=1)
def _phrases() -> Dict[Tuple[str, ...], Tuple[str, str]]:
    """(the words of a phrase) -> (English, group)."""
    groups = (("charge", _CHARGES), ("word", _WORDS), ("label", _LABELS), ("adjustment", _ADJUSTMENTS), ("person", _PEOPLE), ("place", _PLACES),
              ("first", _COMES_FIRST), ("filler", {"": _FILLERS}))
    table: Dict[Tuple[str, ...], Tuple[str, str]] = {}
    for group, entries in groups:
        for english, written in entries.items():
            for phrase in written.split("|"):
                table.setdefault(tuple(_fold(w) for w in _WORD.findall(phrase)), (english, group))
    return table


@lru_cache(maxsize=1)
def _longest() -> int:
    return max(len(p) for p in _phrases())


def _singular(words: str) -> set:
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w for w in _LATIN.findall(words.lower())}


def _tidy(text: str) -> str:
    text = re.sub(r"\(\s*\)|\[\s*\]", " ", text)
    text = re.sub(r"\(\s+", "(", re.sub(r"\s+([),.:;])", r"\1", text))
    text = re.sub(r"(?:(?<=\s)|^)[/|,\-](?=\s|$)", " ", text)
    return " ".join(text.split()).strip(" /|,")


def read_in_english(name: Optional[str]) -> EnglishReading:
    """``name`` with its Hindi and Marathi words in English. Not cached: lines of a document are never kept (ADR-003)."""
    name = name or ""
    if not has_devanagari(name):
        return EnglishReading(name)
    has_latin = bool(re.search("[A-Za-z]", name))
    if len(name) > _MAX_CHARS:
        return EnglishReading(name, complete=False, has_latin=has_latin)

    words = list(_WORD.finditer(name))
    folded = [_fold(w.group()) for w in words]
    parts: List[str] = []  # what goes into the text, in order
    english_at: List[int] = []  # which of the parts are translations
    groups = set()
    known = unknown = 0
    position = index = 0
    while index < len(words):
        parts.append(name[position : words[index].start()])
        size, hit = 1, None
        for length in range(min(_longest(), len(words) - index), 0, -1):
            gaps = [name[words[k].end() : words[k + 1].start()] for k in range(index, index + length - 1)]
            hit = _phrases().get(tuple(folded[index : index + length])) if all(_JOINT.fullmatch(g) for g in gaps) else None
            if hit:
                size = length
                break
        position = words[index + size - 1].end()
        if hit is None:
            parts.append(words[index].group())
            unknown += 1
        else:
            english, group = hit
            groups.add(group)
            if group == "filler":
                parts.append(" ")
            else:
                known += 1
                if group == "first" and english_at:
                    parts[english_at[-1]] = f"{english} {parts[english_at[-1]]}"
                else:
                    english_at.append(len(parts))
                    parts.append(english)
            if size > 1 and "." in name[words[index].start() : position] and name[position : position + 1] == ".":
                position += 1  # the last dot of सी.बी.सी.
        index += size
    parts.append(name[position:])

    # A bilingual line says the same thing twice: "Room Rent / कमरे का किराया".
    translated = _singular(" ".join(parts[i] for i in english_at))
    latin = _singular(_WORD.sub(" ", name))
    if translated and not unknown and translated <= latin:
        for i in english_at:
            parts[i] = " "
    return EnglishReading(
        text=_tidy("".join(parts).translate(_DIGITS)), complete=unknown == 0, translated=True, has_latin=has_latin, known=known, unknown=unknown,
        names_a_charge="charge" in groups, is_label="label" in groups, is_adjustment="adjustment" in groups, names_a_person="person" in groups,
        names_a_place="place" in groups,
    )
