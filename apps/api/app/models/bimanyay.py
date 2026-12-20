"""BimaNyay: claim-denial disputes, grievances and their SLA timeline."""

from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    DateTime,
    Float,
    Boolean,
    ForeignKey,
    Text,
)

from app.database import Base


class BimaNyayCase(Base):
    """Represents an insurance claim dispute dossier.

    SEC-04: `case_id` optionally links this dispute record to a Kadi case (ADR-009's
    access-token-authorized case). Nullable — BimaNyay can still be used stand-alone
    (its own screen has no case-creation flow), but when a case_id IS supplied, the
    caller must hold that case's access token (app.case_auth) and consent
    (app.consent) before the record is created, and the record is cascade-deleted with
    its case (ondelete=CASCADE), exactly like every other module's case-linked data."""

    __tablename__ = "bimanyay_cases"

    id = Column(String, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("kadi_cases.id", ondelete="CASCADE"), nullable=True, index=True)
    # ADR-026: the signed-in account that created this record without a case link, so
    # account deletion erases it too. NULL for guest use and for case-linked records
    # (those go with their case through purge_case).
    owner_user_id = Column(String, ForeignKey("kadi_users.id"), nullable=True, index=True)
    policy_number = Column(String, index=True, nullable=False)
    insurer_name = Column(String, index=True, nullable=False)
    policy_age_years = Column(Float, default=0.0)
    claimed_amount = Column(Float, default=0.0)
    denied_amount = Column(Float, default=0.0)
    denial_category = Column(String, nullable=False)
    denial_reason_raw = Column(String, nullable=False)
    diagnosis = Column(String, nullable=False)
    outcome = Column(String(30), nullable=True)  # GROUNDS_FOUND, NEEDS_MORE_INFORMATION, NO_GROUNDS_FOUND
    # Written before ADR-033 only; kept so earlier rows are not altered.
    is_wrongful = Column(Boolean, nullable=True)
    reversal_probability = Column(Float, nullable=True)
    primary_grounds = Column(String, nullable=True)
    # The drafts as shown, kept only for a case-linked record so the claim pack can carry them.
    gro_letter = Column(Text, nullable=True)
    bima_bharosa_text = Column(Text, nullable=True)
    ombudsman_statement = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class BimaNyayGrievance(Base):
    """Represents a multi-tier statutory grievance tracking record.

    SEC-04: same optional case_id linkage as BimaNyayCase above."""

    __tablename__ = "bimanyay_grievances"

    id = Column(String, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("kadi_cases.id", ondelete="CASCADE"), nullable=True, index=True)
    # ADR-026: the signed-in account that created this record without a case link, so
    # account deletion erases it too. NULL for guest use and for case-linked records
    # (those go with their case through purge_case).
    owner_user_id = Column(String, ForeignKey("kadi_users.id"), nullable=True, index=True)
    claim_number = Column(String, index=True, nullable=True)
    insurer_name = Column(String, index=True, nullable=False)
    current_tier = Column(String, default="LEVEL_1_GRO")
    date_initiated = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class BimaNyayTimelineEvent(Base):
    """Milestone event in the grievance escalation SLA tracker."""

    __tablename__ = "bimanyay_timeline_events"

    id = Column(String, primary_key=True, index=True)
    grievance_id = Column(String, ForeignKey("bimanyay_grievances.id", ondelete="CASCADE"), nullable=False)
    tier = Column(String, nullable=False)
    title = Column(String, nullable=False)
    deadline_date = Column(String, nullable=False)
    status = Column(String, default="PENDING")
    instructions = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
