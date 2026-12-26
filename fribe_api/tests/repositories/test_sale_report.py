from datetime import UTC, datetime
from decimal import Decimal

import pytest

from fribe_api.v1.models.sale import Sale
from fribe_api.v1.repositories.sale_report import SaleReportRepository

SALE_COUNT = 2


@pytest.mark.asyncio
async def test_get_sale_financial_summary(
    test_session_factory,
    auth_test_user: dict,
):
    user_id = auth_test_user["id"]

    async with test_session_factory() as session, session.begin():
        sales = [
            Sale(
                gross_total=Decimal("100.00"),
                discount_type="fixed",
                discount_value=Decimal("10.00"),
                discount_amount=Decimal("10.00"),
                total=Decimal("90.00"),
                paid_amount=Decimal("90.00"),
                status="completed",
                payment_status="paid",
                user_id=user_id,
                completed_at=datetime(2026, 12, 26, 12, tzinfo=UTC),
            ),
            Sale(
                gross_total=Decimal("200.00"),
                discount_type="fixed",
                discount_value=Decimal("20.00"),
                discount_amount=Decimal("20.00"),
                total=Decimal("180.00"),
                paid_amount=Decimal("180.00"),
                status="completed",
                payment_status="paid",
                user_id=user_id,
                completed_at=datetime(2026, 12, 26, 15, tzinfo=UTC),
            ),
            Sale(
                gross_total=Decimal("300.00"),
                discount_type="fixed",
                discount_value=Decimal("30.00"),
                discount_amount=Decimal("30.00"),
                total=Decimal("270.00"),
                paid_amount=Decimal("270.00"),
                status="cancelled",
                payment_status="paid",
                user_id=user_id,
                completed_at=datetime(2026, 12, 26, 16, tzinfo=UTC),
                cancelled_at=datetime(2026, 12, 27, 10, tzinfo=UTC),
            ),
        ]

        session.add_all(sales)
        await session.flush()

        repository = SaleReportRepository(session)

        summary = await repository.get_sale_financial_summary(
            start=datetime(2026, 12, 26, 3, tzinfo=UTC),
            end=datetime(2026, 12, 27, 3, tzinfo=UTC),
        )

        assert summary.gross_total == Decimal("300.00")
        assert summary.discount_amount == Decimal("30.00")
        assert summary.net_total == Decimal("270.00")
        assert summary.sales_count == SALE_COUNT
        assert summary.average_ticket == Decimal("135.00")
