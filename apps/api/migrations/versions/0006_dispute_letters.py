"""Keep the dispute letters drafted for a case, so the claim pack can carry them (audit 2026-12-19, D12).

Filled only for records linked to a case; they are deleted with it.

Revision ID: 0006_dispute_letters
Revises: 0005_denial_outcome
Create Date: 2026-12-20
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0006_dispute_letters'
down_revision: Union[str, None] = '0005_denial_outcome'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

COLUMNS = ('gro_letter', 'bima_bharosa_text', 'ombudsman_statement')


def upgrade() -> None:
    with op.batch_alter_table('bimanyay_cases', schema=None) as batch_op:
        for name in COLUMNS:
            batch_op.add_column(sa.Column(name, sa.Text(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table('bimanyay_cases', schema=None) as batch_op:
        for name in reversed(COLUMNS):
            batch_op.drop_column(name)
