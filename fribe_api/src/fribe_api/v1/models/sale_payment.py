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
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fribe_api.v1.database.dependencies import Base
from fribe_api.v1.enums.sale_payment_status import SalePaymentStatus

if TYPE_CHECKING:
    from .sale import Sale
    from .user import User


class SalePayment(Base):
    __tablename__ = "sale_payments"

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_sale_payment_amount"),
        CheckConstraint(
            "method IN ('cash', 'pix', 'credit_card', 'debit_card')",
            name="ck_sale_payment_method",
        ),
        CheckConstraint(
            "status IN ('pending', 'confirmed', 'rejected')",
            name="ck_sale_payment_status",
        ),
        CheckConstraint(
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
            name="ck_sale_payment_confirmation",
        ),
        Index(
            "ix_sale_payments_sale_id_created_at",
            "sale_id",
            "created_at",
            "id",
        ),
        Index(
            "ix_sale_payments_sale_confirmed",
            "sale_id",
            postgresql_include=["amount"],
            postgresql_where=text("status = 'confirmed'"),
        ),
        Index(
            "ix_sale_payments_confirmed_at_method",
            "confirmed_at",
            "method",
            postgresql_include=["sale_id", "amount"],
            postgresql_where=text("status = 'confirmed'"),
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    method: Mapped[str] = mapped_column(String(20), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default=SalePaymentStatus.PENDING,
        server_default="pending",
    )
    confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    confirmed_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
        default=None,
    )
    sale_id: Mapped[int] = mapped_column(
        ForeignKey("sales.id", ondelete="RESTRICT"), nullable=False
    )

    sale: Mapped[Sale] = relationship(back_populates="payments")
    confirmed_by_user: Mapped[User | None] = relationship(
        foreign_keys=[confirmed_by_user_id],
    )
