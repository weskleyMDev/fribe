import 'dart:async';

import 'package:decimal/decimal.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';
import 'package:fribe_app/repositories/interfaces/iproduct_repository.dart';
import 'package:mocktail/mocktail.dart';

class MockProductRepository extends Mock implements IProductRepository;

final class _TestAppException extends AppException {
  const new(super.message);
}

void main() {
  late MockProductRepository productRepository;
  late ProductCubit productCubit;

  final product = ProductResponse(
    id: 1,
    sku: 'PRD-123',
    name: 'Peito de frango',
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

  final anotherProduct = ProductResponse(
    id: 2,
    sku: 'PRD-456',
    name: 'Coxa de frango',
    minimumQuantity: Decimal.parse('2.000'),
    quantity: Decimal.parse('8.000'),
    costPrice: Decimal.parse('8.99'),
    price: Decimal.parse('19.99'),
    categoryId: 1,
    category: 'Aves',
    unitOfMeasure: UnitOfMeasure.kg,
    createdAt: DateTime.utc(2026, 12, 29),
    updatedAt: DateTime.utc(2026, 12, 29),
  );

  final products = [product, anotherProduct];

  setUp(() {
    productRepository = MockProductRepository();

    productCubit = ProductCubit(productRepository: productRepository);
  });

  tearDown(() async {
    await productCubit.close();
  });

  group('initial state', () {
    test('should emit ProductInitial initially', () {
      expect(productCubit.state, isA<ProductInitial>());
    });
  });

  group('getAll', () {
    test('should emit ProductLoading and ProductSuccess', () async {
      when(() => productRepository.getAll()).thenAnswer((_) async => products);

      unawaited(
        expectLater(
          productCubit.stream,
          emitsInOrder([
            const ProductLoading(),
            ProductSuccess(products: products),
          ]),
        ),
      );

      await productCubit.getAll();
    });

    test('should emit ProductFailure when an AppException occurs', () async {
      when(() => productRepository.getAll())
          .thenThrow(const _TestAppException('Unable to load products.'));

      await productCubit.getAll();

      expect(
        productCubit.state,
        const ProductFailure(message: 'Unable to load products.'),
      );
    });
  });

  group('searchProducts', () {
    test('should search products by name', () async {
      when(() => productRepository.searchByName(name: 'frango'))
          .thenAnswer((_) async => products);

      await productCubit.searchProducts('frango');

      expect(productCubit.state, ProductSuccess(products: products));

      verify(() => productRepository.searchByName(name: 'frango')).called(1);
    });

    test('should retrieve all products when query is empty', () async {
      when(() => productRepository.getAll()).thenAnswer((_) async => products);

      await productCubit.searchProducts('  ');

      expect(productCubit.state, ProductSuccess(products: products));

      verify(() => productRepository.getAll()).called(1);
    });

    test(
      'should not search when query has fewer than two characters',
      () async {
        await productCubit.searchProducts('a');

        expect(productCubit.state, const ProductSuccess(products: []));

        verifyNever(
          () => productRepository.searchByName(name: any(named: 'name')),
        );
      },
    );

    test('should discard outdated search responses', () async {
      final firstRequest = Completer<List<ProductResponse>>();
      final secondRequest = Completer<List<ProductResponse>>();

      when(() => productRepository.searchByName(name: 'frango'))
          .thenAnswer((_) => firstRequest.future);

      when(() => productRepository.searchByName(name: 'carne'))
          .thenAnswer((_) => secondRequest.future);

      final firstSearch = productCubit.searchProducts('frango');
      final secondSearch = productCubit.searchProducts('carne');

      secondRequest.complete([anotherProduct]);
      await secondSearch;

      firstRequest.complete([product]);
      await firstSearch;

      expect(productCubit.state, ProductSuccess(products: [anotherProduct]));
    });
  });

  group('loadMore', () {
    test('should append products from the next page', () async {
      final firstPage = List<ProductResponse>.filled(10, product);
      final secondPage = [anotherProduct];

      when(() => productRepository.getAll()).thenAnswer((_) async => firstPage);

      when(() => productRepository.getAll(skip: 10))
          .thenAnswer((_) async => secondPage);

      await productCubit.getAll();
      await productCubit.loadMore();

      expect(
        productCubit.state,
        ProductSuccess(products: [...firstPage, ...secondPage]),
      );

      verify(() => productRepository.getAll(skip: 10)).called(1);
    });

    test('should not request more products when hasMore is false', () async {
      when(() => productRepository.getAll()).thenAnswer((_) async => products);

      await productCubit.getAll();
      await productCubit.loadMore();

      verify(() => productRepository.getAll()).called(1);
    });

    test('should preserve products when loading more fails', () async {
      final firstPage = List<ProductResponse>.filled(10, product);

      when(() => productRepository.getAll()).thenAnswer((_) async => firstPage);

      when(() => productRepository.getAll(skip: 10))
          .thenThrow(const _TestAppException('Unable to load more products.'));

      await productCubit.getAll();
      await productCubit.loadMore();

      expect(
        productCubit.state,
        ProductLoadMoreFailure(
          products: firstPage,
          message: 'Unable to load more products.',
          hasMore: true,
        ),
      );
    });

    test('should not execute concurrent pagination requests', () async {
      final firstPage = List<ProductResponse>.filled(10, product);
      final completer = Completer<List<ProductResponse>>();

      when(() => productRepository.getAll()).thenAnswer((_) async => firstPage);

      when(() => productRepository.getAll(skip: 10))
          .thenAnswer((_) => completer.future);

      await productCubit.getAll();

      final firstLoad = productCubit.loadMore();
      await productCubit.loadMore();

      verify(() => productRepository.getAll(skip: 10)).called(1);

      completer.complete([anotherProduct]);
      await firstLoad;
    });
  });

  group('getById', () {
    test('should emit ProductDetailSuccess', () async {
      when(() => productRepository.getById(1)).thenAnswer((_) async => product);

      await productCubit.getById(1);

      expect(productCubit.state, ProductDetailSuccess(product: product));

      verify(() => productRepository.getById(1)).called(1);
    });
  });

  group('createProduct', () {
    test('should emit ProductCreated', () async {
      final request = ProductCreate(
        name: 'Peito de frango',
        minimumQuantity: Decimal.parse('5.000'),
        costPrice: Decimal.parse('12.99'),
        price: Decimal.parse('49.99'),
        categoryId: 1,
        unitOfMeasure: UnitOfMeasure.kg,
      );

      when(() => productRepository.create(request))
          .thenAnswer((_) async => product);

      await productCubit.createProduct(request);

      expect(productCubit.state, ProductCreated(product: product));

      verify(() => productRepository.create(request)).called(1);
    });

    test('should emit ProductCreateFailure when creation fails', () async {
      final request = ProductCreate(
        name: 'Peito de frango',
        minimumQuantity: Decimal.parse('5.000'),
        costPrice: Decimal.parse('12.99'),
        price: Decimal.parse('49.99'),
        categoryId: 1,
        unitOfMeasure: UnitOfMeasure.kg,
      );

      when(() => productRepository.create(request))
          .thenThrow(const _TestAppException('Unable to create product.'));

      await productCubit.createProduct(request);

      expect(
        productCubit.state,
        const ProductCreateFailure(message: 'Unable to create product.'),
      );
    });
  });

  group('updateProduct', () {
    test('should emit ProductUpdated', () async {
      final request = ProductUpdate(price: Decimal.parse('59.99'));

      when(() => productRepository.update(productId: 1, product: request))
          .thenAnswer((_) async => product);

      await productCubit.updateProduct(productId: 1, product: request);

      expect(productCubit.state, ProductUpdated(product: product));

      verify(() => productRepository.update(productId: 1, product: request))
          .called(1);
    });

    test('should emit ProductUpdateFailure when update fails', () async {
      final request = ProductUpdate(price: Decimal.parse('59.99'));

      when(() => productRepository.update(productId: 1, product: request))
          .thenThrow(const _TestAppException('Unable to update product.'));

      await productCubit.updateProduct(productId: 1, product: request);

      expect(
        productCubit.state,
        const ProductUpdateFailure(message: 'Unable to update product.'),
      );
    });
  });
}
