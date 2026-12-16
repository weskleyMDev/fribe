from decimal import Decimal
import re

from fribe_api.v1.enums.product import UnitOfMeasure

DECIMAL_PATTERN = re.compile(
    r"^(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?$"
    r"|^\d+(?:\.\d+)?$"
)

QUANTITY_PATTERN = re.compile(r"^\d+(?:[.,]\d{1,3})?$")


def normalize_decimal(value: str) -> str:
    value = value.strip()

    if not DECIMAL_PATTERN.fullmatch(value):
        raise ValueError("Invalid decimal format")

    if "," in value:
        return value.replace(".", "").replace(",", ".")

    return value


def normalize_quantity(value: str) -> str:
    value = value.strip()

    if not QUANTITY_PATTERN.fullmatch(value):
        raise ValueError("Invalid quantity format")

    if "," in value:
        return value.replace(".", "").replace(",", ".")

    return value


def normalize_name(value: str) -> str:
    return " ".join(value.split()).title()


def validate_unit_quantity(
    unit: str,
    quantity: Decimal,
) -> None:
    if unit == UnitOfMeasure.UNIT and quantity != quantity.to_integral_value():
        raise ValueError(
            "Products measured in units cannot have fractional quantities."
        )
