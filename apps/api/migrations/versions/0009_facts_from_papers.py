"""A confirmed fact may come from the policy schedule or the discharge summary (ADR-077).

Revision ID: 0009_facts_from_papers
Revises: 0008_two_billnyay_letters
Create Date: 2026-12-29
"""
from typing import Sequence, Union

from alembic import op


revision: str = '0009_facts_from_papers'
down_revision: Union[str, None] = '0008_two_billnyay_letters'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

NAME = 'ck_kadi_case_facts_source'


def upgrade() -> None:
    with op.batch_alter_table('kadi_case_facts', schema=None) as batch_op:
        batch_op.drop_constraint(NAME, type_='check')
        batch_op.create_check_constraint(NAME, "source IN ('typed', 'insurer_letter', 'policy_schedule', 'discharge_summary')")


def downgrade() -> None:
    # The person confirmed these values, so they stay; only where they came from is lost.
    op.execute("UPDATE kadi_case_facts SET source = 'typed' WHERE source IN ('policy_schedule', 'discharge_summary')")
    with op.batch_alter_table('kadi_case_facts', schema=None) as batch_op:
        batch_op.drop_constraint(NAME, type_='check')
        batch_op.create_check_constraint(NAME, "source IN ('typed', 'insurer_letter')")
