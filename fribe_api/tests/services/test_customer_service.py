from datetime import datetime, timezone
from decimal import Decimal

from pydantic import ValidationError
import pytest

from fribe_api.core.secutiry import hash_password
from fribe_api.infrastructure.unit_of_work import UnitOfWork
from fribe_api.models.role import Role, RoleType
from fribe_api.models.sale import PaymentStatus, Sale, SaleStatus
from fribe_api.models.user import User
from fribe_api.schemas.customer import CustomerCreate, CustomerUpdate
from fribe_api.services.customer import (
    CustomerInUseError,
    CustomerNotFoundError,
    CustomerService,
)


@pytest.mark.asyncio
async def test_create_customer(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        customer = await service.create(CustomerCreate(name="João Silva"))

        customer_id = customer.id

    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        saved_customer = await service.get_by_id(customer_id)

        assert saved_customer.name == "João Silva"


@pytest.mark.asyncio
async def test_list_customers(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        await service.create(CustomerCreate(name="Carlos"))
        await service.create(CustomerCreate(name="Ana"))
        await service.create(CustomerCreate(name="Bruno"))

    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        customers = await service.get_all()

        names = [customer.name for customer in customers]

        assert names == ["Ana", "Bruno", "Carlos"]


@pytest.mark.asyncio
async def test_update_customer(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        customer = await service.create(CustomerCreate(name="João Silva"))

        customer_id = customer.id

    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        updated = await service.update(
            customer_id,
            CustomerUpdate(name="João Santos"),
        )

        assert updated.name == "João Santos"


@pytest.mark.asyncio
async def test_update_customer_without_changes(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        customer = await service.create(CustomerCreate(name="Maria Silva"))

        customer_id = customer.id

    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        updated = await service.update(
            customer_id,
            CustomerUpdate(),
        )

        assert updated.name == "Maria Silva"


@pytest.mark.asyncio
async def test_customer_not_found(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        with pytest.raises(CustomerNotFoundError):
            await service.get_by_id(999999)


@pytest.mark.asyncio
async def test_update_customer_not_found(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        with pytest.raises(CustomerNotFoundError):
            await service.update(
                999999,
                CustomerUpdate(name="Novo Nome"),
            )


@pytest.mark.asyncio
async def test_update_customer_with_null_name():
    with pytest.raises(ValidationError):
        CustomerUpdate(name=None)


@pytest.mark.asyncio
async def test_delete_customer(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        customer = await service.create(
            CustomerCreate(name="Cliente Para Excluir")
        )

        customer_id = customer.id

    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        await service.delete(customer_id)

    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        with pytest.raises(CustomerNotFoundError):
            await service.get_by_id(customer_id)


@pytest.mark.asyncio
async def test_delete_customer_not_found(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        with pytest.raises(CustomerNotFoundError):
            await service.delete(999999)


@pytest.mark.asyncio
async def test_delete_customer_with_sales(test_session_factory):
    async with UnitOfWork(test_session_factory) as uow:
        role = Role(
            name=RoleType.USER,
            description="Regular user",
        )

        uow.session.add(role)
        await uow.session.flush()

        user = User(
            name="Test User",
            email="test.customer@example.com",
            password=hash_password("TestPassword123"),
            role_id=role.id,
        )

        uow.session.add(user)
        await uow.session.flush()

        service = CustomerService(uow.session)

        customer = await service.create(
            CustomerCreate(name="Cliente Com Venda")
        )

        customer_id = customer.id

        sale = Sale(
            gross_total=Decimal("100.00"),
            discount_type="none",
            discount_value=Decimal("0.00"),
            discount_amount=Decimal("0.00"),
            total=Decimal("100.00"),
            paid_amount=Decimal("100.00"),
            status=SaleStatus.COMPLETED.value,
            payment_status=PaymentStatus.PAID.value,
            completed_at=datetime.now(timezone.utc),
            user_id=user.id,
            customer_id=customer_id,
        )

        uow.session.add(sale)
        await uow.session.flush()

    with pytest.raises(CustomerInUseError):
        async with UnitOfWork(test_session_factory) as uow:
            service = CustomerService(uow.session)

            await service.delete(customer_id)

    async with UnitOfWork(test_session_factory) as uow:
        service = CustomerService(uow.session)

        saved_customer = await service.get_by_id(customer_id)

        assert saved_customer.name == "Cliente Com Venda"

