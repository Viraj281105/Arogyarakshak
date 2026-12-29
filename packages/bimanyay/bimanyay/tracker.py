"""
BimaNyay Statutory SLA Grievance Timeline Tracker.

Computes milestones and statutory deadlines under:
1. The insurer's grievance officer - 14 days (IRDAI: "two weeks").
2. A complaint registered on IRDAI's Bima Bharosa portal - 14 days for the insurer to answer it ("two weeks").
3. Insurance Ombudsman Rules 2017 - 1 year (365 days) limitation period.
"""

from datetime import date, datetime, timedelta, timezone
from typing import List, Optional

from kadi.explanation import (
    EvidenceItem,
    Explanation,
    ProvenanceClass,
    RuleUsed,
    TrustState,
    Undetermined,
    fact,
)

from bimanyay.models import GrievanceTimelineEvent, GrievanceTrackerResponse
from bimanyay.timeline_i18n import t

# Where each period was read; files, pages and hashes are in data/legal_sources/README.md. The runtime does not check them again.
_SRC_GRO = (
    "IRDAI/PP&GR/CIR/MISC/117/9/2024 (5 September 2024), Section I, Part B, item VI.2(i): the insurer resolves a complaint "
    "within 14 days (read on irdai.gov.in 2026-12-27)"
)
_SRC_BIMA_BHAROSA = (
    "IRDAI policyholder site, policyholder.gov.in/web/guest/grievance-cell-cad: the insurer attends to a complaint registered on "
    "Bima Bharosa within two weeks (page of 2026-11-24, read 2026-12-27). IRDAI states no period for its own review."
)
_SRC_OMBUDSMAN = "Insurance Ombudsman Rules, 2017, rule 14(3)(b) (Council for Insurance Ombudsmen, text as amended to 09.11.2023, read 2026-12-27)"

GRO_DAYS = 14
OMBUDSMAN_YEAR_DAYS = 365
OMBUDSMAN_SOURCE = _SRC_OMBUDSMAN

_TIER_RULES = {
    "LEVEL_1_GRO": ("Insurer GRO must resolve within 14 days", GRO_DAYS, _SRC_GRO),
    "LEVEL_2_BIMA_BHAROSA": ("Insurer must answer a Bima Bharosa complaint within 14 days; counted here from the end of the GRO window", 14, _SRC_BIMA_BHAROSA),
    "LEVEL_3_OMBUDSMAN": ("Ombudsman complaint limitation of one year (365 days)", OMBUDSMAN_YEAR_DAYS, _SRC_OMBUDSMAN),
}


# India has no daylight saving, so a fixed +05:30 offset is exact (and needs no tz database in the container).
_IST = timezone(timedelta(hours=5, minutes=30))


def india_today() -> date:
    """Today's date in India. The server may run in UTC, where between 18:30 and 24:00 the date is still yesterday's in India."""
    return datetime.now(_IST).date()


def _explain_deadline(
    tier: str,
    deadline: date,
    status: str,
    *,
    start_date: date,
    start_date_read: bool,
    current_tier: str,
    today: date,
    reply_date: Optional[date] = None,
    language: str = "en",
) -> Explanation:
    name, days, source = _TIER_RULES[tier]
    after_gro = tier == "LEVEL_2_BIMA_BHAROSA"
    undetermined = [
        Undetermined(
            code="CLOCK_START_ASSUMED",
            reason=t("u_clock_start", language),
        ),
        Undetermined(
            code="CALENDAR_DAYS",
            reason=t("u_calendar_days", language),
        ),
    ]
    if not start_date_read:
        undetermined.insert(0, Undetermined(
            code="START_DATE_UNREADABLE",
            reason=t("u_start_unreadable", language),
        ))
    if after_gro:
        undetermined.append(Undetermined(
            code="ESCALATION_DATE_ASSUMED",
            reason=t("u_escalation", language),
        ))
    from_reply = tier == "LEVEL_3_OMBUDSMAN" and reply_date is not None
    if tier == "LEVEL_3_OMBUDSMAN":
        # The clock-start caveat is about the dispute start date, which this tier no longer
        # uses once the insurer's reply date is known.
        if from_reply:
            undetermined = [u for u in undetermined if u.code != "CLOCK_START_ASSUMED"]
        else:
            undetermined.append(Undetermined(
                code="REJECTION_DATE_NOT_USED",
                reason=t("u_rejection_not_used", language),
            ))
    if from_reply:
        basis = t("basis_reply", language, reply=reply_date.isoformat())
    else:
        basis = t("basis_gro" if after_gro else "basis_start", language)
    headline = t("headline", language, deadline=deadline.isoformat(), days=days, basis=basis)
    return Explanation(
        finding_type="BIMANYAY_DEADLINE",
        headline=headline,
        evidence=[
            EvidenceItem(
                label="Dispute start date",
                value=start_date.isoformat() if start_date_read else None,
                provenance=ProvenanceClass.USER_ENTERED if start_date_read else ProvenanceClass.NOT_RECORDED,
            ),
            EvidenceItem(label="Current escalation stage", value=current_tier, provenance=ProvenanceClass.USER_ENTERED),
            *(
                [EvidenceItem(label="Insurer's rejection or reply date", value=reply_date.isoformat(),
                              provenance=ProvenanceClass.USER_ENTERED)]
                if from_reply else []
            ),
        ],
        rules=[
            RuleUsed(
                kind="STATUTORY_PERIOD",
                name=name,
                source=source,
                facts=[
                    fact("Period (calendar days)", days),
                    fact("Specific clause", "rule 14(3)(b)" if tier == "LEVEL_3_OMBUDSMAN" else None),
                ],
            ),
            RuleUsed(
                kind="COMPUTATION",
                name="Deadline = " + ("insurer reply date" if from_reply else "GRO deadline" if after_gro else "start date")
                + f" + {days} days; status from stage and today's date",
                facts=[
                    fact("Deadline", deadline.isoformat()),
                    fact("Status", status),
                    fact("Date treated as today (server date)", today.isoformat()),
                ],
            ),
        ],
        trust=TrustState(
            code="RULE_COMPUTED",
            label=t("trust_label", language),
            detail=t("trust_detail", language),
        ),
        undetermined=undetermined,
    )


def calculate_grievance_timeline(
    insurer_name: str,
    date_initiated: str,
    claim_number: Optional[str] = None,
    current_tier: str = "LEVEL_1_GRO",
    insurer_reply_date: Optional[str] = None,
    language: str = "en",
    today: Optional[date] = None,
) -> GrievanceTrackerResponse:
    """
    Computes statutory escalation deadlines starting from the date the dispute was first raised.

    Args:
        insurer_name: Name of insurance provider
        date_initiated: Date dispute was registered (ISO format YYYY-MM-DD)
        claim_number: Unique insurance claim identifier
        current_tier: Current escalation level ('LEVEL_1_GRO', 'LEVEL_2_BIMA_BHAROSA', 'LEVEL_3_OMBUDSMAN')
        insurer_reply_date: Date of the insurer's rejection or reply (YYYY-MM-DD), optional. The
            Ombudsman's one-year limit runs from it (rule 14(3)(b)); without it the dispute
            start date is used and the result says the real deadline may be earlier.

    Returns:
        GrievanceTrackerResponse containing milestone deadlines and actionable instructions.
    """
    today = today or india_today()
    start_date_read = True
    try:
        init_date = datetime.strptime(date_initiated, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        init_date = today
        start_date_read = False

    reply_date: Optional[date] = None
    if insurer_reply_date:
        try:
            reply_date = datetime.strptime(insurer_reply_date, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            reply_date = None  # unreadable: fall back to the start date, and say so

    # Deadlines
    gro_deadline = init_date + timedelta(days=GRO_DAYS)
    bima_deadline = gro_deadline + timedelta(days=14)
    # Audit 2026-12-11 (REG-01): rule 14(3)(b) counts from the insurer's reply.
    ombudsman_deadline = (reply_date or init_date) + timedelta(days=OMBUDSMAN_YEAR_DAYS)

    def determine_status(deadline: date, tier_name: str) -> str:
        # A limitation period that has run out is overdue whatever stage the dispute is at.
        if tier_name == "LEVEL_3_OMBUDSMAN" and today > deadline:
            return "OVERDUE"
        if current_tier == tier_name:
            return "OVERDUE" if today > deadline else "ACTIVE"
        if tier_name == "LEVEL_1_GRO" and current_tier in ("LEVEL_2_BIMA_BHAROSA", "LEVEL_3_OMBUDSMAN"):
            return "COMPLETED"
        if tier_name == "LEVEL_2_BIMA_BHAROSA" and current_tier == "LEVEL_3_OMBUDSMAN":
            return "COMPLETED"
        return "PENDING"

    def explain(tier: str, deadline: date) -> Explanation:
        return _explain_deadline(
            tier, deadline, determine_status(deadline, tier),
            start_date=init_date, start_date_read=start_date_read, current_tier=current_tier, today=today,
            reply_date=reply_date, language=language,
        )

    events: List[GrievanceTimelineEvent] = [
        GrievanceTimelineEvent(
            tier="LEVEL_1_GRO",
            title=t("title_gro", language, insurer=insurer_name),
            deadline_date=gro_deadline.isoformat(),
            status=determine_status(gro_deadline, "LEVEL_1_GRO"),
            explanation=explain("LEVEL_1_GRO", gro_deadline),
            instructions=t("instr_gro", language)
        ),
        GrievanceTimelineEvent(
            tier="LEVEL_2_BIMA_BHAROSA",
            title=t("title_bima", language),
            deadline_date=bima_deadline.isoformat(),
            status=determine_status(bima_deadline, "LEVEL_2_BIMA_BHAROSA"),
            explanation=explain("LEVEL_2_BIMA_BHAROSA", bima_deadline),
            instructions=t("instr_bima", language)
        ),
        GrievanceTimelineEvent(
            tier="LEVEL_3_OMBUDSMAN",
            title=t("title_omb", language),
            deadline_date=ombudsman_deadline.isoformat(),
            status=determine_status(ombudsman_deadline, "LEVEL_3_OMBUDSMAN"),
            explanation=explain("LEVEL_3_OMBUDSMAN", ombudsman_deadline),
            # Rule citations verified 2026-09-13, 2026-12-20 and 2026-12-27 (rule 14(3)(a), 14(4)) against the
            # CIO consolidated text (cioins.co.in, "as amended till 09.11.2023") and G.S.R. 828(E).
            instructions=t("instr_omb", language)
            + t("instr_omb_earliest", language)
            + ("" if reply_date else t("instr_omb_no_reply", language))
            + (t("instr_omb_late", language) if today > ombudsman_deadline else "")
        )
    ]

    return GrievanceTrackerResponse(
        claim_number=claim_number,
        insurer_name=insurer_name,
        date_initiated=init_date.isoformat(),
        current_tier=current_tier,
        gro_deadline_days=14,
        bimabharosa_deadline_days=14,
        ombudsman_limitation_days=365,
        timeline_events=events
    )
