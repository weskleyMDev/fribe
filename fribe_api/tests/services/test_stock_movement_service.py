from decimal import Decimal

from pydantic import ValidationError
import pytest

from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.models.stock_movement import MovementReason, MovementType
from fribe_api.schemas.stock_movement import StockMovementCreate
from fribe_api.services.product import ProductService
from fribe_api.services.stock_movement import (
    InsufficientStockError,
    StockMovementNotFoundError,
    StockMovementProductNotFoundError,
    StockMovementService,
)

MIN_LEN = 2


@pytest.mark.asyncio
async def test_create_stock_entry(
    test_session_factory,
    product_data,
    test_user_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = StockMovementService(uow.session)

        movement = await service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

        movement_id = movement.id

        assert movement.movement_type == MovementType.ENTRY
        assert movement.quantity == Decimal("10.000")
        assert movement.reason == MovementReason.INVENTORY_ADJUSTMENT
        assert movement.user_id == test_user_id

    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(product_id)

        assert product.quantity == Decimal("10.000")

        movement = await StockMovementService(uow.session).get_by_id(
            movement_id
        )

        assert movement.product_id == product_id


@pytest.mark.asyncio
async def test_create_stock_exit(
    test_session_factory,
    product_data,
    test_user_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product_service = ProductService(uow.session)
        product = await product_service.create(product_data)
        product.quantity = Decimal("10.000")
        product_id = product.id

        await uow.session.flush()

    async with UnitOfWork(test_session_factory) as uow:
        service = StockMovementService(uow.session)

        movement = await service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.EXIT,
                quantity=Decimal("3.000"),
                reason=MovementReason.OWN_USE,
            ),
            user_id=test_user_id,
        )

        assert movement.movement_type == MovementType.EXIT
        assert movement.quantity == Decimal("3.000")

    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(product_id)

        assert product.quantity == Decimal("7.000")


@pytest.mark.asyncio
async def test_create_stock_exit_insufficient_stock(
    test_session_factory,
    product_data,
    test_user_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    with pytest.raises(InsufficientStockError):
        async with UnitOfWork(test_session_factory) as uow:
            service = StockMovementService(uow.session)

            await service.create(
                StockMovementCreate(
                    product_id=product_id,
                    movement_type=MovementType.EXIT,
                    quantity=Decimal("5.000"),
                    reason=MovementReason.OWN_USE,
                ),
                user_id=test_user_id,
            )

    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(product_id)

        assert product.quantity == Decimal("0.000")


@pytest.mark.asyncio
async def test_create_fractional_entry_for_unit_product(
    test_session_factory,
    product_data,
    test_user_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    with pytest.raises(ValueError):
        async with UnitOfWork(test_session_factory) as uow:
            service = StockMovementService(uow.session)

            await service.create(
                StockMovementCreate(
                    product_id=product_id,
                    movement_type=MovementType.ENTRY,
                    quantity=Decimal("1.500"),
                    reason=MovementReason.INVENTORY_ADJUSTMENT,
                ),
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_create_fractional_exit_for_unit_product(
    test_session_factory,
    product_data,
    test_user_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product.quantity = Decimal("10.000")
        product_id = product.id
        await uow.session.flush()

    with pytest.raises(ValueError):
        async with UnitOfWork(test_session_factory) as uow:
            service = StockMovementService(uow.session)

            await service.create(
                StockMovementCreate(
                    product_id=product_id,
                    movement_type=MovementType.EXIT,
                    quantity=Decimal("1.500"),
                    reason=MovementReason.OWN_USE,
                ),
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_create_fractional_movement_for_kg_product(
    test_session_factory,
    product_kg_data,
    test_user_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_kg_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = StockMovementService(uow.session)

        movement = await service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("2.500"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

        assert movement.quantity == Decimal("2.500")

    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).get_by_id(product_id)

        assert product.quantity == Decimal("2.500")


@pytest.mark.asyncio
async def test_stock_movement_product_not_found(
    test_session_factory,
    test_user_id,
):
    with pytest.raises(StockMovementProductNotFoundError):
        async with UnitOfWork(test_session_factory) as uow:
            service = StockMovementService(uow.session)

            await service.create(
                StockMovementCreate(
                    product_id=999999,
                    movement_type=MovementType.ENTRY,
                    quantity=Decimal("5.000"),
                    reason=MovementReason.INVENTORY_ADJUSTMENT,
                ),
                user_id=test_user_id,
            )


@pytest.mark.asyncio
async def test_get_stock_movement_by_id_not_found(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = StockMovementService(uow.session)

        with pytest.raises(StockMovementNotFoundError):
            await service.get_by_id(999999)


@pytest.mark.asyncio
async def test_get_stock_movements_by_product(
    test_session_factory,
    product_data,
    test_user_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = StockMovementService(uow.session)

        await service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("10.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

        await service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.EXIT,
                quantity=Decimal("2.000"),
                reason=MovementReason.OWN_USE,
            ),
            user_id=test_user_id,
        )

    async with UnitOfWork(test_session_factory) as uow:
        service = StockMovementService(uow.session)

        movements = await service.get_by_product(product_id)

        assert len(movements) == MIN_LEN
        assert movements[0].movement_type == MovementType.EXIT
        assert movements[1].movement_type == MovementType.ENTRY


@pytest.mark.asyncio
async def test_get_stock_movements_by_product_not_found(
    test_session_factory,
):
    async with UnitOfWork(test_session_factory) as uow:
        service = StockMovementService(uow.session)

        with pytest.raises(StockMovementProductNotFoundError):
            await service.get_by_product(999999)


@pytest.mark.asyncio
async def test_get_all_stock_movements(
    test_session_factory,
    product_data,
    test_user_id,
):
    async with UnitOfWork(test_session_factory) as uow:
        product = await ProductService(uow.session).create(product_data)
        product_id = product.id

    async with UnitOfWork(test_session_factory) as uow:
        service = StockMovementService(uow.session)

        await service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.ENTRY,
                quantity=Decimal("5.000"),
                reason=MovementReason.INVENTORY_ADJUSTMENT,
            ),
            user_id=test_user_id,
        )

        await service.create(
            StockMovementCreate(
                product_id=product_id,
                movement_type=MovementType.EXIT,
                quantity=Decimal("1.000"),
                reason=MovementReason.OWN_USE,
            ),
            user_id=test_user_id,
        )

    async with UnitOfWork(test_session_factory) as uow:
        service = StockMovementService(uow.session)

        movements = await service.get_all()

        assert len(movements) == MIN_LEN
        assert movements[0].movement_type == MovementType.EXIT
        assert movements[1].movement_type == MovementType.ENTRY


def test_stock_movement_rejects_sale_reason(product_data):
    with pytest.raises(ValidationError):
        StockMovementCreate(
            product_id=1,
            movement_type=MovementType.EXIT,
            quantity=Decimal("1.000"),
            reason=MovementReason.SALE,
        )


def test_stock_movement_rejects_sale_cancellation_reason():
    with pytest.raises(ValidationError):
        StockMovementCreate(
            product_id=1,
            movement_type=MovementType.ENTRY,
            quantity=Decimal("1.000"),
            reason=MovementReason.SALE_CANCELLATION,
        )


def test_stock_movement_rejects_own_use_entry():
    with pytest.raises(ValidationError):
        StockMovementCreate(
            product_id=1,
            movement_type=MovementType.ENTRY,
            quantity=Decimal("1.000"),
            reason=MovementReason.OWN_USE,
        )
