"""add sale payment status consistency constraint

Revision ID: d1c7f203198c
Revises: 7514ee88c5ce
Create Date: 2026-12-08 19:03:48.883960

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd1c7f203198c'
down_revision: Union[str, Sequence[str], None] = '7514ee88c5ce'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_sale_payment_status_consistency",
        "sales",
        """
        (
            (payment_status = 'pending' AND paid_amount = 0)
            OR
            (payment_status = 'partial' AND paid_amount > 0 AND paid_amount < total)
            OR
            (payment_status = 'paid' AND paid_amount = total)
        )
        """,
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_sale_payment_status_consistency",
        "sales",
        type_="check",
    )
