import re

DECIMAL_PATTERN = re.compile(
    r"^(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?$"
    r"|^\d+(?:\.\d+)?$"
)


def normalize_decimal(value: str) -> str:
    value = value.strip()

    if not DECIMAL_PATTERN.fullmatch(value):
        raise ValueError("Invalid decimal format")

    if "," in value:
        return value.replace(".", "").replace(",", ".")

    return value
