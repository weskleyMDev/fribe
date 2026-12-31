from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from fribe_api.v1.database.dependencies import Base
from fribe_api.v1.enums.sale import DiscountType, PaymentStatus

if TYPE_CHECKING:
    from .customer import Customer
    from .sale_item import SaleItem
    from .sale_payment import SalePayment
    from .stock_movement import StockMovement
    from .user import User


class Sale(Base):
    __tablename__ = "sales"

    __table_args__ = (
        CheckConstraint("total >= 0", name="ck_sale_total"),
        CheckConstraint("paid_amount >= 0", name="ck_sale_paid_amount"),
        CheckConstraint(
            "paid_amount <= total",
            name="ck_sale_paid_amount_lte_total",
        ),
        CheckConstraint(
            "status IN ('completed', 'cancelled')",
            name="ck_sale_status",
        ),
        CheckConstraint(
            "payment_status IN ('pending', 'partial', 'paid')",
            name="ck_sale_payment_status",
        ),
        CheckConstraint(
            "discount_type IN ('none', 'percent_3', 'percent_5', 'fixed')",
            name="ck_sale_discount_type",
        ),
        CheckConstraint(
            "gross_total >= 0",
            name="ck_sale_gross_total",
        ),
        CheckConstraint(
            "discount_value >= 0",
            name="ck_sale_discount_value",
        ),
        CheckConstraint(
            "discount_amount >= 0",
            name="ck_sale_discount_amount",
        ),
        CheckConstraint(
            "discount_amount <= gross_total",
            name="ck_sale_discount_amount_lte_gross_total",
        ),
        CheckConstraint(
            "total = gross_total - discount_amount",
            name="ck_sale_total_matches_discount",
        ),
        CheckConstraint(
            "(discount_type = 'none' AND discount_value = 0 AND discount_amount = 0) OR (discount_type = 'percent_3' AND discount_value = 3 AND discount_amount = ROUND(gross_total * 0.03, 2)) OR (discount_type = 'percent_5' AND discount_value = 5 AND discount_amount = ROUND(gross_total * 0.05, 2)) OR (discount_type = 'fixed' AND discount_value > 0 AND discount_value <= gross_total AND discount_amount = discount_value)",
            name="ck_sale_discount_consistency",
        ),
        CheckConstraint(
            "(status = 'completed' AND completed_at IS NOT NULL AND cancelled_at IS NULL) OR (status = 'cancelled' AND completed_at IS NOT NULL AND cancelled_at IS NOT NULL)",
            name="ck_sale_status_timestamps",
        ),
        CheckConstraint(
            "payment_status = 'paid' OR customer_id IS NOT NULL",
            name="ck_sale_customer_required_for_debt",
        ),
        CheckConstraint(
            "(payment_status = 'pending' AND paid_amount = 0) OR "
            "(payment_status = 'partial' AND paid_amount > 0 AND paid_amount < total) OR "
            "(payment_status = 'paid' AND paid_amount = total)",
            name="ck_sale_payment_status_consistency",
        ),
        UniqueConstraint(
            "idempotency_key",
            name="uq_sale_idempotency_key",
        ),
        Index("ix_sales_user_created", "user_id", "created_at", "id"),
        Index(
            "ix_sales_user_customer_created",
            "user_id",
            "customer_id",
            "created_at",
            "id",
        ),
        Index(
            "ix_sales_user_status_created",
            "user_id",
            "status",
            "created_at",
            "id",
        ),
        Index(
            "ix_sales_user_payment_status_created",
            "user_id",
            "payment_status",
            "created_at",
            "id",
        ),
        Index(
            "ix_sales_user_cancelled_created",
            "user_id",
            "created_at",
            "id",
            postgresql_where=text("cancelled_at IS NOT NULL"),
        ),
        Index(
            "ix_sales_user_completed",
            "user_id",
            "completed_at",
            "id",
            postgresql_where=text("status = 'completed'"),
        ),
        Index(
            "ix_sales_completed_at",
            "completed_at",
            postgresql_where=text("status = 'completed'"),
        ),
        Index(
            "ix_sales_customer_completed_at",
            "customer_id",
            "completed_at",
            postgresql_where=text("status = 'completed'"),
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    idempotency_key: Mapped[str] = mapped_column(
        String(40), nullable=False, default=lambda: str(uuid4())
    )
    gross_total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )
    discount_type: Mapped[str] = mapped_column(
        String(15), default=DiscountType.NONE, nullable=False
    )
    discount_value: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0.00",
    )
    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0.00",
    )
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    paid_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default="0.00",
    )
    status: Mapped[str] = mapped_column(String(10), nullable=False)
    payment_status: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        default=PaymentStatus.PENDING,
        server_default="pending",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
    cancelled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )

    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    customer_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=True,
        default=None,
    )

    user: Mapped["User"] = relationship(back_populates="sales")
    items: Mapped[list["SaleItem"]] = relationship(back_populates="sale")
    payments: Mapped[list["SalePayment"]] = relationship(back_populates="sale")
    customer: Mapped["Customer | None"] = relationship(back_populates="sales")
    stock_movements: Mapped[list["StockMovement"]] = relationship(
        back_populates="sale"
    )

    @property
    def remaining_amount(self) -> Decimal:
        return self.total - self.paid_amount
