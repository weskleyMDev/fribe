from datetime import date, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.constants import ZERO
from fribe_api.v1.core.datetime.periods import (
    DateRange,
    custom_range,
    daily_range,
    monthly_range,
    weekly_range,
    yearly_range,
)
from fribe_api.v1.enums.report_period import ReportPeriodType
from fribe_api.v1.enums.sale_payment import PaymentMethod
from fribe_api.v1.repositories.sale.sale_report import SaleReportRepository
from fribe_api.v1.schemas.sale_report import (
    PaymentMethodSummaryResp,
    SaleReportQuery,
    SalesFinancialSummaryResp,
)


class SaleReportService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = SaleReportRepository(session)

    @staticmethod
    def _require_reference_date(query: SaleReportQuery) -> date:
        if query.reference_date is None:
            raise ValueError("Reference date is required")

        return query.reference_date

    async def get_summary_by_period(
        self,
        query: SaleReportQuery,
    ) -> SalesFinancialSummaryResp:
        period = self._resolve_period(query)

        return await self.get_financial_summary(
            start=period.start,
            end=period.end,
        )

    def _resolve_period(self, query: SaleReportQuery) -> DateRange:
        if query.period == ReportPeriodType.DAILY:
            return daily_range(self._require_reference_date(query))

        if query.period == ReportPeriodType.WEEKLY:
            return weekly_range(self._require_reference_date(query))

        if query.period == ReportPeriodType.MONTHLY:
            return monthly_range(self._require_reference_date(query))

        if query.period == ReportPeriodType.YEARLY:
            return yearly_range(self._require_reference_date(query))

        if query.start_date is None or query.end_date is None:
            raise ValueError("Start date and end date are required")

        return custom_range(
            query.start_date,
            query.end_date,
        )

    async def get_financial_summary(
        self,
        start: datetime,
        end: datetime,
    ) -> SalesFinancialSummaryResp:

        summary = await self.repository.get_sale_financial_summary(
            start=start,
            end=end,
        )

        payments = await self.repository.get_payments_by_method(
            start=start,
            end=end,
        )

        payment_totals = {
            PaymentMethod(payment.method): payment.total
            for payment in payments
        }

        payments_by_method = [
            PaymentMethodSummaryResp(
                method=method,
                total=payment_totals.get(method, ZERO),
            )
            for method in PaymentMethod
        ]

        received_total = sum(payment_totals.values(), ZERO)

        pending_total = summary.net_total - received_total

        return SalesFinancialSummaryResp(
            gross_total=summary.gross_total,
            discount_amount=summary.discount_amount,
            net_total=summary.net_total,
            received_total=received_total,
            pending_total=pending_total,
            sales_count=summary.sales_count,
            average_ticket=summary.average_ticket,
            payments_by_method=payments_by_method,
        )
