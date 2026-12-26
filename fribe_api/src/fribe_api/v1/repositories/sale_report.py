from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.enums.sale import SaleStatus
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_payment import SalePayment
from fribe_api.v1.schemas.sale_report import (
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
                SalePayment.method, func.sum(SalePayment.amount).label("total")
            )
            .join(Sale, Sale.id == SalePayment.sale_id)
            .where(
                Sale.status == SaleStatus.COMPLETED.value,
                Sale.completed_at >= start,
                Sale.completed_at < end,
            )
            .group_by(SalePayment.method)
            .order_by(SalePayment.method)
        )

        return [
            PaymentMethodSummaryResp(method=row.method, total=row.total)
            for row in result
        ]
