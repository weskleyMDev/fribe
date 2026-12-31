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
from fribe_api.v1.core.exceptions.customer import CustomerNotFoundError
from fribe_api.v1.enums.report_period import ReportPeriodType
from fribe_api.v1.enums.sale_payment import PaymentMethod
from fribe_api.v1.repositories.customer import CustomerRepository
from fribe_api.v1.repositories.sale.sale_report import SaleReportRepository
from fribe_api.v1.schemas.sale_report import (
    CustomerSalesFinancialSummaryResp,
    PaymentMethodSummaryResp,
    SaleReportQuery,
    SalesFinancialSummaryResp,
)


class SaleReportService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = SaleReportRepository(session)
        self.customer_repository = CustomerRepository(session)

    @staticmethod
    def _require_reference_date(query: SaleReportQuery) -> date:
        if query.reference_date is None:
            raise ValueError("Reference date is required")

        return query.reference_date

    @staticmethod
    def _build_payments_by_method(
        payments: list[PaymentMethodSummaryResp],
    ) -> list[PaymentMethodSummaryResp]:
        payment_totals = {
            PaymentMethod(payment.method): payment.total
            for payment in payments
        }

        return [
            PaymentMethodSummaryResp(
                method=method,
                total=payment_totals.get(method, ZERO),
            )
            for method in PaymentMethod
        ]

    def _resolve_period(self, query: SaleReportQuery) -> DateRange:
        if query.period == ReportPeriodType.CUSTOM:
            if query.start_date is None or query.end_date is None:
                raise ValueError(
                    "Start date and end date are required for custom reports"
                )

            if query.start_date >= query.end_date:
                raise ValueError(
                    "Start date must be earlier than end date"
                )

            return custom_range(query.start_date, query.end_date)

        reference_date = self._require_reference_date(query)

        resolvers = {
            ReportPeriodType.DAILY: daily_range,
            ReportPeriodType.WEEKLY: weekly_range,
            ReportPeriodType.MONTHLY: monthly_range,
            ReportPeriodType.YEARLY: yearly_range,
        }

        resolver = resolvers.get(query.period)

        if resolver is None:
            raise ValueError(
                f"Unsupported report period: {query.period}"
            )

        return resolver(reference_date)

    async def get_summary_by_period(
        self,
        query: SaleReportQuery,
    ) -> SalesFinancialSummaryResp:
        period = self._resolve_period(query)

        return await self.get_financial_summary(
            start=period.start,
            end=period.end,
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

        pending_total = await self.repository.get_pending_total(
            start=start,
            end=end,
        )

        payments_by_method = self._build_payments_by_method(payments)

        received_total = sum(
            (payment.total for payment in payments),
            ZERO,
        )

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

    async def get_customer_financial_summary(
        self,
        customer_id: int,
    ) -> CustomerSalesFinancialSummaryResp:
        customer = await self.customer_repository.get_by_id(customer_id)

        if customer is None:
            raise CustomerNotFoundError

        summary = await self.repository.get_customer_sales_financial_summary(
            customer_id=customer_id,
        )

        if summary is None:
            return CustomerSalesFinancialSummaryResp(
                customer_id=customer.id,
                customer_name=customer.name,
                gross_total=ZERO,
                discount_amount=ZERO,
                net_total=ZERO,
                received_total=ZERO,
                pending_total=ZERO,
                sales_count=0,
                payments_by_method=self._build_payments_by_method([]),
            )

        payments = await self.repository.get_customer_payments_by_method(
            customer_id=customer_id,
        )

        payments_by_method = self._build_payments_by_method(payments)

        return CustomerSalesFinancialSummaryResp(
            customer_id=summary.customer_id,
            customer_name=summary.customer_name,
            gross_total=summary.gross_total,
            discount_amount=summary.discount_amount,
            net_total=summary.net_total,
            received_total=summary.received_total,
            pending_total=summary.pending_total,
            sales_count=summary.sales_count,
            payments_by_method=payments_by_method,
        )
