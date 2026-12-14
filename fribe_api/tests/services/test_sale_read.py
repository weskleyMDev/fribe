from decimal import Decimal

import pytest

from fribe_api.v1.core.exceptions.sale import (
    SaleCustomerNotFoundError,
    SaleNotFoundError,
)
from fribe_api.v1.enums.sale import DiscountType
from fribe_api.v1.schemas.sale import SaleCreate, SaleResponse
from fribe_api.v1.schemas.sale_item import SaleItemCreate
from fribe_api.v1.services.sale import SaleService
from tests.services.test_sale_create import (
    MIN_LENGTH,
    _create_product_with_stock,
)


async def _create_sale(
    session_factory,
    user_id: int,
    customer_id: int | None,
    product_id: int,
) -> int:
    async with session_factory() as session, session.begin():
        service = SaleService(session, user_id)

        sale = await service.create(
            SaleCreate(
                customer_id=customer_id,
                items=[
                    SaleItemCreate(
                        product_id=product_id,
                        quantity=Decimal("1.000"),
                    )
                ],
                discount_type=DiscountType.NONE,
                payments=[],
            )
        )

        return sale.id


@pytest.mark.asyncio
async def test_get_by_id(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    product_id = await _create_product_with_stock(
        concurrency_session_factory,
        concurrency_category_id,
        concurrency_user_id,
        Decimal("5.000"),
    )

    sale_id = await _create_sale(
        concurrency_session_factory,
        concurrency_user_id,
        concurrency_customer_id,
        product_id,
    )

    async with concurrency_session_factory() as session:
        service = SaleService(session, concurrency_user_id)

        sale = await service.get_by_id(sale_id)

        assert isinstance(sale, SaleResponse)
        assert sale.id == sale_id
        assert sale.customer_id == concurrency_customer_id
        assert sale.gross_total == Decimal("15.00")
        assert sale.total == Decimal("15.00")
        assert sale.paid_amount == Decimal("0.00")
        assert sale.remaining_amount == Decimal("15.00")
        assert len(sale.items) == 1
        assert len(sale.payments) == 0


@pytest.mark.asyncio
async def test_get_by_id_not_found(
    concurrency_session_factory,
    concurrency_user_id,
):
    async with concurrency_session_factory() as session:
        service = SaleService(session, concurrency_user_id)

        with pytest.raises(SaleNotFoundError):
            await service.get_by_id(999999999)


@pytest.mark.asyncio
async def test_get_all(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    product_id = await _create_product_with_stock(
        concurrency_session_factory,
        concurrency_category_id,
        concurrency_user_id,
        Decimal("5.000"),
    )

    sale_ids = []

    for _ in range(3):
        sale_id = await _create_sale(
            concurrency_session_factory,
            concurrency_user_id,
            concurrency_customer_id,
            product_id,
        )
        sale_ids.append(sale_id)

    async with concurrency_session_factory() as session:
        service = SaleService(session, concurrency_user_id)

        sales = await service.get_all()

        assert len(sales) >= (MIN_LENGTH + 1)
        assert all(isinstance(sale, SaleResponse) for sale in sales)

        returned_ids = [sale.id for sale in sales]

        for sale_id in sale_ids:
            assert sale_id in returned_ids

        assert returned_ids == sorted(
            returned_ids,
            key=lambda sale_id: next(
                (
                    (sale.created_at, sale.id)
                    for sale in sales
                    if sale.id == sale_id
                ),
                None,
            ),
            reverse=True,
        )


@pytest.mark.asyncio
async def test_get_by_customer(
    concurrency_session_factory,
    concurrency_user_id,
    concurrency_category_id,
    concurrency_customer_id,
):
    product_id = await _create_product_with_stock(
        concurrency_session_factory,
        concurrency_category_id,
        concurrency_user_id,
        Decimal("5.000"),
    )

    sale_ids = []

    for _ in range(2):
        sale_id = await _create_sale(
            concurrency_session_factory,
            concurrency_user_id,
            concurrency_customer_id,
            product_id,
        )
        sale_ids.append(sale_id)

    async with concurrency_session_factory() as session:
        service = SaleService(session, concurrency_user_id)

        sales = await service.get_by_customer(concurrency_customer_id)

        assert len(sales) >= MIN_LENGTH
        assert all(
            sale.customer_id == concurrency_customer_id for sale in sales
        )
        assert all(isinstance(sale, SaleResponse) for sale in sales)

        returned_ids = [sale.id for sale in sales]

        for sale_id in sale_ids:
            assert sale_id in returned_ids


@pytest.mark.asyncio
async def test_get_by_customer_not_found(
    concurrency_session_factory,
    concurrency_user_id,
):
    async with concurrency_session_factory() as session:
        service = SaleService(session, concurrency_user_id)

        with pytest.raises(SaleCustomerNotFoundError):
            await service.get_by_customer(999999999)
