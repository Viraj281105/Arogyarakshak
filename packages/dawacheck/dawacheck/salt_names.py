"""
DawaCheck: the salt printed after a medicine's name ("Metformin Hydrochloride"), ADR-079.

The price control list is the National List of Essential Medicines 2022. Its report (page 27 of the file) names a
medicine without its salt when all its salts are included, and with it when that salt is a different case
("betamethasone valerate"). Isomers and prodrugs are other medicines (page 28).

So a salt is read past only in a pair written here: this medicine with this salt. A list of salt words alone would
turn "vitamin D3 calcium" into vitamin D3. The pairs are the team's own list, from general pharmacy knowledge, and
no pharmacist has checked them. Left out on purpose, so the name is refused: esters and prodrugs ("cefuroxime axetil",
"clindamycin phosphate", "hydrocortisone acetate"), metoprolol succinate (always slow release, and its strength is
often printed as the weight of the salt), and caffeine citrate and zinc, where the amount may be of either.
"""

import re
from typing import Dict, FrozenSet, List, Tuple

# salt -> the medicines of the price list sold as that salt
_MEDICINES: Dict[str, str] = {
    "hydrochloride": (
        "amiodarone amitriptyline bupivacaine buprenorphine cetirizine ciprofloxacin clindamycin clomipramine daclatasvir "
        "daunarubicin daunorubicin dicyclomine diltiazem dobutamine donepezil dopamine doxorubicin doxycycline esmolol "
        "ethambutol flunarizine fluoxetine gemcitabine ketamine labetalol lidocaine lignocaine loperamide mefloquine metformin "
        "metoclopramide midazolam morphine moxifloxacin naloxone ondansetron phenylephrine pilocarpine proparacaine propranolol "
        "pyridoxine quinine terbinafine thiamine tramadol trihexyphenidyl valganciclovir vancomycin verapamil xylometazoline"
    ),
    "hydrobromide": "homatropine teneligliptin",
    "bromide": "ipratropium neostigmine tiotropium vecuronium",
    "chloride": "succinylcholine",
    "sodium": (
        "aciclovir acyclovir amoxicillin amoxycillin ampicillin cefazolin cefotaxime ceftriaxone cefuroxime cloxacillin diclofenac "
        "dolutegravir enoxaparin heparin levothyroxine methotrexate montelukast pantoprazole phenobarbitone phenytoin piperacillin "
        "tazobactam warfarin"
    ),
    "potassium": "diclofenac raltegravir",
    "calcium": "atorvastatin",
    "sulphate": (
        "abacavir amikacin atazanavir atropine chloroquine framycetin gentamicin hydroxychloroquine morphine quinine salbutamol "
        "streptomycin vinblastine vincristine"
    ),
    "bisulphate": "clopidogrel",
    "phosphate": "chloroquine primaquine",
    "nitrate": "pilocarpine",
    "mononitrate": "thiamine",
    "carbonate": "lithium",
    "maleate": "domperidone enalapril methylergometrine midazolam pheniramine timolol",
    "fumarate": "formoterol",
    "succinate": "sumatriptan",
    "tartrate": "adrenaline metoprolol zolpidem",
    "bitartrate": "adrenaline noradrenaline norepinephrine",
    "citrate": "diethylcarbamazine fentanyl tamoxifen",
    "oxalate": "escitalopram",
    "besylate": "amlodipine atracurium",
    "mesylate": "desferrioxamine",
    "hyclate": "doxycycline",
}
# Sold as a hydrate without another salt. After a salt above, a hydrate is read past as well.
_HYDRATES: FrozenSet[str] = frozenset(
    "amoxicillin amoxycillin ampicillin azithromycin carbidopa cefadroxil cefixime ceftazidime docetaxel doxycycline entecavir "
    "levofloxacin meropenem tacrolimus zoledronic".split()
)
_HYDRATE_RE = r"(?:mono|di|tri|hemi|penta|sesqui)?hydrate|anhydrous"
_SPELLINGS: Dict[str, str] = {
    "hydrochloride": r"(?:di)?hydrochloride|hcl",
    "hydrobromide": r"hydrobromide|hbr",
    "sulphate": r"sul(?:ph|f)ate",
    "bisulphate": r"bisul(?:ph|f)ate|hydrogen sul(?:ph|f)ate",
    "bitartrate": r"bitartrate|(?:hydrogen|acid) tartrate",
    "besylate": r"bes[yi]late",
    "mesylate": r"mes[yi]late",
}


def _by_medicine() -> Dict[str, FrozenSet[str]]:
    pairs: Dict[str, set] = {medicine: set() for medicine in _HYDRATES}
    for salt, medicines in _MEDICINES.items():
        for medicine in medicines.split():
            pairs.setdefault(medicine, set()).add(salt)
    return {medicine: frozenset(salts) for medicine, salts in pairs.items()}


SALTS_OF: Dict[str, FrozenSet[str]] = _by_medicine()
# Words that name only the salt: alone they say nothing about which medicine it is.
SALT_WORDS: FrozenSet[str] = frozenset(_MEDICINES) | {
    "hcl", "hbr", "sulfate", "bisulfate", "besilate", "mesilate", "dihydrochloride", "anhydrous", "hydrate",
    *(f"{count}hydrate" for count in ("mono", "di", "tri", "hemi", "penta", "sesqui")),
}
_ONE_SALT = "|".join(f"(?P<{salt}>{_SPELLINGS.get(salt, salt)})" for salt in _MEDICINES) + f"|(?P<hydrate>{_HYDRATE_RE})"
_ONE_SALT_RE = re.compile(rf"(?:{_ONE_SALT})(?![^\W_])")
# Only a space, a hyphen or a bracket may stand before the salt: after "+", a comma or a strength it is an ingredient.
_JOIN_RE = re.compile(r"\s{0,3}(?:-\s?)?(?P<open>\(\s?)?(?:as (?:an? |the )?)?")
_ANHYDROUS_RE = re.compile(rf"(?<![^\W_])anhydrous (?=(?:{'|'.join(sorted(_HYDRATES))})(?![^\W_]))")
_CLOSE_RE = re.compile(r"\s?\)")
# "Amlodipine besylate IP equivalent to amlodipine 5 mg": one amount, and it is the medicine's.
_EQUIVALENT_RE = re.compile(r"(?:\s(?:ip|bp|usp))?\s?\(?\s?(?:equivalent|equiv\.?|eq\.?) to(?=\s)")
_MEDICINE_RE = re.compile(rf"(?<![^\W_])({'|'.join(sorted(SALTS_OF, key=len, reverse=True))})(?: acid)?(?=[\s(-])")


def read_past_salts(text: str) -> Tuple[str, Tuple[str, ...]]:
    """The text without the salts that belong to the medicine before them, and those salts in printed order."""
    kept: List[str] = []
    text, before = _ANHYDROUS_RE.subn("", text)
    salts: List[str] = ["anhydrous"] if before else []
    done = 0
    for medicine in _MEDICINE_RE.finditer(text):
        if medicine.start() < done:
            continue
        end, found = medicine.end(), []
        while True:
            join = _JOIN_RE.match(text, end)
            salt = _ONE_SALT_RE.match(text, join.end()) if join else None
            if not salt or salt.start() == end:
                break
            is_hydrate = salt.lastgroup == "hydrate"
            allowed = medicine[1] in _HYDRATES or bool(found) if is_hydrate else salt.lastgroup in SALTS_OF[medicine[1]]
            close = _CLOSE_RE.match(text, salt.end()) if join["open"] else None
            if not allowed or bool(join["open"]) != bool(close):
                break
            found.append(salt[0] if is_hydrate else str(salt.lastgroup))
            end = close.end() if close else salt.end()
        if found:
            kept += [text[done:medicine.end()], " "]
            same = _EQUIVALENT_RE.match(text, end)
            if same and re.match(rf"[^a-z]*{medicine[1]}(?![^\W_])", text[same.end():]):
                end = same.end()
            salts += found
            done = end
    return "".join(kept) + text[done:], tuple(dict.fromkeys(salts))
