from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, model_validator
from pydantic_core import PydanticCustomError

from fribe_api.v1.enums.report_period import ReportPeriodType
from fribe_api.v1.enums.sale_payment import PaymentMethod
from fribe_api.v1.services.sale.sale_calculations import money


class PaymentMethodSummaryResp(BaseModel):
    method: PaymentMethod
    total: Decimal


class SalesFinancialSummaryResp(BaseModel):
    gross_total: Decimal
    discount_amount: Decimal
    net_total: Decimal
    received_total: Decimal
    pending_total: Decimal
    sales_count: int
    average_ticket: Decimal
    payments_by_method: list[PaymentMethodSummaryResp]


class SaleReportQuery(BaseModel):
    period: ReportPeriodType
    reference_date: date | None = None
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_period(self):
        if self.period == ReportPeriodType.CUSTOM:
            if self.start_date is None or self.end_date is None:
                raise PydanticCustomError(
                    "CUSTOM_DATES_REQUIRED",
                    "Start date and end date are required for custom period",
                )

            if self.start_date > self.end_date:
                raise PydanticCustomError(
                    "INVALID_DATE_RANGE",
                    "Start date must be earlier than end date",
                )

            if self.reference_date is not None:
                raise PydanticCustomError(
                    "REFERENCE_DATE_NOT_ALLOWED",
                    "Reference date cannot be used with custom period",
                )
        else:
            if self.reference_date is None:
                raise PydanticCustomError(
                    "REFERENCE_DATE_REQUIRED",
                    "Reference date is required for this period",
                )

            if self.start_date is not None or self.end_date is not None:
                raise PydanticCustomError(
                    "CUSTOM_DATES_NOT_ALLOWED",
                    "Custom dates cannot be used with this period",
                )

        return self


@dataclass(frozen=True, slots=True)
class SalesFinancialSummary:
    gross_total: Decimal
    discount_amount: Decimal
    net_total: Decimal
    sales_count: int

    @property
    def average_ticket(self) -> Decimal:
        if self.sales_count == 0:
            return Decimal("0.00")

        return money(self.net_total / self.sales_count)


@dataclass(frozen=True, slots=True)
class CustomerSalesSummary:
    net_total: Decimal
    paid_total: Decimal
    remaining_total: Decimal
    sales_count: int


@dataclass(frozen=True, slots=True)
class CustomerSalesFinancialSummary:
    customer_id: int
    customer_name: str
    gross_total: Decimal
    discount_amount: Decimal
    net_total: Decimal
    received_total: Decimal
    pending_total: Decimal
    sales_count: int


class CustomerSalesFinancialSummaryResp(BaseModel):
    customer_id: int
    customer_name: str

    gross_total: Decimal
    discount_amount: Decimal
    net_total: Decimal

    received_total: Decimal
    pending_total: Decimal

    sales_count: int
    payments_by_method: list[PaymentMethodSummaryResp]
