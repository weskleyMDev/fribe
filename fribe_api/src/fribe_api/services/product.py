from decimal import Decimal
from typing import Any
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.core.exceptions.product import (
    ProductCategoryNotFoundError,
    ProductInUseError,
    ProductNotFoundError,
)
from fribe_api.models.audit_log import AuditAction, AuditEntity
from fribe_api.models.category import Category
from fribe_api.models.product import Product
from fribe_api.models.stock_movement import StockMovement
from fribe_api.schemas.audit_log import AuditLogCreate
from fribe_api.schemas.product import (
    ProductCreate,
    ProductUpdate,
    validate_unit_quantity,
)
from fribe_api.services.audit_log import AuditLogService

LIMIT = 10


class ProductService:
    def __init__(self, session: AsyncSession, user_id: int) -> None:
        self.session = session
        self.user_id = user_id
        self.audit_service = AuditLogService(session)

    @staticmethod
    def _get_integrity_error_details(
        exc: IntegrityError,
    ) -> tuple[str | None, str | None]:
        original_error = exc.orig

        sqlstate = None
        constraint = None

        while original_error is not None:
            sqlstate = (
                sqlstate
                or getattr(original_error, "sqlstate", None)
                or getattr(original_error, "pgcode", None)
            )

            constraint = constraint or getattr(
                original_error, "constraint_name", None
            )

            diag = getattr(original_error, "diag", None)

            if diag is not None:
                constraint = constraint or getattr(
                    diag, "constraint_name", None
                )

            if sqlstate is not None and constraint is not None:
                break

            original_error = (
                original_error.__cause__ or original_error.__context__
            )

        return sqlstate, constraint

    @classmethod
    def _is_category_not_found_error(cls, exc: IntegrityError) -> bool:
        sqlstate, constraint = cls._get_integrity_error_details(exc)

        return (
            sqlstate == "23503" and constraint == "products_category_id_fkey"
        )

    @classmethod
    def _is_product_in_use_error(cls, exc: IntegrityError) -> bool:
        sqlstate, constraint = cls._get_integrity_error_details(exc)

        if sqlstate != "23503":
            return False

        if constraint is not None:
            return constraint in {
                "stock_movements_product_id_fkey",
                "sale_items_product_id_fkey",
            }

        original_error = exc.orig

        while original_error is not None:
            message = str(original_error)

            if (
                "stock_movements_product_id_fkey" in message
                or "sale_items_product_id_fkey" in message
            ):
                return True

            original_error = (
                original_error.__cause__ or original_error.__context__
            )

        return False

    async def create(self, data: ProductCreate) -> Product:
        category_result = await self.session.execute(
            select(Category.id).where(Category.id == data.category_id)
        )

        if category_result.scalar_one_or_none() is None:
            raise ProductCategoryNotFoundError

        product = Product(
            **data.model_dump(),
            sku=f"PRD-{uuid4().hex.upper()}",
            quantity=Decimal("0.000"),
        )

        try:
            self.session.add(product)
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_category_not_found_error(exc):
                raise ProductCategoryNotFoundError from exc
            raise

        return product

    async def get_by_id(self, product_id: int) -> Product:
        result = await self.session.execute(
            select(Product).where(Product.id == product_id)
        )

        product = result.scalar_one_or_none()

        if product is None:
            raise ProductNotFoundError

        return product

    async def get_by_sku(self, sku: str) -> Product:
        result = await self.session.execute(
            select(Product).where(Product.sku == sku)
        )

        product = result.scalar_one_or_none()

        if product is None:
            raise ProductNotFoundError

        return product

    async def get_all(self, skip: int = 0) -> list[Product]:
        result = await self.session.execute(
            select(Product)
            .order_by(func.lower(Product.name), Product.id)
            .offset(skip)
            .limit(LIMIT)
        )

        return list(result.scalars().all())

    async def update(self, product_id: int, data: ProductUpdate) -> Product:
        product = await self.get_by_id(product_id)

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return product

        new_category_id = update_data.get("category_id")

        if (
            new_category_id is not None
            and new_category_id != product.category_id
        ):
            category_result = await self.session.execute(
                select(Category.id).where(Category.id == new_category_id)
            )

            if category_result.scalar_one_or_none() is None:
                raise ProductCategoryNotFoundError

        new_minimum_quantity = update_data.get(
            "minimum_quantity", product.minimum_quantity
        )

        validate_unit_quantity(product.unit_of_measure, new_minimum_quantity)

        changes: dict[str, Any] = {}

        for field, new_value in update_data.items():
            old_value = getattr(product, field)

            if old_value != new_value:
                changes[field] = {"old": old_value, "new": new_value}

                setattr(product, field, new_value)

        if not changes:
            return product

        try:
            await self.session.flush()
            await self.session.refresh(product, attribute_names=["updated_at"])
            await self.audit_service.create_log(
                data=AuditLogCreate(
                    entity_type=AuditEntity.PRODUCT,
                    entity_id=product.id,
                    action=AuditAction.UPDATE,
                    changes=changes,
                ),
                user_id=self.user_id,
            )
        except IntegrityError as exc:
            if self._is_category_not_found_error(exc):
                raise ProductCategoryNotFoundError from exc
            raise

        return product

    async def delete(self, product_id: int):
        product = await self.get_by_id(product_id)

        movement_exists = await self.session.scalar(
            select(StockMovement.id)
            .where(StockMovement.product_id == product_id)
            .limit(1)
        )

        if movement_exists is not None:
            raise ProductInUseError

        try:
            await self.session.delete(product)
            await self.session.flush()
        except IntegrityError as exc:
            if self._is_product_in_use_error(exc):
                raise ProductInUseError from exc
            raise
