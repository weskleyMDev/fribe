from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.models.customer import Customer
from fribe_api.schemas.customer import CustomerCreate, CustomerUpdate


class CustomerNotFoundError(Exception):
    """Raised when a customer is not found"""


class CustomerInUseError(Exception):
    """Raised when a customer is already in use"""


class CustomerService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, data: CustomerCreate) -> Customer:
        customer = Customer(**data.model_dump())

        self.session.add(customer)
        await self.session.flush()

        return customer

    async def get_by_id(self, customer_id: int) -> Customer:
        result = await self.session.execute(
            select(Customer).where(Customer.id == customer_id)
        )

        customer = result.scalar_one_or_none()

        if customer is None:
            raise CustomerNotFoundError("Customer not found")

        return customer

    async def get_all(self) -> list[Customer]:
        result = await self.session.execute(
            select(Customer).order_by(func.lower(Customer.name), Customer.name)
        )

        return list(result.scalars().all())

    async def update(self, customer_id: int, data: CustomerUpdate) -> Customer:
        customer = await self.get_by_id(customer_id)

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return customer

        new_name = update_data.get("name")

        if new_name == customer.name:
            return customer

        if new_name is not None:
            customer.name = new_name
            await self.session.flush()

        return customer

    async def delete(self, customer_id: int) -> None:
        customer = await self.get_by_id(customer_id)

        try:
            await self.session.delete(customer)
            await self.session.flush()

        except IntegrityError as exc:
            raise CustomerInUseError(
                "It is no possible to delete a customer that has associated sales"
            ) from exc
