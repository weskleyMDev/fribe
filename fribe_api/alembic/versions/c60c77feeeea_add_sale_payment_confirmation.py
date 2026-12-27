"""add sale payment confirmation

Revision ID: c60c77feeeea
Revises: 365efbc7e2b7
Create Date: 2026-12-26 19:59:26.879551

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c60c77feeeea"
down_revision: str | Sequence[str] | None = "365efbc7e2b7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "sale_payments",
        sa.Column(
            "status",
            sa.String(length=10),
            nullable=False,
            server_default="pending",
        ),
    )

    op.add_column(
        "sale_payments",
        sa.Column(
            "confirmed_at",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )

    op.add_column(
        "sale_payments",
        sa.Column(
            "confirmed_by_user_id",
            sa.Integer(),
            nullable=True,
        ),
    )

    op.create_foreign_key(
        "fk_sale_payments_confirmed_by_user_id_users",
        "sale_payments",
        "users",
        ["confirmed_by_user_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    op.create_check_constraint(
        "ck_sale_payment_status",
        "sale_payments",
        "status IN ('pending', 'confirmed', 'rejected')",
    )

    op.create_check_constraint(
        "ck_sale_payment_confirmation",
        "sale_payments",
        """
        (
            status = 'confirmed'
            AND confirmed_at IS NOT NULL
            AND confirmed_by_user_id IS NOT NULL
        )
        OR
        (
            status IN ('pending', 'rejected')
            AND confirmed_at IS NULL
            AND confirmed_by_user_id IS NULL
        )
        """,
    )

    op.create_index(
        "ix_sale_payments_confirmed_at_method",
        "sale_payments",
        ["confirmed_at", "method"],
        unique=False,
        postgresql_where=sa.text("status = 'confirmed'"),
    )


def downgrade() -> None:
    op.drop_index(
        "ix_sale_payments_confirmed_at_method",
        table_name="sale_payments",
    )

    op.drop_constraint(
        "ck_sale_payment_confirmation",
        "sale_payments",
        type_="check",
    )

    op.drop_constraint(
        "ck_sale_payment_status",
        "sale_payments",
        type_="check",
    )

    op.drop_constraint(
        "fk_sale_payments_confirmed_by_user_id_users",
        "sale_payments",
        type_="foreignkey",
    )

    op.drop_column("sale_payments", "confirmed_by_user_id")
    op.drop_column("sale_payments", "confirmed_at")
    op.drop_column("sale_payments", "status")
