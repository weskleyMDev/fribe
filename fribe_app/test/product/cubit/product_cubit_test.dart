import 'dart:async';

import 'package:bloc_test/bloc_test.dart';
import 'package:decimal/decimal.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/network_exception.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';
import 'package:fribe_app/repositories/interfaces/iproduct_repository.dart';
import 'package:mocktail/mocktail.dart';

class MockProductRepository extends Mock implements IProductRepository;

void main() {
  late MockProductRepository productRepository;
  late ProductCubit productCubit;

  late final Completer<List<ProductResponse>> completer;
  late final Completer<List<ProductResponse>> paginationCompleter;
  late final Completer<ProductResponse> singleCompleter;
  late Completer<void> paginationStarted;

  late ProductResponse product;
  late ProductResponse anotherProduct;
  late ProductCreate productCreate;
  late ProductUpdate productUpdate;

  late List<ProductResponse> firstPage;

  setUp(() {
    productRepository = MockProductRepository();

    productCubit = ProductCubit(productRepository: productRepository);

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

    productCreate = ProductCreate(
      name: 'Produto de teste',
      description: 'Descrição do produto',
      minimumQuantity: Decimal.parse('5'),
      costPrice: Decimal.parse('15.50'),
      price: Decimal.parse('25.90'),
      categoryId: 1,
      unitOfMeasure: UnitOfMeasure.un,
    );

    productUpdate = ProductUpdate(
      name: 'Notebook atualizado',
      description: 'Nova descrição',
      minimumQuantity: Decimal.parse('2'),
      costPrice: Decimal.parse('120'),
      price: Decimal.parse('180'),
    );

    firstPage = List.generate(
      10,
      (index) => index.isEven ? product : anotherProduct,
    );
  });

  setUpAll(() {
    registerFallbackValue(
      ProductCreate(
        name: 'Produto de teste',
        description: 'Descrição do produto',
        minimumQuantity: Decimal.parse('5'),
        costPrice: Decimal.parse('15.50'),
        price: Decimal.parse('25.90'),
        categoryId: 1,
        unitOfMeasure: UnitOfMeasure.un,
      ),
    );

    registerFallbackValue(const ProductUpdate(name: 'Produto de teste'));
  });

  group('ProductCubit.getAll()', () {
    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductLoading e ProductSuccess '
      'quando a busca for realizada com sucesso',
      build: () {
        when(() => productRepository.getAll())
            .thenAnswer((_) async => [product, anotherProduct]);

        return productCubit;
      },
      act: (cubit) => cubit.getAll(),
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: [product, anotherProduct]),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductLoading e ProductSuccess '
      'quando não houver produtos',
      build: () {
        when(() => productRepository.getAll()).thenAnswer((_) async => []);

        return productCubit;
      },
      act: (cubit) => cubit.getAll(),
      expect: () => [
        const ProductLoading(),
        const ProductSuccess(products: []),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve indicar que existem mais produtos '
      'quando retornar exatamente o tamanho da página',
      build: () {
        final products = List.generate(
          10,
          (index) => index.isEven ? product : anotherProduct,
        );

        when(() => productRepository.getAll())
            .thenAnswer((_) async => products);

        return productCubit;
      },
      act: (cubit) => cubit.getAll(),
      expect: () => [
        const ProductLoading(),
        isA<ProductSuccess>()
            .having((state) => state.products.length, 'quantidade', 10)
            .having((state) => state.hasMore, 'hasMore', isTrue),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductFailure quando ocorrer ApiException',
      build: () {
        when(() => productRepository.getAll()).thenThrow(
          const ApiException(
            message: 'Erro ao buscar produtos',
            statusCode: 400,
          ),
        );

        return productCubit;
      },
      act: (cubit) => cubit.getAll(),
      expect: () => [
        const ProductLoading(),
        const ProductFailure(message: 'Erro ao buscar produtos'),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductFailure quando ocorrer uma exceção inesperada',
      build: () {
        when(() => productRepository.getAll())
            .thenThrow(Exception('Erro inesperado'));

        return productCubit;
      },
      act: (cubit) => cubit.getAll(),
      expect: () => [
        const ProductLoading(),
        const ProductFailure(message: 'An unexpected error occurred.'),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
      },
    );
  });

  group('ProductCubit.loadMore()', () {
    blocTest<ProductCubit, ProductState>(
      'não deve carregar mais produtos quando estiver no estado inicial',
      build: () => productCubit,
      act: (cubit) => cubit.loadMore(),
      expect: () => <dynamic>[],
      verify: (_) {
        verifyNever(() => productRepository.getAll());
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve carregar a próxima página quando houver mais produtos',
      build: () {
        when(() => productRepository.getAll())
            .thenAnswer((_) async => firstPage);

        when(() => productRepository.getAll(skip: 10))
            .thenAnswer((_) async => [product, anotherProduct]);

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();
        await cubit.loadMore();
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: firstPage, hasMore: true),
        ProductLoadingMore(products: firstPage),
        ProductSuccess(products: [...firstPage, product, anotherProduct]),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
        verify(() => productRepository.getAll(skip: 10)).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve preservar os produtos anteriores quando carregar a próxima página',
      build: () {
        when(() => productRepository.getAll())
            .thenAnswer((_) async => firstPage);

        when(() => productRepository.getAll(skip: 10))
            .thenAnswer((_) async => [anotherProduct]);

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();
        await cubit.loadMore();
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: firstPage, hasMore: true),
        ProductLoadingMore(products: firstPage),
        ProductSuccess(products: [...firstPage, anotherProduct]),
      ],
    );

    blocTest<ProductCubit, ProductState>(
      'não deve carregar mais produtos quando hasMore for false',
      build: () {
        when(() => productRepository.getAll())
            .thenAnswer((_) async => [product, anotherProduct]);

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();
        await cubit.loadMore();
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: [product, anotherProduct]),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
        verifyNever(() => productRepository.getAll(skip: 2));
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve atualizar hasMore para false quando a última página '
      'retornar menos produtos que o tamanho da página',
      build: () {
        when(() => productRepository.getAll())
            .thenAnswer((_) async => firstPage);

        when(() => productRepository.getAll(skip: 10))
            .thenAnswer((_) async => [anotherProduct]);

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();
        await cubit.loadMore();
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: firstPage, hasMore: true),
        ProductLoadingMore(products: firstPage),
        ProductSuccess(products: [...firstPage, anotherProduct]),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
        verify(() => productRepository.getAll(skip: 10)).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductLoadMoreFailure quando ocorrer ApiException',
      build: () {
        when(() => productRepository.getAll())
            .thenAnswer((_) async => firstPage);

        when(() => productRepository.getAll(skip: 10)).thenThrow(
          const ApiException(
            message: 'Erro ao carregar mais produtos',
            statusCode: 500,
          ),
        );

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();
        await cubit.loadMore();
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: firstPage, hasMore: true),
        ProductLoadingMore(products: firstPage),
        ProductLoadMoreFailure(
          products: firstPage,
          message: 'Erro ao carregar mais produtos',
          hasMore: true,
        ),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
        verify(() => productRepository.getAll(skip: 10)).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductLoadMoreFailure quando ocorrer uma exceção '
      'inesperada',
      build: () {
        when(() => productRepository.getAll())
            .thenAnswer((_) async => firstPage);

        when(() => productRepository.getAll(skip: 10))
            .thenThrow(Exception('Erro inesperado'));

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();
        await cubit.loadMore();
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: firstPage, hasMore: true),
        ProductLoadingMore(products: firstPage),
        ProductLoadMoreFailure(
          products: firstPage,
          message: 'An unexpected error occurred.',
          hasMore: true,
        ),
      ],
    );

    blocTest<ProductCubit, ProductState>(
      'deve permitir nova tentativa após falha ao carregar mais produtos',
      build: () {
        var attempts = 0;

        when(() => productRepository.getAll())
            .thenAnswer((_) async => firstPage);

        when(() => productRepository.getAll(skip: 10)).thenAnswer((_) async {
          attempts++;

          if (attempts == 1) {
            throw const NetworkException(message: 'Falha de conexão');
          }

          return [anotherProduct];
        });

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();
        await cubit.loadMore();
        await cubit.loadMore();
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: firstPage, hasMore: true),
        ProductLoadingMore(products: firstPage),
        ProductLoadMoreFailure(
          products: firstPage,
          message: 'Falha de conexão',
          hasMore: true,
        ),
        ProductLoadingMore(products: firstPage),
        ProductSuccess(products: [...firstPage, anotherProduct]),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
        verify(() => productRepository.getAll(skip: 10)).called(2);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'não deve realizar requisições duplicadas durante o carregamento',

      build: () {
        completer = Completer<List<ProductResponse>>();

        when(() => productRepository.getAll())
            .thenAnswer((_) async => firstPage);

        when(() => productRepository.getAll(skip: 10))
            .thenAnswer((_) => completer.future);

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();

        final firstRequest = cubit.loadMore();
        await Future<void>.delayed(Duration.zero);

        await cubit.loadMore();

        completer.complete([anotherProduct]);

        await firstRequest;
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: firstPage, hasMore: true),
        ProductLoadingMore(products: firstPage),
        ProductSuccess(products: [...firstPage, anotherProduct]),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
        verify(() => productRepository.getAll(skip: 10)).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve ignorar a resposta da paginação quando uma nova listagem for '
      'iniciada',
      build: () {
        paginationCompleter = Completer<List<ProductResponse>>();

        paginationStarted = Completer<void>();

        var listingCalls = 0;

        when(() => productRepository.getAll()).thenAnswer((_) async {
          listingCalls++;

          if (listingCalls == 1) {
            return firstPage;
          }

          return [anotherProduct];
        });

        when(() => productRepository.getAll(skip: 10)).thenAnswer((_) {
          paginationStarted.complete();
          return paginationCompleter.future;
        });

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();

        final paginationRequest = cubit.loadMore();

        await paginationStarted.future;

        await cubit.getAll();

        paginationCompleter.complete([product]);

        await paginationRequest;
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: firstPage, hasMore: true),
        ProductLoadingMore(products: firstPage),
        const ProductLoading(),
        ProductSuccess(products: [anotherProduct]),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(2);
        verify(() => productRepository.getAll(skip: 10)).called(1);
      },
    );
  });

  group('ProductCubit.getById()', () {
    late Completer<List<ProductResponse>> paginationCompleter;
    late Completer<void> paginationStarted;
    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductLoading e ProductDetailSuccess '
      'quando encontrar o produto',
      build: () {
        when(() => productRepository.getById(1))
            .thenAnswer((_) async => product);

        return productCubit;
      },
      act: (cubit) => cubit.getById(1),
      expect: () => [
        const ProductLoading(),
        ProductDetailSuccess(product: product),
      ],
      verify: (_) {
        verify(() => productRepository.getById(1)).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve encaminhar corretamente o identificador ao repositório',
      build: () {
        when(() => productRepository.getById(2))
            .thenAnswer((_) async => anotherProduct);

        return productCubit;
      },
      act: (cubit) => cubit.getById(2),
      expect: () => [
        const ProductLoading(),
        ProductDetailSuccess(product: anotherProduct),
      ],
      verify: (_) {
        verify(() => productRepository.getById(2)).called(1);
        verifyNever(() => productRepository.getById(1));
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductFailure quando ocorrer ApiException',
      build: () {
        when(() => productRepository.getById(1)).thenThrow(
          const ApiException(
            message: 'Produto não encontrado',
            statusCode: 404,
          ),
        );

        return productCubit;
      },
      act: (cubit) => cubit.getById(1),
      expect: () => [
        const ProductLoading(),
        const ProductFailure(message: 'Produto não encontrado'),
      ],
      verify: (_) {
        verify(() => productRepository.getById(1)).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductFailure quando ocorrer NetworkException',
      build: () {
        when(() => productRepository.getById(1))
            .thenThrow(const NetworkException(message: 'Falha de conexão'));

        return productCubit;
      },
      act: (cubit) => cubit.getById(1),
      expect: () => [
        const ProductLoading(),
        const ProductFailure(message: 'Falha de conexão'),
      ],
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductFailure quando ocorrer uma exceção inesperada',
      build: () {
        when(() => productRepository.getById(1))
            .thenThrow(Exception('Erro inesperado'));

        return productCubit;
      },
      act: (cubit) => cubit.getById(1),
      expect: () => [
        const ProductLoading(),
        const ProductFailure(message: 'An unexpected error occurred.'),
      ],
    );

    blocTest<ProductCubit, ProductState>(
      'deve ignorar a resposta da paginação quando getById for iniciado',
      build: () {
        paginationCompleter = Completer<List<ProductResponse>>();
        paginationStarted = Completer<void>();

        when(() => productRepository.getAll())
            .thenAnswer((_) async => firstPage);

        when(() => productRepository.getAll(skip: 10)).thenAnswer((_) {
          paginationStarted.complete();
          return paginationCompleter.future;
        });

        when(() => productRepository.getById(1))
            .thenAnswer((_) async => product);

        return productCubit;
      },
      act: (cubit) async {
        await cubit.getAll();

        final paginationRequest = cubit.loadMore();

        await paginationStarted.future;

        await cubit.getById(1);

        paginationCompleter.complete([anotherProduct]);

        await paginationRequest;
      },
      expect: () => [
        const ProductLoading(),
        ProductSuccess(products: firstPage, hasMore: true),
        ProductLoadingMore(products: firstPage),
        const ProductLoading(),
        ProductDetailSuccess(product: product),
      ],
      verify: (_) {
        verify(() => productRepository.getAll()).called(1);
        verify(() => productRepository.getAll(skip: 10)).called(1);
        verify(() => productRepository.getById(1)).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'não deve emitir estados quando o Cubit for fechado durante a consulta',
      build: () {
        singleCompleter = Completer<ProductResponse>();

        when(() => productRepository.getById(1))
            .thenAnswer((_) => singleCompleter.future);

        return productCubit;
      },
      act: (cubit) async {
        final request = cubit.getById(1);

        await Future<void>.delayed(Duration.zero);

        await cubit.close();

        singleCompleter.complete(product);

        await request;
      },
      expect: () => [const ProductLoading()],
    );
  });

  group('ProductCubit.createProduct()', () {
    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductCreating e ProductCreated quando a '
      'criação for bem-sucedida',
      build: () {
        when(() => productRepository.create(any()))
            .thenAnswer((_) async => product);

        return productCubit;
      },
      act: (cubit) => cubit.createProduct(productCreate),
      expect: () => [const ProductCreating(), ProductCreated(product: product)],
      verify: (_) {
        final captured = verify(() => productRepository.create(captureAny()))
            .captured;

        expect(captured.single, same(productCreate));
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve encaminhar o objeto ProductCreate original ao repositório',
      build: () {
        when(() => productRepository.create(any()))
            .thenAnswer((_) async => product);

        return productCubit;
      },
      act: (cubit) => cubit.createProduct(productCreate),
      expect: () => [const ProductCreating(), ProductCreated(product: product)],
      verify: (_) {
        final captured = verify(() => productRepository.create(captureAny()))
            .captured;

        expect(captured.single, same(productCreate));
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductCreateFailure quando ocorrer ApiException',
      build: () {
        when(() => productRepository.create(any())).thenThrow(
          const ApiException(message: 'Produto já cadastrado', statusCode: 409),
        );

        return productCubit;
      },
      act: (cubit) => cubit.createProduct(productCreate),
      expect: () => [
        const ProductCreating(),
        const ProductCreateFailure(message: 'Produto já cadastrado'),
      ],
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductCreateFailure quando ocorrer NetworkException',
      build: () {
        when(() => productRepository.create(any()))
            .thenThrow(const NetworkException(message: 'Falha de conexão'));

        return productCubit;
      },
      act: (cubit) => cubit.createProduct(productCreate),
      expect: () => [
        const ProductCreating(),
        const ProductCreateFailure(message: 'Falha de conexão'),
      ],
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductCreateFailure quando ocorrer uma exceção inesperada',
      build: () {
        when(() => productRepository.create(any()))
            .thenThrow(Exception('Erro inesperado'));

        return productCubit;
      },
      act: (cubit) => cubit.createProduct(productCreate),
      expect: () => [
        const ProductCreating(),
        const ProductCreateFailure(message: 'An unexpected error occurred.'),
      ],
    );
  });

  group('ProductCubit.updateProduct()', () {
    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductUpdating e ProductUpdated quando a '
      'atualização for bem-sucedida',
      build: () {
        when(
          () => productRepository.update(
            productId: any(named: 'productId'),
            product: any(named: 'product'),
          ),
        ).thenAnswer((_) async => product);

        return productCubit;
      },
      act: (cubit) => cubit.updateProduct(productId: 1, product: productUpdate),
      expect: () => [const ProductUpdating(), ProductUpdated(product: product)],
      verify: (_) {
        verify(
          () => productRepository.update(productId: 1, product: productUpdate),
        ).called(1);
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve encaminhar corretamente o identificador e o objeto '
      'ProductUpdate original ao repositório',
      build: () {
        when(
          () => productRepository.update(
            productId: any(named: 'productId'),
            product: any(named: 'product'),
          ),
        ).thenAnswer((_) async => product);

        return productCubit;
      },
      act: (cubit) => cubit.updateProduct(productId: 1, product: productUpdate),
      expect: () => [const ProductUpdating(), ProductUpdated(product: product)],
      verify: (_) {
        final captured = verify(
          () => productRepository.update(
            productId: captureAny(named: 'productId'),
            product: captureAny(named: 'product'),
          ),
        ).captured;

        expect(captured[0], 1);
        expect(captured[1], same(productUpdate));
      },
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductUpdateFailure quando ocorrer ApiException',
      build: () {
        when(
          () => productRepository.update(
            productId: any(named: 'productId'),
            product: any(named: 'product'),
          ),
        ).thenThrow(
          const ApiException(
            message: 'Produto não encontrado',
            statusCode: 404,
          ),
        );

        return productCubit;
      },
      act: (cubit) => cubit.updateProduct(productId: 1, product: productUpdate),
      expect: () => [
        const ProductUpdating(),
        const ProductUpdateFailure(message: 'Produto não encontrado'),
      ],
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductUpdateFailure quando ocorrer NetworkException',
      build: () {
        when(
          () => productRepository.update(
            productId: any(named: 'productId'),
            product: any(named: 'product'),
          ),
        ).thenThrow(const NetworkException(message: 'Falha de conexão'));

        return productCubit;
      },
      act: (cubit) => cubit.updateProduct(productId: 1, product: productUpdate),
      expect: () => [
        const ProductUpdating(),
        const ProductUpdateFailure(message: 'Falha de conexão'),
      ],
    );

    blocTest<ProductCubit, ProductState>(
      'deve emitir ProductUpdateFailure quando ocorrer uma exceção inesperada',
      build: () {
        when(
          () => productRepository.update(
            productId: any(named: 'productId'),
            product: any(named: 'product'),
          ),
        ).thenThrow(Exception('Erro inesperado'));

        return productCubit;
      },
      act: (cubit) => cubit.updateProduct(productId: 1, product: productUpdate),
      expect: () => [
        const ProductUpdating(),
        const ProductUpdateFailure(message: 'An unexpected error occurred.'),
      ],
    );
  });
}
