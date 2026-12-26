"""
Kadi — Shared Billing Line-Item Parsing.

Single source of truth for turning a raw document line into a billing line item.

Both the OCR parser (``kadi.ocr.ocr_parser``) and the heuristic extraction fallback
(``kadi.extraction``) previously carried their own near-duplicate regex and their own
summary-term filter. They disagreed: the same source line could be persisted twice under
two different names and two different amounts. Everything that interprets a
``<description> <amount>`` line now lives here so the two callers cannot drift apart.
"""

import re
from itertools import accumulate
from typing import Any, Dict, List, NamedTuple, Optional, Tuple

from kadi.bill_words import EnglishReading, has_devanagari, read_in_english
from kadi.item_codes import find_item_codes, is_column_heading, without_code

# Currency prefixes seen on Indian hospital bills.
_CURRENCY = r"(?:₹|rs\.?|inr|(?:रुपये|रुपए|रु|रू)[.॰]?)"
# "2500 रुपये मात्र": the currency after the amount.
_CURRENCY_AFTER_RE = re.compile(
    r"(?:₹\s*)?(?P<amount>(?<![\d.,])\d[\d,]*(?:\.\d{1,2})?)\s*(?:रुपये|रुपए|रु|रू)[.॰]?(?:\s*(?:मात्र|फक्त|केवल|केवळ))?\s*$"
)

# A billing line is "<description><separator><optional currency><amount>" with the amount
# anchored to END OF LINE. Anchoring is what makes "Dolo 650: 33" resolve to
# (name="Dolo 650", amount=33) instead of (name="Dolo", amount=650) — i.e. it stops the
# drug strength being read as the price. The separator is whitespace, a colon, or a hyphen/dash
# that has whitespace on BOTH sides ("Consultation - 400"); a hyphen glued to a digit
# ("Date: 2024-01-15") is never a separator, so that still does not parse as an item costing 15.
_SEP = r"(?P<sep>\s+[-–—]\s+|[\s:])"
_AMOUNT = r"(?P<amount>\d[\d,]*(?:\.\d{1,2})?)"

_LINE_ITEM_RE = re.compile(
    rf"^\s*(?P<name>\S.*?){_SEP}\s*(?P<cur>{_CURRENCY})?\s*{_AMOUNT}\s*$",
    re.IGNORECASE,
)

# The same line followed by a payment-status remark: "Consultation: 500 (paid)", "Rs 250/-",
# "350 only". Only an enumerated set of payment words is tolerated, and only when the amount is
# explicitly marked as a price (colon, dash or currency): "Pan 40 (Strip of 15)" and
# "Dolo 650 paid" keep being rejected rather than read as a charge of 40 / 650. "4,500/-" is marked by its own ending.
_TRAILER = (
    r"(?P<trailer>(?:\s*(?:\((?:paid|unpaid|due|pending|cash|card|upi|only)\)|/[-=]|-/|only\b|paid\b))+)"
)
_PRICE_ENDING_RE = re.compile(r"/[-=]|-/")
_LINE_ITEM_TRAILING_RE = re.compile(
    rf"^\s*(?P<name>\S.*?){_SEP}\s*(?P<cur>{_CURRENCY})?\s*{_AMOUNT}{_TRAILER}\s*$",
    re.IGNORECASE,
)

# Totals, taxes and document metadata. These are not billable line items; counting them
# would double the audited total.
SUMMARY_TERMS = {
    "total",
    "subtotal",
    "sub total",
    "sub-total",
    "grand total",
    "total bill",
    "total amount",
    "total charges",
    "total due",
    "total payable",
    "net total",
    "net amount",
    "net payable",
    "amount payable",
    "amount due",
    "balance due",
    "balance",
    "rounded off",
    "round off",
    "discount",
    "advance",
    "advance paid",
    "amount paid",
    "date",
    "invoice",
    "invoice no",
    "invoice number",
    "bill no",
    "bill number",
    "receipt no",
    "tax",
    "gst",
    "cgst",
    "sgst",
    "igst",
    "vat",
    "mrp",
}

_SUMMARY_PREFIXES = (
    "total bill",
    "total amount",
    "total charges",
    "total due",
    "total payable",
    "grand total",
    "net total",
    "net amount",
    "net payable",
    "sub total",
    "sub-total",
    "subtotal",
    "amount payable",
    "amount due",
    "balance due",
    "claimed amount",
    "claim amount",
)

_TOTAL_WORD_RE = re.compile(r"\b(?:total|subtotal|payable|amount due)\b", re.IGNORECASE)

# A diagnosis line often ends in a grade ("Chronic kidney disease, stage 5"), not a price.
_DIAGNOSIS_LINE_RE = re.compile(r"^\s*(?:(?:final|provisional|primary|secondary)\s+)?diagnosis\b", re.IGNORECASE)

# "Sample Nagar, Pune 411000": an address ending in a six-digit postal code.
_ADDRESS_WORD_RE = re.compile(
    r"\b(?:plot|road|marg|nagar|street|lane|sector|floor|chowk|colony|peth|society|opposite|near)\b", re.IGNORECASE
)
_PIN_RE = re.compile(r"^[1-9]\d{5}$")
# "City Hospital, Pune - 411 001": the name of a hospital, a large city or a state, then six digits written as a PIN code. A price has
# a comma, a currency or a charge before it.
_PLACES = (
    "agra|ahmedabad|ahmednagar|ajmer|akola|aligarh|allahabad|amravati|amritsar|asansol|aurangabad|bangalore|bareilly|belagavi|belgaum|bengaluru|"
    "bhavnagar|bhilai|bhiwandi|bhopal|bhubaneswar|bikaner|bokaro|bombay|calicut|chandigarh|chennai|cochin|coimbatore|cuttack|dehradun|delhi|dhanbad|"
    "dharwad|dhule|durgapur|erode|ernakulam|faridabad|firozabad|gandhinagar|ghaziabad|gorakhpur|gulbarga|guntur|gurgaon|gurugram|guwahati|gwalior|"
    "howrah|hubli|hubballi|hyderabad|indore|jabalpur|jaipur|jalandhar|jalgaon|jammu|jamnagar|jamshedpur|jhansi|jodhpur|kalyan|kannur|kanpur|karad|"
    "kochi|kolhapur|kolkata|kollam|kota|kottayam|kozhikode|latur|lucknow|ludhiana|madurai|malappuram|malegaon|mangalore|mangaluru|meerut|moradabad|"
    "mumbai|mysore|mysuru|nagpur|nanded|nashik|nasik|navi mumbai|nellore|noida|panaji|patna|pimpri|chinchwad|pondicherry|prayagraj|puducherry|pune|"
    "raipur|rajkot|ranchi|ratnagiri|rourkela|saharanpur|salem|sambhajinagar|sangli|satara|secunderabad|shimla|siliguri|solapur|srinagar|surat|thane|"
    "thiruvananthapuram|thrissur|tiruchirappalli|tirupati|tiruppur|trichy|trivandrum|udaipur|ujjain|vadodara|varanasi|vasai|vijayawada|virar|"
    "visakhapatnam|warangal|"
    "andhra pradesh|assam|bihar|chhattisgarh|goa|gujarat|haryana|himachal pradesh|jharkhand|karnataka|kerala|madhya pradesh|maharashtra|manipur|"
    "meghalaya|odisha|punjab|rajasthan|sikkim|tamil ?nadu|telangana|tripura|uttar pradesh|uttarakhand|west bengal|india"
)
_PLACE_AND_PIN_RE = re.compile(
    rf"\b(?:{_PLACES}|hospital|clinic|nursing home|medical cent(?:re|er)|pin ?code)(?: ?\([a-z]{{1,6}}\))?[ :.,\-–]{{1,4}}[1-9]\d{{2}}[ \-]?\d{{3}}[ .]{{0,2}}$|"
    r"\b(?:dist|district|taluka|tehsil)\b[^\d]{1,40}[1-9]\d{2} ?\d{3}$|"
    r"(?:^|, ?)pin[ :.\-–]{1,3}[1-9]\d{5}$",  # not "Schanz Pin 125500"
    re.IGNORECASE,
)
# A line that names a service is a charge, whatever place it mentions ("Ambulance to Mumbai 150500").
_SERVICE_RE = re.compile(
    r"\b(?:ambulance|transport\w*|transfer|travel|visits?|consult\w*|doctor|surgeon|surgery|operation|room|ward|bed|stay|icu|tests?|lab|scans?|"
    r"charges?|fees?|cost|package|treatment|medicines?|pharmacy|nursing care|procedure|bill|total|amount|deposit|advance|paid)\b",
    re.IGNORECASE,
)

# Header fields of a bill or letter, whose number or date is not a price.
_HEADER_FIELD_RE = re.compile(
    r"(?:\b(?:no|number|id)\b\.?\s*:?\s*$)|^(?:gstin|sum insured)\b|^(?:date of\b|(?:admission|discharge|bill) date\b)",
    re.IGNORECASE,
)

# A table row "<serial?> <description> <qty> <rate> <amount>", accepted only when the
# columns multiply out; otherwise the numbers stay part of the description.
_NUMBER = r"\d[\d,]*(?:\.\d{1,2})?"
# A serial is followed by a word. Single-letter openings are listed, so "2 D Echo" keeps its number.
_SERIAL = r"(?:\d{1,3}[.)]?\s+(?=[A-Za-z]{2}|X[\s-]?ray|C[\s-](?:arm|section)|(?!डी[\s-])[ऄ-ह]))?"
_TABLE_ROW_RE = re.compile(
    rf"^\s*{_SERIAL}(?P<name>\S.*?)\s+(?P<qty>\d{{1,3}})\s+{_CURRENCY}?\s*(?P<rate>{_NUMBER})"
    rf"\s+{_CURRENCY}?\s*(?P<amount>{_NUMBER})\s*$",
    re.IGNORECASE,
)
_LAST_HEADING = r"\b(?:amount|amt|total|value)\b"
# The same with the rate before the quantity, used only under a heading in that order: "480 3 1,440" fits both ways.
_RATE_FIRST_ROW_RE = re.compile(
    rf"^\s*{_SERIAL}(?P<name>\S.*?)\s+{_CURRENCY}?\s*(?P<rate>{_NUMBER})\s+(?P<qty>\d{{1,3}})"
    rf"\s+{_CURRENCY}?\s*(?P<amount>{_NUMBER})\s*$",
    re.IGNORECASE,
)
# Also as OCR misreads it: "Oty", "aly", "Qu". A column "Unit" may hold "Pair", so it counts only when there is no other.
_QTY_WORD_RE = re.compile(r"\b(?:quantity|[qoag][tli]?y|q[tu]\w?)\b", re.IGNORECASE)
_UNITS_WORD_RE = re.compile(
    r"(?<!per )(?<!/)(?<!/ )\b(?:units|unit(?!\s+(?:rate|price|mrp))|nos|pcs|pieces|days|hrs|hours|no(?=\.?\s+(?:unit\s+)?(?:rate|price|mrp)))\b", re.IGNORECASE)
# The amount is not a multiple of these: 4,500 after a discount of 500 is not nine pieces.
_DEDUCTION_HEADING_RE = re.compile(r"\b(?:disc(?:ount)?|less|tax|[cis]?gst|vat|cess)\b", re.IGNORECASE)
# The same without a rate column, used only under a "Qty ... Amount" heading.
_QTY_ROW_RE = re.compile(
    rf"^\s*{_SERIAL}(?P<name>\S.*?)\s+(?P<qty>\d{{1,3}})\s+{_CURRENCY}?\s*(?P<amount>{_NUMBER})\s*$",
    re.IGNORECASE,
)
_QTY_HEADING_RE = re.compile(r"\b(?:qty|quantity)\b.*\bamount\b", re.IGNORECASE)
_RATE_HEADING_RE = re.compile(r"\b(?:rate|price|mrp)\b", re.IGNORECASE)
# OCR often misses a lone digit in the quantity column (and misreads its heading), leaving
# "<serial?>  <description>  <rate>  <amount>". Columns are two or more spaces apart.
# "ROOM RATE AND NURSING CHARGES" is a section title, so "Charges" counts only as a column of its own at the end.
_RATE_AMOUNT_HEADING_RE = re.compile(rf"\b(?:rate|price|mrp)\b(?:.*{_LAST_HEADING}|.*\s{{2,}}(?:[a-z]+ )?charges?\W*$)", re.IGNORECASE)
_RATE_ROW_RE = re.compile(
    rf"^\s*(?:\d{{1,3}}[.)]?\s{{2,}})?(?P<name>\S.*?)\s{{2,}}{_CURRENCY}?\s*(?P<rate>{_NUMBER})"
    rf"\s+{_CURRENCY}?\s*(?P<amount>{_NUMBER})\s*$",
    re.IGNORECASE,
)

# Short clinical abbreviations that are legitimate, frequently-overcharged bill lines.
# Without this allowlist a blanket minimum-length filter silently deletes "ICU" — the
# single most commonly inflated item on an Indian hospital bill.
SHORT_CLINICAL_TERMS = {
    "icu",
    "ccu",
    "hdu",
    "nicu",
    "picu",
    "sicu",
    "ot",
    "ct",
    "mri",
    "ecg",
    "ekg",
    "eeg",
    "usg",
    "abg",
    "cbc",
    "lft",
    "kft",
    "rft",
    "tsh",
    "crp",
    "esr",
    "hba1c",
    "iv",
    "im",
    "ppe",
    "tpa",
    "bp",
    "spo2",
    "xray",
    "x-ray",
    "echo",
    "dialysis",
}

# Dosage-form and route hints that mark a line as a medicine rather than a procedure.
_MEDICINE_HINTS = (
    "tab",
    "tablet",
    "cap",
    "capsule",
    "syr",
    "syrup",
    "inj",
    "injection",
    "vial",
    "ampoule",
    "infusion",
    "ointment",
    "cream",
    "drops",
    "suspension",
    "sachet",
    "mg",
    "mcg",
    "ml",
    "gm",
    "iu",
)

_MIN_NAME_LENGTH = 4

# Identity / contact fields. These carry digits and therefore match the line-item shape,
# but they are not charges. Left unfiltered, "Contact: 9876543210" was persisted as a
# billing item worth 9.8 billion rupees and "Aadhaar: 1234 5678 9012" leaked government-ID
# digits into an entity name. Matched on the label before the first colon, so legitimate
# lines such as "Doctor Consultation: 500" are unaffected.
IDENTITY_TERMS = {
    "patient",
    "patient name",
    "name",
    "insured",
    "insured name",
    "attendant",
    "guardian",
    "contact",
    "contact no",
    "contact number",
    "phone",
    "phone no",
    "mobile",
    "mobile no",
    "tel",
    "telephone",
    "email",
    "e-mail",
    "address",
    "residence",
    "city",
    "pin",
    "pincode",
    "pin code",
    "aadhaar",
    "aadhar",
    "uid",
    "pan",
    "uhid",
    "mrn",
    "age",
    "dob",
    "date of birth",
    "gender",
    "sex",
    "policy no",
    "policy number",
    "claim no",
    "claim number",
    "registration no",
    "reg no",
    "ip no",
    "opd no",
    "room no",
    "bed no",
    "ward no",
}

# No single hospital bill line item reaches ten integer digits; a value that long is an
# identifier (phone number, account number) that slipped through the label check.
_MAX_AMOUNT_DIGITS = 10

# SEC-09: a real hospital bill, even an itemized multi-day ICU stay, does not run to
# thousands of billable lines. Without a ceiling, a pathological document (a malformed
# OCR read that turns a scanned image into thousands of matching "noise" lines, or a
# deliberately crafted .txt/.csv upload) can push an unbounded number of KadiEntity rows
# into a single upload/extraction cycle — a memory and database-write exhaustion vector,
# not a real audit improvement. Configurable per call so a caller with a genuinely
# different bound (e.g. a test) is not forced to reach into module internals.
MAX_LINE_ITEMS = 500


def is_identity_line(name: str) -> bool:
    """True when the description labels an identity/contact field rather than a charge."""
    label = name.split(":", 1)[0].strip().lower().rstrip(".-").strip()
    return label in IDENTITY_TERMS


def normalise_amount(raw: str) -> float:
    """Converts a captured amount such as ``"2,500.00"`` into a float."""
    return float(raw.replace(",", "").strip())


def _is_too_long(raw_amount: str) -> bool:
    return len(raw_amount.replace(",", "").split(".")[0]) >= _MAX_AMOUNT_DIGITS


# 1500, 1,500, 1,63,000, 163,000 and 1,234,567. "36,84" and "3300,001" are figures that were not read well.
_WELL_GROUPED_RE = re.compile(r"\d+|\d{1,2}(?:,\d{2})*,\d{3}|\d{1,3}(?:,\d{3})+")
_ONLY_NOUGHTS_RE = re.compile(r"[0०]{2,}")
# "300 . 05" and "200, 001": the end of an amount that was read in two pieces. "0300" by itself is a price.
_SPLIT_AMOUNT_RE = re.compile(r"\d ?(?:\. [0०]\d+|, [0०]\d\d)$")


def _is_not_a_price(name: str, raw_amount: str) -> bool:
    """True when no bill prints such an amount, in any text. A wrong price is worse than a line reported as not read."""
    whole = raw_amount.split(".")[0].rstrip(",")
    return bool(not _WELL_GROUPED_RE.fullmatch(whole) or _ONLY_NOUGHTS_RE.fullmatch(whole) or _SPLIT_AMOUNT_RE.search(f"{name[-3:]} {whole}"))


# "Less Advance", "Bill Amount (Rs)". Not "Advance life support" or "Pharmacy Bill Amount".
_PAYMENT_OR_BILL_RE = re.compile(
    r"less\W{1,3}(?:advance|deposit|discount|concession|rebate|refund|amount paid|paid|payment|tds|co-?pay(?:ment)?|round(?:ed|ing)? off)\b.*|"
    r"(?:(?:total|final|gross|net|hospital) )?bill (?:amount|amt|value)\W{0,3}(?:(?:rs|inr)\W{0,3})?|"
    r"less\W{1,3}deductions?|gross (?:amount|amt)|(?:tpa |insurance )?approved (?:amount|amt)|total claimed|"
    r"balance payable(?: by (?:the )?(?:patient|insurer|tpa|company))?|"
    r"(?:advance|deposit) (?:amount|paid|received|refund(?:ed)?|adjusted)(?: amount)?|refund (?:amount|amt|due)|"
    r"grand t\w{2,3}[l1i]"  # "Grand Tocal", as OCR reads it
)
# The prefixes above also stand in front of operations: "Subtotal thyroidectomy".
_SUBTOTAL_OPERATION_RE = re.compile(r"sub[\s-]?total \w{0,30}(?:ectomy|ectomies)\b")
_TOTAL_LINE_WORDS = {
    "total", "subtotal", "sub", "grand", "gross", "net", "final", "bill", "amount", "amt", "charges", "value", "sum", "due", "payable", "balance", "of", "the",
    "in", "and", "rs", "inr", "qty", "quantity", "items", "discount", "concession", "advance", "deposit", "paid", "received", "refund", "less", "round", "rounded",
    "off", "tax", "gst", "cgst", "sgst", "igst", *"abcdefgh",
}


def _totals_and_figures(name: str) -> int:
    """How many totals a description names when it has nothing but the words of totals, and figures ("Total 6,550.00 Total", what
    is left of two totals that were joined on one line). 0 for any other description."""
    tokens = re.findall(r"[^\W_]+", name.lower()) if len(name) <= 200 else []
    words = [t for t in tokens if not t.isdigit()]
    if len(words) == len(tokens) or _LETTERED_TOTAL_RE.fullmatch(name):
        return 0
    totals = sum(w in ("total", "subtotal") for w in words)
    if not totals and not {"payable", "balance", "due"} & set(words):
        return 0
    allowed = _TOTAL_LINE_WORDS | _SECTION_WORDS | _FILLER_WORDS if totals > 1 else _TOTAL_LINE_WORDS
    return max(1, totals) if set(words) <= allowed else 0


def is_summary_line(name: str) -> bool:
    """True when the description is a total/tax/metadata row rather than a charge."""
    lowered = without_leading_date(name).lower().strip().rstrip(":-–—").strip()
    if lowered in SUMMARY_TERMS:
        return True
    if _SUBTOTAL_OPERATION_RE.match(lowered):
        return False
    return lowered.startswith(_SUMMARY_PREFIXES) or bool(_PAYMENT_OR_BILL_RE.fullmatch(lowered)) or _totals_and_figures(lowered) > 0


# "Lab Total", "Total Pharmacy Charges", "Carried forward". Every other word must name a part of a bill, so a test or an
# operation with "total" in its name ("Bilirubin Total", "Total Knee Replacement") is not one.
_SECTION_TOTAL_RE = re.compile(r"\b(?:sub ?)?total\b|\b(?:carried|brought) (?:forward|over)\b")
_SECTION_WORDS = {
    "room", "rooms", "ward", "bed", "icu", "nursing", "doctor", "doctors", "consultation", "consultations", "visit", "visits", "pharmacy", "medicine",
    "medicines", "drug", "drugs", "lab", "laboratory", "pathology", "radiology", "imaging", "investigation", "investigations", "diagnostic",
    "diagnostics", "test", "tests", "surgery", "surgical", "operation", "theatre", "ot", "procedure", "procedures", "consumable", "consumables",
    "disposables", "supplies", "implants", "equipment", "miscellaneous", "misc", "other", "others", "page", "section",
}
# The total of a lettered part or column: "Total (A)", "Total (A+B)". Not "Total IV" or "Total T3".
_LETTERED_TOTAL_RE = re.compile(
    r"\W{0,3}(?:total\W{0,3}(?:[a-h]|(?<=[(\[])(?:[a-h]|i{1,3}|iv|v|\d)(?: ?[+&,] ?(?:[a-h]|i{1,3}|iv|v|\d)){0,8})|[(\[](?:[a-h]|i{1,3}|iv|v|\d)[)\]] total)\W{0,3}", re.IGNORECASE
)
_FILLER_WORDS = {"charge", "charges", "amount", "amt", "bill", "cost", "fee", "fees", "of", "for", "the", "and", "from", "to", "previous", "next", "rs", "inr"}


def names_a_section_total(name: str) -> bool:
    """True when the description is the total of one part of a bill ("Lab Total"), going by its words alone."""
    reading = read_in_english(without_leading_date(name)[:200])
    if not reading.complete:
        return False
    if _names_a_running_total(name) or _LETTERED_TOTAL_RE.fullmatch(reading.text):
        return True
    words = " ".join(re.findall(r"[a-z0-9]+", reading.text.lower()))
    match = _SECTION_TOTAL_RE.search(words)
    if not match:
        return False
    rest = set(_SECTION_TOTAL_RE.sub(" ", words).split())
    if not rest <= _SECTION_WORDS | _FILLER_WORDS:
        return False
    return bool(rest & _SECTION_WORDS) or "total" not in match.group()


# A running total printed at the foot of a page and again at the head of the next one, once _plain_label has taken out the
# marks. "B/F Catheter" is not one, and "B/O" is "baby of".
_PAGE_WORDS = r"(?: (?:from|to|on|in))?(?: the)?(?: (?:previous|prev|last|earlier|next))? (?:pages?|sheet)(?: no)?(?: \d{1,3})?"
_RUNNING_TOTAL_RE = re.compile(
    r"(?:(?:(?:sub |grand |net |page )?total |amount |amt |balance |bal )?(?:(?:carr(?:y|ied)|brought) ?(?:forward(?:ed)?|fo?r?wd|over|down)|[bc]/f|c/o)"
    r"|(?:(?:sub )?total|amount|amt|balance|bal) [bc]/[do])"
    rf"(?: total| amount| amt| balance)?(?:{_PAGE_WORDS})?"
    r"|(?:cumulative|running|progressive) (?:total|amount|balance)"
)
# The same words can also be the dues of an earlier bill ("Balance B/F") or "care of" ("C/O").
_OR_SOMETHING_ELSE_RE = re.compile(r"(?:balance|bal) (?:b/|brought)|c/o$")


def _plain_label(name: str) -> str:
    """"Total (Carried-forward)" and "Total C.F." as "total carried forward" and "total c/f"."""
    if len(name) > 200:
        return ""  # no label is that long
    text = without_leading_date(read_in_english(name).text).lower()
    text = re.sub(r"\(qty \d{1,3}\)$", "", text)
    text = re.sub(r"\b([bc]) ?[/.] ?(?:(f)(?:o?r?wd|orward)?|([do]))\b", lambda m: f"{m[1]}/{m[2] or m[3]}", text)
    return " ".join(re.sub(r"[^a-z0-9/]+", " ", text).split())


def _names_a_running_total(name: str) -> bool:
    return bool(_RUNNING_TOTAL_RE.fullmatch(_plain_label(name)))


def _may_be_something_else(name: str) -> bool:
    return bool(_OR_SOMETHING_ELSE_RE.match(_plain_label(name)))


# Words of a charge. A line that has one before a page, bill or date mark is about the charge, not about the document.
_CHARGE_WORD_RE = re.compile(
    r"\b(?:charges?|fees?|rent|cost|consultations?|visits?|nursing(?! home)|pharmacy|medicines|drugs?|inj(?:ections?)?|tab(?:lets?)?|dressings?|procedures?|"
    r"(?:photo ?)?cop(?:y|ies|ying)|photostat|xerox|records?|charts?|case papers?|prints?|printing|films?|scan\w{0,4}|lamination|certificates?|mrd)\b",
    re.IGNORECASE,
)
_LETTER_RE = re.compile(r"[^\W\d_]")

# "Page 2 of 3", with the slips OCR makes in it. The rules below read the end of a line only, so its length does not matter.
_TAIL = 100
_PAGE = r"(?<!per )(?<!/)(?:\bpa[gq][eo]|\bpg|पेज)(?![a-z])[\s.:\-–(]{0,4}(?:(?:no|number)(?![a-z])[\s.:\-–(]{0,4})?"
_PAGE_OF_RE = re.compile(rf"{_PAGE}[\dil|!]{{0,4}}\s{{0,2}}(?:[o0]f|o[il1]|0[il])\s{{0,2}}\d{{1,4}}[\s.)]{{0,3}}$", re.IGNORECASE)
_PAGE_SLASH_RE = re.compile(rf"{_PAGE}(?P<number>\d{{1,4}})\s{{0,2}}[/|]\s{{0,2}}(?P<last>\d{{1,4}})[\s.)]{{0,3}}$", re.IGNORECASE)
# "of" read as a nought: "Page 10 1", "Page 1 0 1", "Page 1 01 3". "Xerox page 10 50" looks the same, so more is asked of these.
_PAGE_NOUGHT_RE = re.compile(rf"{_PAGE}(?P<number>[\dlt|!]{{0,3}}?)(?:\s?0\s{{1,2}}|\s01\s{{1,2}})(?P<last>\d{{1,2}})[\s.)]{{0,3}}$", re.IGNORECASE)
_PAGE_ALONE_RE = re.compile(rf"{_PAGE}\d{{1,3}}[\s.)]{{0,3}}$", re.IGNORECASE)
_HOSPITAL_RE = re.compile(r"\b(?:hospital|clinic|nursing home|medical cent(?:re|er)|not real)\b", re.IGNORECASE)


def _is_page_number(text: str) -> bool:
    text = without_leading_date(text.strip())
    tail = text[-_TAIL:]
    if _PAGE_OF_RE.search(tail):
        return True
    match = _PAGE_SLASH_RE.search(tail) or _PAGE_NOUGHT_RE.search(tail) or _PAGE_ALONE_RE.search(tail)
    if not match:
        return False
    before = text[: len(text) - len(tail) + match.start()]
    about_a_charge = bool(_CHARGE_WORD_RE.search(before))
    document = not before.strip(" -–|*") or (bool(_HOSPITAL_RE.search(before)) and not about_a_charge)
    if match.re is _PAGE_ALONE_RE:
        return document
    last, number = int(match["last"]), match["number"]
    in_order = not number.isdigit() or int(number) <= last
    if match.re is _PAGE_SLASH_RE:
        return document or not about_a_charge or (in_order and last < 20)
    return last < 20 if document else in_order and last < 10 and not about_a_charge


# "Discharge 09/09 2026": a date whose last slash was not read. The word must stand right before it: the price in
# "Room Rent 03/09 2000" and "Vicryl 2-0 2050" looks the same.
_SPLIT_DATE_RE = re.compile(
    r"\b(?:(?:(?:bill|invoice|receipt|report|print|printed|admission|discharge|operation|surgery)\s{1,2})?date|dated|admission|admitted|dis?char[gq]e|dis?char[gq]ed|"
    r"do[ads]|d\.o\.[ads])\b(?:\s{0,2}(?:date|dt|on)\b)?[\s.:\-]{0,4}(?:0?[1-9]|[12]\d|3[01])[./\-](?:0?[1-9]|1[0-2])\s{1,2}20[1-3]\d$",
    re.IGNORECASE,
)
_HEADER_LABEL_RE = re.compile(r":|\d[./\-]\d{1,2}[./\-]\d{2}|\b(?:uhid|mrn|no|name|patient|age|sex|hospital|do[abds]|consultant|doctor|dr|room|ward|bed)\b", re.IGNORECASE)


def _is_a_split_date(text: str) -> bool:
    text = text.strip()
    tail = text[-_TAIL:]
    match = _SPLIT_DATE_RE.search(tail)
    if not match:
        return False
    before = text[: len(text) - len(tail) + match.start()]
    return not _LETTER_RE.search(before) or (bool(_HEADER_LABEL_RE.search(before)) and not _CHARGE_WORD_RE.search(before))


# "Printed on 06/09/2026 10:30", "Time 10:30", "10:00". Not "Room 12:50".
_CLOCK_RE = re.compile(
    r"(?:(?:[./\-]|\s)\d{2,4}|\b(?:time|at)\b)(?:[\s:,\-]{1,4}|T)(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?$|(?<!\d)(?:[01]?\d|2[0-3]):(?:[0-5]\d:)?00$", re.IGNORECASE
)


# "Bill No: SYN2026 0417": the end of a number that was read in two pieces. Without such a label "0300" is a price.
_IDENTIFIER_RE = re.compile(
    r"\b(?:(?:bill|invoice|inv|receipt|ipd?|opd?|reg(?:istration|n|d)?|admission|adm|case|patient|policy|claim|card|file|ref(?:erence)?|batch|licen[cs]e|lic|dl|mrd?)"
    r"\.?\s{0,2}(?:no|number|id)|uhid|mrn|crn|cin|gstin|hsn|sac|code)\b[\s.:#\-]{0,4}"
    r"(?:(?P<letters>[a-z]{1,6})[ /\-])?(?:(?=[\w/\-]{0,20}\d)[\w/\-]{1,24}\s{1,2}){0,3}0\d{1,12}$|^(?:room|ward|bed|cabin)(?:\s{1,2}no\b)?[\s.:\-]{1,3}0\d{1,2}$",
    re.IGNORECASE,
)


# "Phone 020 2612 3456": the last group of a phone number is no price. "Phone charges 300" has a word in between.
_PHONE_RE = re.compile(
    r"^\W{0,3}(?:(?:tele)?phone(?:/(?:fax|mobile))?|tel|ph|mobile|mob|cell|fax|contact|helpline|toll free|whatsapp|फोन|फ़ोन|मोबाइल|मोबाईल|दूरध्वनी|संपर्क)"
    r"[\s.:]{0,3}(?:(?:nos?|numbers?|नंबर|नं|क्रमांक|क्र)[\s.:]{0,3})?(?!(?:\d{4}[/.\-])?\d{1,2}[/.\-]\d{1,2}[/.\-\s])[+(]?\d[\d\s()+\-]{6,40}$",
    re.IGNORECASE,
)


def _is_a_phone_number(line: str) -> bool:
    if not _PHONE_RE.match(line) or not 8 <= sum(map(str.isdigit, line)) <= 13:
        return False
    figures = [int(figure) for figure in re.findall(r"\d+", line)]
    return len(figures) != 3 or figures[0] * figures[1] != figures[2]  # quantity, rate and amount


def _ends_in_an_identifier(text: str) -> bool:
    text = text.strip()
    tail = text[-_TAIL:]
    if not re.search(r"\s0\d{1,12}$", tail):
        return False
    match = _IDENTIFIER_RE.search(tail)
    if not match or (match["letters"] or "").lower() in SHORT_CLINICAL_TERMS | {"rs", "inr"}:
        return False
    return not _CHARGE_WORD_RE.search(text[: len(text) - len(tail) + match.start()])


# The names of the months are written out: "5 Decadron 20 mg" is not a day in December.
_MONTH = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
)
_DATE = (
    r"(?:\d{1,2}[./\-]\d{1,2}[./\-]\d{4}|(?:0?[1-9]|[12]\d|3[01])[./\-](?:0?[1-9]|1[0-2])[./\-]\d{2}|\d{4}-\d{2}-\d{2}|"
    rf"\d{{1,2}}[ ./\-]{_MONTH}[ .,/\-]{{1,2}}(?:\d{{4}}|\d{{2}}))(?!\d)"
)
# Every part is bounded, because this runs on every line of every audit. A number behind the date is a serial only with its
# mark ("1. ECG"): "2 D Echo", "24 Hour Holter" and "5 Fluorouracil" keep theirs.
_LEADING_DATE_RE = re.compile(
    rf"\s{{0,6}}(?:\d{{1,3}}[.)]?\s{{1,6}})?{_DATE}(?:\s{{0,3}}(?:-|–|to)\s{{0,3}}{_DATE})?"
    r"(?:\s{1,6}\d{1,2}:\d{2}(?::\d{2})?(?:\s{0,3}[ap]\.?m\b\.?)?)?[\s:,\-]{1,6}(?:\d{1,3}[.)]\s{1,6})?(?=.{0,60}[^\W\d_])",
    re.IGNORECASE,
)


def without_leading_date(name: str) -> str:
    """The description without the serial number and date a table prints in front of it. The date stays in the name that
    is stored, because it tells two days of the same charge apart; this is for looking the charge up."""
    match = _LEADING_DATE_RE.match(name)
    return name[match.end() :] if match else name


def _adds_up_lines_above(item: Dict[str, Any], above: List[Dict[str, Any]]) -> bool:
    """True when the amount is the sum of the lines right above it. Another section's total ends the run. The totals of
    lettered parts may all stand at the end, so the first of them is the sum of the first lines."""
    if _LETTERED_TOTAL_RE.fullmatch(without_leading_date(item["item"])[:200]):
        if any(abs(so_far - item["charged"]) <= 1 for so_far in accumulate(line["charged"] for line in above)):
            return True
    running = 0.0
    for line in reversed(above):
        if names_a_section_total(line["item"]):
            return False
        running += line["charged"]
        if abs(running - item["charged"]) <= 1:
            return True
        if running > item["charged"]:
            return False
    return False


def _repeats_lines_above(item: Dict[str, Any], above: List[Dict[str, Any]], page_start: int, carried: List[float]) -> bool:
    """True when a running total is the sum of lines that were read, or an amount carried forward before.

    ``carried``: the running totals seen before; ``page_start``: where the lines since the last one begin."""
    amount = item["charged"]
    charges = [line["charged"] for line in above]
    if any(abs(amount - known) <= 1 for known in [*carried, *([sum(charges), sum(charges[page_start:])] if charges else [])]):
        return True
    if _may_be_something_else(item["item"]):
        return False
    return any(abs(amount - known) <= 1 for known in accumulate(charges)) or _adds_up_lines_above(item, above)


def _nearly_repeats_lines_above(item: Dict[str, Any], above: List[Dict[str, Any]]) -> bool:
    """For a running total that does not fit exactly, because a line above it was not read well or because pages were not
    given. The smaller error counts: when the lines above make up at least half of it, counting it as well would add more
    than leaving it out can lose. Far below their sum it is something else, such as old dues."""
    return not _may_be_something_else(item["item"]) and item["charged"] / 2 <= sum(line["charged"] for line in above) <= item["charged"] * 2


def is_noise_name(name: str) -> bool:
    """True when the description is too short or too degraded to be a real item."""
    cleaned = name.strip()
    if not re.search(r"[A-Za-z]", cleaned):
        return True
    if len(cleaned) >= _MIN_NAME_LENGTH:
        return False
    # Short strings survive only if they are recognised clinical abbreviations.
    return cleaned.lower().strip(".:-") not in SHORT_CLINICAL_TERMS


# Words that make a trailing bare number a room/ward/bed identifier rather than a drug
# strength, so "Room 302" is not mistaken for a medicine the way "Dolo 650" is.
_NON_DRUG_LEADERS = {
    "room",
    "ward",
    "bed",
    "cabin",
    "floor",
    "suite",
    "counter",
    "block",
    "unit",
    "icu",
    "ot",
    "day",
    "days",
    "night",
    "visit",
    "visits",
    "session",
    "sessions",
}

# "<brand> <strength>" with the strength written bare, e.g. "Dolo 650", "Pan 40".
_BARE_STRENGTH_RE = re.compile(r"^([A-Za-z][A-Za-z\-]*)\s+(\d{2,4})$")
# A drug name followed by an administration route, e.g. "Paracetamol IV". Only a TRAILING route
# counts: "IV Cannulation" starts with the route and is a procedure.
_TRAILING_ROUTE_RE = re.compile(r"\b[a-z][a-z\-]{3,}\s+(?:iv|im|sc)\s*$", re.IGNORECASE)


def looks_like_medicine(name: str) -> bool:
    """True when a description carries a dosage form, route or strength marker."""
    cleaned = read_in_english(without_leading_date(name)).text.strip()
    lowered = f" {cleaned.lower()} "

    # Explicit strength with a unit is unambiguous.
    if re.search(r"\d+\s*(mg|mcg|ml|gm|g|iu)\b", lowered):
        return True

    if any(f" {hint} " in lowered or f" {hint}." in lowered for hint in _MEDICINE_HINTS):
        return True

    if _TRAILING_ROUTE_RE.search(cleaned):
        return True

    # Bare trailing strength, e.g. "Dolo 650" — only when the leading word is not a
    # facility/occupancy term.
    bare = _BARE_STRENGTH_RE.match(cleaned)
    if bare and bare.group(1).lower() not in _NON_DRUG_LEADERS:
        return True

    return False


# After these a brand name follows, which no list can hold.
_MEDICINE_FORMS = ("injection", "tablet", "capsule", "syrup")


_THREE_LETTERS_RE = re.compile(r"[A-Za-z]{3}")
# Common tests of three letters. In a discharge summary "RBS 140" is a result, so they count only below a heading of a bill.
_SHORT_TESTS = {"rbs", "fbs", "hiv", "psa", "cpk", "ptt", "afp", "cea", "fsh", "bun", "nst", "tvs"}
_BILL_HEADING_RE = re.compile(
    r"\b(?:description|particular|item|service|name|product|medicine|drug|investigation|test|treatment|procedure)s?\b.*"
    r"\b(?:amount|amt|total|charges?|rate|price|mrp)\b\W*(?:rs|inr)?\W*$", re.IGNORECASE)


def _is_devanagari_charge(reading: EnglishReading, marked: bool) -> bool:
    """Whether a description without any Latin letters is a charge. Its words must say so, or it must be written as a price."""
    if reading.is_adjustment or (reading.names_a_person and not reading.complete):
        return False
    if reading.names_a_charge:
        return marked or reading.known >= reading.unknown or reading.text.startswith(_MEDICINE_FORMS)
    return marked and not (reading.is_label or reading.names_a_person or reading.complete)


def _charge(name: str, raw_amount: str, marked: bool = False, in_table: bool = False) -> Optional[Dict[str, Any]]:
    """``{"item", "charged"}`` when the description and amount can be a charge. ``marked``: the amount is written as a price.
    ``in_table``: the columns around it prove that it is a name, so "RBS" is not too short."""
    if not name:
        return None
    reading = read_in_english(name)
    # "B/F" is short, but it may be all there is of the pages that were not given.
    noise = is_noise_name(name) and not (in_table and _THREE_LETTERS_RE.search(name)) and (_may_be_something_else(name) or not _names_a_running_total(name))
    if noise if reading.has_latin else not _is_devanagari_charge(reading, marked):
        return None
    if is_summary_line(reading.text) or is_identity_line(reading.text) or _HEADER_FIELD_RE.search(without_leading_date(reading.text)):
        return None
    if _is_too_long(raw_amount) or _is_not_a_price(name, raw_amount):
        return None
    try:
        charged = normalise_amount(raw_amount)
    except ValueError:
        return None
    return {"item": " ".join(name.split()), "charged": charged}


_WORD_AFTER_RE = re.compile(r"\b(?!rs\b|inr\b)[a-z]", re.IGNORECASE)


def _columns_order(heading: str) -> Optional[bool]:
    """Whether the rate stands before the quantity under this heading. None when the heading does not tell. With two prices
    ("MRP  Qty  Rate") the last one counts, because it makes the amount. A "Total Price" at the end is the amount."""
    rates = list(_RATE_HEADING_RE.finditer(heading))
    if len(rates) > 1 and not _WORD_AFTER_RE.search(heading, rates[-1].end()):
        rates.pop()
    quantities = list(_QTY_WORD_RE.finditer(heading)) or list(_UNITS_WORD_RE.finditer(heading))
    return rates[-1].start() < quantities[-1].start() if rates and quantities else None


def _headed_row(line: str, rate_first: Optional[bool]) -> Optional[Dict[str, Any]]:
    if rate_first is not None:
        return _table_row(line, headed=True, rate_first=rate_first)
    one, other = _table_row(line, headed=True), _table_row(line, headed=True, rate_first=True)
    if one and other and one["item"] != other["item"]:
        # Either figure can be the quantity. Without one the app asks how many; with a wrong one it compares the wrong sum.
        return {**one, "item": one["item"].rsplit(" (Qty ", 1)[0]}
    return one or other


def _table_row(line: str, headed: bool = False, rate_first: bool = False) -> Optional[Dict[str, Any]]:
    """``headed``: a column heading is open. Without one, the quantity must sit behind a column gap."""
    match = (_RATE_FIRST_ROW_RE if rate_first else _TABLE_ROW_RE).match(line)
    if not match or not (headed or match.start("qty") - match.end("name") >= 2):
        return None
    qty = int(match.group("qty"))
    rate, amount = normalise_amount(match.group("rate")), normalise_amount(match.group("amount"))
    if qty < 1 or abs(qty * rate - amount) > 1:
        return None
    item = _charge(match.group("name").strip(), match.group("amount"), marked=True, in_table=headed)
    if item:
        item["item"] += f" (Qty {qty})"  # the document's own column, read by the price rules
    return item


def _rate_row(line: str) -> Optional[Dict[str, Any]]:
    """A row that lost its quantity: it is amount / rate, only when that is a whole number."""
    match = _RATE_ROW_RE.match(line)
    if not match:
        return None
    rate, amount = normalise_amount(match.group("rate")), normalise_amount(match.group("amount"))
    qty = round(amount / rate) if rate > 0 else 0
    if not 1 <= qty <= 999 or abs(qty * rate - amount) > 1:
        return None
    item = _charge(match.group("name").strip(), match.group("amount"), marked=True, in_table=True)
    if item:
        item["item"] += f" (Qty {qty})"
    return item


def _squeeze(line: str) -> str:
    """Long runs of spaces become two (still a column break), so patterns cannot backtrack over them. A Hindi or Marathi
    currency word behind the amount becomes a sign in front of it."""
    line = re.sub(r"\s{3,}", "  ", line)
    return _CURRENCY_AFTER_RE.sub(r"₹\g<amount>", line) if has_devanagari(line) else line


def _is_address(name: str, raw_amount: str) -> bool:
    # The length first: Python refuses to turn thousands of digits into a number.
    if len(raw_amount) != 6 or not raw_amount.isdigit() or not _PIN_RE.match(str(int(raw_amount))):
        return False
    reading = read_in_english(name)
    return (
        bool(_ADDRESS_WORD_RE.search(reading.text)) or (reading.names_a_place and not reading.names_a_charge)
    )


def _ends_in_a_pin_code(line: str) -> bool:
    if not _PLACE_AND_PIN_RE.search(line) or _SERVICE_RE.search(line):
        return False
    first, last = re.search(r"(\d{3})[ \-]?(\d{3})[ .]*$", line).groups()
    # A round figure is taken as a price ("City Hospital 250000"), and so are a rate and its multiple ("Oxygen Pune 200 400").
    return last != "000" and (int(last) % int(first) != 0 or f"{first}{last}" in line)


def line_in_english(line: str) -> EnglishReading:
    """A whole line, amount included, with its Hindi and Marathi words in English."""
    return read_in_english(_squeeze(line))


class _AmountLine(NamedTuple):
    name: str
    raw_amount: str
    marked: bool  # the amount is written as a price


def _amount_line(line: str) -> Optional[_AmountLine]:
    """A squeezed line taken apart, or None when it does not end in an amount: a page number, a date, a PIN code."""
    english = read_in_english(line).text
    if _DIAGNOSIS_LINE_RE.match(english) or _is_a_phone_number(line):
        return None
    if _ends_in_a_pin_code(line) or _is_page_number(english) or _is_a_split_date(english) or _ends_in_an_identifier(english) or _CLOCK_RE.search(english[-_TAIL:].strip()):
        return None
    match = _LINE_ITEM_RE.match(line)
    price_ending = False
    if not match:
        match = _LINE_ITEM_TRAILING_RE.match(line)
        price_ending = bool(match and _PRICE_ENDING_RE.search(match.group("trailer")))
        if match and not (match.group("cur") or match.group("sep").strip() or price_ending):
            match = None  # trailing text needs an explicit price marker (colon, dash, currency, "/-")
    if not match:
        return None
    name = match.group("name").strip().rstrip(":").strip().rstrip("-–—").strip()
    raw_amount = match.group("amount")
    marked = bool(match.group("cur")) or price_ending
    if not marked and _is_address(name, raw_amount) and not _table_row(line):
        return None
    return _AmountLine(name, raw_amount, marked or "," in raw_amount or "." in raw_amount)


def _has_an_impossible_amount(found: _AmountLine) -> bool:
    """True for a charge or a total whose amount was not read well."""
    if _is_too_long(found.raw_amount) or not _is_not_a_price(found.name, found.raw_amount):
        return False
    return bool(_TOTAL_WORD_RE.search(read_in_english(found.name).text) or _charge(found.name, "1", found.marked))


# What tidy_row (kadi/ocr/figures.py) puts behind an amount that can be read in two ways.
_HELD_BACK_RE = re.compile(r"\d \?\s*$")


def has_unread_amounts(text: str) -> bool:
    """True when a line ends in an amount that no bill prints or that was held back as unclear, or when the words in front of an amount are Hindi or Marathi and
    could not be understood. A charge may be missing then. Also when the only total on the bill is two totals on one line,
    or when a running total was left out without proof."""
    if _read_items(text)[1]:
        return True
    has_a_total: Optional[bool] = None
    for source_line in (text or "").splitlines():
        if _HELD_BACK_RE.search(source_line[-_TAIL:]):
            return True
        line = _squeeze(source_line)
        found = _amount_line(line)
        if found and _has_an_impossible_amount(found):
            return True
        if found and _totals_and_figures(read_in_english(found.name).text) > 1 and has_a_total is None:
            has_a_total = extract_total_amount(text) > 0
            if not has_a_total:
                return True
        if not has_devanagari(source_line):
            continue
        match = _LINE_ITEM_RE.match(line)
        if not match or parse_line_item(line):
            continue
        reading = read_in_english(match.group("name"))
        if reading.has_latin or reading.complete or reading.names_a_person or _is_address(match.group("name"), match.group("amount")):
            continue
        if not _is_too_long(match.group("amount")):
            return True
    return False


def parse_line_item(line: str) -> Optional[Dict[str, Any]]:
    """Parses one line into ``{"item", "charged"}``, or None if it is not a charge."""
    line = _squeeze(line)
    found = _amount_line(line)
    return found and (_table_row(line) or _charge(*found))


def _short_test(line: str) -> Optional[Dict[str, Any]]:
    found = _amount_line(line)
    name = re.sub(r"^\d{1,3}[.)]? ", "", " ".join(found.name.split())) if found else ""
    return _charge(name, found.raw_amount, found.marked, in_table=True) if found and name.lower() in _SHORT_TESTS else None


def _read_without_code(line: str, source_line: str) -> Optional[Dict[str, Any]]:
    """The charge on a line whose tax code was taken out. A short name such as "RBS" must not cost the charge."""
    item = parse_line_item(line)
    if item is None and parse_line_item(source_line):
        found = _amount_line(line)
        item = found and _charge(*found, in_table=True)
        return item or parse_line_item(source_line)
    return item


def _iter_items(text: str):
    """Yields ``(item, source line)``, remembering which columns the last heading opened."""
    quantity_column = rate_column = deduction = on_a_bill = False
    rate_first: Optional[bool] = None
    source_lines = (text or "").splitlines()
    for source_line, (bare_line, code) in zip(source_lines, find_item_codes(source_lines)):
        line = _squeeze(bare_line)
        # A heading names columns and carries no figures.
        if is_column_heading(line):
            heading = read_in_english(line).text
            on_a_bill = on_a_bill or bool(_BILL_HEADING_RE.search(heading))
            has_rate = bool(_RATE_AMOUNT_HEADING_RE.search(heading))
            if has_rate or _QTY_HEADING_RE.search(heading):
                quantity_column, rate_column = not _RATE_HEADING_RE.search(heading), has_rate
                rate_first, deduction = _columns_order(heading), bool(_DEDUCTION_HEADING_RE.search(heading))
                continue
        item = parse_line_item(line) if bare_line == source_line else _read_without_code(line, source_line)
        if item is None and on_a_bill:
            item = _short_test(line)
        if item is None:
            continue
        if quantity_column:
            match = _QTY_ROW_RE.match(line)
            if match and int(match.group("qty")) > 0:
                named = _charge(match.group("name").strip(), match.group("amount"))
                if named:
                    named["item"] += f" (Qty {int(match.group('qty'))})"
                    item = named
        if rate_column:
            item = _headed_row(line, rate_first) or (None if deduction else _rate_row(line)) or item
        yield {**item, "item": without_code(item["item"], code)}, source_line


def parse_line_items(text: str, max_items: int = MAX_LINE_ITEMS) -> List[Dict[str, Any]]:
    """Extracts every billable line item from a block of document text, up to
    `max_items` (SEC-09) — a pathological document cannot make this grow without bound.

    A section's total ("Lab Total") is left out when it equals the lines above it. Otherwise it is kept: the lines it sums
    up may not be on the bill, or may not have been read. So does a running total ("Brought forward"), with more room for
    lines that were misread."""
    return _read_items(text, max_items)[0]


def _read_items(text: str, max_items: int = MAX_LINE_ITEMS) -> Tuple[List[Dict[str, Any]], bool]:
    """``(items, doubt)``. ``doubt``: a running total was left out although it does not fit the lines above it exactly."""
    items: List[Dict[str, Any]] = []
    carried: List[float] = []
    page_start = 0
    guessed: List[Tuple[int, Dict[str, Any], float]] = []
    exact: List[float] = []
    for count, (item, _) in enumerate(_iter_items(text)):
        if count >= max_items:
            break
        if _names_a_running_total(item["item"]):
            repeats = _repeats_lines_above(item, items, page_start, carried)
            if not repeats and _nearly_repeats_lines_above(item, items):
                repeats = True
                guessed.append((len(items), item, item["charged"] - sum(line["charged"] for line in items)))
            elif repeats:
                exact.append(item["charged"])
            if repeats or not _may_be_something_else(item["item"]):
                carried.append(item["charged"])
            if not repeats:
                items.append(item)
            page_start = len(items)
            continue
        if names_a_section_total(item["item"]) and _adds_up_lines_above(item, items):
            continue
        items.append(item)
    # The bill's own total can show that it did stand for pages that were not given.
    if not guessed and not exact:
        return items, False
    total = extract_total_amount(text)
    missing = total - sum(line["charged"] for line in items)
    for place, item, _ in guessed:
        if abs(missing - item["charged"]) <= 1:
            items.insert(place, item)
            return items, False
    # As much is missing at the end as there: a tax or a discount explains it. The check of the total deals with that.
    unexplained = any(not total or min(abs(missing), abs(missing - gap)) > 1 for _, _, gap in guessed)
    # An exact repeat may still stand for a page that was not given, or a tax has the same amount by chance.
    return items, unexplained or any(abs(missing - amount) <= 1 for amount in exact)


_NAME_TOKEN_RE = re.compile(r"[a-z][a-z\-]{2,}")


def ground_medicine_source_lines(text: str, medicines: List[Dict[str, Any]]) -> None:
    """Sets ``source_line`` on each medicine dict to the description of the one document
    line it was read from, when that line can be identified with certainty.

    An extractor (the LLM especially) may normalise "Pan 40 (Strip of 15)" to "Pan 40",
    dropping what the document says about quantity or pack size — the facts needed to
    know whether a price is per tablet or per strip. A line is accepted only when it is
    the single line whose amount equals the medicine's cost and which contains a word of
    the medicine's name; otherwise ``source_line`` is left unset (never guessed).
    Mutates the dicts in place; the line text is used transiently and is not a stored field.
    """
    lines = list(_iter_items(text))
    for med in medicines:
        if med.get("source_line"):
            continue
        name = str(med.get("name") or "").lower()
        tokens = set(_NAME_TOKEN_RE.findall(name)) - {"tab", "tablet", "cap", "capsule", "inj", "syr"}
        try:
            cost = float(med.get("cost")) if med.get("cost") is not None else None
        except (TypeError, ValueError):
            cost = None
        if cost is None or not tokens:
            continue
        hits = [
            item["item"]
            for item, raw in lines
            if abs(item["charged"] - cost) < 0.005
            and tokens & set(_NAME_TOKEN_RE.findall(raw.lower()))
        ]
        if len(hits) == 1:
            med["source_line"] = hits[0]


_LONGEST_TOTAL_LINE = 300  # the pattern below goes back and forth over a line


def extract_total_amount(text: str) -> float:
    """Returns the document's stated grand total, or 0.0 when none is present.

    Prefers the most specific label available so that a "Total Amount" row is not shadowed
    by an earlier "Total Tax" row.
    """
    best = 0.0
    pattern = re.compile(
        rf"^\s*(?P<label>[^:\d]*\b(?:total|net|amount\s+payable|balance\s+due)\b[^:\d]*)"
        rf"[\s:]\s*{_CURRENCY}?\s*(?P<amount>\d[\d,]*(?:\.\d{{1,2}})?)\s*(?:/[-=]|-/)?\s*$",
        re.IGNORECASE,
    )
    for source_line in (text or "").splitlines():
        line = line_in_english(source_line).text if has_devanagari(source_line) else _squeeze(source_line)
        match = pattern.match(line) if len(line) <= _LONGEST_TOTAL_LINE else None
        if not match or _is_too_long(match.group("amount")) or _is_not_a_price("", match.group("amount")):
            continue
        label = match.group("label").lower()
        if any(skip in label for skip in ("tax", "gst", "discount", "advance")):
            continue
        try:
            value = normalise_amount(match.group("amount"))
        except ValueError:
            continue
        best = max(best, value)
    return best
