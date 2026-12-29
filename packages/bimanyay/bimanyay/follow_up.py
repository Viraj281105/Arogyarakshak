"""
BimaNyay follow-up letter: the reply to the insurer's answer to a first appeal (week plan task 5.5).

It is written from two sets of facts, the ones the first appeal rested on and the ones in the insurer's newest
letter, and does two things the first letter did not need to:

1. It says what changed, from the facts only (a different reason, a different amount, fraud now alleged, a policy
   term now named). Nothing is inferred about why the insurer changed its position.
2. It repeats no claim the new facts do not support. The grounds are worked out again from the newest facts with the
   same rules as the first audit. A provision the first appeal relied on that the rules no longer find is listed as
   one the person is "no longer relying on", never carried forward.

Like every draft here it alleges no missed deadline and asks for no interest. Hindi and Marathi wording is machine
written and has not been reviewed by a native speaker.
"""

from datetime import date
from typing import Annotated, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field, StringConstraints, field_validator, model_validator

from bimanyay import catalogue
from bimanyay.clause_auditor import Finding, audit_claim_denial
from bimanyay.letter_facts import names_policy_terms
from bimanyay.models import ClaimDenialInput, DenialOutcome
from bimanyay.tracker import india_today

ReplyKind = Literal["REJECTED_AGAIN", "NEW_REASON", "PART_PAID", "NO_REPLY", "ASKED_FOR_PAPERS"]
PaperName = Annotated[str, StringConstraints(max_length=300)]


class FollowUpInput(BaseModel):
    earlier: ClaimDenialInput = Field(..., description="The facts the first appeal was based on.")
    now: ClaimDenialInput = Field(
        ..., description="The facts in the insurer's newest letter. Same shape; with no reply, the same as `earlier`."
    )
    reply_kind: ReplyKind = Field(..., description="What the insurer did since the first appeal.")
    first_appeal_date: Optional[str] = Field(None, description="Date the first appeal was sent (YYYY-MM-DD). Optional.")
    reply_date: Optional[str] = Field(None, description="Date of the insurer's reply (YYYY-MM-DD). Optional.")
    papers_enclosed: List[PaperName] = Field(
        default_factory=list, max_length=30, description="ASKED_FOR_PAPERS: the papers sent with this letter, only those the person says they have."
    )
    papers_to_follow: List[PaperName] = Field(default_factory=list, max_length=30, description="ASKED_FOR_PAPERS: asked for, and not there yet.")

    @field_validator("first_appeal_date", "reply_date", mode="before")
    @classmethod
    def _blank_is_not_given(cls, value):
        return None if isinstance(value, str) and not value.strip() else value

    @field_validator("first_appeal_date", "reply_date")
    @classmethod
    def _real_past_date(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            raise ValueError("Use a real calendar date in the form YYYY-MM-DD.") from None
        if parsed.isoformat() != value:
            raise ValueError("Use a real calendar date in the form YYYY-MM-DD.")
        if parsed > india_today():
            raise ValueError("A date in the past, please: this letter records what already happened.")
        return value

    @model_validator(mode="after")
    def _same_claim(self) -> "FollowUpInput":
        a, b = self.earlier, self.now
        if (a.policy_number.strip(), a.insurer_name.strip().lower()) != (b.policy_number.strip(), b.insurer_name.strip().lower()):
            raise ValueError("The earlier and the newest facts must be for the same policy and insurer.")
        return self


class FollowUpResult(BaseModel):
    outcome: DenialOutcome
    changes: List[str] = Field(default_factory=list, description="What differs from the first appeal, from the facts only.")
    grounds_now: str = Field(..., description="The grounds the newest facts support, or why none can be stated.")
    no_longer_relied_on: List[str] = Field(
        default_factory=list, description="Provisions the first appeal rested on that the newest facts no longer support."
    )
    information_needed: List[str] = Field(default_factory=list)
    questions_for_insurer: List[str] = Field(default_factory=list)
    letter: str


_T = {
    "en": {
        "on": " on {date}",
        "kind_REJECTED_AGAIN": "You replied{when} and kept your decision.",
        "kind_NEW_REASON": "You replied{when} and gave a different reason.",
        "kind_PART_PAID": "You replied{when} and paid part of the claim.",
        "kind_NO_REPLY": "I have not received a reply to that letter.",
        "kind_ASKED_FOR_PAPERS": "You replied{when} and asked for more papers.",
        "enclosed": "PAPERS ENCLOSED:",
        "to_follow": "PAPERS I AM STILL TRYING TO GET:",
        "from_hospital": "If the hospital holds any of these, please collect them from the hospital.",
        "decide": "Please decide the claim in writing on these papers. If you still need another one, please name it and say why.",
        "to": "TO:\nThe Grievance Redressal Officer (GRO)",
        "subject": "SUBJECT: Reply to your response about the claim under Policy No. {policy}",
        "subject_no_reply": "SUBJECT: Reminder: no reply yet about the claim under Policy No. {policy}",
        "claim_ref": "Claim No: {claim}",
        "claim_placeholder": "[CLAIM NUMBER]",
        "earlier_ref": "My earlier letter: {date}",
        "letter_date": "Date of your latest letter: {date}",
        "hello": "Dear Sir / Madam,",
        "intro": "I wrote to you about the decision on my health insurance claim for the treatment of {diagnosis}. {kind}",
        "changed": "WHAT HAS CHANGED SINCE MY EARLIER LETTER:",
        "unchanged": "Nothing in the facts I gave has changed.",
        "reason_changed": "The reason given is now: \"{now}\". Before it was: \"{before}\".",
        "reason_same": "The reason given is: \"{now}\".",
        "amount_changed": "The amount still refused or deducted is INR {now} (it was INR {before}).",
        "fraud_now": "Your letter now alleges fraud.",
        "fraud_gone": "Your letter no longer alleges fraud.",
        "clause_now": "Your letter now points to specific policy terms.",
        "clause_gone": "Your letter no longer points to specific policy terms.",
        "details_now": "I am giving details about the claim that were not in my earlier letter, or that I have corrected.",
        "grounds": "GROUNDS FOR REVIEW:",
        "rules": "PROVISIONS RELIED ON:",
        "retired": "I raised the following in my earlier letter. I am not relying on it now, because the facts I now have do not support it:",
        "earlier_reason": "The following from my earlier letter answers your earlier reason. It still stands if you return to that reason:",
        "no_grounds": "I would like to understand the basis of your decision before taking it further.",
        "ask": "PLEASE PROVIDE:",
        "request": "I request you to reassess the claim and pay the admissible part of INR {denied}.",
        "closing": "Please reply in writing. If I am not satisfied with the reply, I may take this to the IRDAI Bima Bharosa portal and the Insurance Ombudsman.",
        "sign": "Yours faithfully,\n[POLICYHOLDER NAME]\nPolicy No: {policy}",
    },
    "hi": {
        "on": " {date} को",
        "kind_REJECTED_AGAIN": "आपने{when} उत्तर दिया और अपना निर्णय बनाए रखा।",
        "kind_NEW_REASON": "आपने{when} उत्तर दिया और एक अलग कारण बताया।",
        "kind_PART_PAID": "आपने{when} उत्तर दिया और दावे का कुछ भाग चुकाया।",
        "kind_NO_REPLY": "मुझे उस पत्र का कोई उत्तर नहीं मिला है।",
        "kind_ASKED_FOR_PAPERS": "आपने{when} उत्तर दिया और कुछ और कागज़ माँगे।",
        "enclosed": "संलग्न कागज़:",
        "to_follow": "जो कागज़ मैं अभी जुटा रहा/रही हूँ:",
        "from_hospital": "यदि इनमें से कोई अस्पताल के पास है, तो कृपया उसे अस्पताल से लें।",
        "decide": "कृपया इन कागज़ों के आधार पर दावे का लिखित निर्णय दें। यदि कोई और कागज़ चाहिए, तो कृपया उसका नाम और कारण बताएँ।",
        "to": "प्रति:\nशिकायत निवारण अधिकारी (GRO)",
        "subject": "विषय: पॉलिसी संख्या {policy} के अंतर्गत दावे पर आपके उत्तर का जवाब",
        "subject_no_reply": "विषय: स्मरण: पॉलिसी संख्या {policy} के अंतर्गत दावे पर अब तक उत्तर नहीं मिला",
        "claim_ref": "दावा संख्या: {claim}",
        "claim_placeholder": "[दावा संख्या]",
        "earlier_ref": "मेरा पिछला पत्र: {date}",
        "letter_date": "आपके नवीनतम पत्र की तारीख़: {date}",
        "hello": "महोदय / महोदया,",
        "intro": "मैंने {diagnosis} के उपचार के अपने स्वास्थ्य बीमा दावे के निर्णय के बारे में आपको लिखा था। {kind}",
        "changed": "मेरे पिछले पत्र के बाद क्या बदला है:",
        "unchanged": "मेरे दिए तथ्यों में कुछ नहीं बदला है।",
        "reason_changed": "अब दिया गया कारण है: \"{now}\"। पहले यह था: \"{before}\"।",
        "reason_same": "दिया गया कारण है: \"{now}\"।",
        "amount_changed": "अब भी अस्वीकृत या काटी गई राशि ₹{now} है (पहले ₹{before} थी)।",
        "fraud_now": "आपका पत्र अब धोखाधड़ी का आरोप लगाता है।",
        "fraud_gone": "आपका पत्र अब धोखाधड़ी का आरोप नहीं लगाता।",
        "clause_now": "आपका पत्र अब पॉलिसी की विशिष्ट शर्तों का उल्लेख करता है।",
        "clause_gone": "आपका पत्र अब पॉलिसी की विशिष्ट शर्तों का उल्लेख नहीं करता।",
        "details_now": "मैं दावे के बारे में ऐसी जानकारी दे रहा/रही हूँ जो मेरे पिछले पत्र में नहीं थी, या जिसे मैंने ठीक किया है।",
        "grounds": "समीक्षा के आधार:",
        "rules": "जिन प्रावधानों पर निर्भरता है:",
        "retired": "मैंने अपने पिछले पत्र में निम्न बात उठाई थी। अब मैं उस पर निर्भर नहीं हूँ, क्योंकि मेरे पास अब जो तथ्य हैं वे उसका समर्थन नहीं करते:",
        "earlier_reason": "मेरे पिछले पत्र की यह बात आपके पहले कारण का उत्तर है। यदि आप फिर उसी कारण पर आते हैं, तो यह बात बनी रहेगी:",
        "no_grounds": "आगे बढ़ने से पहले मैं आपके निर्णय का आधार समझना चाहता/चाहती हूँ।",
        "ask": "कृपया उपलब्ध कराएँ:",
        "request": "कृपया दावे का पुनर्मूल्यांकन कर ₹{denied} का देय भाग चुकाएँ।",
        "closing": "कृपया लिखित उत्तर दें। उत्तर से संतुष्ट न होने पर मैं यह मामला IRDAI बीमा भरोसा पोर्टल और बीमा लोकपाल के पास ले जा सकता/सकती हूँ।",
        "sign": "भवदीय,\n[पॉलिसीधारक का नाम]\nपॉलिसी संख्या: {policy}",
    },
    "mr": {
        "on": " {date} रोजी",
        "kind_REJECTED_AGAIN": "तुम्ही{when} उत्तर दिले आणि तुमचा निर्णय कायम ठेवला.",
        "kind_NEW_REASON": "तुम्ही{when} उत्तर दिले आणि वेगळे कारण दिले.",
        "kind_PART_PAID": "तुम्ही{when} उत्तर दिले आणि दाव्याचा काही भाग दिला.",
        "kind_NO_REPLY": "मला त्या पत्राचे कोणतेही उत्तर मिळालेले नाही.",
        "kind_ASKED_FOR_PAPERS": "तुम्ही{when} उत्तर दिले आणि आणखी कागदपत्रे मागितली.",
        "enclosed": "सोबत जोडलेली कागदपत्रे:",
        "to_follow": "मी अजून मिळवत असलेली कागदपत्रे:",
        "from_hospital": "यापैकी काही रुग्णालयाकडे असल्यास कृपया ती रुग्णालयाकडून घ्यावीत.",
        "decide": "कृपया या कागदपत्रांच्या आधारे दाव्याचा लेखी निर्णय द्यावा. आणखी कोणते कागदपत्र हवे असल्यास कृपया त्याचे नाव आणि कारण सांगावे.",
        "to": "प्रति:\nतक्रार निवारण अधिकारी (GRO)",
        "subject": "विषय: पॉलिसी क्र. {policy} अंतर्गत दाव्यावरील तुमच्या उत्तराला प्रतिसाद",
        "subject_no_reply": "विषय: स्मरणपत्र: पॉलिसी क्र. {policy} अंतर्गत दाव्यावर अजून उत्तर मिळालेले नाही",
        "claim_ref": "दावा क्रमांक: {claim}",
        "claim_placeholder": "[दावा क्रमांक]",
        "earlier_ref": "माझे आधीचे पत्र: {date}",
        "letter_date": "तुमच्या ताज्या पत्राची तारीख: {date}",
        "hello": "महोदय / महोदया,",
        "intro": "मी {diagnosis} च्या उपचारासाठीच्या माझ्या आरोग्य विमा दाव्यावरील निर्णयाबद्दल तुम्हाला लिहिले होते. {kind}",
        "changed": "माझ्या आधीच्या पत्रानंतर काय बदलले आहे:",
        "unchanged": "मी दिलेल्या तथ्यांत काहीही बदललेले नाही.",
        "reason_changed": "आता दिलेले कारण आहे: \"{now}\". आधी ते होते: \"{before}\".",
        "reason_same": "दिलेले कारण आहे: \"{now}\".",
        "amount_changed": "अजूनही नाकारलेली किंवा कापलेली रक्कम ₹{now} आहे (आधी ₹{before} होती).",
        "fraud_now": "तुमचे पत्र आता फसवणुकीचा आरोप करते.",
        "fraud_gone": "तुमचे पत्र आता फसवणुकीचा आरोप करत नाही.",
        "clause_now": "तुमचे पत्र आता पॉलिसीच्या विशिष्ट अटींचा उल्लेख करते.",
        "clause_gone": "तुमचे पत्र आता पॉलिसीच्या विशिष्ट अटींचा उल्लेख करत नाही.",
        "details_now": "मी दाव्याबद्दल अशी माहिती देत आहे जी माझ्या आधीच्या पत्रात नव्हती, किंवा जी मी दुरुस्त केली आहे.",
        "grounds": "पुनर्विचाराची कारणे:",
        "rules": "ज्या तरतुदींचा आधार घेतला आहे:",
        "retired": "मी माझ्या आधीच्या पत्रात पुढील मुद्दा मांडला होता. आता मी त्यावर अवलंबून नाही, कारण आता माझ्याकडे असलेली तथ्ये त्याला आधार देत नाहीत:",
        "earlier_reason": "माझ्या आधीच्या पत्रातील हा मुद्दा तुमच्या आधीच्या कारणाला उत्तर देतो. तुम्ही पुन्हा त्याच कारणावर आलात, तर हा मुद्दा कायम राहील:",
        "no_grounds": "पुढे जाण्यापूर्वी मला तुमच्या निर्णयाचा आधार समजून घ्यायचा आहे.",
        "ask": "कृपया पुढील माहिती द्यावी:",
        "request": "कृपया दाव्याचे पुनर्मूल्यांकन करून ₹{denied} पैकी देय रक्कम द्यावी.",
        "closing": "कृपया लेखी उत्तर द्यावे. उत्तराने समाधान न झाल्यास मी हे प्रकरण IRDAI विमा भरोसा पोर्टल व विमा लोकपाल यांच्याकडे नेऊ शकतो/शकते.",
        "sign": "आपला नम्र,\n[पॉलिसीधारकाचे नाव]\nपॉलिसी क्र: {policy}",
    },
}


# What the person answers about their own claim. A change here can bring or remove a ground, so the letter never says
# "nothing has changed" over it.
_ANSWERS = ("policy_age_years", "waiting_period_kind", "treatment_after_accident", "condition_declared", "missing_papers_from_hospital",
            "policy_limit_kind", "policy_limit_value", "limit_is_only_reason", "repayment_claim_sent")


def _norm(text: str) -> str:
    return " ".join(text.lower().split())


def _money(value: float) -> str:
    return f"{value:,.2f}"


def _quote(text: str) -> str:
    """A quoted reason without its own closing stop, so the sentence around it does not end `".".`."""
    return (text or "").strip().rstrip(".。।!? ")


def _changes(a: ClaimDenialInput, b: ClaimDenialInput, t: dict) -> List[str]:
    out: List[str] = []
    if _norm(a.denial_reason_raw) != _norm(b.denial_reason_raw):
        out.append(t["reason_changed"].format(now=_quote(b.denial_reason_raw), before=_quote(a.denial_reason_raw)))
    if abs(a.denied_or_deducted_amount - b.denied_or_deducted_amount) >= 0.005:
        out.append(t["amount_changed"].format(now=_money(b.denied_or_deducted_amount), before=_money(a.denied_or_deducted_amount)))
    if bool(b.fraud_alleged) and not a.fraud_alleged:
        out.append(t["fraud_now"])
    elif bool(a.fraud_alleged) and b.fraud_alleged is False:
        out.append(t["fraud_gone"])
    first, newest = names_policy_terms(a), names_policy_terms(b)
    if newest is True and first is not True:
        out.append(t["clause_now"])
    elif first is True and newest is False:
        out.append(t["clause_gone"])
    # An answer left out now says nothing: it may only have belonged to the earlier reason.
    if any(getattr(b, f) is not None and getattr(b, f) != getattr(a, f) for f in _ANSWERS):
        out.append(t["details_now"])
    return out


def _relied_on(finding: Finding) -> set:
    """Two grounds can rest on the same paragraph, so each is known by its clause and what it says happened."""
    return {(v.clause_reference, v.violation_summary) for v in finding.violations} if finding.outcome == "GROUNDS_FOUND" else set()


def _retired(before: Finding, now: Finding, for_old_reason: Finding) -> Tuple[List[str], List[str]]:
    """What the first letter relied on and the new one does not, compared by ground: (the newest facts end it, it still
    answers the earlier reason). Only the first may be given up; a new reason alone takes nothing away."""
    ended: List[str] = []
    standing: List[str] = []
    for v in before.violations if before.outcome == "GROUNDS_FOUND" else []:
        if (v.clause_reference, v.violation_summary) not in _relied_on(now):
            line = f"{v.clause_reference} ({v.statute_or_circular}): {v.violation_summary}"
            (standing if (v.clause_reference, v.violation_summary) in _relied_on(for_old_reason) else ended).append(line)
    return ended, standing


def _under_old_reason(a: ClaimDenialInput, b: ClaimDenialInput) -> ClaimDenialInput:
    """The newest facts, judged against the type of rejection the first letter answered."""
    # The clause can be what named the waiting period (ADR-059).
    kept = {f: getattr(a, f) for f in (*_ANSWERS, "policy_clause_text") if getattr(b, f) is None}
    return b.model_copy(update={"denial_category": a.denial_category, **kept})


def draft_follow_up(data: FollowUpInput, language: str = "en") -> FollowUpResult:
    lang = catalogue.normalise_language(language)
    t = _T[lang]
    a, b = data.earlier, data.now
    before = audit_claim_denial(a, language=language)
    # The newest letter came after the first, so when its date is missing the first one's date still shows which rules had begun.
    dated = b if b.insurer_letter_date else b.model_copy(update={"insurer_letter_date": a.insurer_letter_date})
    now = audit_claim_denial(dated, language=language)
    changes = _changes(a, b, t)
    retired, standing = _retired(before, now, audit_claim_denial(_under_old_reason(a, dated), language=language))

    when = t["on"].format(date=data.reply_date) if data.reply_date else ""
    refs = []
    refs.append(t["claim_ref"].format(claim=b.claim_number or a.claim_number or t["claim_placeholder"]))
    if data.first_appeal_date:
        refs.append(t["earlier_ref"].format(date=data.first_appeal_date))
    if b.insurer_letter_date:
        refs.append(t["letter_date"].format(date=b.insurer_letter_date))
    if b.policy_clause_text:
        refs.append(catalogue.clause_line(b.policy_clause_text, lang))

    v = dict(policy=b.policy_number, diagnosis=b.diagnosis, denied=_money(b.denied_or_deducted_amount))
    parts = [
        t["to"] + "\n" + b.insurer_name,
        t["subject_no_reply" if data.reply_kind == "NO_REPLY" else "subject"].format(**v),
        "\n".join(refs),
        t["hello"],
        t["intro"].format(diagnosis=b.diagnosis, kind=t[f"kind_{data.reply_kind}"].format(when=when)),
        t["changed"] + "\n" + ("\n".join(f"- {c}" for c in changes) if changes else t["unchanged"]),
    ]
    if not changes:
        parts[-1] += "\n" + t["reason_same"].format(now=_quote(b.denial_reason_raw))
    if data.reply_kind == "ASKED_FOR_PAPERS":
        if data.papers_enclosed:
            parts.append(t["enclosed"] + "\n" + "\n".join(f"- {p}" for p in data.papers_enclosed))
        if data.papers_to_follow:
            parts.append(t["to_follow"] + "\n" + "\n".join(f"- {p}" for p in data.papers_to_follow) + "\n" + t["from_hospital"])
        parts.append(t["decide"])
    if now.outcome == "GROUNDS_FOUND":
        parts.append(f'{t["grounds"]}\n{now.grounds}')
        rules = "\n".join(f"- {r.clause_reference} ({r.statute_or_circular}): {r.violation_summary}" for r in now.violations)
        parts.append(f'{t["rules"]}\n{rules}')
        parts.append(t["request"].format(**v))
    else:
        parts.append(t["no_grounds"])
    if standing:
        parts.append(t["earlier_reason"] + "\n" + "\n".join(f"- {r}" for r in standing))
    if retired:
        parts.append(t["retired"] + "\n" + "\n".join(f"- {r}" for r in retired))
    parts.append(t["ask"] + "\n" + "\n".join(f"- {q}" for q in now.questions_for_insurer))
    parts.append(t["closing"])
    parts.append(t["sign"].format(**v))

    return FollowUpResult(
        outcome=now.outcome,
        changes=changes,
        grounds_now=now.grounds,
        no_longer_relied_on=retired,
        information_needed=now.information_needed,
        questions_for_insurer=now.questions_for_insurer,
        letter="\n\n".join(parts) + "\n",
    )
