from decimal import Decimal

import pytest

from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.models.product import UnitOfMeasure
from fribe_api.models.stock_movement import (
    MovementReason,
    MovementType,
    StockMovement,
)
from fribe_api.schemas.product import ProductCreate, ProductUpdate
from fribe_api.services.product import (
    ProductAlreadyExistsError,
    ProductCategoryNotFoundError,
    ProductInUseError,
    ProductNotFoundError,
    ProductService,
)


@pytest.mark.asyncio
async def test_create_product(test_session_factory, product_data):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        product = await service.create(product_data)

        product_id = product.id

        assert product.sku == "PROD-001"
        assert product.name == "Produto Teste"
        assert product.quantity == Decimal("0.000")

    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        saved_product = await service.get_by_id(product_id)

        assert saved_product.quantity == Decimal("0.000")


@pytest.mark.asyncio
async def test_get_product_by_id(test_session_factory, product_data):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        product = await service.create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        saved_product = await service.get_by_id(product_id)

        assert saved_product.sku == "PROD-001"


@pytest.mark.asyncio
async def test_get_product_by_sku(test_session_factory, product_data):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        await service.create(product_data)

    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        product = await service.get_by_sku("PROD-001")

        assert product.name == "Produto Teste"


@pytest.mark.asyncio
async def test_list_products(test_session_factory, category_id):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        await service.create(
            ProductCreate(
                sku="PROD-002",
                name="Zebra",
                price=Decimal("10.00"),
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=category_id,
            )
        )

        await service.create(
            ProductCreate(
                sku="PROD-003",
                name="abacaxi",
                price=Decimal("5.00"),
                unit_of_measure="un",
                category_id=category_id,
            )
        )

        await service.create(
            ProductCreate(
                sku="PROD-004",
                name="Banana",
                price=Decimal("3.00"),
                unit_of_measure="kg",
                category_id=category_id,
            )
        )

    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        products = await service.get_all()

        names = [product.name for product in products]

        assert names == ["abacaxi", "Banana", "Zebra"]


@pytest.mark.asyncio
async def test_update_product(
    test_session_factory,
    product_data,
):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        product = await service.create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        updated = await service.update(
            product_id,
            ProductUpdate(
                name="Produto Atualizado",
                price=Decimal("20.00"),
            ),
        )

        assert updated.name == "Produto Atualizado"
        assert updated.price == Decimal("20.00")
        assert updated.quantity == Decimal("0.000")


@pytest.mark.asyncio
async def test_update_product_category(
    test_session_factory,
    product_data,
    second_category_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        product = await service.create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        updated = await service.update(
            product_id,
            ProductUpdate(category_id=second_category_id),
        )

        assert updated.category_id == second_category_id


@pytest.mark.asyncio
async def test_update_product_without_changes(
    test_session_factory,
    product_data,
):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        product = await service.create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        updated = await service.update(
            product_id,
            ProductUpdate(),
        )

        assert updated.name == "Produto Teste"


@pytest.mark.asyncio
async def test_product_not_found(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        with pytest.raises(ProductNotFoundError):
            await service.get_by_id(999999)


@pytest.mark.asyncio
async def test_product_sku_not_found(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        with pytest.raises(ProductNotFoundError):
            await service.get_by_sku("SKU-INEXISTENTE")


@pytest.mark.asyncio
async def test_duplicate_product_sku(
    test_session_factory,
    product_data,
):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        await service.create(product_data)

    duplicate_data = product_data.model_copy(update={"name": "Outro Produto"})

    with pytest.raises(ProductAlreadyExistsError):
        async with UnitOfWork(test_session_factory) as uow:
            service = ProductService(uow.session)
            await service.create(duplicate_data)


@pytest.mark.asyncio
async def test_update_duplicate_sku(
    test_session_factory,
    category_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        await service.create(
            ProductCreate(
                sku="PROD-001",
                name="Produto A",
                price=Decimal("10.00"),
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=category_id,
            )
        )

        product_b = await service.create(
            ProductCreate(
                sku="PROD-002",
                name="Produto B",
                price=Decimal("20.00"),
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=category_id,
            )
        )

        product_b_id = product_b.id

    with pytest.raises(ProductAlreadyExistsError):
        async with UnitOfWork(test_session_factory) as uow:
            service = ProductService(uow.session)

            await service.update(
                product_b_id,
                ProductUpdate(sku="PROD-001"),
            )


@pytest.mark.asyncio
async def test_create_product_invalid_category(
    test_session_factory,
):
    with pytest.raises(ProductCategoryNotFoundError):
        async with UnitOfWork(test_session_factory) as uow:
            service = ProductService(uow.session)

            await service.create(
                ProductCreate(
                    sku="PROD-INVALID",
                    name="Produto Inválido",
                    price=Decimal("10.00"),
                    unit_of_measure=UnitOfMeasure.UNIT,
                    category_id=999999,
                )
            )


@pytest.mark.asyncio
async def test_update_product_invalid_category(
    test_session_factory,
    product_data,
):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        product = await service.create(product_data)
        product_id = product.id

    with pytest.raises(ProductCategoryNotFoundError):
        async with UnitOfWork(test_session_factory) as uow:
            service = ProductService(uow.session)

            await service.update(
                product_id,
                ProductUpdate(category_id=999999),
            )


@pytest.mark.asyncio
async def test_delete_product(
    test_session_factory,
    product_data,
):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        product = await service.create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        await service.delete(product_id)

    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        with pytest.raises(ProductNotFoundError):
            await service.get_by_id(product_id)


@pytest.mark.asyncio
async def test_delete_product_not_found(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)

        with pytest.raises(ProductNotFoundError):
            await service.delete(999999)


@pytest.mark.asyncio
async def test_delete_product_with_stock_movements(
    test_session_factory,
    product_data,
    test_user_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        service = ProductService(uow.session)
        product = await service.create(product_data)
        product_id = product.id

        movement = StockMovement(
            movement_type=MovementType.ENTRY.value,
            quantity=Decimal("5.000"),
            reason=MovementReason.INVENTORY_ADJUSTMENT.value,
            product_id=product_id,
            user_id=test_user_id,
        )

        uow.session.add(movement)
        await uow.session.flush()

    with pytest.raises(ProductInUseError):
        async with UnitOfWork(test_session_factory) as uow:
            service = ProductService(uow.session)
            await service.delete(product_id)


@pytest.mark.asyncio
async def test_delete_product_with_sale_items(
    test_session_factory,
    product_data,
):
    # Este teste será complementado com a criação de uma Sale
    # e SaleItem válidos, respeitando as FKs e constraints
    # dos respectivos models.
    pass
