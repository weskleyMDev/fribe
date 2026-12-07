from decimal import Decimal

import pytest

from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.models.product import Product, UnitOfMeasure
from fribe_api.schemas.category import CategoryCreate, CategoryUpdate
from fribe_api.services.category import (
    CategoryAlreadyExistsError,
    CategoryInUseError,
    CategoryNotFoundError,
    CategoryService,
)


@pytest.mark.asyncio
async def test_create_category(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        category = await service.create(CategoryCreate(name="Bebidas"))

        category_id = category.id

    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        saved_category = await service.get_by_id(category_id)

        assert saved_category.name == "Bebidas"


@pytest.mark.asyncio
async def test_list_categories(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        await service.create(CategoryCreate(name="Alimentos"))
        await service.create(CategoryCreate(name="Bebidas"))

    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        categories = await service.get_all()

        names = [category.name for category in categories]

        assert "Alimentos" in names
        assert "Bebidas" in names


@pytest.mark.asyncio
async def test_update_category(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        category = await service.create(CategoryCreate(name="Higiene"))

        category_id = category.id

    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        updated = await service.update(
            category_id,
            CategoryUpdate(name="Higiene Pessoal"),
        )

        assert updated.name == "Higiene Pessoal"


@pytest.mark.asyncio
async def test_duplicate_category(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        await service.create(CategoryCreate(name="Bebidas"))

    with pytest.raises(CategoryAlreadyExistsError):
        async with UnitOfWork(test_session_factory) as uow:
            service = CategoryService(uow.session)

            await service.create(CategoryCreate(name="Bebidas"))

    # Verifica se uma nova transação continua funcionando.
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        categories = await service.get_all()

        assert sum(c.name == "Bebidas" for c in categories) == 1


@pytest.mark.asyncio
async def test_category_not_found(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        with pytest.raises(CategoryNotFoundError):
            await service.get_by_id(999999)


@pytest.mark.asyncio
async def test_delete_category(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        category = await service.create(
            CategoryCreate(name="Categoria Para Excluir")
        )

        category_id = category.id

    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        await service.delete(category_id)

    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        with pytest.raises(CategoryNotFoundError):
            await service.get_by_id(category_id)


@pytest.mark.asyncio
async def test_delete_category_with_products(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        category = await service.create(
            CategoryCreate(name="Categoria Com Produto")
        )

        category_id = category.id

        product = Product(
            sku="TEST-CAT-001",
            name="Produto de Teste",
            quantity=Decimal("10.000"),
            minimum_quantity=Decimal("2.000"),
            price=Decimal("15.00"),
            cost_price=Decimal("8.00"),
            unit_of_measure=UnitOfMeasure.UNIT.value,
            category_id=category_id,
        )

        uow.session.add(product)
        await uow.session.flush()

    with pytest.raises(CategoryInUseError):
        async with UnitOfWork(test_session_factory) as uow:
            service = CategoryService(uow.session)

            await service.delete(category_id)

    # Confirma que a categoria continua existindo.
    async with UnitOfWork(test_session_factory) as uow:
        service = CategoryService(uow.session)

        saved_category = await service.get_by_id(category_id)

        assert saved_category.name == "Categoria Com Produto"
