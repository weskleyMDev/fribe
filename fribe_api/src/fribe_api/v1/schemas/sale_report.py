from dataclasses import dataclass
from decimal import Decimal

from pydantic import BaseModel

from fribe_api.v1.enums.sale_payment import PaymentMethod
from fribe_api.v1.services.sale.sale_calculations import money


class PaymentMethodSummaryResp(BaseModel):
    method: PaymentMethod
    total: Decimal


class SalesFinancialSummaryResp(BaseModel):
    gross_total: Decimal
    discount_amount: Decimal
    net_total: Decimal
    sales_count: int
    payments_by_method: list[PaymentMethodSummaryResp]
    average_ticket: Decimal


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
