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
    from .product import Product
    from .sale import Sale
    from .user import User


class StockMovement(Base):
    __tablename__ = "stock_movements"

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_stock_movement_quantity"),
        CheckConstraint(
            "movement_type IN ('entry', 'exit')", name="ck_stock_movement_type"
        ),
        CheckConstraint(
            "reason IN ('sale', 'inventory_adjustment', 'own_use', 'sale_cancellation')",
            name="ck_stock_movement_reason",
        ),
        CheckConstraint(
            "(reason IN ('sale', 'sale_cancellation') AND sale_id IS NOT NULL) OR (reason NOT IN ('sale', 'sale_cancellation') AND sale_id IS NULL)",
            name="ck_stock_movement_sale_reference",
        ),
        CheckConstraint(
            "(reason = 'inventory_adjustment' OR (reason IN ('sale', 'own_use') AND movement_type = 'exit') OR (reason = 'sale_cancellation' AND movement_type = 'entry'))",
            name="ck_stock_movement_type_reason",
        ),
        Index(
            "ix_stock_movements_user_created", "user_id", "created_at", "id"
        ),
        Index(
            "ix_stock_movements_user_type_created",
            "user_id",
            "movement_type",
            "created_at",
            "id",
        ),
        Index(
            "ix_stock_movement_product_created_at",
            "product_id",
            "created_at",
            "id",
        ),
        Index("ix_stock_movements_sale_id", "sale_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    movement_type: Mapped[str] = mapped_column(String(8), nullable=False)
    product_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    reason: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    product_id: Mapped[int | None] = mapped_column(
        ForeignKey("products.id", ondelete="SET NULL"),
        nullable=True,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    sale_id: Mapped[int | None] = mapped_column(
        ForeignKey("sales.id", ondelete="RESTRICT"),
        nullable=True,
    )

    user: Mapped[User] = relationship(back_populates="stock_movements")
    product: Mapped[Product | None] = relationship(
        back_populates="stock_movements"
    )
    sale: Mapped[Sale | None] = relationship(back_populates="stock_movements")
