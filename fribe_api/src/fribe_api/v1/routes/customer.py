from fastapi import APIRouter, Query, status

from fribe_api.v1.api.dependencies import CustomerServiceDep
from fribe_api.v1.schemas.customer import CustomerCreate, CustomerResponse

router = APIRouter()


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
