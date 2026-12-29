"""Finding the clause an insurer cites in the person's own policy (plan item I5, ADR-066). Shared Kadi layer: import from here."""

from kadi.policy_document.finder import find_clause
from kadi.policy_document.models import MAX_CLAUSE_CHARS, ClausePassage, PolicyClause, PolicyClauseResult
from kadi.policy_document.pages import PolicyPage, pages_from_text

__all__ = ["MAX_CLAUSE_CHARS", "ClausePassage", "PolicyClause", "PolicyClauseResult", "PolicyPage", "find_clause", "pages_from_text"]
