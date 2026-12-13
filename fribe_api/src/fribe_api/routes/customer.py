from fastapi import APIRouter, Depends, Query, status

from fribe_api.api.dependencies import CustomerServiceDep
from fribe_api.core.dependencies import get_current_user
from fribe_api.schemas.customer import CustomerCreate, CustomerResponse

router = APIRouter(
    prefix="/customers",
    tags=["Customers"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "/", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED
)
async def create_customer(
    service: CustomerServiceDep, data: CustomerCreate
) -> CustomerResponse:
    return await service.create(data)


@router.get("/", response_model=list[CustomerResponse])
async def get_all_customers(
    service: CustomerServiceDep, skip: int = Query(0, ge=0)
) -> list[CustomerResponse]:
    return await service.get_all(skip)
