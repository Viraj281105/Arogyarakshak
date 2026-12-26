"""
BillNyay: every point a person can put in the letter to the hospital, as one list with the biggest first (ADR-054).

A point is a line above the CGHS reference, a line CGHS counts in another charge, a finding of `bill_checks`, an operation
above its package rate, or a line that was compared with nothing. The last kind is never suggested: only the person can say
whether they know what it was for. A line at or below the reference has no point,
and neither has an operation that is asked about together with its package.
"""

from dataclasses import dataclass
from typing import Iterable, List, Literal, Optional, Sequence

from pydantic import BaseModel

from billnyay.bill_checks import BillFinding
from billnyay.package_view import PackageView, worth_asking


@dataclass(frozen=True)
class AuditedLine:
    line_id: Optional[str]
    item_name: str
    charged: float
    reference: Optional[float]
    status: str


class BillQuestion(BaseModel):
    # Made from what the point is about, so it stays the same when the audit is run again.
    id: str
    about: Literal["line", "finding", "package"]
    # Its place in `audit_items`, in the findings of `bill_checks`, or in `packages` of the same audit.
    index: int
    # The money the point is about. It is not what the person would get back.
    amount: float
    suggested: bool


def _finding_id(finding: BillFinding) -> str:
    about = finding.lines[0].line_id if finding.lines else f"{finding.document}:{finding.stated_total}"
    return f"{finding.kind}:{about}"


def _finding_amount(finding: BillFinding) -> float:
    if finding.kind == "total_differs":
        return finding.difference or 0.0
    if finding.kind == "repeated_line":  # the first one is not in question
        return finding.lines_total - finding.lines[0].charged
    return finding.lines_total


def _line_question(index: int, line: AuditedLine) -> Optional[BillQuestion]:
    if not line.line_id or line.charged <= 0 or line.status == "within_benchmark":
        return None
    over = line.charged - (line.reference or 0) if line.status == "overcharged" else line.charged
    return BillQuestion(
        id=f"line:{line.line_id}", about="line", index=index, amount=round(over, 2), suggested=line.status != "not_benchmarked",
    )


def list_questions(
    lines: Iterable[AuditedLine], findings: Sequence[BillFinding], packages: Sequence[PackageView]
) -> List[BillQuestion]:
    """The points in the order to show them: those worth asking first, and the biggest amount first."""
    worth = worth_asking(packages, findings)
    # Its package question names the operation, its price and its rate already.
    operations = {operation.line_id for view in worth for operation in view.operations}
    asked = [q for q in (_line_question(n, line) for n, line in enumerate(lines) if line.line_id not in operations) if q]
    asked += [
        BillQuestion(id=_finding_id(f), about="finding", index=n, amount=round(_finding_amount(f), 2), suggested=True)
        for n, f in enumerate(findings)
    ]
    asked += [
        BillQuestion(id=f"package:{p.operations[0].line_id}", about="package", index=n, amount=round(p.difference or 0, 2), suggested=True)
        for n, p in enumerate(packages) if any(p is w for w in worth)
    ]
    return sorted(asked, key=lambda q: (not q.suggested, -q.amount))
