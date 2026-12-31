from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.constants import ZERO
from fribe_api.v1.enums.sale import SaleStatus
from fribe_api.v1.enums.sale_payment_status import SalePaymentStatus
from fribe_api.v1.models.customer import Customer
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_payment import SalePayment
from fribe_api.v1.schemas.sale_report import (
    CustomerSalesFinancialSummary,
    PaymentMethodSummaryResp,
    SalesFinancialSummary,
)


class SaleReportRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_sale_financial_summary(
        self, start: datetime, end: datetime
    ) -> SalesFinancialSummary:
        result = await self.session.execute(
            select(
                func.coalesce(func.sum(Sale.gross_total), 0).label(
                    "gross_total"
                ),
                func.coalesce(func.sum(Sale.discount_amount), 0).label(
                    "discount_amount"
                ),
                func.coalesce(func.sum(Sale.total), 0).label("net_total"),
                func.count(Sale.id).label("sales_count"),
            ).where(
                Sale.status == SaleStatus.COMPLETED.value,
                Sale.completed_at >= start,
                Sale.completed_at < end,
            )
        )

        row = result.one()

        return SalesFinancialSummary(
            gross_total=row.gross_total,
            discount_amount=row.discount_amount,
            net_total=row.net_total,
            sales_count=row.sales_count,
        )

    async def get_payments_by_method(
        self, start: datetime, end: datetime
    ) -> list[PaymentMethodSummaryResp]:
        result = await self.session.execute(
            select(
                SalePayment.method,
                func.sum(SalePayment.amount).label("total"),
            )
            .join(Sale, Sale.id == SalePayment.sale_id)
            .where(
                SalePayment.status == SalePaymentStatus.CONFIRMED.value,
                SalePayment.confirmed_at >= start,
                SalePayment.confirmed_at < end,
                Sale.status == SaleStatus.COMPLETED.value,
            )
            .group_by(SalePayment.method)
            .order_by(SalePayment.method)
        )

        return [
            PaymentMethodSummaryResp(
                method=row.method,
                total=row.total,
            )
            for row in result
        ]

    async def get_pending_total(
        self,
        start: datetime,
        end: datetime,
    ) -> Decimal:
        confirmed_payments = (
            select(
                SalePayment.sale_id,
                func.sum(SalePayment.amount).label("confirmed_total"),
            )
            .where(
                SalePayment.status == SalePaymentStatus.CONFIRMED.value,
            )
            .group_by(SalePayment.sale_id)
            .subquery()
        )

        result = await self.session.execute(
            select(
                func.coalesce(
                    func.sum(
                        Sale.total
                        - func.coalesce(
                            confirmed_payments.c.confirmed_total,
                            ZERO,
                        )
                    ),
                    ZERO,
                )
            )
            .outerjoin(
                confirmed_payments,
                confirmed_payments.c.sale_id == Sale.id,
            )
            .where(
                Sale.status == SaleStatus.COMPLETED.value,
                Sale.completed_at >= start,
                Sale.completed_at < end,
            )
        )

        return result.scalar_one()

    async def get_customer_sales_financial_summary(
        self,
        customer_id: int,
    ) -> CustomerSalesFinancialSummary | None:
        confirmed_payments = (
            select(
                SalePayment.sale_id,
                func.sum(SalePayment.amount).label("confirmed_total"),
            )
            .where(
                SalePayment.status == SalePaymentStatus.CONFIRMED.value,
            )
            .group_by(SalePayment.sale_id)
            .subquery()
        )

        result = await self.session.execute(
            select(
                Sale.customer_id.label("customer_id"),
                Customer.name.label("customer_name"),
                func.coalesce(func.sum(Sale.gross_total), ZERO).label(
                    "gross_total"
                ),
                func.coalesce(func.sum(Sale.discount_amount), ZERO).label(
                    "discount_amount"
                ),
                func.coalesce(func.sum(Sale.total), ZERO).label("net_total"),
                func.coalesce(
                    func.sum(
                        func.coalesce(
                            confirmed_payments.c.confirmed_total, ZERO
                        )
                    ),
                    ZERO,
                ).label("received_total"),
                func.coalesce(
                    func.sum(
                        Sale.total
                        - func.coalesce(
                            confirmed_payments.c.confirmed_total, ZERO
                        )
                    ),
                    ZERO,
                ).label("pending_total"),
                func.count(Sale.id).label("sales_count"),
            )
            .join(Customer, Customer.id == Sale.customer_id)
            .outerjoin(
                confirmed_payments,
                confirmed_payments.c.sale_id == Sale.id,
            )
            .where(
                Sale.customer_id == customer_id,
                Sale.status == SaleStatus.COMPLETED.value,
            )
            .group_by(Sale.customer_id, Customer.name)
        )

        row = result.one_or_none()

        if row is None:
            return None

        return CustomerSalesFinancialSummary(
            customer_id=row.customer_id,
            customer_name=row.customer_name,
            gross_total=row.gross_total,
            discount_amount=row.discount_amount,
            net_total=row.net_total,
            received_total=row.received_total,
            pending_total=row.pending_total,
            sales_count=row.sales_count,
        )

    async def get_customer_payments_by_method(
        self,
        customer_id: int,
    ) -> list[PaymentMethodSummaryResp]:
        result = await self.session.execute(
            select(
                SalePayment.method,
                func.sum(SalePayment.amount).label("total"),
            )
            .join(Sale, Sale.id == SalePayment.sale_id)
            .where(
                Sale.customer_id == customer_id,
                Sale.status == SaleStatus.COMPLETED.value,
                SalePayment.status == SalePaymentStatus.CONFIRMED.value,
            )
            .group_by(SalePayment.method)
            .order_by(SalePayment.method)
        )

        return [
            PaymentMethodSummaryResp(
                method=row.method,
                total=row.total,
            )
            for row in result
        ]
