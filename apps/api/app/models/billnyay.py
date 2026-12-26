"""BillNyay: written, signed letters."""

from datetime import datetime
from sqlalchemy import (
    CheckConstraint,
    Column,
    String,
    DateTime,
    ForeignKey,
    LargeBinary,
    UniqueConstraint,
)

from app.database import Base


class BillNyayAppeal(Base):
    """A letter, its compiled PDF and integrity signature (#66): the appeal to the insurer
    or the letter to the hospital (ADR-055).

    The appeal letter is LLM-drafted (or template-fallback) and can differ between
    calls to POST .../appeal, so the PDF download and integrity verification must
    render/check the exact bytes generated at draft time — not a value regenerated
    later, which could silently differ. One row per case and kind; writing it again replaces it.
    """

    __tablename__ = "billnyay_appeals"
    __table_args__ = (
        UniqueConstraint("case_id", "kind", name="uq_billnyay_appeals_case_kind"),
        CheckConstraint("kind IN ('insurer_denial_appeal', 'hospital_bill_query')", name="ck_billnyay_appeals_kind"),
    )

    id = Column(String, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("kadi_cases.id", ondelete="CASCADE"), nullable=False)
    kind = Column(String(32), nullable=False)
    appeal_letter = Column(String, nullable=False)
    pdf_bytes = Column(LargeBinary, nullable=False)
    sha256_hash = Column(String, nullable=False)
    hmac_signature = Column(String, nullable=False)
    # When this text was written: set again when the letter is written again, not when its annex changes.
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
