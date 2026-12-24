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
    from .sale import Sale


class SalePayment(Base):
    __tablename__ = "sale_payments"

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_sale_payment_amount"),
        CheckConstraint(
            "method IN ('cash', 'pix', 'credit_card', 'debit_card')",
            name="ck_sale_payment_method",
        ),
        Index(
            "ix_sale_payments_sale_id_created_at",
            "sale_id",
            "created_at",
            "id",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    method: Mapped[str] = mapped_column(String(20), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    sale_id: Mapped[int] = mapped_column(
        ForeignKey("sales.id", ondelete="RESTRICT"), nullable=False
    )

    sale: Mapped[Sale] = relationship(back_populates="payments")
