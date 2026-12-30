// cSpell: disable
import 'package:decimal/decimal.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/cubits/product/form/validators/product_category.dart';
import 'package:fribe_app/cubits/product/form/validators/product_cost_price.dart';
import 'package:fribe_app/cubits/product/form/validators/product_description.dart';
import 'package:fribe_app/cubits/product/form/validators/product_minimum_quantity.dart';
import 'package:fribe_app/cubits/product/form/validators/product_price.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';
import 'package:fribe_app/utils/formatters/name_normalization.dart';

void main() {
  group('normalizeName()', () {
    test('deve capitalizar o nome', () {
      expect(normalizeName('notebook'), 'Notebook');
    });

    test('deve capitalizar todas as palavras', () {
      expect(normalizeName('notebook gamer'), 'Notebook Gamer');
    });

    test('deve remover espaços duplicados', () {
      expect(normalizeName('  notebook  gamer  '), 'Notebook Gamer');
    });

    test('deve normalizar nomes em letras maiúsculas', () {
      expect(normalizeName('NOTEBOOK GAMER'), 'Notebook Gamer');
    });

    test('deve normalizar espaços consecutivos', () {
      expect(normalizeName('produto   teste'), 'Produto Teste');
    });
  });

  group('ProductDescription', () {
    test('deve aceitar descrição vazia', () {
      expect(const ProductDescription.dirty().isValid, isTrue);
    });

    test('deve aceitar descrição com 255 caracteres', () {
      expect(ProductDescription.dirty('a' * 255).isValid, isTrue);
    });

    test('deve rejeitar descrição com mais de 255 caracteres', () {
      expect(ProductDescription.dirty('a' * 256).isValid, isFalse);
    });
  });

  group('ProductPrice', () {
    group('valores válidos', () {
      for (final value in [
        '0',
        '0.00',
        '0,00',
        '0.01',
        '0,01',
        '10.99',
        '99999999.99',
      ]) {
        test('deve aceitar $value', () {
          expect(ProductPrice.dirty(value).isValid, isTrue);
        });
      }
    });

    group('valores inválidos', () {
      for (final value in [
        '-0.01',
        '-1',
        '100000000.00',
        '10.999',
        '000000000',
        '000000000.00',
        '000000000,00',
        '00',
        '01.50',
        '01,50',
        '0.',
        '0,',
      ]) {
        test('deve rejeitar $value', () {
          expect(ProductPrice.dirty(value).isValid, isFalse);
        });
      }
    });

    test('deve rejeitar preço vazio', () {
      expect(const ProductPrice.dirty().isValid, isFalse);
    });
  });

  group('ProductCostPrice', () {
    group('valores válidos', () {
      for (final value in [
        '',
        '0',
        '0.00',
        '0,00',
        '0.01',
        '10.99',
        '99999999.99',
      ]) {
        test('deve aceitar "$value"', () {
          expect(ProductCostPrice.dirty(value).isValid, isTrue);
        });
      }
    });

    group('valores inválidos', () {
      for (final value in [
        '-0.01',
        '-1',
        '100000000.00',
        '10.999',
        '000000000',
        '000000000.00',
        '000000000,00',
        '00',
        '01.50',
        '01,50',
        '0.',
        '0,',
      ]) {
        test('deve rejeitar "$value"', () {
          expect(ProductCostPrice.dirty(value).isValid, isFalse);
        });
      }
    });
  });

  group('ProductCreate', () {
    test('deve utilizar valores padrão para campos opcionais', () {
      final product = ProductCreate(
        name: 'Notebook',
        price: Decimal.parse('10.00'),
        categoryId: 1,
        unitOfMeasure: UnitOfMeasure.un,
      );

      expect(product.costPrice, Decimal.zero);
      expect(product.minimumQuantity, Decimal.zero);
    });

    test('deve preservar os valores informados', () {
      final product = ProductCreate(
        name: 'Notebook',
        price: Decimal.parse('10.00'),
        costPrice: Decimal.parse('5.00'),
        minimumQuantity: Decimal.parse('2'),
        categoryId: 1,
        unitOfMeasure: UnitOfMeasure.un,
      );

      expect(product.costPrice, Decimal.parse('5.00'));
      expect(product.minimumQuantity, Decimal.parse('2'));
    });
  });

  group('ProductMinimumQuantity', () {
    group('valores válidos', () {
      for (final quantity in [
        '0',
        '0.000',
        '0,000',
        '10',
        '10.5',
        '10,5',
        '10.123',
        '9999999.999',
      ]) {
        test('deve aceitar $quantity em kg', () {
          final input = ProductMinimumQuantityValue(
            quantity: quantity,
            unitOfMeasure: UnitOfMeasure.kg,
          );

          expect(ProductMinimumQuantity.dirty(input).isValid, isTrue);
        });
      }

      test('deve aceitar zero em unidades', () {
        const input = ProductMinimumQuantityValue(
          quantity: '0',
          unitOfMeasure: UnitOfMeasure.un,
        );

        expect(const ProductMinimumQuantity.dirty(input).isValid, isTrue);
      });

      test('deve aceitar quantidade inteira em unidades', () {
        const input = ProductMinimumQuantityValue(
          quantity: '10',
          unitOfMeasure: UnitOfMeasure.un,
        );

        expect(const ProductMinimumQuantity.dirty(input).isValid, isTrue);
      });
    });

    group('valores inválidos', () {
      for (final quantity in [
        '-1',
        '-0.001',
        '000000000',
        '000000000.000',
        '000000000,000',
        '00',
        '01',
        '01.5',
        '01,5',
        '10.1234',
        '10000000.000',
        '1.',
        '1,',
        '.5',
        ',5',
      ]) {
        test('deve rejeitar $quantity em kg', () {
          final input = ProductMinimumQuantityValue(
            quantity: quantity,
            unitOfMeasure: UnitOfMeasure.kg,
          );

          expect(ProductMinimumQuantity.dirty(input).isValid, isFalse);
        });
      }
    });

    group('unidades inteiras', () {
      for (final quantity in ['1.5', '1,5', '10.123']) {
        test('deve rejeitar $quantity em unidades', () {
          final input = ProductMinimumQuantityValue(
            quantity: quantity,
            unitOfMeasure: UnitOfMeasure.un,
          );

          expect(ProductMinimumQuantity.dirty(input).isValid, isFalse);
        });
      }
    });
  });

  group('ProductUpdate', () {
    test('deve omitir campos não informados', () {
      const update = ProductUpdate();

      expect(update.toMap(), isEmpty);
    });

    test('deve serializar os campos informados', () {
      final update = ProductUpdate(
        name: 'Notebook',
        price: Decimal.parse('10.00'),
        costPrice: Decimal.parse('5.00'),
        minimumQuantity: Decimal.parse('2'),
      );

      expect(update.toMap(), {
        'name': 'Notebook',
        'price': '10',
        'cost_price': '5',
        'minimum_quantity': '2',
      });
    });

    test('deve omitir description quando não informado', () {
      const update = ProductUpdate();

      expect(update.toMap().containsKey('description'), isFalse);
    });

    test('deve permitir limpar description com null', () {
      const update = ProductUpdate(description: null);

      expect(update.toMap(), {'description': null});
    });

    test('deve serializar description quando informado', () {
      const update = ProductUpdate(description: 'Nova descrição');

      expect(update.toMap(), {'description': 'Nova descrição'});
    });

    test('withoutDescription deve omitir description', () {
      const update = ProductUpdate.withoutDescription(name: 'Notebook');

      expect(update.toMap(), {'name': 'Notebook'});
    });

    test('deve serializar JSON corretamente', () {
      const update = ProductUpdate(description: null);

      expect(update.toJson(), '{"description":null}');
    });
  });

  group('ProductCategory', () {
    test('deve aceitar identificador positivo', () {
      expect(const ProductCategory.dirty(1).isValid, isTrue);
    });

    test('deve aceitar identificador positivo grande', () {
      expect(const ProductCategory.dirty(999999).isValid, isTrue);
    });

    for (final value in [0, -1, -100]) {
      test('deve rejeitar identificador $value', () {
        expect(ProductCategory.dirty(value).isValid, isFalse);
      });
    }

    test('deve rejeitar identificador nulo', () {
      expect(const ProductCategory.dirty().isValid, isFalse);
    });
  });

  group('UnitOfMeasure', () {
    test('deve possuir exatamente duas unidades', () {
      expect(UnitOfMeasure.values, hasLength(2));
    });

    test('deve serializar quilograma como kg', () {
      expect(UnitOfMeasure.kg.toMap(), 'kg');
    });

    test('deve serializar unidade como un', () {
      expect(UnitOfMeasure.un.toMap(), 'un');
    });

    test('deve desserializar kg corretamente', () {
      expect(UnitOfMeasure.fromMap('kg'), UnitOfMeasure.kg);
    });

    test('deve desserializar un corretamente', () {
      expect(UnitOfMeasure.fromMap('un'), UnitOfMeasure.un);
    });

    test('deve rejeitar unidade desconhecida', () {
      expect(
        () => UnitOfMeasure.fromMap('invalid'),
        throwsA(isA<FormatException>()),
      );
    });
  });
}
