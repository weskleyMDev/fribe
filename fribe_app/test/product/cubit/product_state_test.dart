import 'package:decimal/decimal.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';

void main() {
  late ProductResponse product;
  late ProductResponse anotherProduct;

  setUp(() {
    product = ProductResponse(
      id: 1,
      sku: 'PRD-001',
      name: 'Notebook',
      description: 'Notebook gamer',
      minimumQuantity: Decimal.parse('1'),
      quantity: Decimal.parse('10'),
      costPrice: Decimal.parse('100'),
      price: Decimal.parse('150'),
      categoryId: 1,
      category: 'Informática',
      unitOfMeasure: UnitOfMeasure.un,
      createdAt: DateTime(2026),
      updatedAt: DateTime(2026),
    );

    anotherProduct = ProductResponse(
      id: 2,
      sku: 'PRD-002',
      name: 'Mouse',
      minimumQuantity: Decimal.parse('1'),
      quantity: Decimal.parse('20'),
      costPrice: Decimal.parse('20'),
      price: Decimal.parse('35'),
      categoryId: 2,
      category: 'Periféricos',
      unitOfMeasure: UnitOfMeasure.un,
      createdAt: DateTime(2026),
      updatedAt: DateTime(2026),
    );
  });

  group('ProductInitial', () {
    test('deve possuir props vazias', () {
      expect(const ProductInitial().props, isEmpty);
    });

    test('deve ser igual a outro estado inicial', () {
      expect(const ProductInitial(), const ProductInitial());
    });
  });

  group('ProductLoading', () {
    test('deve possuir props vazias', () {
      expect(const ProductLoading().props, isEmpty);
    });

    test('deve ser igual a outro estado de carregamento', () {
      expect(const ProductLoading(), const ProductLoading());
    });
  });

  group('ProductSuccess', () {
    test('deve armazenar os produtos corretamente', () {
      final state = ProductSuccess(products: [product]);

      expect(state.products, [product]);
      expect(state.hasMore, isFalse);
    });

    test('deve permitir informar hasMore', () {
      final state = ProductSuccess(products: [product], hasMore: true);

      expect(state.hasMore, isTrue);
    });

    test('deve considerar produtos diferentes como estados diferentes', () {
      final first = ProductSuccess(products: [product]);
      final second = ProductSuccess(products: [anotherProduct]);

      expect(first, isNot(second));
    });

    test('deve considerar hasMore na comparação', () {
      final first = ProductSuccess(products: [product]);

      final second = ProductSuccess(products: [product], hasMore: true);

      expect(first, isNot(second));
    });

    test('deve considerar listas vazias como válidas', () {
      const state = ProductSuccess(products: []);

      expect(state.products, isEmpty);
    });
  });

  group('ProductFailure', () {
    test('deve armazenar a mensagem de erro', () {
      const state = ProductFailure(message: 'Erro ao carregar produtos');

      expect(state.message, 'Erro ao carregar produtos');
    });

    test('deve considerar mensagens diferentes como estados diferentes', () {
      const first = ProductFailure(message: 'Erro 1');
      const second = ProductFailure(message: 'Erro 2');

      expect(first, isNot(second));
    });
  });

  group('ProductLoadingMore', () {
    test('deve preservar os produtos já carregados', () {
      final state = ProductLoadingMore(products: [product]);

      expect(state.products, [product]);
    });

    test('deve permitir lista vazia', () {
      const state = ProductLoadingMore(products: []);

      expect(state.products, isEmpty);
    });

    test('deve considerar listas diferentes como estados diferentes', () {
      final first = ProductLoadingMore(products: [product]);
      final second = ProductLoadingMore(products: [anotherProduct]);

      expect(first, isNot(second));
    });
  });

  group('ProductCreating', () {
    test('deve possuir props vazias', () {
      expect(const ProductCreating().props, isEmpty);
    });

    test('deve ser igual a outro estado de criação', () {
      expect(const ProductCreating(), const ProductCreating());
    });
  });

  group('ProductCreated', () {
    test('deve armazenar o produto criado', () {
      final state = ProductCreated(product: product);

      expect(state.product, product);
    });

    test('deve considerar produtos diferentes como estados diferentes', () {
      expect(
        ProductCreated(product: product),
        isNot(ProductCreated(product: anotherProduct)),
      );
    });
  });

  group('ProductCreateFailure', () {
    test('deve armazenar a mensagem de erro', () {
      const state = ProductCreateFailure(message: 'Erro ao criar produto');

      expect(state.message, 'Erro ao criar produto');
    });

    test('deve considerar mensagens diferentes como estados diferentes', () {
      expect(
        const ProductCreateFailure(message: 'Erro 1'),
        isNot(const ProductCreateFailure(message: 'Erro 2')),
      );
    });
  });

  group('ProductUpdating', () {
    test('deve possuir props vazias', () {
      expect(const ProductUpdating().props, isEmpty);
    });

    test('deve ser igual a outro estado de atualização', () {
      expect(const ProductUpdating(), const ProductUpdating());
    });
  });

  group('ProductUpdated', () {
    test('deve armazenar o produto atualizado', () {
      final state = ProductUpdated(product: product);

      expect(state.product, product);
    });

    test('deve considerar produtos diferentes como estados diferentes', () {
      expect(
        ProductUpdated(product: product),
        isNot(ProductUpdated(product: anotherProduct)),
      );
    });
  });

  group('ProductUpdateFailure', () {
    test('deve armazenar a mensagem de erro', () {
      const state = ProductUpdateFailure(message: 'Erro ao atualizar produto');

      expect(state.message, 'Erro ao atualizar produto');
    });

    test('deve considerar mensagens diferentes como estados diferentes', () {
      expect(
        const ProductUpdateFailure(message: 'Erro 1'),
        isNot(const ProductUpdateFailure(message: 'Erro 2')),
      );
    });
  });

  group('ProductDetailSuccess', () {
    test('deve armazenar o produto carregado', () {
      final state = ProductDetailSuccess(product: product);

      expect(state.product, product);
    });

    test('deve considerar produtos diferentes como estados diferentes', () {
      expect(
        ProductDetailSuccess(product: product),
        isNot(ProductDetailSuccess(product: anotherProduct)),
      );
    });
  });

  group('ProductLoadMoreFailure', () {
    test('deve preservar os produtos e a mensagem de erro', () {
      const message = 'Erro ao carregar mais produtos';

      final state = ProductLoadMoreFailure(
        products: [product],
        message: message,
        hasMore: true,
      );

      expect(state.products, [product]);
      expect(state.message, message);
      expect(state.hasMore, isTrue);
    });

    test('deve considerar hasMore na comparação', () {
      final first = ProductLoadMoreFailure(
        products: [product],
        message: 'Erro',
        hasMore: true,
      );

      final second = ProductLoadMoreFailure(
        products: [product],
        message: 'Erro',
        hasMore: false,
      );

      expect(first, isNot(second));
    });

    test('deve permitir preservar lista vazia', () {
      const state = ProductLoadMoreFailure(
        products: [],
        message: 'Erro',
        hasMore: false,
      );

      expect(state.products, isEmpty);
    });
  });
}
