"""allow product deletion preserving history

Revision ID: bfe9f6bbf89b
Revises: c60c77feeeea
Create Date: 2026-12-31 16:56:59.722716

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "bfe9f6bbf89b"
down_revision: str | Sequence[str] | None = "c60c77feeeea"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "stock_movements",
        sa.Column("product_name", sa.String(150), nullable=True),
    )

    op.execute(
        """
        UPDATE stock_movements sm
        SET product_name = p.name
        FROM products p
        WHERE sm.product_id = p.id
        """
    )

    op.alter_column(
        "stock_movements",
        "product_name",
        existing_type=sa.String(150),
        nullable=False,
    )

    op.drop_constraint(
        "sale_items_product_id_fkey",
        "sale_items",
        type_="foreignkey",
    )

    op.drop_constraint(
        "stock_movements_product_id_fkey",
        "stock_movements",
        type_="foreignkey",
    )

    op.alter_column(
        "sale_items",
        "product_id",
        existing_type=sa.Integer(),
        nullable=True,
    )

    op.alter_column(
        "stock_movements",
        "product_id",
        existing_type=sa.Integer(),
        nullable=True,
    )

    op.create_foreign_key(
        "sale_items_product_id_fkey",
        "sale_items",
        "products",
        ["product_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_foreign_key(
        "stock_movements_product_id_fkey",
        "stock_movements",
        "products",
        ["product_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "sale_items_product_id_fkey",
        "sale_items",
        type_="foreignkey",
    )

    op.drop_constraint(
        "stock_movements_product_id_fkey",
        "stock_movements",
        type_="foreignkey",
    )

    op.execute("DELETE FROM sale_items WHERE product_id IS NULL")

    op.execute("DELETE FROM stock_movements WHERE product_id IS NULL")

    op.alter_column(
        "sale_items",
        "product_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    op.alter_column(
        "stock_movements",
        "product_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    op.create_foreign_key(
        "sale_items_product_id_fkey",
        "sale_items",
        "products",
        ["product_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    op.create_foreign_key(
        "stock_movements_product_id_fkey",
        "stock_movements",
        "products",
        ["product_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    op.drop_column("stock_movements", "product_name")
