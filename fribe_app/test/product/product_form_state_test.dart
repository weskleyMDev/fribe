import 'package:decimal/decimal.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/cubits/product/form/validators/product_category.dart';
import 'package:fribe_app/cubits/product/form/validators/product_cost_price.dart';
import 'package:fribe_app/cubits/product/form/validators/product_description.dart';
import 'package:fribe_app/cubits/product/form/validators/product_minimum_quantity.dart';
import 'package:fribe_app/cubits/product/form/validators/product_name.dart';
import 'package:fribe_app/cubits/product/form/validators/product_price.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';

void main() {
  final product = ProductResponse(
    id: 1,
    sku: 'PRD-123',
    name: 'Peito de frango',
    description: 'Produto fresco',
    minimumQuantity: Decimal.parse('5.000'),
    quantity: Decimal.parse('10.000'),
    costPrice: Decimal.parse('12.99'),
    price: Decimal.parse('49.99'),
    categoryId: 1,
    category: 'Aves',
    unitOfMeasure: UnitOfMeasure.kg,
    createdAt: DateTime.utc(2026, 12, 29),
    updatedAt: DateTime.utc(2026, 12, 29),
  );

  group('toCreate', () {
    test('should generate ProductCreate with valid form values', () {
      const state = ProductFormState(
        name: ProductName.dirty('Peito de frango'),
        description: ProductDescription.dirty('Produto fresco'),
        price: ProductPrice.dirty('49.99'),
        costPrice: ProductCostPrice.dirty('12.99'),
        minimumQuantity: ProductMinimumQuantity.dirty(
          ProductMinimumQuantityValue(
            quantity: '5.000',
            unitOfMeasure: UnitOfMeasure.kg,
          ),
        ),
        category: ProductCategory.dirty(1),
      );

      final result = state.toCreate();

      expect(
        result,
        ProductCreate(
          name: 'Peito de frango',
          description: 'Produto fresco',
          minimumQuantity: Decimal.parse('5.000'),
          costPrice: Decimal.parse('12.99'),
          price: Decimal.parse('49.99'),
          categoryId: 1,
          unitOfMeasure: UnitOfMeasure.kg,
        ),
      );
    });

    test('should convert empty description to null', () {
      const state = ProductFormState(
        name: ProductName.dirty('Peito de frango'),
        description: ProductDescription.dirty('   '),
        price: ProductPrice.dirty('49.99'),
        costPrice: ProductCostPrice.dirty('12.99'),
        minimumQuantity: ProductMinimumQuantity.dirty(
          ProductMinimumQuantityValue(
            quantity: '5',
            unitOfMeasure: UnitOfMeasure.un,
          ),
        ),
        category: ProductCategory.dirty(1),
      );

      expect(state.toCreate().description, isNull);
    });

    test('should throw StateError when form is invalid', () {
      const state = ProductFormState();

      expect(state.toCreate, throwsStateError);
    });

    test('should throw StateError when form is editing', () {
      const state = ProductFormState(
        name: ProductName.dirty('Peito de frango'),
        description: ProductDescription.dirty(),
        price: ProductPrice.dirty('49.99'),
        costPrice: ProductCostPrice.dirty('12.99'),
        minimumQuantity: ProductMinimumQuantity.dirty(
          ProductMinimumQuantityValue(
            quantity: '5',
            unitOfMeasure: UnitOfMeasure.kg,
          ),
        ),
        category: ProductCategory.dirty(1),
        isEditing: true,
      );

      expect(state.toCreate, throwsStateError);
    });
  });

  group('toUpdate', () {
    test('should generate ProductUpdate with valid form values', () {
      final state = ProductFormState(
        name: ProductName.dirty(product.name),
        description: ProductDescription.dirty(product.description!),
        price: const ProductPrice.dirty('59.99'),
        costPrice: const ProductCostPrice.dirty('12.99'),
        minimumQuantity: ProductMinimumQuantity.dirty(
          ProductMinimumQuantityValue(
            quantity: '6.000',
            unitOfMeasure: product.unitOfMeasure,
          ),
        ),
        category: ProductCategory.dirty(product.categoryId),
        isEditing: true,
      );

      final result = state.toUpdate();

      expect(
        result,
        ProductUpdate(
          name: 'Peito de frango',
          description: 'Produto fresco',
          minimumQuantity: Decimal.parse('6.000'),
          costPrice: Decimal.parse('12.99'),
          price: Decimal.parse('59.99'),
        ),
      );
    });

    test('should allow clearing the description', () {
      final state = ProductFormState(
        name: ProductName.dirty(product.name),
        description: const ProductDescription.dirty(),
        price: const ProductPrice.dirty('49.99'),
        costPrice: const ProductCostPrice.dirty('12.99'),
        minimumQuantity: const ProductMinimumQuantity.dirty(
          ProductMinimumQuantityValue(
            quantity: '5',
            unitOfMeasure: UnitOfMeasure.kg,
          ),
        ),
        category: ProductCategory.dirty(product.categoryId),
        isEditing: true,
      );

      final result = state.toUpdate();

      expect(result.description, '');
      expect(result.toMap()['description'], '');
    });

    test('should throw StateError when form is invalid', () {
      const state = ProductFormState(isEditing: true);

      expect(state.toUpdate, throwsStateError);
    });

    test('should throw StateError when form is not editing', () {
      const state = ProductFormState();

      expect(state.toUpdate, throwsStateError);
    });
  });
}
