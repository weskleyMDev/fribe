from typing import Annotated

from fastapi import APIRouter, Query

from fribe_api.v1.api.dependencies import SaleReportServiceDep
from fribe_api.v1.schemas.sale_report import (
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
