"""
What was found in a policy document (ADR-066).

  * ``found``     -> exactly one clause;
  * ``several``   -> the reference fits two or more places, each given, none chosen;
  * ``mismatch``  -> the number and the title (or code, or section) of the letter do not lead to the same clause;
  * ``not_found`` -> no clause, and why.

Headings and passages are words of the document, never a summary. ``finder`` checks each one against its page before it is returned.
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field, model_validator

MAX_CLAUSE_CHARS = 6000

MatchedBy = Literal["number", "title", "code"]
NotFoundReason = Literal["reference_not_understood", "not_there", "only_mentioned", "part_not_found", "columns_mixed"]


class ClausePassage(BaseModel):
    """An unbroken piece of one page. A clause that runs over a page has one for each page."""

    page: Optional[int] = Field(None, description="Page of the file, counted from 1. Null when the text came without pages.")
    text: str


class PolicyClause(BaseModel):
    number: str = Field(..., description="The number or code of the clause, written in plain digits.")
    heading: str = Field(..., description="The start of the clause as the policy prints it: number and title.")
    under: Optional[str] = Field(None, description="Heading of the section or clause this one stands in.")
    passages: List[ClausePassage] = Field(..., min_length=1)
    matched_by: List[MatchedBy] = Field(..., min_length=1)
    end_unsure: bool = Field(False, description="The clause may go on after the last passage.")
    cut_short: bool = Field(False, description="The clause is longer than what is returned here.")


class PolicyClauseResult(BaseModel):
    status: Literal["found", "several", "mismatch", "not_found"]
    clauses: List[PolicyClause] = []
    reason: Optional[NotFoundReason] = Field(None, description="Why nothing was found; null otherwise.")
    mentioned_on: List[int] = Field([], description="Pages worth reading by hand: the number is written there, or the page could not be read in order.")
    more: int = Field(0, description="Further places that fit and are not listed.")
    title_not_compared: bool = Field(False, description="The letter gives a title that could not be compared with the policy's, for example in another language.")

    @model_validator(mode="after")
    def _status_matches_content(self) -> "PolicyClauseResult":
        least, most = {"found": (1, 1), "not_found": (0, 0), "several": (2, None), "mismatch": (1, None)}[self.status]
        if len(self.clauses) < least or (most is not None and len(self.clauses) > most):
            raise ValueError(f"{self.status} does not fit {len(self.clauses)} clause(s)")
        if (self.reason is not None) != (self.status == "not_found"):
            raise ValueError("a reason goes with not_found, and only with it")
        return self
