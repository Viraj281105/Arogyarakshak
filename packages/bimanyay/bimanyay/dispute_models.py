"""
What a dispute needs to know after the first complaint, and what it gives back (plan item I6, ADR-076).

The person says what the insurer answered and when. Nothing here is read from a document. A fact that is missing stays
missing: it becomes a question, never a guess.
"""

from datetime import date
from typing import Annotated, List, Literal, Optional

from pydantic import BaseModel, Field, StringConstraints, field_validator, model_validator

from bimanyay.models import ClaimDenialInput
from bimanyay.tracker import india_today

InsurerAnswer = Literal["NOTHING_YET", "REFUSED", "PART_PAID", "PAID", "ASKED_FOR_PAPERS"]

State = Literal[
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
    "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha",
    "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir",
    "Ladakh", "Lakshadweep", "Puducherry",
]

MAX_PAPERS = 30
MAX_PAPER_CHARS = 200
PaperKey = Annotated[str, StringConstraints(max_length=MAX_PAPER_CHARS + 20)]


class DisputeInput(BaseModel):
    earlier: ClaimDenialInput = Field(..., description="The facts the first complaint was based on.")
    now: ClaimDenialInput = Field(..., description="The newest facts. The same as `earlier` when the insurer gave nothing new.")
    complaint_sent_on: Optional[str] = Field(
        None, description="Date the person sent the written complaint to the insurer (YYYY-MM-DD). Null: not sent, or not known."
    )
    answer: InsurerAnswer = Field("NOTHING_YET", description="What the insurer answered to that complaint, as the person says.")
    answer_on: Optional[str] = Field(None, description="Date the person received the answer (YYYY-MM-DD). Needed for every answer except NOTHING_YET.")
    new_reason: Optional[bool] = Field(None, description="REFUSED or PART_PAID: whether the insurer gave another reason than before. Null: not said.")
    papers_asked_for: List[str] = Field(default_factory=list, max_length=MAX_PAPERS, description="ASKED_FOR_PAPERS: the papers, as the insurer's message names them.")
    papers_wanted_by: Optional[str] = Field(None, description="ASKED_FOR_PAPERS: the date the insurer's message gives (YYYY-MM-DD). It may lie ahead.")
    papers_held: List[PaperKey] = Field(default_factory=list, max_length=2 * MAX_PAPERS, description="Keys of the papers the person says they have.")
    court_case: Optional[bool] = Field(None, description="Whether a court, consumer commission or arbitrator has or had the same matter. Null: not said.")
    state: Optional[State] = Field(None, description="State or union territory where the person lives. Used for the Ombudsman's office only, never stored.")

    @field_validator("complaint_sent_on", "answer_on", "papers_wanted_by", mode="before")
    @classmethod
    def _blank_is_not_given(cls, value):
        return None if isinstance(value, str) and not value.strip() else value

    @field_validator("complaint_sent_on", "answer_on", "papers_wanted_by")
    @classmethod
    def _real_date(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            parsed = None
        if parsed is None or parsed.isoformat() != value or not 2000 <= parsed.year <= 2100:
            raise ValueError("Use a real calendar date in the form YYYY-MM-DD.")
        return value

    @field_validator("complaint_sent_on", "answer_on")
    @classmethod
    def _already_happened(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and date.fromisoformat(value) > india_today():
            raise ValueError("This date is in the future. Enter it once it has happened.")
        return value

    @field_validator("papers_asked_for")
    @classmethod
    def _short_names(cls, value: List[str]) -> List[str]:
        names = list(dict.fromkeys(" ".join(name.split()) for name in value if name.strip()))
        if any(len(name) > MAX_PAPER_CHARS for name in names):
            raise ValueError(f"Name each paper in {MAX_PAPER_CHARS} characters or fewer.")
        return names

    @model_validator(mode="after")
    def _facts_fit_together(self) -> "DisputeInput":
        a, b = self.earlier, self.now
        if (a.policy_number.strip(), a.insurer_name.strip().lower()) != (b.policy_number.strip(), b.insurer_name.strip().lower()):
            raise ValueError("The earlier and the newest facts must be for the same policy and insurer.")
        if self.answer == "NOTHING_YET":
            if self.answer_on:
                raise ValueError("There is a date for the insurer's answer. Say what the answer was.")
            return self
        if not self.complaint_sent_on:
            raise ValueError("Enter the date you sent your complaint: the insurer's answer is counted as an answer to it.")
        if not self.answer_on:
            raise ValueError("Enter the date you received the insurer's answer.")
        if self.answer_on < self.complaint_sent_on:
            raise ValueError("The insurer's answer cannot be older than your complaint. Its first letter is not an answer to the complaint.")
        if self.answer in ("REFUSED", "PART_PAID") and b.denied_or_deducted_amount <= 0:
            raise ValueError("The amount still refused is 0. If the insurer paid everything, choose that answer.")
        if self.answer in ("REFUSED", "PART_PAID") and self.new_reason and not reason_changed(a, b):
            raise ValueError("Type the insurer's new reason, or say that the reason is the same.")
        return self


def reason_changed(earlier: ClaimDenialInput, now: ClaimDenialInput) -> bool:
    """The words or the type of the refusal differ. Capital letters, spaces and a final stop do not count."""
    def plain(text: str) -> str:
        return " ".join(text.lower().split()).rstrip(".। ")

    return plain(earlier.denial_reason_raw) != plain(now.denial_reason_raw) or earlier.denial_category != now.denial_category


StepKind = Literal[
    "SEND_COMPLAINT", "WAIT_FOR_INSURER", "BIMA_BHAROSA", "SEND_PAPERS", "SAY_IF_REASON_IS_NEW", "ANSWER_NEW_REASON",
    "ANSWER_QUESTIONS", "SEND_REPAYMENT_CLAIM", "OMBUDSMAN", "OMBUDSMAN_LATE", "OTHER_CASE_RUNNING", "CHECK_PAYMENT",
]
LetterKind = Literal["COMPLAINT", "BIMA_BHAROSA", "INSURER_REPLY", "OMBUDSMAN_STATEMENT"]
ConditionState = Literal["met", "not_met", "unknown", "note"]
Verdict = Literal["CONDITIONS_MET", "NOT_YET", "NEEDS_ANSWERS", "LATE", "CANNOT", "NOTHING_LEFT"]
DisputeQuestion = Literal["complaint_sent_on", "new_reason", "court_case", "repayment_claim_sent", "state"]


class DisputeStep(BaseModel):
    kind: StepKind
    title: str
    why: str
    on: Optional[str] = Field(None, description="The date of this step (YYYY-MM-DD). Null when no source gives one.")
    on_means: Optional[str] = Field(None, description="What the date is: the end of a period, or the first day something is possible.")


class DisputeLetter(BaseModel):
    kind: LetterKind
    text: str


class NewReason(BaseModel):
    """A reason the insurer gave only in its answer. It is kept beside the first one, never in its place."""
    first: str
    now: str
    looks_like: List[str] = Field(default_factory=list, description="Types of rejection the new words read like, when the chosen type is not among them.")


class PaperItem(BaseModel):
    key: str
    what: str
    from_whom: str
    how_to_get: str
    held: bool = Field(..., description="Only true when the person said they have it.")


class OmbudsmanCondition(BaseModel):
    key: str
    state: ConditionState
    text: str
    rule: str


class OmbudsmanCheck(BaseModel):
    """Whether the Rules' own conditions are met on what the person said. The Ombudsman's office decides."""
    verdict: Verdict
    summary: str
    conditions: List[OmbudsmanCondition]
    opens_on: Optional[str] = Field(None, description="First day a complaint is possible, when only time is missing.")
    file_by: Optional[str] = Field(None, description="Last day of the one year in rule 14(3)(b).")
    safer_by: Optional[str] = Field(None, description="An earlier day, if the year is counted from the first letter or from the complaint.")
    safer_note: Optional[str] = None
    source: str


OfficeStatus = Literal["STATE_NOT_GIVEN", "ONE_OFFICE", "SPLIT", "NOT_ON_LIST"]


class OmbudsmanOffice(BaseModel):
    centre: str
    part_of_state: Optional[str] = Field(None, description="The part of the state it covers, in the words of the official list. Null: all of it.")
    address: str
    phone: str
    email: str
    area_list_url: Optional[str] = Field(None, description="The official list of wards and areas, where there is one.")
    source_url: str
    read_on: str


class OfficeAnswer(BaseModel):
    status: OfficeStatus
    text: str
    offices: List[OmbudsmanOffice] = Field(default_factory=list)
    official_page: str
    read_on: str = Field(..., description="The day the official page was read (YYYY-MM-DD). Offices move: check the page.")


class HearingSection(BaseModel):
    heading: str
    lines: List[str]


class HearingNotes(BaseModel):
    """One page for the person's own use: facts they checked, and questions they may be asked. No advice and no promise."""
    title: str
    about: str
    sections: List[HearingSection]
    footer: str


class DisputePlan(BaseModel):
    """One next step, its letter and papers, and whether the Ombudsman can take the case."""
    step: DisputeStep
    questions: List[DisputeQuestion] = Field(default_factory=list, description="What the person still has to say, first one first.")
    letters: List[DisputeLetter] = Field(
        default_factory=list,
        description="The letter of this step first, then any other that is already possible. Empty when none is due, or a question comes first.",
    )
    new_reason: Optional[NewReason] = None
    changes: List[str] = Field(default_factory=list, description="What differs from the first complaint, from the facts only.")
    no_longer_relied_on: List[str] = Field(default_factory=list, description="Provisions the first complaint used that the newest facts no longer support.")
    papers: List[PaperItem]
    ombudsman: OmbudsmanCheck
    office: OfficeAnswer
    hearing: Optional[HearingNotes] = Field(None, description="Notes for a hearing, to print. Null while the Ombudsman cannot take the case, or a question is open.")
