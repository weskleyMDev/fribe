from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.constants import DEFAULT_RESULT_LIMIT
from fribe_api.v1.core.exceptions.customer import CustomerInUseError
from fribe_api.v1.models.customer import Customer


class CustomerRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def _is_customer_in_use_error(exc: IntegrityError) -> bool:
        original_error = exc.orig

        while original_error is not None:
            sqlstate = getattr(original_error, "sqlstate", None)
            constraint = getattr(original_error, "constraint_name", None)

            if sqlstate == "23503" and constraint == "sales_customer_id_fkey":
                return True

            original_error = (
                original_error.__cause__ or original_error.__context__
            )

        return False

    async def create(self, customer: Customer) -> Customer:
        self.session.add(customer)
        await self.session.flush()

        return customer

    async def get_by_id(self, customer_id: int) -> Customer | None:
        result = await self.session.execute(
            select(Customer).where(Customer.id == customer_id)
        )

        return result.scalar_one_or_none()

    async def get_all(self, skip: int) -> list[Customer]:
        result = await self.session.execute(
            select(Customer)
            .order_by(func.lower(Customer.name), Customer.id)
            .offset(skip)
            .limit(DEFAULT_RESULT_LIMIT)
        )

        return list(result.scalars().all())

    async def update(self, customer: Customer) -> Customer:
        await self.session.flush()

        return customer

    async def delete(self, customer: Customer) -> None:
        await self.session.delete(customer)

        try:
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_customer_in_use_error(exc):
                raise CustomerInUseError from exc
