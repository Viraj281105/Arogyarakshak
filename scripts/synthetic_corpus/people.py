"""Invented people, places and organisations (Faker locales en_IN, hi_IN and mr_IN, plus hand lists)."""

import random
from typing import Dict, List, Tuple

from faker import Faker

# state -> (preferred language, cities). Covers the three app languages and a spread of states for SchemeSetu.
STATES: Dict[str, Tuple[str, List[str]]] = {
    "Maharashtra": ("mr", ["Pune", "Mumbai", "Nagpur", "Nashik", "Aurangabad", "Kolhapur", "Solapur"]),
    "Uttar Pradesh": ("hi", ["Lucknow", "Kanpur", "Varanasi", "Agra", "Prayagraj"]),
    "Madhya Pradesh": ("hi", ["Bhopal", "Indore", "Jabalpur", "Gwalior"]),
    "Rajasthan": ("hi", ["Jaipur", "Jodhpur", "Udaipur", "Kota"]),
    "Bihar": ("hi", ["Patna", "Gaya", "Muzaffarpur"]),
    "Delhi": ("hi", ["New Delhi", "Dwarka", "Rohini"]),
    "Karnataka": ("en", ["Bengaluru", "Mysuru", "Hubballi"]),
    "Tamil Nadu": ("en", ["Chennai", "Coimbatore", "Madurai"]),
    "Gujarat": ("en", ["Ahmedabad", "Surat", "Vadodara"]),
    "West Bengal": ("en", ["Kolkata", "Howrah", "Siliguri"]),
    "Kerala": ("en", ["Kochi", "Thiruvananthapuram", "Kozhikode"]),
    "Telangana": ("en", ["Hyderabad", "Warangal"]),
    "Odisha": ("en", ["Bhubaneswar", "Cuttack"]),
    "Punjab": ("en", ["Ludhiana", "Amritsar"]),
}

# (English, Hindi, Marathi) spellings of invented company words.
INSURER_WORDS: List[Tuple[str, str, str]] = [
    ("Harbourlight", "हार्बरलाइट", "हार्बरलाईट"), ("Greenfield", "ग्रीनफ़ील्ड", "ग्रीनफील्ड"), ("Trident", "ट्राइडेंट", "ट्रायडंट"),
    ("Silverleaf", "सिल्वरलीफ़", "सिल्व्हरलीफ"), ("Northstar", "नॉर्थस्टार", "नॉर्थस्टार"), ("Sagartat", "सागरतट", "सागरतट"),
    ("Navdeep", "नवदीप", "नवदीप"), ("Mitram", "मित्रम", "मित्रम"), ("Lokhit", "लोकहित", "लोकहित"), ("Sahyadri", "सह्याद्री", "सह्याद्री"),
    ("Purva", "पूर्वा", "पूर्वा"), ("Wainganga", "वैनगंगा", "वैनगंगा"), ("Konkan", "कोंकण", "कोकण"), ("Kite Shield", "काइट शील्ड", "काइट शील्ड"),
    ("Banyan Mutual", "बनियन म्यूचुअल", "बनियन म्युच्युअल"), ("Neem Grove", "नीम ग्रोव", "नीम ग्रोव्ह"),
]
INSURER_KINDS: List[Tuple[str, str, str]] = [
    ("General Insurance Co. Ltd.", "जनरल इंश्योरेंस कंपनी लिमिटेड", "जनरल इन्शुरन्स कंपनी लिमिटेड"),
    ("Health Insurance Ltd", "हेल्थ इंश्योरेंस लिमिटेड", "हेल्थ इन्शुरन्स लिमिटेड"),
    ("Health Assurance Company Limited", "हेल्थ एश्योरेंस कंपनी लिमिटेड", "हेल्थ अश्युरन्स कंपनी लिमिटेड"),
    ("Mutual Health Insurance Ltd.", "म्यूचुअल स्वास्थ्य बीमा लिमिटेड", "म्युच्युअल आरोग्य विमा लिमिटेड"),
]
HOSPITAL_WORDS = ["Meadowbrook", "Blue Lantern", "Neem Grove", "Sunrise", "Lotus", "Cedar", "Riverside", "Hillcrest", "Orchid", "Banyan"]
HOSPITAL_KINDS = ["Multispeciality Hospital", "Institute of Medical Sciences", "Heart and General Hospital", "Nursing Home", "Medical Centre"]

_fakes: Dict[str, Faker] = {}


def faker(locale: str) -> Faker:
    if locale not in _fakes:
        _fakes[locale] = Faker(locale)
    return _fakes[locale]


def seed_faker(seed: int) -> None:
    for loc in ("en_IN", "hi_IN", "mr_IN"):
        faker(loc).seed_instance(seed)


def _clean_local(name: str) -> str:
    for suffix in ("जी", "साहब"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    return name.strip()


def person(rng: random.Random, language: str, state: str) -> Dict[str, object]:
    """An invented person. `name` is shown in the document's own script when the language is hi or mr."""
    en = faker("en_IN").name()
    local = _clean_local(faker({"hi": "hi_IN", "mr": "mr_IN"}.get(language, "en_IN")).name())
    return {
        "name_en": en,
        "name": local if language in ("hi", "mr") else en,
        "age": rng.choice([rng.randint(1, 17), rng.randint(18, 40), rng.randint(41, 65), rng.randint(66, 90)]),
        "sex": rng.choice("MF"),
        "state": state,
        "city": rng.choice(STATES[state][1]),
    }


def insurer(rng: random.Random) -> Dict[str, str]:
    w = rng.choice(INSURER_WORDS)
    k = rng.choice(INSURER_KINDS)
    return {"en": f"{w[0]} {k[0]}", "hi": f"{w[1]} {k[1]}", "mr": f"{w[2]} {k[2]}", "code": "".join(p[0] for p in w[0].split()).upper() + "H"}


def hospital(rng: random.Random, city: str) -> Dict[str, str]:
    return {
        "name": f"{rng.choice(HOSPITAL_WORDS)} {rng.choice(HOSPITAL_KINDS)} (Fictional)",
        "address": f"{rng.randint(1, 99)} Sample Road, {city} {rng.randint(400000, 799999)}",
        "reg": f"SYN-H-{rng.randint(10000, 99999)}",
    }


def doctor(rng: random.Random) -> str:
    return f"Dr. {faker('en_IN').first_name()} {faker('en_IN').last_name()} (Fictional)"
