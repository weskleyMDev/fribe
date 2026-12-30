# cSpell: disable
from decimal import Decimal

from fribe_api.v1.core.utils import normalize_name
from fribe_api.v1.enums.product import UnitOfMeasure
from fribe_api.v1.schemas.product import ProductCreate, ProductUpdate
import pytest
from pydantic import ValidationError

class TestNameField:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("notebook", "Notebook"),
            ("notebook gamer", "Notebook Gamer"),
            ("  notebook  gamer  ", "Notebook Gamer"),
            ("NOTEBOOK GAMER", "Notebook Gamer"),
            ("produto   teste", "Produto Teste"),
        ],
    )
    def test_normalize_name(self, value, expected):
        assert normalize_name(value) == expected

    def test_product_name_cannot_be_empty(self):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="   ",
                price=Decimal("10.00"),
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=1,
            )

    def test_product_name_cannot_exceed_150_characters(self):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="a" * 151,
                price=Decimal("10.00"),
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=1,
            )

class TestDescriptionField:
    def test_product_description_can_be_none(self):
        product = ProductCreate(
            name="Notebook",
            price=Decimal("10.00"),
            unit_of_measure=UnitOfMeasure.UNIT,
            category_id=1,
            description=None,
        )

        assert product.description is None


    def test_product_description_can_be_empty(self):
        product = ProductCreate(
            name="Notebook",
            price=Decimal("10.00"),
            unit_of_measure=UnitOfMeasure.UNIT,
            category_id=1,
            description="",
        )

        assert product.description == ""


    def test_product_description_accepts_255_characters(self):
        description = "a" * 255

        product = ProductCreate(
            name="Notebook",
            price=Decimal("10.00"),
            unit_of_measure=UnitOfMeasure.UNIT,
            category_id=1,
            description=description,
        )

        assert product.description == description


    def test_product_description_rejects_more_than_255_characters(self):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="Notebook",
                price=Decimal("10.00"),
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=1,
                description="a" * 256,
            )


class TestPriceField:
    @pytest.mark.parametrize(
        "price",
        [
            "0",
            "0.00",
            "0,00",
            "0.01",
            "0,01",
            "10.99",
            "99999999.99",
        ],
    )
    def test_accepts_valid_prices(self, price):
        product = ProductCreate(
            name="Notebook",
            price=price,
            unit_of_measure=UnitOfMeasure.UNIT,
            category_id=1,
        )

        assert product.price == Decimal(
            price.replace(",", ".")
        )

    @pytest.mark.parametrize(
        "price",
        [
            "-0.01",
            "-1",
            "100000000.00",
            "10.999",
            "000000000",
            "000000000.00",
            "000000000,00",
            "00",
            "01.50",
            "01,50",
        ],
    )
    def test_rejects_invalid_prices(self, price):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="Notebook",
                price=price,
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=1,
            )

    def test_price_is_required(self):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="Notebook",
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=1,
            )

    def test_accepts_numeric_zero_price(self):
        product = ProductCreate(
            name="Notebook",
            price=Decimal("0"),
            unit_of_measure=UnitOfMeasure.UNIT,
            category_id=1,
        )

        assert product.price == Decimal("0")


class TestCostPriceField:
    @pytest.mark.parametrize(
        "cost_price",
        [
            "0",
            "0.00",
            "0,00",
            "0.01",
            "10.99",
            "99999999.99",
        ],
    )
    def test_accepts_valid_cost_prices(self, cost_price):
        product = ProductCreate(
            name="Notebook",
            price="10.00",
            cost_price=cost_price,
            unit_of_measure=UnitOfMeasure.UNIT,
            category_id=1,
        )

        assert product.cost_price == Decimal(
            cost_price.replace(",", ".")
        )

    @pytest.mark.parametrize(
        "cost_price",
        [
            "-0.01",
            "-1",
            "100000000.00",
            "10.999",
            "000000000",
            "000000000.00",
            "000000000,00",
            "00",
            "01.50",
        ],
    )
    def test_rejects_invalid_cost_prices(self, cost_price):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="Notebook",
                price="10.00",
                cost_price=cost_price,
                unit_of_measure=UnitOfMeasure.UNIT,
                category_id=1,
            )

    def test_cost_price_defaults_to_zero(self):
        product = ProductCreate(
            name="Notebook",
            price="10.00",
            unit_of_measure=UnitOfMeasure.UNIT,
            category_id=1,
        )

        assert product.cost_price == Decimal("0.00")


class TestMinimumQuantityField:
    @pytest.mark.parametrize(
        ("quantity", "unit"),
        [
            ("0", "un"),
            ("0.000", "un"),
            ("0,000", "un"),
            ("0", "kg"),
            ("0.000", "kg"),
            ("10", "un"),
            ("10", "kg"),
            ("10.5", "kg"),
            ("10,5", "kg"),
            ("10.123", "kg"),
            ("9999999.999", "kg"),
        ],
    )
    def test_accepts_valid_quantities(self, quantity, unit):
        product = ProductCreate(
            name="Notebook",
            price="10.00",
            minimum_quantity=quantity,
            unit_of_measure=unit,
            category_id=1,
        )

        assert product.minimum_quantity == Decimal(
            quantity.replace(",", ".")
        )

    @pytest.mark.parametrize(
        "quantity",
        [
            "-1",
            "-0.001",
            "000000000",
            "000000000.000",
            "000000000,000",
            "00",
            "01",
            "01.5",
            "01,5",
            "10.1234",
            "10000000.000",
            "1.",
            "1,",
            ".5",
            ",5",
        ],
    )
    def test_rejects_invalid_quantities(self, quantity):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="Notebook",
                price="10.00",
                minimum_quantity=quantity,
                unit_of_measure="kg",
                category_id=1,
            )

    @pytest.mark.parametrize(
        "quantity",
        [
            "1.5",
            "1,5",
            "10.123",
        ],
    )
    def test_rejects_fractional_quantities_for_unit(self, quantity):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="Notebook",
                price="10.00",
                minimum_quantity=quantity,
                unit_of_measure="un",
                category_id=1,
            )

    def test_accepts_integer_quantity_for_unit(self):
        product = ProductCreate(
            name="Notebook",
            price="10.00",
            minimum_quantity="10",
            unit_of_measure="un",
            category_id=1,
        )

        assert product.minimum_quantity == Decimal("10")

    @pytest.mark.parametrize("unit", ["un", "kg"])
    def test_minimum_quantity_defaults_to_zero(self, unit):
        product = ProductCreate(
            name="Notebook",
            price="10.00",
            unit_of_measure=unit,
            category_id=1,
        )

        assert product.minimum_quantity == Decimal("0.000")


class TestProductUpdate:
    def test_accepts_empty_update(self):
        product = ProductUpdate()

        assert product.model_fields_set == set()

    def test_accepts_null_description(self):
        product = ProductUpdate(description=None)

        assert "description" in product.model_fields_set
        assert product.description is None

    def test_accepts_empty_description(self):
        product = ProductUpdate(description="")

        assert product.description == ""

    def test_accepts_description_with_255_characters(self):
        description = "a" * 255

        product = ProductUpdate(description=description)

        assert product.description == description

    def test_rejects_description_with_more_than_255_characters(self):
        with pytest.raises(ValidationError):
            ProductUpdate(description="a" * 256)

    @pytest.mark.parametrize(
        "field",
        ["name", "price", "cost_price", "minimum_quantity"],
    )
    def test_rejects_explicit_null_for_non_nullable_fields(self, field):
        with pytest.raises(ValidationError):
            ProductUpdate(**{field: None})

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("name", ""),
            ("name", "   "),
            ("price", "-0.01"),
            ("price", "100000000.00"),
            ("price", "10.999"),
            ("price", "000000000"),
            ("cost_price", "-0.01"),
            ("cost_price", "100000000.00"),
            ("cost_price", "10.999"),
            ("cost_price", "000000000"),
            ("minimum_quantity", "-1"),
            ("minimum_quantity", "10000000.000"),
            ("minimum_quantity", "10.1234"),
            ("minimum_quantity", "000000000"),
        ],
    )
    def test_rejects_invalid_field_values(self, field, value):
        with pytest.raises(ValidationError):
            ProductUpdate(**{field: value})

    def test_rejects_unknown_fields(self):
        with pytest.raises(ValidationError):
            ProductUpdate(unknown_field="value")

    def test_normalizes_name(self):
        product = ProductUpdate(name="  notebook   gamer  ")

        assert product.name == "Notebook Gamer"

    def test_accepts_zero_prices(self):
        product = ProductUpdate(
            price="0",
            cost_price="0",
            minimum_quantity="0",
        )

        assert product.price == Decimal("0")
        assert product.cost_price == Decimal("0")
        assert product.minimum_quantity == Decimal("0")



class TestCategoryIdField:
    def test_accepts_positive_category_id(self):
        product = ProductCreate(
            name="Notebook",
            price="10.00",
            category_id=1,
            unit_of_measure="un",
        )

        assert product.category_id == 1

    def test_accepts_large_positive_category_id(self):
        product = ProductCreate(
            name="Notebook",
            price="10.00",
            category_id=999999,
            unit_of_measure="un",
        )

        assert product.category_id == 999999

    @pytest.mark.parametrize("category_id", [0, -1, -100])
    def test_rejects_non_positive_category_id(self, category_id):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="Notebook",
                price="10.00",
                category_id=category_id,
                unit_of_measure="un",
            )

    def test_rejects_missing_category_id(self):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="Notebook",
                price="10.00",
                unit_of_measure="un",
            )

    @pytest.mark.parametrize(
        "category_id",
        ["1.5", "abc", None],
    )
    def test_rejects_invalid_category_id_type(self, category_id):
        with pytest.raises(ValidationError):
            ProductCreate(
                name="Notebook",
                price="10.00",
                category_id=category_id,
                unit_of_measure="un",
            )

