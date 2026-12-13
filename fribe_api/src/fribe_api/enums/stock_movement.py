from enum import StrEnum


class MovementType(StrEnum):
    ENTRY = "entry"
    EXIT = "exit"


class MovementReason(StrEnum):
    SALE = "sale"
    SALE_CANCELLATION = "sale_cancellation"
    INVENTORY_ADJUSTMENT = "inventory_adjustment"
    OWN_USE = "own_use"
