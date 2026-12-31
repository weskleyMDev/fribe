from typing import Annotated

from fastapi import APIRouter, Path, Query

from fribe_api.v1.api.dependencies import SaleReportServiceDep
from fribe_api.v1.schemas.sale_report import (
    CustomerSalesFinancialSummaryResp,
    SaleReportQuery,
    SalesFinancialSummaryResp,
)

router = APIRouter()


@router.get("/", response_model=SalesFinancialSummaryResp)
async def get_sales_financial_summary(
    service: SaleReportServiceDep,
    params: Annotated[SaleReportQuery, Query()],
) -> SalesFinancialSummaryResp:
    return await service.get_summary_by_period(params)


@router.get(
    "/customers/{customer_id}/financial-summary",
    response_model=CustomerSalesFinancialSummaryResp,
)
async def get_customer_financial_summary(
    service: SaleReportServiceDep,
    customer_id: int = Path(..., gt=0),
) -> CustomerSalesFinancialSummaryResp:

    return await service.get_customer_financial_summary(
        customer_id=customer_id,
    )
