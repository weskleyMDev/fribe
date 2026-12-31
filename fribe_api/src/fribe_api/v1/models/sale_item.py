from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fribe_api.v1.database.dependencies import Base

if TYPE_CHECKING:
    from .product import Product
    from .sale import Sale


class SaleItem(Base):
    __tablename__ = "sale_items"

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_sale_item_quantity"),
        CheckConstraint("unit_price >= 0", name="ck_sale_item_unit_price"),
        CheckConstraint("subtotal >= 0", name="ck_sale_item_subtotal"),
        CheckConstraint(
            "unit_of_measure IN ('un', 'kg')",
            name="ck_sale_item_unit_of_measure",
        ),
        CheckConstraint(
            "unit_of_measure != 'un' OR quantity = TRUNC(quantity)",
            name="ck_sale_item_unit_quantity",
        ),
        CheckConstraint(
            "subtotal = ROUND(quantity * unit_price, 2)",
            name="ck_sale_item_subtotal_consistency",
        ),
        Index("ix_sale_items_sale_id_product_id", "sale_id", "product_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_name: Mapped[str] = mapped_column(String(150), nullable=False)
    unit_of_measure: Mapped[str] = mapped_column(String(3), nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    sale_id: Mapped[int] = mapped_column(
        ForeignKey("sales.id", ondelete="RESTRICT"), nullable=False
    )
    product_id: Mapped[int | None] = mapped_column(
        ForeignKey("products.id", ondelete="SET NULL"),
        nullable=True,
    )

    sale: Mapped[Sale] = relationship(back_populates="items")
    product: Mapped[Product | None] = relationship(back_populates="sale_items")
