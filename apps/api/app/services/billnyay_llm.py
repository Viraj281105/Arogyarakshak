"""
LLM client for BillNyay's appeal pipeline, and its deterministic offline fallback.

Moved out of ``app.api.v1.endpoints.billnyay`` (restructuring, 2026-10): an outbound HTTP
adapter and canned templates are infrastructure, not routing. Every agent in
``packages/billnyay/billnyay/agents`` receives one of these clients as ``client`` and calls
``client.generate(...)``; ``used_fallback`` tells callers whether anything was actually read
from the document. ``llm_client()`` picks the live client when GROQ_API_KEY is set.
"""

import json
import logging
from typing import Optional

from app.config import settings
from kadi.llm import (
    LlmRequest,
    PromptVersion,
    ResilientLlmClient,
    TokenBudget,
    default_runtime,
    register_prompt_version,
)
from kadi.privacy.redaction import redact_pii

logger = logging.getLogger("arogyarakshak.api.billnyay")

# WS2 (ADR-024): bounded labels for the observer/shadow statistics, one per agent. The
# agents' system prompts vary per call (language, judge critique), so they carry explicit
# versions — bump one when that agent's prompt changes meaningfully.
_AGENT_PROMPTS = {
    "auditor agent": register_prompt_version(PromptVersion("billnyay.auditor", "1")),
    "clinician agent": register_prompt_version(PromptVersion("billnyay.clinician", "2")),
    "barrister agent": register_prompt_version(PromptVersion("billnyay.barrister", "4")),
}
_GENERIC_PROMPT = register_prompt_version(PromptVersion("billnyay.generic", "1"))


def _prompt_for(system: str) -> PromptVersion:
    sys_text = (system or "").lower()
    for marker, version in _AGENT_PROMPTS.items():
        if marker in sys_text:
            return version
    return _GENERIC_PROMPT


class GroqClient:
    """Configured Groq Cloud inference client using settings.groq_model.

    The HTTP call goes through ``kadi.llm.ResilientLlmClient`` (timeout, retries, circuit
    breaker, optional fallback model, observer events). ``token_budget`` is this pipeline
    run's token budget (``llm_client()`` creates one per run when
    LLM_CASE_TOKEN_BUDGET > 0)."""

    def __init__(self, api_key: str, model: str, token_budget: Optional[TokenBudget] = None):
        self.api_key = api_key
        self.model = model
        self.token_budget = token_budget
        # Set when a live call fails and this instance silently served a canned
        # fallback response instead. Callers must check this before claiming any
        # fact drawn from that response was actually extracted from the document.
        self.used_fallback = False

    def generate(self, prompt: str, system: str = "", **kwargs) -> str:
        # Only request a JSON response format when the calling agent actually wants
        # JSON. The Barrister Agent emits prose; forcing json_object on it would make
        # Groq return a JSON envelope instead of an appeal letter.
        json_mode = kwargs.get("json_mode", True)
        version = _prompt_for(system)
        request = LlmRequest(
            system=system or "You are an expert healthcare auditor.",
            # Agent prompts quote the document: identifiers are masked before they leave.
            prompt=redact_pii(prompt),
            kind=version.name,
            prompt_version=version,
            temperature=kwargs.get("temperature", 0.0),
            max_tokens=kwargs.get("max_tokens", 1024),
            json_mode=json_mode,
            timeout_s=12,
            budget=self.token_budget,
        )
        try:
            return ResilientLlmClient(api_key=self.api_key, model=self.model).complete(request).text
        except Exception as e:
            # Type only: an exception message can quote provider output or prompt text.
            logger.warning("[GroqClient] Cloud inference call failed (%s). Falling back.", type(e).__name__)
            self.used_fallback = True
            return GroqClientFallback().generate(prompt, system=system, **kwargs)


# Offline, nothing was read from the document, so nothing is returned as read. It used to hold an invented
# code and clause ("DEN-999", "Section 4.1 Room limit exclusions"), which reached letters as the insurer's
# own reason whenever the live call failed.
_FALLBACK_DENIAL_JSON = json.dumps(
    {
        "denial_code": "",
        "insurer_reason_snippet": "",
        "policy_clause_text": "",
        "procedure_denied": "",
        "confidence_score": 0.0,
        "raw_evidence_chunks": [],
    }
)

_FALLBACK_CLINICAL_JSON = json.dumps(
    {
        "root": [
            {
                "article_title": "Clinical Standard of Care for Inpatient Hospitalisation",
                "summary_of_finding": (
                    "Established clinical guidelines support inpatient admission where an active "
                    "line of treatment and continuous monitoring are documented. General clinical "
                    "reasoning — not a cited source."
                ),
                # P1-7: was a hardcoded fake PMID presented as a real citation in every
                # offline-mode appeal letter. This system has no PubMed/NCBI lookup, so
                # an invented identifier here is exactly the kind of fabricated,
                # checkable-looking fact the no-fabrication principle forbids. Null,
                # always — clinician.py's _strip_unverifiable_citations() also strips
                # this defensively even if a future edit reintroduces a value here.
                "pubmed_id": None,
            },
            {
                "article_title": "Medical Necessity Determination in Acute Care Admissions",
                "summary_of_finding": (
                    "Treating-physician documentation of an active line of treatment is the accepted "
                    "determinant of medical necessity for inpatient care. General clinical reasoning "
                    "— not a cited source."
                ),
                "pubmed_id": None,
            },
        ]
    }
)

# The standard letter. It is sent when there is no AI draft, or when the AI draft carried a detail that is in
# no source, so it may state nothing about the case: no treatment, no medical conclusion, no amount. The two
# references were read on irdai.gov.in (law_library.json; ADR-033 for paragraph 17). The thirty days are the
# insured's own request (REG-02).
_FALLBACK_APPEAL_LETTER = """SUBJECT: Formal Notice of Representation and Appeal Against Claim Rejection / Reduction

To the Grievance Redressal Officer,

Dear Sir / Madam,

RECITALS
I ask you to review the rejection / reduction communicated in respect of the captioned claim. I dispute that
decision and request a written reply with its full basis.

SECTION I - CLINICAL JUSTIFICATION AND MEDICAL NECESSITY
If the decision rests on medical necessity or on the nature of the treatment, please state the clinical
basis, the records relied on and who reviewed them. I will attach the hospital's records of the treatment.

SECTION II - STATUTORY AND IRDAI REGULATORY PROVISIONS
Please name the specific policy term relied on, and confirm that the Claims Review Committee approved the
decision (IRDAI Master Circular on Health Insurance Business, IRDAI/HLT/CIR/PRO/84/5/2024, paragraph 17(a)
and paragraph 17(b)). If an exclusion is relied on, its wording must be specific and unambiguous (IRDAI
Guidelines on Standardization of Exclusions, IRDAI/HLT/REG/CIR/177/09/2019, Chapter VI, Clause 4).

SECTION III - FORMAL DEMAND AND TIMELINE FOR REVERSAL
I request that the claim be reassessed and the admissible amount paid, and ask for a written reply within
thirty (30) days of this letter. If I am not satisfied with the reply, I may take the matter to the IRDAI
Bima Bharosa portal and the Insurance Ombudsman.

Yours faithfully,
The Insured
"""

# Hindi and Marathi versions of the same letter (#39). MACHINE-WRITTEN, not reviewed by a native speaker.
_FALLBACK_APPEAL_LETTER_HI = """विषय: दावा अस्वीकृति / कटौती के विरुद्ध औपचारिक प्रतिनिधित्व एवं अपील

शिकायत निवारण अधिकारी के नाम,

महोदय / महोदया,

प्रस्तावना
उल्लिखित दावे के संबंध में सूचित अस्वीकृति / कटौती की समीक्षा का अनुरोध है। मैं इस निर्णय से असहमत हूँ और
इसके पूरे आधार सहित लिखित उत्तर चाहता/चाहती हूँ।

खंड I - चिकित्सीय औचित्य एवं चिकित्सा आवश्यकता
यदि निर्णय चिकित्सा आवश्यकता या उपचार के स्वरूप पर आधारित है, तो कृपया उसका चिकित्सीय आधार, देखे गए अभिलेख
और समीक्षा करने वाले का विवरण दें। मैं उपचार से जुड़े अस्पताल के अभिलेख संलग्न करूँगा/करूँगी।

खंड II - सांविधिक एवं IRDAI विनियामक प्रावधान
कृपया पॉलिसी की वह विशिष्ट शर्त बताएँ जिस पर निर्णय आधारित है, और पुष्टि करें कि दावा समीक्षा समिति ने इसे
स्वीकृति दी थी (IRDAI Master Circular on Health Insurance Business, IRDAI/HLT/CIR/PRO/84/5/2024, पैरा 17(a) और
पैरा 17(b))। यदि किसी अपवर्जन का सहारा लिया गया है, तो उसकी भाषा विशिष्ट और स्पष्ट होनी चाहिए (IRDAI Guidelines on
Standardization of Exclusions, IRDAI/HLT/REG/CIR/177/09/2019, Chapter VI, Clause 4)।

खंड III - औपचारिक माँग एवं समयसीमा
कृपया दावे का पुनर्मूल्यांकन कर देय राशि का भुगतान करें और इस पत्र से तीस (30) दिनों के भीतर लिखित उत्तर दें।
उत्तर से संतुष्ट न होने पर मैं यह मामला IRDAI बीमा भरोसा पोर्टल और बीमा लोकपाल के पास ले जा सकता/सकती हूँ।

भवदीय,
पॉलिसीधारक
"""

_FALLBACK_APPEAL_LETTER_MR = """विषय: दावा नकार / कपातीविरुद्ध औपचारिक निवेदन आणि अपील

तक्रार निवारण अधिकारी यांना,

महोदय / महोदया,

प्रस्तावना
संबंधित दाव्याबाबत कळवलेल्या नकाराचा / कपातीचा पुनर्विचार करावा ही विनंती. मला हा निर्णय मान्य नाही आणि
त्याच्या पूर्ण आधारासह लेखी उत्तर हवे आहे.

विभाग I - वैद्यकीय औचित्य आणि वैद्यकीय गरज
निर्णय वैद्यकीय गरजेवर किंवा उपचाराच्या स्वरूपावर आधारित असल्यास, कृपया त्याचा वैद्यकीय आधार, पाहिलेल्या नोंदी
आणि पुनरावलोकन कोणी केले हे कळवावे. उपचारांच्या रुग्णालयातील नोंदी मी सोबत जोडेन.

विभाग II - वैधानिक आणि IRDAI नियामक तरतुदी
निर्णय ज्या विशिष्ट पॉलिसी अटीवर आधारित आहे ती कृपया सांगावी, आणि दावा पुनरावलोकन समितीने त्याला मान्यता दिली
होती याची खात्री द्यावी (IRDAI Master Circular on Health Insurance Business, IRDAI/HLT/CIR/PRO/84/5/2024, परिच्छेद 17(a)
आणि परिच्छेद 17(b)). वगळणी कलमाचा आधार घेतला असल्यास त्याची भाषा विशिष्ट आणि स्पष्ट असावी (IRDAI Guidelines on
Standardization of Exclusions, IRDAI/HLT/REG/CIR/177/09/2019, Chapter VI, Clause 4).

विभाग III - औपचारिक मागणी आणि कालमर्यादा
कृपया दाव्याचे पुनर्मूल्यांकन करून देय रक्कम द्यावी आणि या पत्रापासून तीस (30) दिवसांच्या आत लेखी उत्तर द्यावे.
उत्तराने समाधान न झाल्यास मी हे प्रकरण IRDAI विमा भरोसा पोर्टल आणि विमा लोकपाल यांच्याकडे नेऊ शकतो/शकते.

आपला विश्वासू,
पॉलिसीधारक
"""

_FALLBACK_APPEAL_LETTERS = {
    "en": _FALLBACK_APPEAL_LETTER,
    "hi": _FALLBACK_APPEAL_LETTER_HI,
    "mr": _FALLBACK_APPEAL_LETTER_MR,
}


def standard_appeal_letter(language: str) -> str:
    """The standard letter in ``language``: it asks for reasons and states nothing about the case."""
    return _FALLBACK_APPEAL_LETTERS.get((language or "en").lower(), _FALLBACK_APPEAL_LETTER)


class GroqClientFallback:
    """Deterministic offline stand-in used when GROQ_API_KEY is not configured.

    Each agent in the pipeline expects a different response shape. Returning the
    Auditor's JSON to every caller (the previous behaviour) made the Barrister emit a
    JSON blob as its "appeal letter", so the fallback is dispatched per agent using the
    system instruction each agent sends.

    Every response here (including `_FALLBACK_DENIAL_JSON`) is a canned template, not
    anything read from the user's document. `used_fallback` lets callers tell the two
    apart instead of trusting that a parseable response means real extraction happened.
    """

    used_fallback = True

    def generate(self, prompt: str, system: str = "", **kwargs) -> str:
        sys_text = (system or "").lower()
        json_mode = kwargs.get("json_mode", True)

        if "clinician agent" in sys_text:
            logger.warning("[GroqClientFallback] Returning fallback clinical evidence.")
            return _FALLBACK_CLINICAL_JSON

        if "barrister agent" in sys_text or not json_mode:
            language = (kwargs.get("language") or "en").lower()
            letter = standard_appeal_letter(language)
            logger.warning("[GroqClientFallback] Returning fallback appeal letter (language=%s).", language)
            return letter

        logger.warning("[GroqClientFallback] Returning fallback denial JSON block.")
        return _FALLBACK_DENIAL_JSON


def llm_client():
    """The live Groq client when GROQ_API_KEY is configured, else the offline fallback.

    Called once per BillNyay pipeline run (one case), so the token budget created here is
    the budget shared by every agent in that run — not a lifetime per-case budget
    (LLM_CASE_TOKEN_BUDGET; 0 or
    unset = unlimited)."""
    if settings.groq_api_key:
        limit = default_runtime().config.case_token_budget
        return GroqClient(
            api_key=settings.groq_api_key,
            model=settings.groq_model,
            token_budget=TokenBudget(limit) if limit > 0 else None,
        )
    return GroqClientFallback()
