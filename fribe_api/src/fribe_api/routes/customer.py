from fastapi import APIRouter, Depends, status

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
async def create_customer(service: CustomerServiceDep, data: CustomerCreate):
    return await service.create(data)
