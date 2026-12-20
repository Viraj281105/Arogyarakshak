"""The shared claim record: facts the person confirmed, one current value for each (ADR-041).

Revision ID: 0007_case_facts
Revises: 0006_dispute_letters
Create Date: 2026-12-20
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0007_case_facts'
down_revision: Union[str, None] = '0006_dispute_letters'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('kadi_case_facts',
    sa.Column('id', sa.String(), nullable=False),
    sa.Column('case_id', sa.String(), nullable=False),
    sa.Column('key', sa.String(length=40), nullable=False),
    sa.Column('value', sa.Text(), nullable=False),
    sa.Column('source', sa.String(length=20), nullable=False),
    sa.Column('quote', sa.Text(), nullable=True),
    sa.Column('confirmed_at', sa.DateTime(), nullable=False),
    sa.Column('replaced_at', sa.DateTime(), nullable=True),
    sa.CheckConstraint("source IN ('typed', 'insurer_letter')", name='ck_kadi_case_facts_source'),
    sa.CheckConstraint("quote IS NULL OR key IN ('stated_reason', 'clause_cited')", name='ck_kadi_case_facts_quote'),
    sa.ForeignKeyConstraint(['case_id'], ['kadi_cases.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('kadi_case_facts', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_kadi_case_facts_case_id'), ['case_id'], unique=False)
    op.create_index(
        'uq_kadi_case_facts_current', 'kadi_case_facts', ['case_id', 'key'], unique=True,
        sqlite_where=sa.text('replaced_at IS NULL'), postgresql_where=sa.text('replaced_at IS NULL'),
    )


def downgrade() -> None:
    op.drop_table('kadi_case_facts')
