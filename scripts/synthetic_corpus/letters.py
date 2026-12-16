"""Insurer rejection / part-payment letters in English, Hindi and Marathi, with the true facts as ground truth.

Covers every denial reason the app reasons about, three layouts, full and part denials, letters with and without a
claim number or clause, competing amounts, and OCR-style noise. The truth dict is what the person would confirm.
"""

import random
from datetime import date, timedelta
from typing import Any, Dict, List

from . import people
from .text import digits, fmt_date, ocr_noise, rupees

REASONS = [
    "PED_NON_DISCLOSURE", "ROOM_RENT_CAPPING", "INVESTIGATION_ONLY", "DELAYED_INTIMATION", "EXCLUSION_DENTAL",
    "EXCLUSION_COSMETIC", "WAITING_PERIOD", "NOT_MEDICALLY_NECESSARY", "NON_PAYABLE_ITEMS", "FRAUD_ALLEGED",
]
CATEGORY = {
    "PED_NON_DISCLOSURE": "PED_NON_DISCLOSURE", "ROOM_RENT_CAPPING": "ROOM_RENT_CAPPING", "INVESTIGATION_ONLY": "INVESTIGATION_ONLY",
    "DELAYED_INTIMATION": "DELAYED_INTIMATION", "EXCLUSION_DENTAL": "EXCLUSION_CLAUSE", "EXCLUSION_COSMETIC": "EXCLUSION_CLAUSE",
    "WAITING_PERIOD": "EXCLUSION_CLAUSE", "NOT_MEDICALLY_NECESSARY": "NOT_MEDICALLY_NECESSARY", "NON_PAYABLE_ITEMS": "EXCLUSION_CLAUSE",
    "FRAUD_ALLEGED": "PED_NON_DISCLOSURE",
}
PART_PAY_REASONS = {"ROOM_RENT_CAPPING", "NON_PAYABLE_ITEMS"}
CONDITIONS = {"en": ["diabetes", "hypertension", "thyroid disease", "asthma", "a heart condition"],
              "hi": ["मधुमेह", "उच्च रक्तचाप", "थायरॉइड रोग", "दमा", "हृदय रोग"],
              "mr": ["मधुमेह", "उच्च रक्तदाब", "थायरॉइड विकार", "दमा", "हृदयविकार"]}

# reason -> language -> sentence (format fields: cond, year, days, limit, ward, n, months)
SENT: Dict[str, Dict[str, str]] = {
    "PED_NON_DISCLOSURE": {
        "en": "Your hospital records show {cond} since {year}, which you did not declare in the proposal form.",
        "hi": "अस्पताल के रिकॉर्ड के अनुसार आपको {year} से {cond} है, जिसकी जानकारी प्रस्ताव पत्र में नहीं दी गई थी।",
        "mr": "रुग्णालयाच्या नोंदीनुसार तुम्हाला {year} पासून {cond} आहे, ज्याची माहिती प्रस्ताव अर्जात दिली नव्हती."},
    "ROOM_RENT_CAPPING": {
        "en": "The room you took ({ward}) is above the eligible limit of {limit}% of the sum insured per day, so related charges are reduced in proportion.",
        "hi": "आपने जो कमरा लिया ({ward}) वह बीमित राशि के प्रतिदिन {limit}% की पात्र सीमा से अधिक है, इसलिए संबंधित शुल्क अनुपात में घटाए गए हैं।",
        "mr": "तुम्ही घेतलेली खोली ({ward}) विमा रकमेच्या प्रतिदिन {limit}% या पात्र मर्यादेपेक्षा जास्त आहे, म्हणून संबंधित शुल्कात प्रमाणशीर कपात केली आहे."},
    "INVESTIGATION_ONLY": {
        "en": "The hospital record says the admission was for diagnostic tests only and no treatment needing admission was given.",
        "hi": "अस्पताल के रिकॉर्ड के अनुसार भर्ती केवल जाँच के लिए थी और भर्ती की आवश्यकता वाला कोई उपचार नहीं हुआ।",
        "mr": "रुग्णालयाच्या नोंदीनुसार दाखल होणे फक्त तपासण्यांसाठी होते आणि दाखल होण्याची गरज असलेला उपचार झाला नाही."},
    "DELAYED_INTIMATION": {
        "en": "The claim was first reported to us {days} days after discharge, while the policy requires notice within 7 days.",
        "hi": "दावा छुट्टी के {days} दिन बाद हमें पहली बार बताया गया, जबकि पॉलिसी में 7 दिन के भीतर सूचना आवश्यक है।",
        "mr": "दावा रुग्णालयातून सुट्टी मिळाल्यानंतर {days} दिवसांनी आम्हाला प्रथम कळवला गेला, तर पॉलिसीनुसार ७ दिवसांत कळवणे आवश्यक आहे."},
    "EXCLUSION_DENTAL": {
        "en": "Dental treatment is excluded under the policy unless it follows an accident.",
        "hi": "पॉलिसी में दंत उपचार अपवर्जित है, जब तक वह दुर्घटना के बाद न हो।",
        "mr": "पॉलिसीमध्ये दंत उपचार वगळलेले आहेत, अपघातानंतर असल्याशिवाय."},
    "EXCLUSION_COSMETIC": {
        "en": "The procedure is cosmetic in nature and cosmetic treatment is excluded under the policy.",
        "hi": "यह प्रक्रिया सौंदर्य संबंधी है और पॉलिसी में सौंदर्य उपचार अपवर्जित है।",
        "mr": "ही प्रक्रिया सौंदर्यविषयक आहे आणि पॉलिसीमध्ये सौंदर्य उपचार वगळलेले आहेत."},
    "WAITING_PERIOD": {
        "en": "A waiting period of {months} months applies to this treatment, and your policy started less than {months} months before admission.",
        "hi": "इस उपचार पर {months} महीने की प्रतीक्षा अवधि लागू है, और भर्ती से पहले आपकी पॉलिसी को {months} महीने पूरे नहीं हुए थे।",
        "mr": "या उपचारावर {months} महिन्यांचा प्रतीक्षा कालावधी लागू आहे आणि दाखल होण्यापूर्वी तुमच्या पॉलिसीला {months} महिने झाले नव्हते."},
    "NOT_MEDICALLY_NECESSARY": {
        "en": "Our medical team finds that the treatment was not medically necessary and could have been given without admission.",
        "hi": "हमारी चिकित्सा टीम के अनुसार उपचार चिकित्सकीय रूप से आवश्यक नहीं था और भर्ती के बिना भी दिया जा सकता था।",
        "mr": "आमच्या वैद्यकीय पथकाच्या मते उपचार वैद्यकीयदृष्ट्या आवश्यक नव्हता आणि दाखल न होताही देता आला असता."},
    "NON_PAYABLE_ITEMS": {
        "en": "{n} items on the bill are non-payable consumables and administrative charges and have been deducted.",
        "hi": "बिल की {n} मदें गैर-देय उपभोग्य सामग्री और प्रशासनिक शुल्क हैं और काटी गई हैं।",
        "mr": "बिलातील {n} बाबी न देय उपभोग्य साहित्य व प्रशासकीय शुल्क असून त्या वजा केल्या आहेत."},
    "FRAUD_ALLEGED": {
        "en": "On review we found material misrepresentation in the documents submitted, and we treat this as a fraudulent claim.",
        "hi": "समीक्षा में प्रस्तुत दस्तावेज़ों में तथ्यों की गंभीर गलत जानकारी मिली, इसलिए हम इसे धोखाधड़ी का दावा मानते हैं।",
        "mr": "तपासणीत सादर केलेल्या कागदपत्रांत तथ्यांची गंभीर चुकीची माहिती आढळली, म्हणून आम्ही हा फसवणुकीचा दावा मानतो."},
}
CLAUSE_WORD = {"en": ["Clause", "Condition", "Exclusion", "Section"], "hi": ["खंड", "धारा"], "mr": ["खंड", "कलम"]}
LBL = {
    "en": dict(date="Date", policy="Policy Number", claim="Claim Number", claimed="Amount claimed", paid="Amount paid", denied="Amount deducted", hdr="Claim Decision Notice", dear="Dear Policyholder,", reg="Regards,\nClaims Department", unable="We are unable to pay this claim in full.", grievance="You may write to our Grievance Officer if you wish to dispute this decision."),
    "hi": dict(date="दिनांक", policy="पॉलिसी क्रमांक", claim="दावा संख्या", claimed="दावा की गई राशि", paid="स्वीकृत राशि", denied="कटौती", hdr="दावा निर्णय सूचना", dear="प्रिय पॉलिसीधारक,", reg="भवदीय,\nदावा विभाग", unable="हम इस दावे का पूरा भुगतान नहीं कर सकते।", grievance="यदि आप असहमत हैं तो शिकायत निवारण अधिकारी को लिख सकते हैं।"),
    "mr": dict(date="दिनांक", policy="पॉलिसी क्रमांक", claim="दावा क्रमांक", claimed="दावा रक्कम", paid="मंजूर रक्कम", denied="कपात", hdr="दावा निर्णय सूचना", dear="प्रिय पॉलिसीधारक,", reg="आपला,\nदावा विभाग", unable="आम्ही हा दावा पूर्ण भरू शकत नाही.", grievance="तुम्ही असहमत असाल तर तक्रार निवारण अधिकाऱ्याला लिहू शकता."),
}


def make_letter(rng: random.Random, language: str, person: Dict[str, Any], insurer: Dict[str, str], reason: str = "", variant: Dict[str, Any] = None) -> Dict[str, Any]:
    """Returns {text, truth, meta}. `variant` may pin: layout, noise, claim_number, clause, unclear_amount, part_pay."""
    v = variant or {}
    reason = reason or rng.choice(REASONS)
    L = LBL[language]
    layout = v.get("layout") or rng.choice(["formal", "table", "re"])
    noise = v["noise"] if "noise" in v else rng.choice([0, 0, 0, 0.04, 0.12])
    issued = date(2026, 1, 1) + timedelta(days=rng.randint(0, 340))
    claimed = rng.choice([35, 48, 62, 70, 85, 95, 120, 145, 186, 240, 310]) * 1000 + rng.choice([0, 0, 0, 500])
    part = v.get("part_pay", reason in PART_PAY_REASONS and rng.random() < 0.85) or (reason == "NOT_MEDICALLY_NECESSARY" and rng.random() < 0.2)
    denied = int(claimed * rng.uniform(0.15, 0.6) // 100 * 100) if part else (claimed if rng.random() < 0.7 else None)
    paid = (claimed - denied) if (part and denied) else 0
    if reason == "FRAUD_ALLEGED":
        part, denied, paid = False, None, 0
    policy_no = f"{insurer['code']}-{rng.choice(['HLT','IND','FAM','MED'])}-{rng.randint(2022, 2026)}-{rng.randint(100000, 999999)}"
    has_claim_no = v["claim_number"] if "claim_number" in v else rng.random() > 0.15
    claim_no = f"{insurer['code']}/CL/{str(issued.year)[2:]}/{rng.randint(10000, 9999999):07d}" if has_claim_no else None
    has_clause = v["clause"] if "clause" in v else rng.random() > 0.35
    clause = f"{rng.choice(CLAUSE_WORD[language])} {rng.randint(1, 9)}.{rng.randint(1, 12)}" if has_clause else None
    name = insurer[language]
    sentence = SENT[reason][language].format(
        cond=rng.choice(CONDITIONS[language]), year=digits(str(rng.randint(2012, 2022)), language, rng), days=digits(str(rng.randint(15, 90)), language, rng),
        limit=digits(rng.choice(["1", "2"]), language, rng), ward=rng.choice(["Suite", "Deluxe", "Private AC"]), n=digits(str(rng.randint(3, 14)), language, rng),
        months=digits(str(rng.choice([24, 36, 48])), language, rng))
    if clause:
        sentence += {"en": f" This is governed by {clause} of the policy.", "hi": f" यह पॉलिसी के {clause} के अंतर्गत आता है।", "mr": f" हे पॉलिसीच्या {clause} अंतर्गत येते."}[language]
    competing = bool(v.get("unclear_amount", rng.random() < 0.04))
    extra = ""
    if competing:
        other = claimed - rng.choice([2000, 5000])
        extra = {"en": f"\nNote: your form says {rupees(claimed, language, rng)} but the hospital bill shows {rupees(other, language, rng)}. Please confirm the correct amount.",
                 "hi": f"\nनोट: आपके फ़ॉर्म में {rupees(claimed, language, rng)} है पर अस्पताल बिल में {rupees(other, language, rng)} है। कृपया सही राशि बताएँ।",
                 "mr": f"\nटीप: तुमच्या अर्जात {rupees(claimed, language, rng)} आहे पण रुग्णालयाच्या बिलात {rupees(other, language, rng)} आहे. कृपया योग्य रक्कम कळवा."}[language]
    rows = [(L["date"], fmt_date(issued, language, rng)), (L["policy"], digits(policy_no, language, rng, 0.15))]
    if claim_no:
        rows.append((L["claim"], digits(claim_no, language, rng, 0.15)))
    amount_rows = [(L["claimed"], rupees(claimed, language, rng))]
    if not competing:
        amount_rows.append((L["paid"], rupees(paid, language, rng)))
    if denied and part:
        amount_rows.append((L["denied"], rupees(denied, language, rng)))
    if layout == "table":
        body = f"{name}\n{L['hdr']}\n" + "-" * 30 + "\n" + "\n".join(f"{k:<18}: {val}" for k, val in rows + amount_rows) + "\n" + "-" * 30 + f"\n{sentence}\n{L['grievance']}"
    elif layout == "re":
        body = f"Re: {L['hdr']}\n\n{name}\n\n{L['dear']}\n\n" + f"{sentence} " + ("\n" + "\n".join(f"{k}: {val}" for k, val in amount_rows if not competing)) + f"\n{L['policy']}: {rows[1][1]}\n{L['date']}: {rows[0][1]}" + (f"\n{L['claim']}: {rows[2][1]}" if claim_no else "") + f"\n\n{L['reg']}"
    else:
        body = f"{name}\n{L['hdr']}\n" + "\n".join(f"{k}: {val}" for k, val in rows) + f"\n\n{L['dear']}\n\n{sentence}\n" + "\n".join(f"{k}: {val}" for k, val in amount_rows) + f"\n\n{L['unable']} {L['grievance']}\n{L['reg']}"
    body += extra
    text = ocr_noise(body, rng, noise)
    truth = {
        "insurer_name": name, "policy_number": policy_no, "claim_number": claim_no, "letter_date": issued.isoformat(),
        "claimed_amount": None if competing else claimed, "claimed_candidates": [claimed, other] if competing else [],
        "paid_amount": None if competing else paid, "denied_amount": denied if (denied and part) else None,
        "reason_sentence": sentence.split(" This is governed")[0].split(" यह पॉलिसी")[0].split(" हे पॉलिसी")[0], "clause_cited": clause,
        "denial_reason": reason, "denial_category": CATEGORY[reason], "part_payment": bool(part and denied), "fraud_alleged": reason == "FRAUD_ALLEGED",
    }
    return {"text": text, "truth": truth, "meta": {"layout": layout, "ocr_noise": noise, "language": language}}
