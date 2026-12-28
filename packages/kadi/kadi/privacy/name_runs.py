"""
Kadi: people's names that no title or label announces.

Two signs are used. A run of capitalised words holding a common Indian name ("The records of Ramesh Belsare were
checked"), and the place of a line (above "Claims Manager", after "Prepared by"). A run that is part of a hospital,
company, road or scheme name is left alone.
"""

import re
from typing import Iterator, List, Optional, Set, Tuple

from kadi.privacy.name_words import FIRST, FIRST_DEV, LAST, LAST_DEV, WEAK

_SP = r"[^\S\n]"
DEV = "\\u0900-\\u0963\\u0970-\\u097F"

# A word that makes the words before it an organisation, a place or a scheme.
ORGANISATION = (
    r"(?:hospitals?|clinics?|nursing|polyclinic|labs?|laborator(?:y|ies)|pathlabs?|pathology|diagnostics?|imaging|scans?|medicals?|"
    r"medicare|healthcare|health|institute|centre|center|foundation|trust|college|school|university|pharmacy|chemists?|insurance|"
    r"assurance|insurers?|tpa|ltd|limited|pvt|llp|inc|company|co|corporation|bank|enterprises|traders|industries|agencies|services|"
    r"yojana|scheme|mission|road|rd|marg|nagar|chowk|street|lane|colony|society|apartments?|building|bhavan|bhawan|complex|market|"
    r"heart|eye|dental|maternity|ortho(?:paedic)?|neuro|cancer|kidney|children|multispeciality|superspeciality|"
    r"हॉस्पिटल|हॉस्पीटल|अस्पताल|रुग्णालय|इस्पितळ|चिकित्सालय|क्लिनिक|क्लिनीक|नर्सिंग|लैब|लॅब|लॅबोरेटरी|पॅथॉलॉजी|पैथोलॉजी|डायग्नोस्टिक|मेडिकल|औषधालय|"
    r"संस्था|संस्थान|केंद्र|केन्द्र|सेंटर|सेवा|ट्रस्ट|प्रतिष्ठान|फाउंडेशन|इंश्योरेंस|इन्शुरन्स|इन्शुरन्स|विमा|बीमा|कंपनी|लिमिटेड|लि|बैंक|बँक|योजना|मार्ग|रोड|नगर|"
    r"चौक|रस्ता|पथ|कॉलनी|कॉलोनी|सोसायटी|भवन|हार्ट|नेत्र|नेत्रालय|हृदय|बाल|प्रसूतिगृह|मल्टीस्पेशालिटी|मल्टीस्पेशलिटी|जन|आरोग्य|फुले)"
)
# Words that carry a sentence on after a person's name, so what follows is not part of a name.
_JOINING = r"(?:को|के|की|का|ने|से|में|पर|जी|द्वारा|और|तथा|एवं|यह|हे|ही|या|आणि|व|यां[^\s]*|साहेब|साहब)"
_ORG_WORD = re.compile(rf"{ORGANISATION}\.?", re.IGNORECASE)
_ORG_AFTER = re.compile(
    rf"(?:{_SP}+(?:[A-Z][\w'’&.]*|&|and|(?!{_JOINING}(?![{DEV}]))[{DEV}]+)){{0,3}}?{_SP}+(?=[A-Z{DEV}])(?i:{ORGANISATION})(?![\w{DEV}])")

# Words that stand capitalised beside a name in these papers and are not part of it.
_DOCUMENT_WORDS = frozenset("""
the a an and or of for to in on at by with from we you your our his her this that it is was as if no not yes dear hi hello regards
thanks thanking yours faithfully sincerely truly respected kind attention attn subject sub ref reference re date dated time day place
name names patient pt policy policyholder holder insured insurer member claimant proposer nominee beneficiary relation relationship
self wife husband son daughter father mother spouse child baby brother sister attendant guardian employee employer corporate group
age sex gender male female years year yrs yr months month address city state district pin code phone mobile mob tel fax email mail web
website contact bill bills billed billing invoice receipt received receive paid pay payable payment amount amt rs inr rupees only total
subtotal net gross balance due advance deposit discount refund cash cashless card cheque online upi neft claim claims claimed approved
approval authorised authorized authorisation authorization signatory signature signed sign seal stamp prepared checked verified reviewed
referred refer consultant consulting doctor doctors dr surgeon physician anaesthetist anesthetist pathologist radiologist cardiologist
nurse sister-in-charge matron staff cashier executive officer manager assistant senior junior deputy chief head team desk cell unit
department dept branch office regional zonal registered regd corporate customer care service support helpline toll free grievance
redressal ombudsman ward room bed icu ot opd ipd op ip er floor block wing general private semi deluxe single sharing suite admission
admitted admit discharge discharged date-of-admission doa dod dob uhid mrn number nos sr sl item items particulars description qty
quantity rate charges charge fee fees rent nursing medicine medicines drugs consumables implant investigation investigations lab test
tests report reports result results sample specimen collected collection reporting method normal range unit units impression advice
diagnosis provisional final history complaints examination findings course treatment procedure surgery operation operative notes
condition follow review visit next summary blood urine serum plasma sugar pressure pulse temperature haemoglobin hemoglobin platelet
count culture x-ray xray ct mri scan ultrasound usg ecg echo tab tablet cap capsule inj injection syrup syp cream drops ointment
morning night daily once twice after before food days weeks type grade stage left right upper lower acute chronic severe mild disease
syndrome fever infection fracture diabetes mellitus hypertension cancer cataract appendicitis dengue malaria pneumonia asthma
insurance health assurance company limited ltd pvt co hospital clinic nursing-home centre center institute medical multispeciality
trust foundation bank india indian maharashtra gujarat karnataka kerala tamil nadu telangana andhra pradesh uttar madhya rajasthan
punjab haryana bihar jharkhand odisha bengal west assam goa delhi mumbai pune nagpur nashik thane kolhapur satara sangli solapur
aurangabad bengaluru bangalore chennai hyderabad kolkata lucknow kanpur jaipur indore bhopal ahmedabad surat vadodara patna ranchi
january february march april may june july august september october november december jan feb mar apr jun jul aug sep sept oct nov dec
monday tuesday wednesday thursday friday saturday sunday mon tue wed thu fri sat sun clause section condition exclusion waiting period
terms act rules regulation regulations circular master permanent floater family plan scheme sum benefit cover product renewal inception
documents document original copy enclosed enclosure letter notice rejection repudiation settlement statement decision details more note
notes important page form part full final interim query pending closed open status room-rent received-from confirmed accepted applied
post pre through under per via please kindly also further however hence therefore since because where when which while who whom whose
mr mrs ms miss master shri smt sri kum kumari late mbbs md ms-ortho dnb frcs mch dm dgo dch bams bhms reg registration licence license
cardiology neurology orthopaedics orthopedics oncology nephrology urology gynaecology gynecology paediatrics pediatrics dermatology
ophthalmology ent psychiatry radiology pathology anaesthesia anesthesia gastroenterology pulmonology endocrinology rheumatology
ayushman bharat yojana hub
electronically generated computer printed system redacted thank
""".split())

_DOCUMENT_WORDS_DEV = frozenset("""
भवदीय भवदीया आपला आपली आपले आपका आपकी आपके विश्वासू विश्वासी नम्र धन्यवाद सही कळावे सादर सविनय स्वाक्षरी हस्ताक्षर मुहर शिक्का दिनांक तारीख स्थान ठिकाण कृते
करिता वतीने ओर कडून सौजन्य आयुष्मान भारत नाव नाम टीम कक्ष आमचा आमची यांना यांचे यांनी महोदय महोदया प्रिय विभाग शाखा
""".split())

# A line made of these is a post or a department, not a person.
_POST_DEV = re.compile(
    r"(?:दाव[ाे]|दाव्य.*|क्लेम.*|कैशलेस|कॅशलेस|.*[अध]?धिकारी|.*अधिकारी|.*प्रबंधक|.*व्यवस्थापक|.*स्वाक्षरीकर्ता|.*हस्ताक्षरकर्ता|समिति|समिती|समीक्षा|निर्णय|निपटारा|"
    r"निवारण|तक्रार|शिकायत|अधिकृत|प्राधिकृत|वरिष्ठ|सहायक|उप|मंडल|मण्डल|क्षेत्रीय|विभागीय|मुख्य|कार्यालय|सेवा|ग्राहक|संलग्न|प्रतिलिपि|प्रत|डॉक्टर|चिकित्सक|"
    r"रोखपाल|कैशियर|कॅशियर|परिचारिका|नर्स|लेखा|दल|संघ)")

_TITLES = r"(?:mr|mrs|ms|miss|master|shri|smt|sri|kum|kumari|late|dr|prof|adv|baby)\b\.?"
_LATIN_WORD = r"(?:[A-Z][A-Za-z]*(?:['’][A-Za-z]+)?\.?)"
_LATIN_RUN = re.compile(rf"(?<![\w'’@./\-]){_LATIN_WORD}(?:{_SP}{_LATIN_WORD})*(?![\w@])")
_DEV_WORD = rf"[{DEV}]+\.?"
_DEV_RUN = re.compile(rf"(?<![\w{DEV}@./\-]){_DEV_WORD}(?:{_SP}{_DEV_WORD})*(?![\w{DEV}@])")
# Case endings written onto a Marathi name: "कुलकर्णींचा", "पाटीलांनी", "रमेशला".
ENDING = r"(?:[ंा]{0,2}(?:ना|नी|ने|ला|चा|ची|चे|च्या|स|शी|त|कडे|कडून|साठी|हून|मुळे|बाबत))"
_ENDING = re.compile(rf"{ENDING}$")


def is_organisation_ahead(text: str, end: int) -> bool:
    """Whether the words just after ``end`` make this the name of a hospital, company, road or scheme."""
    return bool(_ORG_AFTER.match(text[end:end + 90]))


def _known(word: str) -> Optional[str]:
    """"strong", "weak" or None: whether ``word`` is a common name."""
    w = word.strip(".").lower().replace("’", "'")
    if w not in FIRST and w not in LAST and w not in FIRST_DEV and w not in LAST_DEV:
        stem = _ENDING.sub("", w)
        if stem == w or len(stem) < 2 or not (stem in FIRST_DEV or stem in LAST_DEV):
            return None
        w = stem
    return "weak" if w in WEAK else "strong"


def is_common_name(word: str) -> bool:
    return _known(word) == "strong"


def _is_initial(word: str) -> bool:
    letters = word.strip(".")
    return len(letters) == 1 and letters.isascii() and letters.isupper() or (word.endswith(".") and len(letters) <= 3 and not letters.isascii())


def _words(run: "re.Match[str]") -> List[Tuple[str, int, int]]:
    return [(m.group(), run.start() + m.start(), run.start() + m.end()) for m in re.finditer(r"\S+", run.group())]


def _groups(words: List[Tuple[str, int, int]]) -> Iterator[List[Tuple[str, int, int]]]:
    """Consecutive words of one run that could all belong to a name."""
    group: List[Tuple[str, int, int]] = []
    for word in words:
        if word[0].strip(".").lower() in _DOCUMENT_WORDS and not _is_initial(word[0]):
            if group:
                yield group
            group = []
        else:
            group.append(word)
    if group:
        yield group


def _latin_names(text: str) -> Iterator[str]:
    for run in _LATIN_RUN.finditer(text):
        for group in _groups(_words(run)):
            if any(_ORG_WORD.fullmatch(w) for w, _, _ in group) or is_organisation_ahead(text, group[-1][2]):
                continue
            marks = [_known(w) for w, _, _ in group]
            known = [i for i, k in enumerate(marks) if k]
            if not known:
                continue
            strong = "strong" in marks
            initials = any(_is_initial(w) for w, _, _ in group)
            if len(group) < 2 or not (strong or len(known) > 1 or initials):
                continue
            first, last = max(0, known[0] - 3), min(len(group), known[-1] + 4)
            yield text[group[first][1]:group[last - 1][2]]


def _dev_names(text: str) -> Iterator[str]:
    for run in _DEV_RUN.finditer(text):
        words = _words(run)
        marks = [_known(w) for w, _, _ in words]
        i = 0
        while i < len(words):
            if not marks[i] and not _is_initial(words[i][0]):
                i += 1
                continue
            j, last = i + 1, i
            while j < len(words) and j - last <= 2 and j - i < 5:  # one unknown word may stand between, as a middle name
                if marks[j]:
                    last = j
                j += 1
            found = marks[i:last + 1]
            if last > i and "strong" in found and not is_organisation_ahead(text, words[last][2]):
                yield text[words[i][1]:words[last][2]]
            i = last + 1


# --- by place ---
_ROLE = (
    r"(?:(?:senior|sr|deputy|dy|asst|assistant|chief|general|regional|branch|zonal|divisional|consulting|consultant|treating|attending|"
    r"medical|claims?|billing|accounts?|admin|customer|grievance|nodal|duty|resident|authori[sz]ed|lab|health)\.?(?:[ \-/]+))*"
    r"(?:manager|officer|executive|signatory|cashier|surgeon|physician|consultant|pathologist|radiologist|an(?:a)?esthetist|cardiologist|"
    r"superintendent|coordinator|co-ordinator|registrar|nurse|supervisor|clerk|incharge|in-charge|head|director|adjudicator|assessor|"
    r"auditor|technician|pharmacist|associate|representative|mbbs|m\.?b\.?b\.?s|md|ms|dnb|reg\.?)"
)
_ROLE_DEV = (
    r"(?:(?:वरिष्ठ|उप|सहायक|शाखा|दावा|दावे|क्लेम|वैद्यकीय|चिकित्सा|विभागीय|क्षेत्रीय|मुख्य|मंडल|मण्डल|प्रादेशिक|प्रशासकीय|अधिकृत|प्राधिकृत|लेखा|तक्रार|शिकायत|निवारण|ग्राहक|सेवा)[ \-]+)*"
    r"(?:अधिकारी|प्रबंधक|व्यवस्थापक|हस्ताक्षरकर्ता|स्वाक्षरीकर्ता|रोखपाल|कैशियर|कॅशियर|चिकित्सक|सर्जन|डॉक्टर|परिचारिका|नर्स|लिपिक|अधीक्षक|समन्वयक|फार्मासिस्ट)"
)
_PLACE_NAME = rf"(?P<name>[A-Z][A-Za-z'’]*\.?(?:{_SP}[A-Z][A-Za-z'’]*\.?){{0,3}})"
_PLACE_NAME_DEV = rf"(?P<name>[{DEV}]{{2,}}\.?(?:{_SP}[{DEV}.]+){{0,3}})"
_BY = (
    r"(?:(?:prepared|checked|verified|billed|signed|authori[sz]ed|approved|reported|received|collected|referred|ref|reviewed|entered|printed|"
    r"issued|processed|handled|attended|examined|operated|assessed|made|generated|seen|advised)[^\S\n]by|cashier|consultant|surgeon|"
    r"physician|treating[^\S\n](?:doctor|dr|consultant|surgeon|physician)|(?:attending[^\S\n])?doctor|an(?:a)?esthetist|assistant|"
    r"pathologist|radiologist|contact[^\S\n]person|nurse|agent|pharmacist|technician|officer|payer|paid[^\S\n]by|user|"
    r"(?:card|account|a/c)[^\S\n]?holder(?:[^\S\n]name)?|spouse|father|mother|husband|wife|relative|kin|informant|witness)"
)
_BY_DEV = (
    r"(?:तपासणारे|तपासले|तपासणी|तयार[^\S\n]करणारे|तयारकर्ता|जांचकर्ता|जाँचकर्ता|बनाने[^\S\n]वाले|द्वारा|कैशियर|कॅशियर|रोखपाल|सर्जन|चिकित्सक|डॉक्टर|"
    r"उपचार(?:[^\S\n]करणारे)?[^\S\n]डॉक्टर|भूलतज्ज्ञ|परिचारिका|पती|पति|पत्नी|वडील|पिता|आई|माता|नातेवाईक|परिजन|वारस|नामनिर्देशित|नॉमिनी|नामांकित|संपर्क[^\S\n]व्यक्ती|"
    r"प्राप्तकर्ता|स्वीकारणारे|एजंट|खातेदार|खाताधारक)"
)
_RELATION = r"(?:[sdwchfb]/o|(?:son|daughter|wife|husband|father|mother|baby|widow)[^\S\n]of)"
_PLACES = [
    re.compile(rf"^{_SP}*(?:\({_SP}*)?(?i:{_TITLES}{_SP}*)?{_PLACE_NAME}(?:{_SP}*\))?,?{_SP}*\n{_SP}*\(?(?i:{_ROLE})(?![A-Za-z])", re.MULTILINE),
    re.compile(rf"^{_SP}*(?:\({_SP}*)?{_PLACE_NAME_DEV}{_SP}*\)?,?{_SP}*\n{_SP}*\(?{_ROLE_DEV}(?![{DEV}])", re.MULTILINE),
    re.compile(rf"(?<!\w)(?i:{_BY}{_SP}*[:\-–]{_SP}*(?:{_TITLES}{_SP}*)?){_PLACE_NAME}"),
    re.compile(rf"(?<!\w)(?i:{_RELATION}{_SP}*[:\-.]?{_SP}*(?:{_TITLES}{_SP}*)?){_PLACE_NAME}"),
    re.compile(rf"(?<![{DEV}]){_BY_DEV}{_SP}*[:\-–]{_SP}*(?:(?:श्रीमती|श्री|सौ|डॉ|कु)\.?{_SP}*)?{_PLACE_NAME_DEV}"),
    re.compile(rf"^{_SP}*(?i:hi|hello){_SP}+(?i:{_TITLES}{_SP}*)?{_PLACE_NAME}{_SP}*[,!]", re.MULTILINE),
    re.compile(rf"^{_SP}*(?:नमस्कार|नमस्ते){_SP}+{_PLACE_NAME_DEV}{_SP}*[,!]", re.MULTILINE),
    # the line under a closing: "Regards,", then the name
    re.compile(
        rf"^{_SP}*(?i:(?:(?:with|warm|kind|best|yours){_SP}+)*(?:regards|sincerely|faithfully|truly|thanks|thanking{_SP}you)){_SP}*[,.]?{_SP}*\n"
        rf"(?:{_SP}*(?:\(?(?i:sd|signed)[/.\-)]*)?{_SP}*\n){{0,3}}{_SP}*(?:\({_SP}*)?(?i:{_TITLES}{_SP}*)?{_PLACE_NAME}{_SP}*\)?{_SP}*,?{_SP}*$",
        re.MULTILINE),
    re.compile(
        rf"^{_SP}*(?:भवदीया?|आपल[ाीे]|आपका|आपकी|आपला{_SP}विश्वासू|आपली{_SP}विश्वासू|धन्यवाद){_SP}*[,.]?{_SP}*\n"
        rf"(?:{_SP}*(?:\(?हस्ता(?:क्षर)?[/.\-)]*|-)?{_SP}*\n){{0,3}}{_SP}*(?:\({_SP}*)?{_PLACE_NAME_DEV}{_SP}*\)?{_SP}*,?{_SP}*$",
        re.MULTILINE),
    re.compile(rf"(?<!\w)(?:Master|Baby|MASTER|BABY){_SP}+{_PLACE_NAME}"),
    re.compile(rf"(?<!\w)(?i:pt\.?{_SP}*(?:name)?{_SP}*[:\-.]?{_SP}*(?:{_TITLES}{_SP}*)?){_PLACE_NAME}"),
    re.compile(rf"(?<![{DEV}])(?:डॉ|डा|चि|ॲड|अ‍ॅड)(?:\.|{_SP}){_SP}*{_PLACE_NAME_DEV}"),
]


def _by_place(text: str) -> Iterator[str]:
    for pattern in _PLACES:
        for m in pattern.finditer(text):
            words = re.sub(r"^(?:(?:श्रीमती|श्री|सौ|कु|डॉ|चि)\.?[^\S\n]+)+", "", m.group("name")).split()
            kept: List[str] = []
            for word in words:
                if word.strip(".").lower() in _DOCUMENT_WORDS and not _is_initial(word):
                    break
                if word.strip(".") in _DOCUMENT_WORDS_DEV or re.fullmatch(_JOINING, word):
                    break
                kept.append(word)
            name = " ".join(kept)
            if any(_POST_DEV.fullmatch(w) for w in kept):
                continue
            if kept and not any(_ORG_WORD.fullmatch(w) for w in kept) and not is_organisation_ahead(text, text.index(name, m.start("name")) + len(name)):
                yield name


def find_unlabelled_names(text: str) -> Set[str]:
    names: Set[str] = set()
    for source in (_latin_names, _dev_names, _by_place):
        names.update(n.strip(" .,-") for n in source(text))
    return {n for n in names if len(n) > 2}
