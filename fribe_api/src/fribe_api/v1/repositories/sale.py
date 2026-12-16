from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from fribe_api.v1.core.constants import DEFAULT_RESULT_LIMIT
from fribe_api.v1.models.customer import Customer
from fribe_api.v1.models.product import Product
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_item import SaleItem
from fribe_api.v1.models.sale_payment import SalePayment
from fribe_api.v1.models.stock_movement import StockMovement


class SaleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, sale_id: int) -> Sale | None:
        result = await self.session.execute(
            select(Sale)
            .where(Sale.id == sale_id)
            .options(
                selectinload(Sale.items),
                selectinload(Sale.payments),
                joinedload(Sale.user),
                joinedload(Sale.customer),
            )
        )

        return result.scalar_one_or_none()

    async def get_by_id_for_update(
        self,
        sale_id: int,
    ) -> Sale | None:
        result = await self.session.execute(
            select(Sale).where(Sale.id == sale_id).with_for_update()
        )

        return result.scalar_one_or_none()

    async def get_all(self, skip: int) -> list[Sale]:
        result = await self.session.execute(
            select(Sale)
            .options(
                selectinload(Sale.items),
                selectinload(Sale.payments),
            )
            .order_by(
                desc(Sale.created_at),
                desc(Sale.id),
            )
            .offset(skip)
            .limit(DEFAULT_RESULT_LIMIT)
        )

        return list(result.scalars().all())

    async def get_by_customer(self, customer_id: int, skip: int) -> list[Sale]:
        result = await self.session.execute(
            select(Sale)
            .where(Sale.customer_id == customer_id)
            .options(
                selectinload(Sale.items),
                selectinload(Sale.payments),
            )
            .order_by(
                desc(Sale.created_at),
                desc(Sale.id),
            )
            .offset(skip)
            .limit(DEFAULT_RESULT_LIMIT)
        )

        return list(result.scalars().all())

    async def customer_exists(self, customer_id: int) -> bool:
        result = await self.session.execute(
            select(Customer.id).where(Customer.id == customer_id)
        )

        return result.scalar_one_or_none() is not None

    async def get_sale_items(self, sale_id: int) -> list[SaleItem]:
        result = await self.session.execute(
            select(SaleItem)
            .where(SaleItem.sale_id == sale_id)
            .order_by(SaleItem.product_id)
        )

        return list(result.scalars().all())

    async def get_products_for_update(
        self, product_ids: list[int]
    ) -> list[Product]:
        if not product_ids:
            return []

        result = await self.session.execute(
            select(Product)
            .where(Product.id.in_(product_ids))
            .order_by(Product.id)
            .with_for_update()
        )

        return list(result.scalars().all())

    async def create(self, sale: Sale) -> Sale:
        self.session.add(sale)
        await self.session.flush()

        return sale

    def add_item(self, item: SaleItem) -> SaleItem:
        self.session.add(item)
        return item

    def add_payment(self, payment: SalePayment) -> SalePayment:
        self.session.add(payment)
        return payment

    def add_stock_movement(self, movement: StockMovement) -> StockMovement:
        self.session.add(movement)
        return movement

    async def flush(self) -> None:
        await self.session.flush()

    async def get_with_relationships(self, sale_id: int) -> Sale | None:
        result = await self.session.execute(
            select(Sale)
            .where(Sale.id == sale_id)
            .options(
                selectinload(Sale.items),
                selectinload(Sale.payments),
            )
            .execution_options(populate_existing=True)
        )

        return result.scalar_one_or_none()

    async def refresh_sale(self, sale: Sale) -> Sale:
        await self.session.refresh(
            sale,
            attribute_names=["items", "payments", "updated_at"],
        )

        return sale
