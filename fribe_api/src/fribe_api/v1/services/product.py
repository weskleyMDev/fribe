from decimal import Decimal
from typing import Any
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from fribe_api.v1.core.exceptions.product import (
    ProductCategoryNotFoundError,
    ProductHasStockError,
    ProductNotFoundError,
)
from fribe_api.v1.enums.audit_log import AuditAction, AuditEntity
from fribe_api.v1.models.product import Product
from fribe_api.v1.repositories.product import ProductRepository
from fribe_api.v1.schemas.audit_log import AuditLogCreate
from fribe_api.v1.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
    validate_unit_quantity,
)
from fribe_api.v1.services.audit_log import AuditLogService


class ProductService:
    def __init__(self, session: AsyncSession, user_id: int) -> None:
        self.repository = ProductRepository(session)
        self.audit_service = AuditLogService(session)
        self.user_id = user_id

    @staticmethod
    def _to_response(product: Product) -> ProductResponse:
        return ProductResponse.model_validate(product)

    async def get_by_id(self, product_id: int) -> ProductResponse:
        product = await self.repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError

        return self._to_response(product)

    async def get_by_sku(self, sku: str) -> ProductResponse:

        product = await self.repository.get_by_sku(sku)

        if product is None:
            raise ProductNotFoundError

        return self._to_response(product)

    async def get_all(self, skip: int) -> list[ProductResponse]:
        products = await self.repository.get_all(skip)

        return [self._to_response(product) for product in products]

    async def search_by_name(
        self, name: str, skip: int
    ) -> list[ProductResponse]:
        products = await self.repository.search_by_name(name.lower(), skip)

        return [self._to_response(product) for product in products]

    async def create(self, data: ProductCreate) -> ProductResponse:
        if not await self.repository.category_exists(data.category_id):
            raise ProductCategoryNotFoundError

        product = Product(
            **data.model_dump(),
            sku=f"PRD-{uuid4().hex.upper()}",
            quantity=Decimal("0.000"),
        )

        product = await self.repository.create(product)

        return self._to_response(product)

    async def update(
        self, product_id: int, data: ProductUpdate
    ) -> ProductResponse:
        product = await self.repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError

        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            return self._to_response(product)

        new_category_id = update_data.get("category_id")

        if (
            new_category_id is not None
            and new_category_id != product.category_id
            and not await self.repository.category_exists(new_category_id)
        ):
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
            return self._to_response(product)
        product = await self.repository.update(product)

        await self.audit_service.create_log(
            data=AuditLogCreate(
                entity_type=AuditEntity.PRODUCT,
                entity_id=product.id,
                action=AuditAction.UPDATE,
                changes=changes,
            ),
            user_id=self.user_id,
        )

        return self._to_response(product)

    async def delete(self, product_id: int) -> None:
        product = await self.repository.get_by_id_for_update(product_id)

        if product is None:
            raise ProductNotFoundError

        if product.quantity > 0:
            raise ProductHasStockError

        changes: dict[str, object] = {
            "sku": product.sku,
            "name": product.name,
            "quantity": product.quantity,
            "unit_of_measure": product.unit_of_measure,
        }

        await self.repository.delete(product)

        await self.audit_service.create_log(
            data=AuditLogCreate(
                entity_type=AuditEntity.PRODUCT,
                entity_id=product.id,
                action=AuditAction.DELETE,
                changes=changes,
            ),
            user_id=self.user_id,
        )
