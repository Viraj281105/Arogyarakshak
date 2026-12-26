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
from typing import Any, Dict, List, Optional

from kadi.bill_words import EnglishReading, has_devanagari, read_in_english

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
# "Dolo 650 paid" keep being rejected rather than read as a charge of 40 / 650.
_TRAILER = (
    r"(?:\s*(?:\((?:paid|unpaid|due|pending|cash|card|upi|only)\)|/-|-/|only\b|paid\b))+"
)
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
# The same without a rate column, used only under a "Qty ... Amount" heading.
_QTY_ROW_RE = re.compile(
    rf"^\s*{_SERIAL}(?P<name>\S.*?)\s+(?P<qty>\d{{1,3}})\s+{_CURRENCY}?\s*(?P<amount>{_NUMBER})\s*$",
    re.IGNORECASE,
)
_QTY_HEADING_RE = re.compile(r"\b(?:qty|quantity)\b.*\bamount\b", re.IGNORECASE)
_RATE_HEADING_RE = re.compile(r"\b(?:rate|price|mrp)\b", re.IGNORECASE)
# OCR often misses a lone digit in the quantity column (and misreads its heading), leaving
# "<serial?>  <description>  <rate>  <amount>". Columns are two or more spaces apart.
_RATE_AMOUNT_HEADING_RE = re.compile(r"\b(?:rate|price|mrp)\b.*\bamount\b", re.IGNORECASE)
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


def is_summary_line(name: str) -> bool:
    """True when the description is a total/tax/metadata row rather than a charge."""
    lowered = name.lower().strip().rstrip(":-–—").strip()
    if lowered in SUMMARY_TERMS:
        return True
    return lowered.startswith(_SUMMARY_PREFIXES)


# "Lab Total", "Total Pharmacy Charges", "Carried forward". Every other word must name a part of a bill, so a test or an
# operation with "total" in its name ("Bilirubin Total", "Total Knee Replacement") is not one.
_SECTION_TOTAL_RE = re.compile(r"\b(?:sub ?)?total\b|\b(?:carried|brought) (?:forward|over)\b")
_SECTION_WORDS = {
    "room", "rooms", "ward", "bed", "icu", "nursing", "doctor", "doctors", "consultation", "consultations", "visit", "visits", "pharmacy", "medicine",
    "medicines", "drug", "drugs", "lab", "laboratory", "pathology", "radiology", "imaging", "investigation", "investigations", "diagnostic",
    "diagnostics", "test", "tests", "surgery", "surgical", "operation", "theatre", "ot", "procedure", "procedures", "consumable", "consumables",
    "disposables", "supplies", "implants", "equipment", "miscellaneous", "misc", "other", "others", "page", "section",
}
_FILLER_WORDS = {"charge", "charges", "amount", "amt", "bill", "cost", "fee", "fees", "of", "for", "the", "and", "from", "to", "previous", "next", "rs", "inr"}


def names_a_section_total(name: str) -> bool:
    """True when the description is the total of one part of a bill ("Lab Total"), going by its words alone."""
    reading = read_in_english(name[:200])
    if not reading.complete:
        return False
    words = " ".join(re.findall(r"[a-z0-9]+", reading.text.lower()))
    match = _SECTION_TOTAL_RE.search(words)
    if not match:
        return False
    rest = set(_SECTION_TOTAL_RE.sub(" ", words).split())
    if not rest <= _SECTION_WORDS | _FILLER_WORDS:
        return False
    return bool(rest & _SECTION_WORDS) or "total" not in match.group()


def _adds_up_lines_above(item: Dict[str, Any], above: List[Dict[str, Any]]) -> bool:
    """True when the amount is the sum of the lines right above it. Another section's total ends the run."""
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
    cleaned = read_in_english(name).text.strip()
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


def _is_devanagari_charge(reading: EnglishReading, marked: bool) -> bool:
    """Whether a description without any Latin letters is a charge. Its words must say so, or it must be written as a price."""
    if reading.is_adjustment or (reading.names_a_person and not reading.complete):
        return False
    if reading.names_a_charge:
        return marked or reading.known >= reading.unknown or reading.text.startswith(_MEDICINE_FORMS)
    return marked and not (reading.is_label or reading.names_a_person or reading.complete)


def _charge(name: str, raw_amount: str, marked: bool = False) -> Optional[Dict[str, Any]]:
    """``{"item", "charged"}`` when the description and amount can be a charge. ``marked``: the amount is written as a price."""
    if not name:
        return None
    reading = read_in_english(name)
    if is_noise_name(name) if reading.has_latin else not _is_devanagari_charge(reading, marked):
        return None
    if is_summary_line(reading.text) or is_identity_line(reading.text) or _HEADER_FIELD_RE.search(reading.text):
        return None
    if len(raw_amount.replace(",", "").split(".")[0]) >= _MAX_AMOUNT_DIGITS:
        return None
    try:
        charged = normalise_amount(raw_amount)
    except ValueError:
        return None
    return {"item": " ".join(name.split()), "charged": charged}


def _table_row(line: str, headed: bool = False) -> Optional[Dict[str, Any]]:
    """``headed``: a column heading is open. Without one, the quantity must sit behind a column gap."""
    match = _TABLE_ROW_RE.match(line)
    if not match or not (headed or match.start("qty") - match.end("name") >= 2):
        return None
    qty = int(match.group("qty"))
    rate, amount = normalise_amount(match.group("rate")), normalise_amount(match.group("amount"))
    if qty < 1 or abs(qty * rate - amount) > 1:
        return None
    item = _charge(match.group("name").strip(), match.group("amount"), marked=True)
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
    item = _charge(match.group("name").strip(), match.group("amount"), marked=True)
    if item:
        item["item"] += f" (Qty {qty})"
    return item


def _squeeze(line: str) -> str:
    """Long runs of spaces become two (still a column break), so patterns cannot backtrack over them. A Hindi or Marathi
    currency word behind the amount becomes a sign in front of it."""
    line = re.sub(r"\s{3,}", "  ", line)
    return _CURRENCY_AFTER_RE.sub(r"₹\g<amount>", line) if has_devanagari(line) else line


def _is_address(name: str, raw_amount: str) -> bool:
    reading = read_in_english(name)
    return bool(_PIN_RE.match(str(int(raw_amount)) if raw_amount.isdigit() else raw_amount)) and (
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


def has_unread_amounts(text: str) -> bool:
    """True when a Hindi or Marathi line ends in an amount but its words could not be understood, so a charge may be missing."""
    for source_line in (text or "").splitlines():
        if not has_devanagari(source_line):
            continue
        line = _squeeze(source_line)
        match = _LINE_ITEM_RE.match(line)
        if not match or parse_line_item(line):
            continue
        reading = read_in_english(match.group("name"))
        if reading.has_latin or reading.complete or reading.names_a_person or _is_address(match.group("name"), match.group("amount")):
            continue
        if len(match.group("amount").replace(",", "").split(".")[0]) < _MAX_AMOUNT_DIGITS:
            return True
    return False


def parse_line_item(line: str) -> Optional[Dict[str, Any]]:
    """Parses one line into ``{"item", "charged"}``, or None if it is not a charge."""
    line = _squeeze(line)
    if _DIAGNOSIS_LINE_RE.match(read_in_english(line).text):
        return None
    if _ends_in_a_pin_code(line):
        return None
    row = _table_row(line)
    if row:
        return row
    match = _LINE_ITEM_RE.match(line)
    if not match:
        match = _LINE_ITEM_TRAILING_RE.match(line)
        if match and not (match.group("cur") or match.group("sep").strip()):
            match = None  # trailing text needs an explicit price marker (colon, dash, currency)
    if not match:
        return None

    name = match.group("name").strip().rstrip(":").strip().rstrip("-–—").strip()
    raw_amount = match.group("amount")
    if not match.group("cur") and _is_address(name, raw_amount):
        return None
    return _charge(name, raw_amount, marked=bool(match.group("cur")) or "," in raw_amount or "." in raw_amount)


def _iter_items(text: str):
    """Yields ``(item, source line)``, remembering which columns the last heading opened."""
    quantity_column = rate_column = False
    for source_line in (text or "").splitlines():
        line = _squeeze(source_line)
        heading = read_in_english(line).text
        has_rate = bool(_RATE_AMOUNT_HEADING_RE.search(heading))
        # A heading names columns and carries no figures.
        if (has_rate or _QTY_HEADING_RE.search(heading)) and not any(c.isdigit() for c in line):
            quantity_column, rate_column = not _RATE_HEADING_RE.search(heading), has_rate
            continue
        item = parse_line_item(line)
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
            item = _table_row(line, headed=True) or _rate_row(line) or item
        yield item, source_line


def parse_line_items(text: str, max_items: int = MAX_LINE_ITEMS) -> List[Dict[str, Any]]:
    """Extracts every billable line item from a block of document text, up to
    `max_items` (SEC-09) — a pathological document cannot make this grow without bound.

    A section's total ("Lab Total") is left out when it equals the lines above it. Otherwise it is kept: the lines it sums
    up may not be on the bill, or may not have been read."""
    items: List[Dict[str, Any]] = []
    for count, (item, _) in enumerate(_iter_items(text)):
        if count >= max_items:
            break
        if names_a_section_total(item["item"]) and _adds_up_lines_above(item, items):
            continue
        items.append(item)
    return items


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


def extract_total_amount(text: str) -> float:
    """Returns the document's stated grand total, or 0.0 when none is present.

    Prefers the most specific label available so that a "Total Amount" row is not shadowed
    by an earlier "Total Tax" row.
    """
    best = 0.0
    pattern = re.compile(
        rf"^\s*(?P<label>[^:\d]*\b(?:total|net|amount\s+payable|balance\s+due)\b[^:\d]*)"
        rf"[\s:]\s*{_CURRENCY}?\s*(?P<amount>\d[\d,]*(?:\.\d{{1,2}})?)\s*$",
        re.IGNORECASE,
    )
    for source_line in (text or "").splitlines():
        line = line_in_english(source_line).text if has_devanagari(source_line) else source_line
        match = pattern.match(line)
        if not match:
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
