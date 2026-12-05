from datetime import datetime
from decimal import Decimal
from enum import StrEnum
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

from fribe_api.database.dependencies import Base

if TYPE_CHECKING:
    from .product import Product
    from .sale import Sale
    from .user import User


class MovementType(StrEnum):
    ENTRY = "entry"
    EXIT = "exit"


class MovementReason(StrEnum):
    SALE = "sale"
    PURCHASE = "purchase"
    INVENTORY_ADJUSTMENT = "inventory_adjustment"
    LOSS = "loss"
    CUSTOMER_RETURN = "customer_return"
    SUPPLIER_RETURN = "supplier_return"
    OWN_USE = "own_use"


class StockMovement(Base):
    __tablename__ = "stock_movements"

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_stock_movement_quantity"),
        CheckConstraint(
            "movement_type IN ('entry', 'exit')", name="ck_stock_movement_type"
        ),
        CheckConstraint(
            "reason IN ('sale', 'purchase', 'inventory_adjustment', 'loss', 'customer_return', 'supplier_return', 'own_use')",
            name="ck_stock_movement_reason",
        ),
        Index(
            "ix_stock_movement_type_created_at", "movement_type", "created_at"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    movement_type: Mapped[str] = mapped_column(String(8), nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    reason: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    sale_id: Mapped[int | None] = mapped_column(
        ForeignKey("sales.sale_id", ondelete="RESTRICT"),
        nullable=True,
    )

    user: Mapped["User"] = relationship(back_populates="stock_movements")
    product: Mapped["Product"] = relationship(back_populates="stock_movements")
    sale: Mapped["Sale | None"] = relationship(
        back_populates="stock_movements"
    )
