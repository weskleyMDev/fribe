from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fribe_api.database.dependencies import Base

if TYPE_CHECKING:
    from .sale import Sale


class PaymentMethod(StrEnum):
    CASH = "cash"
    PIX = "pix"
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"


class SalePayment(Base):
    __tablename__ = "sale_payments"

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_sale_payment_amount"),
        CheckConstraint(
            "method IN ('cash', 'pix', 'credit_card', 'debit_card')",
            name="ck_sale_payment_method",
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

    sale: Mapped["Sale"] = relationship(back_populates="payments")
