from enum import StrEnum


class AuditEntity(StrEnum):
    PRODUCT = "product"
    CATEGORY = "category"
    USER = "user"


class AuditAction(StrEnum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    ACTIVATE = "activate"
    DEACTIVATE = "deactivate"
