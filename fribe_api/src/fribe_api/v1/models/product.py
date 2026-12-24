from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fribe_api.v1.database.dependencies import Base

if TYPE_CHECKING:
    from .category import Category
    from .sale_item import SaleItem
    from .stock_movement import StockMovement


class Product(Base):
    __tablename__ = "products"

    __table_args__ = (
        CheckConstraint("price >= 0", name="ck_product_price"),
        CheckConstraint("cost_price >= 0", name="ck_product_cost_price"),
        CheckConstraint("quantity >= 0", name="ck_product_quantity"),
        CheckConstraint(
            "minimum_quantity >= 0", name="ck_product_minimum_quantity"
        ),
        CheckConstraint(
            "unit_of_measure IN ('un', 'kg')",
            name="ck_product_unit_of_measure",
        ),
        CheckConstraint(
            "unit_of_measure != 'un' OR (quantity = TRUNC(quantity) AND minimum_quantity = TRUNC(minimum_quantity))",
            name="ck_product_unit_quantity",
        ),
        Index("ix_products_category_id", "category_id"),
        Index(
            "ix_products_name_trgm",
            "name",
            postgresql_using="gin",
            postgresql_ops={"name": "gin_trgm_ops"},
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sku: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(
        String(255), default=None, nullable=True
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    minimum_quantity: Mapped[Decimal] = mapped_column(
        Numeric(10, 3),
        nullable=False,
        default=Decimal("0.000"),
        server_default="0.000",
    )
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    cost_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0.00",
    )
    unit_of_measure: Mapped[str] = mapped_column(String(3), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    category_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
    )

    category: Mapped[Category] = relationship(back_populates="products")
    stock_movements: Mapped[list[StockMovement]] = relationship(
        back_populates="product", passive_deletes="all"
    )
    sale_items: Mapped[list[SaleItem]] = relationship(
        back_populates="product",
        passive_deletes="all",
    )
