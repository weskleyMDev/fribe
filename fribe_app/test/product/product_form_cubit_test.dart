import 'package:decimal/decimal.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/cubits/product/form/validators/product_category.dart';
import 'package:fribe_app/cubits/product/form/validators/product_cost_price.dart';
import 'package:fribe_app/cubits/product/form/validators/product_description.dart';
import 'package:fribe_app/cubits/product/form/validators/product_minimum_quantity.dart';
import 'package:fribe_app/cubits/product/form/validators/product_name.dart';
import 'package:fribe_app/cubits/product/form/validators/product_price.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';

void main() {
  late ProductResponse product;
  late ProductFormCubit productFormCubit;

  setUp(() {
    product = ProductResponse(
      id: 1,
      sku: 'PRD-123',
      name: 'Peito de frango',
      description: 'Peito de frango resfriado',
      minimumQuantity: Decimal.parse('2.500'),
      quantity: Decimal.parse('10.000'),
      costPrice: Decimal.parse('12.99'),
      price: Decimal.parse('49.99'),
      categoryId: 1,
      category: 'Aves',
      unitOfMeasure: UnitOfMeasure.kg,
      createdAt: DateTime.utc(2026, 12, 29),
      updatedAt: DateTime.utc(2026, 12, 29),
    );
  });

  tearDown(() async {
    await productFormCubit.close();
  });

  group('creation', () {
    setUp(() {
      productFormCubit = ProductFormCubit.create();
    });

    test('should initialize with empty fields', () {
      final state = productFormCubit.state;

      expect(state, isA<ProductFormState>());
      expect(state.name.value, '');
      expect(state.description.value, '');
      expect(state.price.value, '');
      expect(state.costPrice.value, '');
      expect(state.minimumQuantity.value.quantity, '');
      expect(state.minimumQuantity.value.unitOfMeasure, UnitOfMeasure.un);
      expect(state.category.value, isNull);
      expect(state.isEditing, isFalse);
      expect(state.isSubmitting, isFalse);
      expect(state.errorMessage, isNull);
    });
  });

  group('editing', () {
    setUp(() {
      productFormCubit = ProductFormCubit.edit(product: product);
    });

    test('should initialize fields with product values', () {
      final state = productFormCubit.state;

      expect(state.name.value, product.name);
      expect(state.description.value, product.description);
      expect(state.price.value, product.price.toString());
      expect(state.costPrice.value, product.costPrice.toString());

      expect(
        state.minimumQuantity.value.quantity,
        product.minimumQuantity.toString(),
      );

      expect(state.minimumQuantity.value.unitOfMeasure, product.unitOfMeasure);

      expect(state.category.value, product.categoryId);
      expect(state.isEditing, isTrue);
      expect(state.isSubmitting, isFalse);
    });

    test('should initialize all fields as valid', () {
      expect(productFormCubit.state.isValid, isTrue);
    });
  });

  group('onNameChanged', () {
    setUp(() {
      productFormCubit = ProductFormCubit.create();
    });

    test('should update product name', () {
      productFormCubit.onNameChanged('Peito de frango');

      expect(
        productFormCubit.state.name,
        const ProductName.dirty('Peito de frango'),
      );
    });

    test('should validate updated product name', () {
      productFormCubit.onNameChanged('');

      expect(
        productFormCubit.state.name.error,
        ProductNameValidationError.empty,
      );
    });
  });

  group('onDescriptionChanged', () {
    setUp(() {
      productFormCubit = ProductFormCubit.create();
    });

    test('should update product description', () {
      productFormCubit.onDescriptionChanged('Produto resfriado');

      expect(
        productFormCubit.state.description,
        const ProductDescription.dirty('Produto resfriado'),
      );
    });

    test('should accept empty description', () {
      productFormCubit.onDescriptionChanged('');

      expect(productFormCubit.state.description.isValid, isTrue);
    });
  });

  group('onPriceChanged', () {
    setUp(() {
      productFormCubit = ProductFormCubit.create();
    });

    test('should update selling price', () {
      productFormCubit.onPriceChanged('49.99');

      expect(productFormCubit.state.price, const ProductPrice.dirty('49.99'));
    });

    test('should accept zero selling price', () {
      productFormCubit.onPriceChanged('0');

      expect(productFormCubit.state.price.error, isNull);
      expect(productFormCubit.state.price.isValid, isTrue);
    });

    test('should reject negative selling price', () {
      productFormCubit.onPriceChanged('-10');

      expect(
        productFormCubit.state.price.error,
        ProductPriceValidationError.invalid,
      );
    });
  });

  group('onCostPriceChanged', () {
    setUp(() {
      productFormCubit = ProductFormCubit.create();
    });

    test('should update cost price', () {
      productFormCubit.onCostPriceChanged('12.99');

      expect(
        productFormCubit.state.costPrice,
        const ProductCostPrice.dirty('12.99'),
      );
    });

    test('should accept zero cost price', () {
      productFormCubit.onCostPriceChanged('0');

      expect(productFormCubit.state.costPrice.isValid, isTrue);
    });
  });

  group('onMinimumQuantityChanged', () {
    setUp(() {
      productFormCubit = ProductFormCubit.create();
    });

    test('should update minimum quantity', () {
      productFormCubit.onMinimumQuantityChanged('2.500');

      expect(productFormCubit.state.minimumQuantity.value.quantity, '2.500');
    });

    test('should preserve unit of measure', () {
      productFormCubit
        ..onUnitOfMeasureChanged(UnitOfMeasure.kg)
        ..onMinimumQuantityChanged('2.500');

      expect(
        productFormCubit.state.minimumQuantity.value.unitOfMeasure,
        UnitOfMeasure.kg,
      );
    });
  });

  group('onCategoryChanged', () {
    setUp(() {
      productFormCubit = ProductFormCubit.create();
    });

    test('should update category', () {
      productFormCubit.onCategoryChanged(1);

      expect(productFormCubit.state.category, const ProductCategory.dirty(1));
    });

    test('should reject null category', () {
      productFormCubit.onCategoryChanged(null);

      expect(
        productFormCubit.state.category.error,
        ProductCategoryValidationError.empty,
      );
    });
  });

  group('onCategoryChanged in edit mode', () {
    setUp(() {
      productFormCubit = ProductFormCubit.edit(product: product);
    });

    test('should not change category', () {
      final originalCategory = productFormCubit.state.category;

      productFormCubit.onCategoryChanged(2);

      expect(productFormCubit.state.category, originalCategory);
      expect(productFormCubit.state.category.value, 1);
    });

    test('should preserve category when null is provided', () {
      final originalCategory = productFormCubit.state.category;

      productFormCubit.onCategoryChanged(null);

      expect(productFormCubit.state.category, originalCategory);
    });
  });

  group('onUnitOfMeasureChanged in edit mode', () {
    setUp(() {
      productFormCubit = ProductFormCubit.edit(product: product);
    });

    test('should not change unit of measure', () {
      final originalQuantity = productFormCubit.state.minimumQuantity;

      productFormCubit.onUnitOfMeasureChanged(UnitOfMeasure.un);

      expect(productFormCubit.state.minimumQuantity, originalQuantity);

      expect(
        productFormCubit.state.minimumQuantity.value.unitOfMeasure,
        UnitOfMeasure.kg,
      );
    });
  });

  group('unit of measure validation', () {
    setUp(() {
      productFormCubit = ProductFormCubit.create();
    });

    test('should accept fractional quantities in kilograms', () {
      productFormCubit
        ..onUnitOfMeasureChanged(UnitOfMeasure.kg)
        ..onMinimumQuantityChanged('2.500');

      expect(productFormCubit.state.minimumQuantity.isValid, isTrue);
    });

    test('should reject fractional quantities in units', () {
      productFormCubit
        ..onUnitOfMeasureChanged(UnitOfMeasure.kg)
        ..onMinimumQuantityChanged('2.500')
        ..onUnitOfMeasureChanged(UnitOfMeasure.un);

      expect(
        productFormCubit.state.minimumQuantity.error,
        ProductMinimumQuantityValidationError.fractionalUnits,
      );
    });

    test('should accept integer quantities in units', () {
      productFormCubit
        ..onUnitOfMeasureChanged(UnitOfMeasure.un)
        ..onMinimumQuantityChanged('2');

      expect(productFormCubit.state.minimumQuantity.isValid, isTrue);
    });

    test('should become valid when changing back to kilograms', () {
      productFormCubit
        ..onUnitOfMeasureChanged(UnitOfMeasure.un)
        ..onMinimumQuantityChanged('2.500');

      expect(productFormCubit.state.minimumQuantity.isValid, isFalse);

      productFormCubit.onUnitOfMeasureChanged(UnitOfMeasure.kg);

      expect(productFormCubit.state.minimumQuantity.isValid, isTrue);
    });
  });
}
