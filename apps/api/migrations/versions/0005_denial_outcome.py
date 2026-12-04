"""The denial check's outcome replaces a wrongful flag and a hand-assigned score (ADR-033).

The old columns stay, nullable and no longer written, so earlier rows keep what they recorded.

Revision ID: 0005_denial_outcome
Revises: 0004_case_actions
Create Date: 2026-11-25
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0005_denial_outcome'
down_revision: Union[str, None] = '0004_case_actions'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('bimanyay_cases', schema=None) as batch_op:
        batch_op.add_column(sa.Column('outcome', sa.String(length=30), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table('bimanyay_cases', schema=None) as batch_op:
        batch_op.drop_column('outcome')
