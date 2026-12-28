"""
Which sentence of a rejection letter states the insurer's reason (plan item K3c, ADR-064).

One ranking serves two uses: ``reason_options`` shows the best three for the person to pick from, and ``stated_reason``
names the best one, but only when it is clearly ahead. Reason words alone (``reason_lexicon``) were not enough:
insurers use words no list holds, and advice, tables and headings use the same words. So this looks at what a sentence does:

* gives a cause and a refusal together ("cannot be paid since ..."), or says it is the reason;
* states a finding, with a sentence after it that only concludes ("Hence the claim is rejected.");
* recites a clause, asks for papers, thanks, or repeats the claim: not a reason, whatever words it holds.

It never joins, shortens or rewrites a sentence. The Hindi and Marathi cues are machine-assembled and unreviewed.
"""

import re
from typing import List, NamedTuple, Tuple

from kadi.denial_letter import reason_lexicon as _r

_I = re.IGNORECASE
# A sentence is named as the reason from this score, and only when it leads the next by this much. Set on the ten spent letter sets.
MIN_SCORE = 1.5
MIN_LEAD = 0.75
_END = r"(?![ऀ-ॿ])"

# "since", "as the ...", "due to"; "के कारण", "चूँकि"; the Marathi endings "-मुळे", "-ल्याने", "-अभावी".
CAUSE = re.compile(
    r"\b(?:because(?!\s+of\s+(?:this|the\s+above|these))|since|due\s+to|owing\s+to|on\s+account\s+of|on\s+the\s+grounds?|for\s+want\s+of|in\s+the\s+absence\s+of|inasmuch|whereas)\b"
    r"|\bas\s+(?:the|your|you|it|no|they|there|this|we|per\s+our\s+records|an?|both|only|h[ei]s?|she|her|any|pre|said)\b(?!\s+(?:per|a\s+result|well))"
    r"|(?:आहे|आहेत|नाही|नाहीत|येत|आली|आले|केली|केले|शकत|है|हैं|नहीं)\s*,?\s+कारण(?![ऀ-ॿ])|^\W*कारण\s|के\s+कारण|की\s+वजह\s+से|क्योंकि|चूँकि|चूंकि|के\s+अभाव\s+में|(?:होने|मिलने|करने|देने|रहने|जाने|पाने)\s+से" + _END +
    r"|(?<![ऀ-ॿ])(?!त्यामुळे|यामुळे|ज्यामुळे|मुळे)[ऀ-ॿ]{2,}(?:मुळे|ल्याने|अभावी)" + _END + r"|\S*ल्या\s*कारणाने|(?:असल्या|नसल्या|झाल्या)\s*कारणे",
    _I,
)
# Joins a finding and its result inside one sentence: "..., hence", "..., इसलिए", "..., त्यामुळे".
JOINS = re.compile(r"(?<=[\w)%ऀ-ॿ])(?:\s*[,;–-]\s*(?:and\s+)?|\s+and\s+)(?:hence|therefore|accordingly|so\s+(?:we|the)|consequently)\b|(?<=[\w)%ऀ-ॿ])\s*[,;–-]?\s+(?:इसलिए|अतः|अत:|जिसके\s+कारण|त्यामुळे|म्हणून|यास्तव|सबब)" + _END + r"(?!\s*[.।])", _I)
CONCLUDES = re.compile(
    r"^\W*(?:(?:we|the\s+claim|it)\s+(?:is\s+|are\s+)?)?(?:therefore|hence|accordingly|consequently|thus|as\s+such|as\s+a\s+result|for\s+(?:this|the\s+above|these|the\s+aforesaid)\s+reasons?|in\s+view\s+of\s+(?:the\s+)?(?:above|this|foregoing)"
    r"|in\s+(?:these|the)\s+circumstances|under\s+the\s+circumstances|so\s*,?\s+(?:we|the|your)|इसलिए|अतः|अत:|अतएव|इस\s*कारण|इस\s+वजह|इसी\s+कारण|उपर्युक्त\s+(?:कारण|के\s+आलोक)|उपरोक्त\s+(?:कारण|बाब)"
    r"|त्यामुळे|म्हणून|यामुळे|सबब|यास्तव|या\s+कारणा|वरील\s+कारणा)" + _END
    + r"|\b(?:is|are|am|was|were|has|have|we|stands?|be)\s+(?:being\s+)?(?:therefore|hence|accordingly|thus)\b",
    _I,
)
REFUSES = re.compile(
    r"\bnot\s+(?:be\s+)?(?:\w+\s+)?(?:payable|admissible|accept\w*|covered|tenable|approved?|authori[sz]ed|paid|considered?|entertain\w*|allowed|possible|settle\w*|eligible)\b"
    r"|\bcan\s?not\b|\bcan't\b|\bcould\s+not\b|\breject(?:ed|ing|ion)\b|\brepudiat|\bdeclin(?:ed|e|ing)\b|\bdenied\b|\bdisallow|\bunable\s+to\b|\binability\b|\bnot\s+able\s+to\b"
    r"|\bdeduct(?:ed|ion)|\breduced\b|\brestricted\s+to\b|\bclosed?\b|\bno\s+(?:amount|payment)\b|\bnot\s+in\s+a\s+position\b|\bproportion(?:ate(?:ly)?)?\b|अनुपात|प्रमाणात"
    r"|नामं[जज़]ू?र|नामंज़ूर|नाकार|देय\s+(?:नाही|नहीं|नस|होत\s+नाही)|अस्वीक|निरस्त|खारिज|अमान्य|असमर्थ|(?:भुगतान|स्वीकार|मंज़?ूर\S*|स्वीकृत)\s+(?:\S+\s+){0,3}?नहीं|नहीं\s+(?:दी|दिया|दे|किया)\s+(?:जा|पा|गई)|राशि\s+देय\s+नहीं"
    r"|(?:मंजूर|मान्य|स्वीकार\S*|देता|देणे|अदा)\s+(?:\S+\s+){0,3}?(?:नाही|शक्य\s+नाही)|समाविष्ट\s+(?:नाही|नस|नहीं)|(?:कटौती|कम)\s+(?:\S+\s+)?(?:की|किया|कर)|का(?:टी|टे|टा)\s+ग|कपात\s+(?:\S+\s+)?(?:केली|करण्या|झाली)|कापली|कापण्या|वगळ|बंद\s+(?:\S+\s+)?(?:कर|कि|की)|संरक्षणात\s+येत\s+नाही",
    _I,
)
# What the insurer found: something missing, late, too much, too early, or outside what the policy covers.
FINDING = re.compile(
    r"\bneither\b|\b(?:do(?:es)?|did|was|were|is|are|has|have|had)\s+not\b|\bnot\s+(?:been\s+)?(?:disclosed|declared|submitted|received|established|mentioned|provided|in\s+force|covered|payable)\b|\bno\s+(?:active|evidence|proof|record|document|reply|in-?patient)"
    r"|\b(?:higher|more|less|lower|later|earlier)\s+than\b|\bexceed|\babove\s+the\b|\bbeyond\b|\bonly\s+(?:after|up\s?to|if)\b|\bfor\s+\w+(?:\s+and\s+\w+)?\s+only\b|\blimits?\b|\blimited\s+to\b|\bmaximum\b|\bcapped\b|\bexpired\b|\blapsed\b|\bexclu|\bwithin\s+(?:the\s+)?(?:first|\w+)\s+(?:\w+\s+)?(?:days|months|years?)\b"
    r"|\b(?:days|hours)\s+after\b|\bafter\s+(?:only\s+)?\d+|\bduring\s+the\s+first\b|\bprimarily\b|\bmainly\b|\bfall(?:s|ing)?\s+(?:within|under)\b|\bwaiting\b|\bfails?\s+to\b|\bwithout\b|\bcould\s+have\s+been\b|\bunder\s+the\s+influence\b|\bcomes\s+under\b"
    r"|नहीं|अधूर|सीमा|सीमित|अधिकतम|न\s+(?:करना|देना|होना|बताना)|अवधि|परिभाषा|अधिक(?![ऀ-ॿ])|बाद\s+(?:जमा|प्राप्त|दी|सूचना|भेज|मिल)|केवल|मुख्यतः|लागू|छिपा|छुपा|शराब|नशे|समाप्त|सह-?\s?भुगतान|अपवर्जन|के\s+(?:अंतर्गत|दायरे\s+में)\s+(?:आत|नहीं)|संभव\s+था"
    r"|नाही|नाहीत|नव्हत|नसल|नसू|मर्याद|कमाल|न\s+(?:देणे|कळव|सांग|केल)|दिवसांनी|पेक्षा\s+(?:जास्त|कमी)|जास्तीत|कालावधी|व्याख्ये|उशिर|उशीर|विलंब|मुदती|फक्त|केवळ|लपव|मद्य|संपली|संपुष्टात|सह-?\s?(?:पेमेंट|देय)|वगळले|शक्य\s+होते",
    _I,
)
EXPLICIT = re.compile(
    r"\b(?:main|primary|principal|sole|only)?\s*(?:reason|ground|basis)s?\s+(?:for\s+(?:\w+\s+){1,6}?)?(?:is|are|being|was)\b|\b(?:deduction|reduction|rejection|refusal)\s+(?:arises|is|was)\s+(?:mainly\s+|chiefly\s+|made\s+)?(?:because|due|on\s+account|as|since)\b"
    r"|\bon\s+the\s+(?:following\s+)?grounds?\s+(?:that|of)\b|\bfor\s+the\s+(?:following\s+)?reason\s+that\b"
    r"|(?:मुख्य\s+)?(?:कारण|वजह)\s+(?:यह\s+है|यह\s+रहा|है\s+कि)|कारण\s+(?:म्हणजे|असे\s+की|हे\s+की|असे\s+आहे)|(?:कारण|आधार)\s+(?:पर|ास्तव)\s+कि",
    _I,
)
_REASON_LABEL = re.compile(r"\b(?:reasons?|remarks?|grounds?|basis|observations?|findings?|why)\b|कारण|वजह|टिप्पणी|शेरा|अभ्युक्ति|आधार|अभिप्राय", _I)
# Tells the person what to do or what happens next.
ADVICE = re.compile(
    r"^\W*(?:if|in\s+case|should\s+you|please|kindly|you\s+(?:may|can|are\s+(?:requested|advised|free|welcome|required))|to\s+(?:ask|seek|request|appeal|know|contest)|for\s+(?:any|further|help|queries|assistance|review)|send|upload|write|call|reply|submit|attach|a\s+review|any\s+(?:further|review|appeal|query|queries))\b"
    r"|\bplease\s+(?:send|submit|contact|write|note|do|feel|ensure|quote|call|upload|reply|find|read|keep|arrange)\b|\byou\s+(?:r?n?m?ay|can|could)\s+(?:\w+\s+)?(?:submit|send|continue|pay|go|ask|appeal|write|approach|file|seek|upload|contact|apply|proceed|claim|represent|request|settle|subrnit)\b"
    r"|\bmay\s+(?:thereafter\s+)?be\s+(?:sent|submitted|raised|made|addressed|filed)\b|\bshould\s+reach\s+us\b|\bwill\s+be\s+(?:examined|considered|reviewed|looked)\b|\bre-?open|\bwe\s+will\s+(?:look|review|consider|re)"
    r"|^\W*(?:यदि|अगर|कृपया|आप\s+(?:चाहें|इलाज|उपचार|अपना|अपनी|इस\s+निर्णय|अस्पताल)|किसी\s+भी|जर|आपण\s+(?:पुनर्|या\s+निर्णय|उपचार))" + _END +
    r"|(?:भेजें|भेज\s+दें|भेजिए|करें|दें|कराएं|कराएँ|लिखें|रखें|देखें|संपर्क\s+करें|जोड़ें)\s*[।.]?\s*$|सकते\s+(?:हैं|है)|सकती\s+(?:हैं|है)|(?:करने|कराने|भेजने)\s+का\s+कष्ट"
    r"|(?:पाठवावी|पाठवावे|पाठवावीत|पाठवा|करावा|करावी|करावे|करावेत|द्यावी|द्यावे|साधावा|साधा|पाहावी|पहावी|पहावे|कळवावे|कळवा|जोडावी|जोडावे|द्यावा)" + _END + r"|शकता" + _END + r"|शकाल" + _END + r"|असल्यास" + _END + r"|(?:हरकत|अडचण)\s+(?:नाही|असल)",
    _I,
)
# Opening, closing and business around the decision.
ROUTINE = re.compile(
    r"^\W*(?:dear|yours|regards|thank|to\s*,|ref\b|subject|sub\b|date\b|policy\s+no|claim\s+no|we\s+(?:are\s+in\s+receipt|refer|have\s+(?:received|examined|reviewed|gone|carefully|considered|completed)|acknowledge|value|assure|wish)|with\s+reference|this\s+(?:has\s+reference|is\s+(?:with|to|in|an?\s+(?:auto|system|computer)|not))|on\s+receipt)\b"
    r"|^\W*(?:प्रिय|महोदय|महोदया|भवदीय|दिनांक|प्रति|विषय|संदर्भ|आपला|आपकी\s+जानकारी|आपके\s+सहयोग)\s*[,:：]"
    r"|(?:computer|system)[\s-]+generated|\bsignature\b|\bwaive|without\s+prejudice|\breserve|\btoll\b|helpline|e-?mail\b|@|www\.|https?:|\bneft\b(?=.*\b(?:account|remitted|credited)\b)|\bremitted\b|\bcredited\b|registered\s+bank"
    r"|\bin\s+receipt\s+of\b|\bwe\s+wish\b|\bspeedy\s+recovery\b|\bregret\s+(?:the|any)\s+inconvenience\b|\bdo\s+not\s+delay\b|\bwhich\s+of\s+the\s+(?:two|figures)\b|\bconfidential\b|\bno\s+claim\s+bonus\b|नो\s+क्लेम\s+बोनस|त्याग|हक्कांना|हक्क\s+(?:राखून|अबाधित)|आदरणीय|\bnot\s+a\s+(?:rejection|refusal|denial|comment)\b|\bdoes\s+not\s+(?:mean|reflect|amount|affect)\b"
    r"|अधिकार\s+सुरक्षित|हेल्पलाइन|हेल्पलाईन|मदत\s+कक्ष|धन्यवाद|शुभकामना|सदिच्छा|बैंक\s+खाते|बँक\s+खात|एनईएफटी|(?:प्राप्त|मिला|मिले)\s+(?:हुआ|हुई|हुए)?\s*(?:था|थी|थे|है|हैं)?\s*[।.]?\s*$(?<!नहीं)|अवलोकन\s+करें"
    r"|(?:तपासल|छाननी|पडताळणी)\S*\s+(?:\S+\s+){0,2}?(?:आहे|आहेत|आली|केली)\s*\.?\s*$|म्हणजे\s+उपचार\s+नाकारणे",
    _I,
)
CLAUSE = re.compile(
    r"\b(?:clause|condition|exclusion|section|article|para(?:graph)?|code)s?\s*(?:no\.?|number)?\s*(?:excl\w*\s*)?[\d(]"
    r"|(?:अपवर्जन|शर्त|नियम|खं?ड|खण्ड|धारा|कलम|अट|अटी|क्लॉज|क्लॉझ|अनुच्छेद|वगळणी)\s*(?:क्रमांक|क्र\.?|संख्या|सं\.?|नं\.?)?\s*[\d०-९]",
    _I,
)
# About this claim, not about policies in general.
THIS_CLAIM = re.compile(
    r"\b(?:you|your|patient|insured|the\s+(?:hospital|documents?|papers|records?|room|operation|surgery|admission|treatment|policy\s+(?:was|had|commenced)))\b"
    r"|आपक[ाेी]|आपने|आपको|रोगी|मरीज़?|बीमित|अभिलेख|भर्ती|आपण|आपल|तुम्ही|तुमच|रुग्ण|विमाधारक|पेशंट|सदर",
    _I,
)
_WHY = re.compile(r"\bwhy\b|\bwhat\s+(?:was|is)\s+(?:not\s+paid|the\s+reason)|क्यों|(?<![ऀ-ॿ])का(?![ऀ-ॿ])[^?]*$|कशामुळे|कारण", _I)
_FOUND_THAT = re.compile(r"\b(?:found|find|observed?|noted?|noticed|evident|seen|revealed?|shows?)\s+(?:to\s+have|that|from)\b|पाया\s+गया|पता\s+चला|ज्ञात\s+हुआ|आढळ|दिसून|निदर्शनास", _I)
# "You have asked for Rs. ... for your son's operation": the claim, told back.
_CLAIM_MADE = re.compile(r"(?:मागणी|दावा|विनंती)\s+(?:\S+\s+){0,4}?(?:केली|केलेली|केला|केलेला|सादर)|(?:दावा|मांग|अनुरोध)\s+(?:\S+\s+){0,3}?(?:की|किया|प्रस्तुत)(?![ऀ-ॿ])|\bclaim\s+(?:was\s+)?(?:submitted|lodged|made|preferred)\b", _I)
# Adds to a late or missing thing; it is not the thing itself.
_NO_EXCUSE = re.compile(r"\bno\s+(?:\w+\s+){0,2}?(?:reason|explanation|justification)\b|(?:विलंब|उशीर|उशिर)\S*\s+(?:\S+\s+){0,3}?कारण|(?:देरी|विलंब|विलम्ब)\s+का\s+(?:\S+\s+){0,2}?कारण", _I)
_WHAT_WAS_ASKED = re.compile(r"\b(?:asked|requested|reminded|reminders?|called\s+for|sought)\b|मांग|माँग|मागव|मागित|मागणी|स्मरण|याद\s+दिला|पूछा|विचारणा", _I)
_ABBREV_END = re.compile(
    r"(?:(?<![\w])(?:cl|no|nos|co|ltd|pvt|st|smt|shri|sri|kum|dt|dtd|approx|viz|i\.e|e\.g|ref|sr|vol|para|sec|ex|w\.e\.f|m/s|regn|hosp|mr|mrs|ms|dr|rs|inc|dept|govt|a/c)"
    r"|(?<![ऀ-ॿ])(?:क्र|कृ|नं|चि|श्री|श्रीमती|सौ|कु|डॉ|दि|रु|रू|मे|प्रा|लि|सं|ता|जि|कं|मा|कै|स्व|पृ|इ|ई|क|ख|ग|अ|ब)|(?:^|(?<=[\s(]))[\dA-Za-z०-९])\.$",
    _I,
)
_FIGURE = re.compile(r"(?<![\w/])[\d०-९][\d०-९,]*(?:\.\d+)?(?:/-)?(?![\w/])")
_WORD = re.compile(r"[A-Za-zऀ-ॿ]{2,}")


class RankedSentence(NamedTuple):
    score: float
    start: int
    end: int
    text: str
    gives_reason: bool  # carries a reason by itself: a cause, a finding or an explicit "the reason is"


def _is_table_line(line: str) -> bool:
    """Columns: wide gaps or bars between cells, or a short label with figures and nothing that reads as a sentence."""
    if not line.strip():
        return False
    cells = [c for c in re.split(r"\s*\|\s*|\t+| {2,}", line.strip()) if c]
    figures = _FIGURE.findall(line)
    words = _WORD.findall(line)
    if len(cells) >= 2 and "|" in line and len(words) <= 14 and not re.search(r"[.।]\s*$", line):
        return True
    if len(cells) >= 3:
        return True
    if len(cells) == 2 and len(words) <= 9 and (figures and _FIGURE.fullmatch(re.sub(r"^(?:Rs\.?|₹|INR|रु\.?|रू\.?)\s*", "", cells[-1], flags=_I))):
        return True
    big = [f for f in figures if len(f) >= 3]
    return len(big) >= 2 and len(words) <= 6 or bool(re.fullmatch(r"[-=_*. ]{3,}", line.strip()))


def _is_heading(piece: str, standing_alone: bool) -> bool:
    if re.search(r"[.।!?,;]\s*$", piece) or CAUSE.search(piece):
        return False
    words = _WORD.findall(piece)
    if piece.isupper() and not re.search(r"[ऀ-ॿ]", piece) and not REFUSES.search(piece):
        return True
    return standing_alone and len(words) <= 8 and not JOINS.search(piece) and not re.search(r"(?:है|हैं|आहे|आहेत|नाही|नहीं|is|are|was|were|not)\s*$", piece, _I)


def _spans(original: str) -> List[Tuple[int, int, bool]]:
    """(start, end, came under a label that names the reason) for each sentence that could state one."""
    masked, pos = [], 0
    for line in original.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        masked.append((pos, pos + len(body), _is_table_line(body)))
        pos += len(line)
    blocks: List[Tuple[int, int]] = []
    start, last = None, 0
    for a, b, table in masked:
        blank = not original[a:b].strip()
        if table or blank:
            if start is not None:
                blocks.append((start, last))
                start = None
            continue
        if start is None:
            start = a
        last = b
    if start is not None:
        blocks.append((start, last))
    return [piece for a, b in blocks for piece in _pieces(original, a, b)]


_LABEL = re.compile(r"[ \t]*(?:[-*•]\s*|\(?[\dA-Za-z०-९]{1,2}[.)]\s*)?([^\s:：\d][^\n:：]{0,60}?)[ \t]*(?:[:：]|\s[–-])[ \t]*(?=\S)")


def _continues(original: str, line_end: int) -> bool:
    """The value of a label runs on to the next line: it breaks off, or the next line starts in the middle of a sentence."""
    if re.search(r"(?:\b(?:of|the|to|for|and|or|a|an|in|on|by|with|from|is|as|at|per|than|Rs\.?|INR)|₹|,|रु\.|क्र\.)\s*$", original[max(0, line_end - 12) : line_end], _I):
        return True
    return _r._wraps_onto_next_line(original, line_end)


def _pieces(original: str, a: int, b: int):
    cuts, starts = {a}, {}
    line_start = a
    while line_start < b:
        nl = original.find("\n", line_start, b)
        line_end = b if nl == -1 else nl
        m = _LABEL.match(original, line_start, line_end)
        if m and len(_WORD.findall(m.group(1))) <= 7:
            cuts.add(line_start)
            starts[line_start] = (m.end(), bool(_REASON_LABEL.search(m.group(1))))
            if line_end < b and not _continues(original, line_end):
                cuts.add(line_end + 1)
        elif re.match(r"[ \t]*(?:[-*•]|\(?[\dA-Za-z०-९]{1,2}[.)])\s+\S", original[line_start:line_end]):
            cuts.add(line_start)
        line_start = line_end + 1
    for m in re.finditer(r"[.!?।]['\"”’)]*\s+", original[a:b]):
        at = a + m.end()
        head = original[max(a, a + m.start() - 14) : a + m.start() + 1]
        if head.endswith(".") and _ABBREV_END.search(head):
            continue
        cuts.add(at)
    ordered, label_end = [], -1
    for c in sorted(c for c in cuts if a <= c < b):  # a cut inside "Reason : " would part the label from its value
        if c in starts:
            label_end = starts[c][0]
        elif c <= label_end:
            continue
        ordered.append(c)
    ordered.append(b)
    for s, e in zip(ordered, ordered[1:]):
        labelled = False
        if s in starts:
            s2, labelled = starts[s]
            if s2 < e:
                s = s2
        if original[s:e].strip():
            yield s, e, labelled
_BULLET = re.compile(r"^\s*(?:[-*•]\s*|\(?[\dA-Za-z०-९]{1,2}[.)]\s+)")


def ranked_sentences(original: str) -> List[RankedSentence]:
    spans = _spans(original)
    ruled_out = _r._disclaimed_kinds(original, [(a, b) for a, b, _ in spans])
    texts = [_BULLET.sub("", re.sub(r"\s+", " ", original[a:b]).strip()) for a, b, _ in spans]
    out: List[RankedSentence] = []
    lone = [REFUSES.search(t) and CONCLUDES.search(t) and not (CAUSE.search(t)) for t in texts]
    for i, (a, b, labelled) in enumerate(spans):
        t = texts[i]
        if len(t) < 12 or len(_WORD.findall(t)) < 3 or _r._DISCLAIMS_GROUND.search(t) or t.endswith("?"):
            continue
        strength, kind = _r._strength(t)
        if kind in ruled_out:
            continue
        asked = i > 0 and texts[i - 1].endswith("?") and bool(_WHY.search(texts[i - 1]))
        standing = "\n" not in original[a:b].strip() and not original[max(0, a - 2) : a].strip() and not original[b : b + 2].strip()
        cause, joins, refuses = bool(CAUSE.search(t)), bool(JOINS.search(t)), bool(REFUSES.search(t))
        finding, explicit = bool(FINDING.search(t)), bool(EXPLICIT.search(t)) or labelled
        concludes = bool(CONCLUDES.search(t)) and (refuses or not (finding or strength))
        cites = bool(CLAUSE.search(t) or _r._CITES_CLAUSE.search(t))
        if _is_heading(t, standing) and not labelled:
            continue
        if (ADVICE.search(t) or _r._ADVICE.search(t)) and not explicit and not (cause and refuses and not ADVICE.match(t)):
            continue
        found_that = bool(_FOUND_THAT.search(t)) and (finding or bool(strength))
        if ROUTINE.search(t) and not (refuses and (cause or joins)) and not explicit and not found_that:
            continue
        if _CLAIM_MADE.search(t) and not (refuses or cause or explicit or found_that):
            continue
        score = min(strength, 3) * 0.5
        full = False
        if explicit:
            score += 3
            full = True
        if asked:
            score += 2
        if (cause or joins) and refuses:
            score += 2.5
            full = True
        elif cause:
            score += 0.75
        if finding:
            score += 1
            full = full or not concludes
            if THIS_CLAIM.search(t):
                score += 0.5
        elif strength and not cites:
            score += 1
            full = True
        if not concludes:
            # the next sentence that is not a recital of the clause draws the conclusion
            for j in (i + 1, i + 2):
                if j < len(texts) and lone[j]:
                    score += (1.5 if finding or strength else 0.5) * (1 if j == i + 1 else 0.75)
                    break
                if j < len(texts) and not CLAUSE.search(texts[j]):
                    break
        if concludes and not cause:
            score -= 2.5
            full = False
        if refuses and not (cause or joins or finding or strength or explicit):
            score -= 1
            full = False
        if cites and not (cause or joins or explicit):
            score -= 1.75
        elif (_r._POINTER.search(t) or _r._RECITES_RULE.search(t)) and not (cause or joins or explicit):
            score -= 0.75
        if _r._recites_claim(t):
            score -= 2
        if _NO_EXCUSE.search(t) and not refuses:
            score -= 1.5
        if _WHAT_WAS_ASKED.search(t) and not refuses and not finding:
            score -= 1
        if score <= 0 and (finding or strength) and cites:
            score, full = 0.1, False  # only cites or recites: offered, never named
        if score > 0:
            skip = _BULLET.match(original[a:b])
            out.append(RankedSentence(score, a + (skip.end() if skip else 0), b, t, full))
    return sorted(out, key=lambda r: (-r.score, r.start))
