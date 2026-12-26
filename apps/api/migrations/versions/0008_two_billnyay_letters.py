"""A case keeps its appeal to the insurer and its letter to the hospital (ADR-055).

Letters stored before this revision have no kind. A letter to the hospital is written by fixed code, so its
first line is one of the subjects below; every other stored letter is an appeal.

Revision ID: 0008_two_billnyay_letters
Revises: 0007_case_facts
Create Date: 2026-12-26
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0008_two_billnyay_letters'
down_revision: Union[str, None] = '0007_case_facts'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# As billnyay/bill_query_letter.py wrote them up to this revision. Do not change them here when the letter changes.
HOSPITAL_SUBJECTS = (
    "SUBJECT: Request for an itemised explanation of hospital charges above CGHS reference rates",
    "SUBJECT: Request for an explanation of the hospital bill",
    "विषय: CGHS संदर्भ दरों से अधिक अस्पताल शुल्कों का मदवार स्पष्टीकरण देने का अनुरोध",
    "विषय: अस्पताल के बिल के स्पष्टीकरण का अनुरोध",
    "विषय: CGHS संदर्भ दरांपेक्षा जास्त रुग्णालय शुल्कांचे बाबनिहाय स्पष्टीकरण देण्याची विनंती",
    "विषय: रुग्णालयाच्या बिलाचे स्पष्टीकरण देण्याची विनंती",
)


def upgrade() -> None:
    op.add_column('billnyay_appeals', sa.Column('kind', sa.String(length=32), nullable=True))
    letters = sa.table('billnyay_appeals', sa.column('kind', sa.String), sa.column('appeal_letter', sa.String))
    op.execute(letters.update().values(kind='insurer_denial_appeal'))
    op.execute(
        letters.update()
        .where(sa.or_(*(letters.c.appeal_letter.startswith(s) for s in HOSPITAL_SUBJECTS)))
        .values(kind='hospital_bill_query')
    )
    with op.batch_alter_table('billnyay_appeals', schema=None) as batch_op:
        batch_op.alter_column('kind', existing_type=sa.String(length=32), nullable=False)
        batch_op.drop_index('ix_billnyay_appeals_case_id')
        batch_op.create_unique_constraint('uq_billnyay_appeals_case_kind', ['case_id', 'kind'])
        batch_op.create_check_constraint(
            'ck_billnyay_appeals_kind', "kind IN ('insurer_denial_appeal', 'hospital_bill_query')")


def downgrade() -> None:
    # Only one letter fits: keep the one written last.
    op.execute(
        "DELETE FROM billnyay_appeals WHERE EXISTS (SELECT 1 FROM billnyay_appeals AS other "
        "WHERE other.case_id = billnyay_appeals.case_id AND (other.created_at > billnyay_appeals.created_at "
        "OR (other.created_at = billnyay_appeals.created_at AND other.id > billnyay_appeals.id)))"
    )
    with op.batch_alter_table('billnyay_appeals', schema=None) as batch_op:
        batch_op.drop_constraint('ck_billnyay_appeals_kind', type_='check')
        batch_op.drop_constraint('uq_billnyay_appeals_case_kind', type_='unique')
        batch_op.create_index('ix_billnyay_appeals_case_id', ['case_id'], unique=True)
        batch_op.drop_column('kind')
