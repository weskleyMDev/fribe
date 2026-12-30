import 'package:decimal/decimal.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/models/product/product_update.dart';

void main() {
  group('ProductUpdate', () {
    group('toMap', () {
      test('should omit description when using withoutDescription', () {
        const product = ProductUpdate.withoutDescription(
          name: 'Peito de frango',
        );

        expect(product.toMap(), {'name': 'Peito de frango'});

        expect(product.toMap().containsKey('description'), isFalse);
      });

      test('should include null description when explicitly cleared', () {
        const product = ProductUpdate(description: null);

        expect(product.toMap(), {'description': null});
      });

      test('should include description when provided', () {
        const product = ProductUpdate(description: 'Produto resfriado');

        expect(product.toMap(), {'description': 'Produto resfriado'});
      });

      test('should serialize decimal values as strings', () {
        final product = ProductUpdate(
          minimumQuantity: Decimal.parse('5.000'),
          costPrice: Decimal.parse('12.99'),
          price: Decimal.parse('49.99'),
        );

        expect(product.toMap(), {
          'minimum_quantity': '5',
          'cost_price': '12.99',
          'price': '49.99',
        });
      });

      test('should omit fields that were not provided', () {
        const product = ProductUpdate();

        expect(product.toMap(), isEmpty);
      });

      test('should serialize all provided fields', () {
        final product = ProductUpdate(
          name: 'Peito de frango',
          description: 'Produto resfriado',
          minimumQuantity: Decimal.parse('5.000'),
          costPrice: Decimal.parse('12.99'),
          price: Decimal.parse('49.99'),
        );

        expect(product.toMap(), {
          'name': 'Peito de frango',
          'description': 'Produto resfriado',
          'minimum_quantity': '5',
          'cost_price': '12.99',
          'price': '49.99',
        });
      });
    });

    group('toJson', () {
      test('should generate valid JSON', () {
        final product = ProductUpdate(
          name: 'Peito de frango',
          price: Decimal.parse('49.99'),
        );

        expect(product.toJson(), '{"name":"Peito de frango","price":"49.99"}');
      });

      test('should preserve explicitly null description', () {
        const product = ProductUpdate(description: null);

        expect(product.toJson(), '{"description":null}');
      });

      test('should omit description when using withoutDescription', () {
        const product = ProductUpdate.withoutDescription();

        expect(product.toJson(), '{}');
      });
    });
  });
}
