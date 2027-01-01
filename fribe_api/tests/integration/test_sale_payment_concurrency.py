
import asyncio
from decimal import Decimal
from uuid import uuid4
from datetime import datetime, UTC

import pytest
from sqlalchemy import select

from fribe_api.v1.core.exceptions.sale import SalePaymentAlreadyProcessedError
from fribe_api.v1.enums.sale_payment_status import SalePaymentStatus
from fribe_api.v1.infrastructure.unit_of_work import UnitOfWork
from fribe_api.v1.models.role import Role
from fribe_api.v1.models.sale import Sale
from fribe_api.v1.models.sale_payment import SalePayment
from fribe_api.v1.models.user import User
from fribe_api.v1.models.customer import Customer
from fribe_api.v1.enums.role import RoleType
from fribe_api.v1.enums.sale import SaleStatus, PaymentStatus
from fribe_api.v1.services.sale.sale_command import SaleCommandService

@pytest.fixture
def anyio_backend():
    return "asyncio"


async def create_admin(session_factory):
    async with UnitOfWork(session_factory) as uow:
        result = await uow.session.execute(
            select(Role).where(Role.name == RoleType.ADMIN.value)
        )
        role = result.scalar_one_or_none()

        if role is None:
            role = Role(
                name=RoleType.ADMIN.value,
                description="Administrador",
            )
            uow.session.add(role)
            await uow.session.flush()

        admin = User(
            name="Admin Test",
            email=f"admin-{uuid4().hex}@example.com",
            password="test-password",
            role_id=role.id,
        )

        uow.session.add(admin)
        await uow.session.flush()

        return admin.id


async def create_sale_with_payments(
    session_factory,
    user_id: int,
    amounts: list[Decimal],
    sale_total: Decimal,
):
    async with UnitOfWork(session_factory) as uow:
        customer = Customer(name="Customer Test")
        uow.session.add(customer)
        await uow.session.flush()

        total = sum(amounts, Decimal("0.00"))

        sale = Sale(
            idempotency_key=str(uuid4()),
            customer_id=customer.id,
            user_id=user_id,
            gross_total=sale_total,
            discount_type="none",
            discount_value=Decimal("0.00"),
            discount_amount=Decimal("0.00"),
            total=sale_total,
            paid_amount=Decimal("0.00"),
            status=SaleStatus.COMPLETED.value,
            payment_status=PaymentStatus.PENDING.value,
            completed_at=datetime.now(UTC),
            cancelled_at=None,
        )

        uow.session.add(sale)
        await uow.session.flush()

        payments = [
            SalePayment(
                sale_id=sale.id,
                amount=amount,
                method="cash",
                status=SalePaymentStatus.PENDING.value,
            )
            for amount in amounts
        ]

        uow.session.add_all(payments)
        await uow.session.flush()

        return sale.id, [payment.id for payment in payments]


async def confirm_payment(
    session_factory,
    admin_id: int,
    payment_id: int,
    barrier: asyncio.Barrier,
):
    await barrier.wait()

    async with UnitOfWork(session_factory) as uow:
        service = SaleCommandService(
            session=uow.session,
            user_id=admin_id,
        )

        return await service.confirm_payment(payment_id)


async def get_persisted_state(session_factory, sale_id, payment_ids):
    async with session_factory() as session:
        sale = await session.get(Sale, sale_id)

        result = await session.execute(
            select(SalePayment).where(
                SalePayment.id.in_(payment_ids)
            )
        )

        payments = list(result.scalars().all())

        return sale, payments


@pytest.mark.asyncio
async def test_same_payment_cannot_be_confirmed_twice(
    concurrency_session_factory,
):
    admin_a = await create_admin(concurrency_session_factory)
    admin_b = await create_admin(concurrency_session_factory)

    user_id = admin_a

    sale_id, payment_ids = await create_sale_with_payments(
        concurrency_session_factory,
        user_id,
        [Decimal("10.00")],
        sale_total=Decimal("20.00"),
    )

    barrier = asyncio.Barrier(2)

    results = await asyncio.gather(
        confirm_payment(
            concurrency_session_factory,
            admin_a,
            payment_ids[0],
            barrier,
        ),
        confirm_payment(
            concurrency_session_factory,
            admin_b,
            payment_ids[0],
            barrier,
        ),
        return_exceptions=True,
    )

    successes = [r for r in results if not isinstance(r, Exception)]
    failures = [r for r in results if isinstance(r, Exception)]

    assert len(successes) == 1
    assert len(failures) == 1
    assert isinstance(
        failures[0],
        SalePaymentAlreadyProcessedError,
    )

    sale, payments = await get_persisted_state(
        concurrency_session_factory,
        sale_id,
        payment_ids,
    )

    assert sale.paid_amount == Decimal("10.00")
    assert sale.payment_status == PaymentStatus.PARTIAL.value

    assert len(payments) == 1
    assert payments[0].status == SalePaymentStatus.CONFIRMED.value
    assert payments[0].confirmed_by_user_id in {admin_a, admin_b}


@pytest.mark.asyncio
async def test_different_payments_of_same_sale_are_confirmed_concurrently(
    concurrency_session_factory,
):
    admin_a = await create_admin(concurrency_session_factory)
    admin_b = await create_admin(concurrency_session_factory)

    sale_id, payment_ids = await create_sale_with_payments(
        concurrency_session_factory,
        admin_a,
        [
            Decimal("30.00"),
            Decimal("40.00"),
        ],
        sale_total=Decimal("100.00"),
    )

    barrier = asyncio.Barrier(2)

    results = await asyncio.gather(
        confirm_payment(
            concurrency_session_factory,
            admin_a,
            payment_ids[0],
            barrier,
        ),
        confirm_payment(
            concurrency_session_factory,
            admin_b,
            payment_ids[1],
            barrier,
        ),
        return_exceptions=True,
    )

    failures = [r for r in results if isinstance(r, Exception)]

    assert not failures

    sale, payments = await get_persisted_state(
        concurrency_session_factory,
        sale_id,
        payment_ids,
    )

    assert sale.paid_amount == Decimal("70.00")
    assert sale.payment_status == PaymentStatus.PARTIAL.value
    assert sale.remaining_amount == Decimal("30.00")

    assert len(payments) == 2
    assert all(
        payment.status == SalePaymentStatus.CONFIRMED.value
        for payment in payments
    )

    assert {
        payment.confirmed_by_user_id for payment in payments
    } == {admin_a, admin_b}
