"""
Rule-based reading of the stated reason and the policy clause an insurer cites (ADR-038, task 2.2).

The reason is the insurer's own sentence, returned as an exact quote, never a paraphrase and
never a category (suggesting a category is ``bimanyay.categorise``, task 2.4, and the person
confirms it). A sentence qualifies only if it contains reason wording from the lexicon below
(English, Hindi, Marathi). When the best sentences point to different kinds of reason with
equal strength the result is ``unclear``, with those sentences as candidates; when nothing
matches it is ``not_found``.

The clause is a reference as the letter writes it ("Clause 2.21", "अपवर्जन खंड ७.४ (दंत उपचार)").
Two different references are ``unclear``. A letter that cites none gives ``not_found``: the
rules never infer a clause from the reason.

The Hindi and Marathi lexicon is machine-assembled and unreviewed.
"""

import re
from typing import Dict, List, Tuple

from kadi.denial_letter.fields import normalise_digits
from kadi.denial_letter.models import MAX_QUOTE_CHARS, LetterFact

# --------------------------------------------------------------------------- reason lexicon

_REASON_KINDS: Dict[str, List[str]] = {
    "pre_existing": [
        r"pre-?existing", r"non-?disclos", r"not\s+disclos", r"did\s+not\s+declare", r"suppress", r"conceal",
        r"पहले\s*से\s*मौजूद", r"छिपा", r"छुपा", r"नहीं\s*बताया",
        r"आधीपासून\s*असलेल", r"लपव", r"न\s*सांगित",
    ],
    "room_rent": [
        r"room\s*rent", r"proportionate", r"room\s+category", r"capping",
        r"कमरे\s*का\s*किराया", r"किराये", r"अनुपात",
        r"खोलीचे\s*भाडे", r"भाड्य", r"प्रमाणात",
    ],
    "investigation_only": [
        r"investigations?\s+only", r"for\s+investigations?", r"evaluation\s+alone", r"definition\s+of\s+hospitali[sz]ation",
        r"less\s+than\s+24", r"only\s+for\s+(?:tests|diagnos)",
        r"केवल\s*जाँच", r"जाँच\s*के\s*लिए", r"भर्ती\s*की\s*परिभाषा",
        r"तपासण्या", r"तपासणीसाठी", r"व्याख्येत",
    ],
    "late_intimation": [
        r"intimat", r"\bdelay", r"informed\s+(?:us\s+)?only", r"within\s+\d+\s+(?:hours|days)", r"notice\s+within",
        r"सूचना\s*(?:देने|नहीं|में)", r"देर\s*से", r"विलंब", r"विलम्ब",
        r"उशिर", r"माहिती\s*कळव", r"सूचना\s*देणे",
    ],
    "exclusion": [
        r"exclu", r"not\s+cover", r"cosmetic", r"aesthetic", r"waiting\s+period", r"bariatric", r"weight-?\s*loss",
        r"अपवर्जन", r"कॉस्मेटिक", r"प्रतीक्षा\s*अवधि", r"सौंदर्य",
        r"प्रतीक्षा\s*कालावधी",
    ],
    "not_medically_necessary": [
        r"medically\s+necessary", r"could\s+have\s+been\s+managed", r"out-?patient\s+basis",
        r"चिकित्सकीय\s*रूप", r"आवश्यक\s*नहीं",
        r"वैद्यकीयदृष्ट्या", r"आवश्यक\s*नव्हते",
    ],
    "non_payable_items": [
        r"non-?payable\s+items", r"consumables", r"non-?medical",
        r"उपभोग्य", r"गैर-?\s*चिकित्सा",
        r"वैद्यकीय\s*नसलेल",
    ],
    "reasonable_charges": [
        r"reasonable\s*(?:and|&|,)\s*customary", r"customary\s*(?:and|&|,)\s*reasonable", r"\bcustomary\s+(?:charges|rates?)",
        r"\b(?:above|exceed\w*|more\s+than|higher\s+than|beyond)\s+(?:the\s+)?prevailing\s+(?:charges|rates?)",
        r"(?:उचित|वाजिब)\s+(?:और|एवं|तथा|व)\s+(?:प्रचलित|प्रथागत|पारंपरिक)", r"प्रचलित\s+(?:शुल्क|दर)",
        r"वाजवी\s+(?:आणि|व)\s+(?:प्रचलित|रूढ|नेहमी)",
    ],
    "policy_limit": [
        r"\bsub-?\s?limits?\b", r"\bco-?\s?pay(?:ments?)?\b", r"सह-?\s?भुगतान", r"उप-?\s?सीमा", r"को-?\s?पे(?:मेंट)?(?![ऀ-ॿ])",
        r"सह-?\s?पेमेंट", r"उप-?\s?मर्याद",
    ],
    "missing_documents": [
        r"\b(?:documents?|papers?)\s+(?:\w+\s+){0,4}?not\s+(?:yet\s+)?(?:been\s+)?(?:submitted|received|provided|furnished|produced|sent)",
        r"\bnot\s+(?:yet\s+)?(?:been\s+)?(?:submitted|received|provided|furnished|produced|sent)\s+(?:\w+\s+){0,3}?(?:documents?|papers?)\b",
        r"\bwant\s+of\s+(?:\w+\s+){0,3}?documents?\b", r"\bnon-?\s?(?:submission|receipt|furnishing|production)\b",
        r"\b(?:missing|incomplete|insufficient|pending|outstanding)\s+(?:\w+\s+){0,2}?(?:documents?|papers?|documentation)\b",
        r"दस्तावे\S*\s+(?:\S+\s+){0,3}?(?:जमा|प्राप्त|उपलब्ध|प्रस्तुत)\s+नहीं", r"अधूरे\s+दस्तावे", r"दस्तावे\S*\s+अधूरे",
        r"कागदपत्र\S*\s+(?:\S+\s+){0,3}?(?:सादर|प्राप्त|जमा|उपलब्ध)\s+(?:\S+\s+)?नाही", r"अपूर्ण\s+कागदपत्र", r"कागदपत्र\S*\s+अपूर्ण",
    ],
}
_COMPILED = {k: [re.compile(p, re.IGNORECASE) for p in v] for k, v in _REASON_KINDS.items()}
# Which words of the "exclusion" list name a waiting period, and which only say that something is excluded.
_WAITING = re.compile(r"waiting\s+period|प्रतीक्षा\s*(?:अवधि|कालावधी)", re.IGNORECASE)
# A refused cashless request. Counted by reason_kinds() only: "your cashless request is denied" says what was decided, not
# why, so it is never quoted as the stated reason.
_CASHLESS_REFUSED = re.compile(
    r"\b(?:cashless|pre-?\s?auth\w*)\b(?:\s+[\w-]+){0,6}?\s+(?:denied|declined|rejected|refused|not\s+(?:been\s+)?(?:approved|authori[sz]ed|granted|allowed|possible)|cannot\s+be)"
    r"|\b(?:den(?:y|ial|ied)|declin\w+|reject\w*|refus\w+|unable\s+to\s+(?:approve|authori[sz]e|grant|allow|offer|provide)|cannot\s+(?:approve|authori[sz]e|grant|allow|offer|provide))"
    r"(?:\s+(?!because|since|due)[\w-]+){0,4}?\s+(?:cashless|pre-?\s?auth\w*)\b"
    r"|कैशलेस(?:\s+[^\s।.]+){0,5}?\s+(?:अस्वीक\S*|नामंज़?ूर|मना|मंज़?ूर\s+नहीं|स्वीक\S+\s+नहीं)"
    r"|कॅशलेस(?:\s+[^\s।.]+){0,5}?\s+(?:नाकार\S*|नामंजूर|मंजूर\s+(?:\S+\s+)?नाही)",
    re.IGNORECASE,
)
# "Room rent sub-limit" names the room limit, which has its own kind.
_ROOM_SUB_LIMIT = re.compile(r"\broom\s+(?:rent\s+)?sub-?\s?limit|\bsub-?\s?limit\s+(?:for|on|of)\s+(?:the\s+)?room", re.IGNORECASE)
_ONLY_SAYS_EXCLUDED = re.compile(r"exclu|not\s+cover|अपवर्जन", re.IGNORECASE)

# Sentence ends: . ! ? । followed by space, but not after abbreviations or inside numbers such as 4.1.
_SENTENCE_END = re.compile(
    r"(?<!\bRs\.)(?<!\bNo\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bMrs\.)(?<!\bDr\.)(?<!\bSri\.)(?<!रु\.)(?<!रू\.)(?<=[.!?।])\s+"
)


# A "Label : value" line of a notice block ("Remarks : Room rent charged ..."). The block has no sentence ends, so
# without this the whole block read as one sentence. Only a line whose label names the reason is a candidate; the
# value of any other label ("Policy Type : Exclusion Plus") says nothing about why the claim was refused.
_LABEL_LINE = re.compile(r"^[ \t]*([^\s:：\d][^\n:：]{0,40}?)[ \t]*[:：][ \t]*(?=\S)", re.MULTILINE)
_REASON_LABEL = re.compile(
    r"remarks?|reasons?|grounds?|basis|rejection|repudiation|decision|outcome|conclusion|comments?|कारण|निर्णय|टिप्पणी|शेरा|नोंद|आधार",
    re.IGNORECASE,
)

# Advice about what to do next ("you may submit a fresh claim after the waiting period ends") repeats the reason's
# words without stating the reason, so it is never taken as the reason.
_ADVICE = re.compile(
    r"\byou\s+(?:may|can|are\s+(?:free|welcome)\s+to)\s+(?:submit|re-?submit|re-?apply|apply|file|re-?file|claim|approach)"
    r"|\bfresh\s+claim\b|\bre-?submi(?:t|ssion)\b|\bre-?appl(?:y|ication)\b"
    r"|(?:नया|पुनः|दोबारा|फिर\s*से)\s+दावा|दावा\s+(?:फिर\s*से|दोबारा|पुनः)"
    r"|(?:पुन्हा|नवीन|नव्याने)\s+दावा|दावा\s+पुन्हा"
    # The way to appeal is not the reason: "within 15 days" there is the appeal deadline, not a late-notice rule.
    r"|\byou\s+(?:may|can|are\s+(?:free|welcome)\s+to)\s+(?:represent|write|approach|appeal|contact|petition)"
    r"|\b(?:if|in\s+case)\s+you\s+(?:disagree|are\s+not\s+satisfied|wish\s+to)\b|\bplease\s+write\s+to\b"
    r"|\bgrievance\s+(?:officer|cell|redressal)\b|\bombudsman\b"
    r"|असहमत|शिकायत\s*निवारण|(?:लिखित\s*रूप\s*से|लिख\s*कर)\s*(?:बता|सूचित)|लिख\s*सकते|संपर्क\s*कर\s*सकते"
    r"|तक्रार\s*निवारण|लेखी\s*कळवावे|असहमत",
    re.IGNORECASE,
)

# A letter that says a matter "is not treated as the ground" tells the reader it is not the reason, so that sentence
# and the other sentences of the same kind are not candidates.
_DISCLAIMS_GROUND = re.compile(
    r"\bnot\s+(?:been\s+)?(?:treated|considered|taken|held|regarded)\s+as\s+(?:the\s+|a\s+)?(?:ground|basis|reason)"
    r"|\bnot\s+(?:the|a)\s+(?:ground|basis|reason)\b|\bis\s+not\s+a\s+ground\b"
    r"|आधार\s+(?:नहीं\s+माना|नहीं\s+बनाया)|आधार\s+मानले\s+नाही|कारण\s+मानले\s+नाही",
    re.IGNORECASE,
)


def _wraps_onto_next_line(original: str, line_end: int) -> bool:
    """A label line that does not end its sentence and whose next line carries on in lower case or Devanagari
    ("Decision: ... on the ground" / "that hypertension was not disclosed.") is one sentence, not a block line."""
    if original[:line_end].rstrip().endswith((".", "!", "?", "।")):
        return False
    nxt = original[line_end + 1 :].lstrip(" \t")
    if not nxt or nxt[0] == "\n" or _LABEL_LINE.match(original, line_end + 1):
        return False
    return nxt[0].islower() or "\u0900" <= nxt[0] <= "\u097f"


def _sentences(original: str) -> List[Tuple[int, int]]:
    """(start, end) of each sentence in the original text; blank lines and notice-block lines also end one."""
    label_lines = list(_LABEL_LINE.finditer(original))
    line_cuts = set()
    for m in label_lines:
        line_end = original.find("\n", m.end())
        line_cuts.add((m.start() - 1, m.start()) if m.start() > 0 else (0, 0))
        if line_end != -1 and not _wraps_onto_next_line(original, line_end):
            line_cuts.add((line_end, line_end + 1))
    cuts = sorted(
        {(m.start(), m.end()) for m in _SENTENCE_END.finditer(original)}
        | {(m.start(), m.end()) for m in re.finditer(r"\n[ \t]*\n", original)}
        | {c for c in line_cuts if c != (0, 0)}
    )
    spans: List[Tuple[int, int]] = []
    start = 0
    for cut_start, cut_end in cuts:
        if cut_start >= start:
            spans.append((start, cut_start))
            start = cut_end
    spans.append((start, len(original)))
    out: List[Tuple[int, int]] = []
    for a, b in spans:
        if not original[a:b].strip():
            continue
        label = _LABEL_LINE.match(original, a)
        if label and label.end() <= b:
            if not _REASON_LABEL.search(label.group(1)) and "\n" not in original[a:b].strip():
                continue
            a = label.end()
        out.append((a, b))
    return out


def _strength(sentence: str) -> Tuple[int, str]:
    """(number of reason-lexicon hits for the strongest kind, that kind); (0, "") if none."""
    best = (0, "")
    for kind, patterns in _COMPILED.items():
        hits = sum(len(p.findall(sentence)) for p in patterns)
        if hits > best[0]:
            best = (hits, kind)
    return best


def reason_kinds(text: str) -> Dict[str, int]:
    """Kinds of reason wording found in ``text`` and how many times each matched, e.g. {"room_rent": 2}.

    The kind names are the lexicon's own (``pre_existing``, ``room_rent``, ``investigation_only``,
    ``late_intimation``, ``exclusion``, ``not_medically_necessary``, ``non_payable_items``, ``missing_documents``,
    ``reasonable_charges``, ``policy_limit``) plus two counted here only: ``waiting_period``, apart from the other
    exclusions (choosing the reason sentence treats both alike), and ``cashless_refused``. When a waiting period, a
    deducted item, high charges or a limit is named, a bare "excluded" or "not covered" adds no second kind.
    Mapping a kind to a BimaNyay denial category is the domain package's job (``bimanyay.categorise``).
    """
    hits = {kind: sum(len(p.findall(text)) for p in patterns) for kind, patterns in _COMPILED.items()}
    hits["waiting_period"] = len(_WAITING.findall(text))
    hits["exclusion"] -= hits["waiting_period"]
    hits["cashless_refused"] = len(_CASHLESS_REFUSED.findall(text))
    hits["policy_limit"] -= len(_ROOM_SUB_LIMIT.findall(text))
    if any(hits[k] for k in ("waiting_period", "non_payable_items", "reasonable_charges", "policy_limit")) and hits["exclusion"] == len(_ONLY_SAYS_EXCLUDED.findall(text)):
        hits["exclusion"] = 0
    return {kind: n for kind, n in hits.items() if n}


# A sentence that cites a clause is quoting the policy (the clause has its own field), so it ranks one step
# lower. Among sentences that rank equal, one addressed to the policyholder ("you were admitted for
# investigations only") states the reason as it applies to this claim and is preferred; that preference only
# breaks ties, it can never lift a weaker sentence over a stronger one. A sentence that recites an amount
# ("your claim of Rs. 1,85,000 cannot be accepted") is not the reason and gets no preference.
_ADDRESSES_PERSON = re.compile(
    r"\b(?:you|your|yours)\b|आप(?:का|की|के|को|ने|से)?(?![ऀ-ॿ])|आपल्[याा]?|तुम्ही|तुमच्या", re.IGNORECASE
)
_MONEY = re.compile(r"(?:\bRs\.?|₹|रु\.?|रू\.?)\s*\d", re.IGNORECASE)


# Two more kinds of sentence that mention the reason without stating it, so they also rank one step lower
# (one step in all, however many apply): one that only points the reader at a list or annexure ("listed in
# Annexure I", "see the exclusion list"), and one that only recites the rule ("you were required to give notice
# within 24 hours"). Found by scoring the first held-out set (docs/evaluation/denial-letters.md); the rule was
# then tuned on the dev letters only.
_POINTER = re.compile(
    r"\b(?:see|refer(?:red)?\s+to|listed\s+in|annexure|schedule|appendix)\b|पाहावी|पाहा\b|देखें|देखिए|संलग्न",
    re.IGNORECASE,
)
_RECITES_RULE = re.compile(
    r"\b(?:was|were|is|are)\s+required\s+to\b|\bmust\b|\b(?:policy|terms)\s+requires?\b|"
    r"आवश्यक\s+(?:था|थी|है|होते|आहे)|देना\s+आवश्यक",
    re.IGNORECASE,
)


# A sentence that links the refusal to a cause ("... because the disease was pre-existing") states the reason
# even when it also cites a clause, so it is not a mere mention.
_GIVES_CAUSE = re.compile(
    r"\b(?:because|since|therefore|hence|consequently|as\s+a\s+result|due\s+to)\b|इसलिए|क्योंकि|कारण|म्हणून",
    re.IGNORECASE,
)


# A sentence that recites the claim ("you have claimed Rs. 1,20,000 for treatment at ...") says what was claimed, not
# why it was refused, and can match the reason words only through a hospital's or a plan's name. It ranks one step
# lower, unless it also says the claim is refused or gives a cause.
_RECITES_CLAIM = re.compile(
    r"\b(?:have\s+|had\s+)?claimed\b|दावा\s*(?:केला|केलेला|किया)",
    re.IGNORECASE,
)
_REFUSES = re.compile(
    r"\bnot\s+(?:payable|admissible|accepted|covered|tenable)\b|\bcannot\b|\bcan\s?not\b|\brejected\b|\brepudiat|\bdeclined\b|"
    r"नामंजूर|नाकार|देय\s+नाही|अस्वीकृत|अस्वीकार|भुगतान\s+नहीं|स्वीकार\s+नहीं",
    re.IGNORECASE,
)


def _recites_claim(sentence: str) -> bool:
    return bool(_MONEY.search(sentence) and _RECITES_CLAIM.search(sentence) and not _REFUSES.search(sentence))


def _mentions_only(sentence: str) -> bool:
    if _GIVES_CAUSE.search(sentence):
        return False
    return bool(
        _CLAUSE.search(sentence) or _POINTER.search(sentence) or _RECITES_RULE.search(sentence) or _recites_claim(sentence)
    )


def _ranked_strength(sentence: str, strength: int) -> int:
    return strength - 1 if _mentions_only(sentence) else strength


def _is_about_the_person(sentence: str) -> bool:
    return bool(_ADDRESSES_PERSON.search(sentence)) and not _MONEY.search(sentence)


def _distinct_texts(original: str, spans) -> List[str]:
    seen: List[str] = []
    for s in spans:
        t = re.sub(r"\s+", " ", original[s[2] : s[3]]).strip()[:MAX_QUOTE_CHARS]
        if t not in seen:
            seen.append(t)
    return seen[:3]


def _disclaimed_kinds(original: str, spans: List[Tuple[int, int]]) -> set:
    kinds = set()
    for a, b in spans:
        sentence = original[a:b]
        if _DISCLAIMS_GROUND.search(sentence):
            _, kind = _strength(sentence)
            if kind:
                kinds.add(kind)
    return kinds


def stated_reason(original: str) -> LetterFact:
    scored = []
    spans = _sentences(original)
    disclaimed = _disclaimed_kinds(original, spans)
    for a, b in spans:
        sentence = original[a:b]
        if _ADVICE.search(sentence):
            continue
        strength, kind = _strength(sentence)
        if kind in disclaimed:
            continue
        if strength:
            scored.append((_ranked_strength(sentence, strength), kind, a, b))
    if not scored:
        return LetterFact.not_found()
    top = max(s[0] for s in scored)
    leaders = [s for s in scored if s[0] == top]
    about_person = [s for s in leaders if _is_about_the_person(original[s[2] : s[3]])]
    leaders = about_person or leaders
    if all(_mentions_only(original[s[2] : s[3]]) for s in leaders):
        # Every best sentence only cites a clause, points at a list or recites a rule: the reader is guessing
        # which one is the reason, so it does not assert one (the person chooses, or types it).
        texts = _distinct_texts(original, leaders)
        if len(texts) > 1:
            return LetterFact.unclear(texts)
        return LetterFact.not_found()
    kinds = {s[1] for s in leaders}
    if len(kinds) > 1:
        # Different kinds of reason tie: show the first sentence of each kind and let the person choose.
        firsts: Dict[str, Tuple[int, str, int, int]] = {}
        for s in leaders:
            firsts.setdefault(s[1], s)
        texts = [re.sub(r"\s+", " ", original[s[2] : s[3]]).strip()[:MAX_QUOTE_CHARS] for s in firsts.values()]
        if len(set(texts)) > 1:
            return LetterFact.unclear(texts)
    _, _, a, b = leaders[0]
    quote = original[a:b].strip()[:MAX_QUOTE_CHARS]
    return LetterFact.found(re.sub(r"\s+", " ", quote), quote)


# --------------------------------------------------------------------------- clause

_NUM = r"\d+(?:\.\d+)*"
_SUB = r"(?:\(\s*[A-Za-zऀ-ॿ]{1,2}\s*\))?"
_NAME = r"(?:[ \t]*\([^()\n]{3,60}\))?"
# "Clause No. 4.2", "खंड क्रमांक 4.2", "कलम क्र. 4.2".
_NUMBERED = r"(?:\s+(?:No\.?|Number|क्रमांक|क्र\.?|संख्या))?\s*"
# A provision of a law or a regulator's document is not a clause of the person's policy.
_STATUTE = re.compile(r"[ \t]*,?\s+of\s+(?:the\s+)?(?:(?![Pp][Oo][Ll][Ii][Cc])[^.\n;]){0,60}?(?<![A-Za-z])(?:Act|Rules|Regulations|Circular)(?![A-Za-z])")
_CLAUSE = re.compile(
    rf"(?:Section\s+{_NUM}\s*,\s*)?(?:Exclusion\s+)?(?:Clause|Condition|Article|Para(?:graph)?|Section|Exclusion)(?![A-Za-z]){_NUMBERED}{_NUM}{_SUB}{_NAME}"
    rf"|(?:Exclusion\s+)?Code[ \t:\-]*Excl[ \t\-]?\d{{2}}"  # IRDAI's standard exclusion codes, "Code Excl01"
    rf"|(?:अपवर्जन\s+)?(?:खंड|धारा|कलम){_NUMBERED}{_NUM}{_SUB}{_NAME}",
    re.IGNORECASE,
)


def clause_cited(text: str, original: str) -> LetterFact:
    """References such as "Clause 2.21" exactly as written; ``text`` is the digit-normalised twin of ``original``."""
    seen: Dict[str, str] = {}
    for m in _CLAUSE.finditer(text):
        if _STATUTE.match(text, m.end()):
            continue
        ref = original[m.start() : m.end()].strip()
        seen.setdefault(re.sub(r"\s+", " ", ref).casefold(), ref)
    values = list(seen.values())
    if not values:
        return LetterFact.not_found()
    # "Clause 5.3" and "Section 5, Clause 5.3 (Room Rent Capping)" are one reference: keep the longer.
    kept = [v for v in values if not any(v != w and v.casefold() in w.casefold() for w in values)]
    if len(kept) == 1:
        return LetterFact.found(re.sub(r"\s+", " ", kept[0]), kept[0])
    return LetterFact.unclear([re.sub(r"\s+", " ", v) for v in kept])


def read_reason_and_clause(letter_text: str) -> Dict[str, LetterFact]:
    return {
        "stated_reason": stated_reason(letter_text),
        "clause_cited": clause_cited(normalise_digits(letter_text), letter_text),
    }
