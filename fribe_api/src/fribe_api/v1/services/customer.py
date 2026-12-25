from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.exceptions.customer import CustomerByIdNotFoundError
from fribe_api.v1.models.customer import Customer
from fribe_api.v1.repositories.customer import CustomerRepository
from fribe_api.v1.schemas.customer import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
)


class CustomerService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = CustomerRepository(session)

    @staticmethod
    def _to_response(customer: Customer) -> CustomerResponse:
        return CustomerResponse.model_validate(customer)

    async def get_by_id(self, customer_id: int) -> CustomerResponse:
        customer = await self.repository.get_by_id(customer_id)

        if customer is None:
            raise CustomerByIdNotFoundError(customer_id)

        return self._to_response(customer)

    async def get_all(self, skip: int) -> list[CustomerResponse]:
        customers = await self.repository.get_all(skip)

        return [self._to_response(customer) for customer in customers]

    async def create(self, data: CustomerCreate) -> CustomerResponse:
        customer = Customer(**data.model_dump())

        customer = await self.repository.create(customer)

        return self._to_response(customer)

    async def update(
        self, customer_id: int, data: CustomerUpdate
    ) -> CustomerResponse:
        customer = await self.repository.get_by_id(customer_id)

        if customer is None:
            raise CustomerByIdNotFoundError(customer_id)

        update_data = data.model_dump(exclude_unset=True)

        new_name = update_data.get("name")

        if new_name is None or new_name == customer.name:
            return self._to_response(customer)

        customer.name = new_name

        customer = await self.repository.update(customer)

        return self._to_response(customer)

    async def delete(self, customer_id: int) -> None:
        customer = await self.repository.get_by_id(customer_id)

        if customer is None:
            raise CustomerByIdNotFoundError(customer_id)

        await self.repository.delete(customer)
