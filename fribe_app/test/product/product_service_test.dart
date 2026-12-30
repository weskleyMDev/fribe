// cSpell: disable
import 'package:decimal/decimal.dart';
import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/errs/serialization_exception.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';
import 'package:fribe_app/services/product_service.dart';
import 'package:mocktail/mocktail.dart';

class MockApiClient extends Mock implements ApiClient;

void main() {
  late MockApiClient apiClient;
  late ProductService productService;

  final productJson = <String, dynamic>{
    'id': 1,
    'sku': 'PROD-001',
    'name': 'Produto de teste',
    'description': 'Descrição do produto',
    'minimum_quantity': '5.0',
    'quantity': '10.0',
    'cost_price': '15.50',
    'price': '25.90',
    'category_id': 1,
    'category': 'Eletrônicos',
    'unit_of_measure': 'un',
    'created_at': '2026-01-01T10:00:00Z',
    'updated_at': '2026-01-02T10:00:00Z',
  };

  final productCreate = ProductCreate(
    name: 'Produto de teste',
    description: 'Descrição do produto',
    minimumQuantity: Decimal.parse('5'),
    costPrice: Decimal.parse('15.50'),
    price: Decimal.parse('25.90'),
    categoryId: 1,
    unitOfMeasure: UnitOfMeasure.un,
  );

  final productCreateJson = <String, dynamic>{
    'name': 'Produto de teste',
    'description': 'Descrição do produto',
    'minimum_quantity': '5',
    'cost_price': '15.5',
    'price': '25.9',
    'unit_of_measure': 'un',
    'category_id': 1,
  };

  Response<List<dynamic>> createResponse(List<dynamic> data) {
    return Response<List<dynamic>>(
      requestOptions: RequestOptions(path: '/products/'),
      data: data,
      statusCode: 200,
    );
  }

  setUp(() {
    apiClient = MockApiClient();
    productService = ProductService(apiClient: apiClient);
  });

  group('ProductService.getAll()', () {
    const endpoint = '/products/';

    test('deve retornar uma lista de produtos', () async {
      // Arrange
      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'skip': 0},
        ),
      ).thenAnswer((_) async => createResponse([productJson]));

      // Act
      final result = await productService.getAll();

      // Assert
      expect(result, isA<List<ProductResponse>>());
      expect(result, hasLength(1));

      expect(result.first.id, 1);
      expect(result.first.sku, 'PROD-001');
      expect(result.first.name, 'Produto de teste');
      expect(result.first.description, 'Descrição do produto');
      expect(result.first.quantity, Decimal.parse('10.0'));
      expect(result.first.price, Decimal.parse('25.90'));

      verify(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'skip': 0},
        ),
      ).called(1);
    });

    test('deve retornar uma lista vazia quando não houver produtos', () async {
      // Arrange
      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'skip': 0},
        ),
      ).thenAnswer((_) async => createResponse([]));

      // Act
      final result = await productService.getAll();

      // Assert
      expect(result, isEmpty);
    });

    test('deve enviar skip igual a zero por padrão', () async {
      // Arrange
      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'skip': 0},
        ),
      ).thenAnswer((_) async => createResponse([]));

      // Act
      await productService.getAll();

      // Assert
      verify(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'skip': 0},
        ),
      ).called(1);
    });

    test('deve enviar o valor personalizado de skip', () async {
      // Arrange
      const skip = 20;

      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'skip': skip},
        ),
      ).thenAnswer((_) async => createResponse([]));

      // Act
      final result = await productService.getAll(skip: skip);

      // Assert
      expect(result, isEmpty);

      verify(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'skip': skip},
        ),
      ).called(1);
    });

    test('deve propagar exceções da API', () async {
      // Arrange
      final exception = Exception('Erro de conexão');

      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'skip': 0},
        ),
      ).thenThrow(exception);

      // Act & Assert
      expect(() => productService.getAll(), throwsA(same(exception)));
    });

    test('deve falhar quando os dados retornados forem inválidos', () async {
      // Arrange
      final invalidProduct = <String, dynamic>{'id': 'invalid-id'};

      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'skip': 0},
        ),
      ).thenAnswer((_) async => createResponse([invalidProduct]));

      // Act & Assert
      expect(() => productService.getAll(), throwsA(anything));
    });
  });

  group('ProductService.searchByName()', () {
    const endpoint = '/products/search';

    test('deve retornar os produtos encontrados', () async {
      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': 'Produto de teste', 'skip': 0},
        ),
      ).thenAnswer((_) async => createResponse([productJson]));

      final result = await productService.searchByName(
        name: 'Produto de teste',
      );

      expect(result, hasLength(1));
      expect(result.first.id, 1);
      expect(result.first.name, 'Produto de teste');

      verify(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': 'Produto de teste', 'skip': 0},
        ),
      ).called(1);
    });

    test(
      'deve retornar uma lista vazia quando não encontrar produtos',
      () async {
        when(
          () => apiClient.get<List<dynamic>>(
            endpoint,
            queryParameters: {'name': 'Produto inexistente', 'skip': 0},
          ),
        ).thenAnswer((_) async => createResponse([]));

        final result = await productService.searchByName(
          name: 'Produto inexistente',
        );

        expect(result, isEmpty);
      },
    );

    test('deve enviar o nome pesquisado corretamente', () async {
      const name = 'Notebook';

      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': name, 'skip': 0},
        ),
      ).thenAnswer((_) async => createResponse([]));

      await productService.searchByName(name: name);

      verify(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': name, 'skip': 0},
        ),
      ).called(1);
    });

    test('deve enviar skip igual a zero por padrão', () async {
      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': 'Notebook', 'skip': 0},
        ),
      ).thenAnswer((_) async => createResponse([]));

      await productService.searchByName(name: 'Notebook');

      verify(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': 'Notebook', 'skip': 0},
        ),
      ).called(1);
    });

    test('deve enviar o skip personalizado', () async {
      const skip = 10;

      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': 'Notebook', 'skip': skip},
        ),
      ).thenAnswer((_) async => createResponse([]));

      final result = await productService.searchByName(
        name: 'Notebook',
        skip: skip,
      );

      expect(result, isEmpty);

      verify(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': 'Notebook', 'skip': skip},
        ),
      ).called(1);
    });

    test('deve propagar exceções da API', () async {
      final exception = Exception('Erro de conexão');

      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': 'Notebook', 'skip': 0},
        ),
      ).thenThrow(exception);

      expect(
        () => productService.searchByName(name: 'Notebook'),
        throwsA(same(exception)),
      );
    });

    test('deve falhar quando os dados retornados forem inválidos', () async {
      final invalidProduct = <String, dynamic>{'id': 'invalid-id'};

      when(
        () => apiClient.get<List<dynamic>>(
          endpoint,
          queryParameters: {'name': 'Notebook', 'skip': 0},
        ),
      ).thenAnswer((_) async => createResponse([invalidProduct]));

      expect(
        () => productService.searchByName(name: 'Notebook'),
        throwsA(anything),
      );
    });
  });

  group('ProductService.getById()', () {
    const productId = 1;
    const endpoint = '/products/id/$productId';

    test('deve retornar o produto correspondente ao ID', () async {
      // Arrange
      when(() => apiClient.get<Map<String, dynamic>>(endpoint)).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: productJson,
          statusCode: 200,
        ),
      );

      // Act
      final result = await productService.getById(productId);

      // Assert
      expect(result, isA<ProductResponse>());
      expect(result.id, productId);
      expect(result.sku, 'PROD-001');
      expect(result.name, 'Produto de teste');
      expect(result.description, 'Descrição do produto');
      expect(result.quantity, Decimal.parse('10'));
      expect(result.price, Decimal.parse('25.90'));

      verify(() => apiClient.get<Map<String, dynamic>>(endpoint)).called(1);
    });

    test('deve propagar exceções da API', () async {
      // Arrange
      final exception = Exception('Erro de conexão');

      when(() => apiClient.get<Map<String, dynamic>>(endpoint))
          .thenThrow(exception);

      // Act & Assert
      expect(() => productService.getById(productId), throwsA(same(exception)));
    });

    test('deve falhar quando os dados retornados forem inválidos', () async {
      // Arrange
      final invalidProduct = <String, dynamic>{'id': 'invalid-id'};

      when(() => apiClient.get<Map<String, dynamic>>(endpoint)).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: invalidProduct,
          statusCode: 200,
        ),
      );

      // Act & Assert
      expect(() => productService.getById(productId), throwsA(anything));
    });

    test('deve propagar erro 404 quando o produto não existir', () async {
      // Arrange
      final exception = DioException(
        requestOptions: RequestOptions(path: endpoint),
        response: Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          statusCode: 404,
        ),
        type: DioExceptionType.badResponse,
      );

      when(() => apiClient.get<Map<String, dynamic>>(endpoint))
          .thenThrow(exception);

      // Act & Assert
      expect(
        () => productService.getById(productId),
        throwsA(
          isA<DioException>().having(
            (error) => error.response?.statusCode,
            'statusCode',
            404,
          ),
        ),
      );
    });
  });

  group('ProductService.create()', () {
    const endpoint = '/admin/products/';

    test('deve criar um produto e retornar sua representação', () async {
      // Arrange
      when(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productCreate.toMap(),
        ),
      ).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: productJson,
          statusCode: 201,
        ),
      );

      // Act
      final result = await productService.create(productCreate);

      // Assert
      expect(result, isA<ProductResponse>());
      expect(result.id, 1);
      expect(result.name, productCreate.name);
      expect(result.description, productCreate.description);
      expect(result.categoryId, productCreate.categoryId);
      expect(result.unitOfMeasure, productCreate.unitOfMeasure);
      expect(result.minimumQuantity, productCreate.minimumQuantity);
      expect(result.costPrice, productCreate.costPrice);
      expect(result.price, productCreate.price);

      verify(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productCreate.toMap(),
        ),
      ).called(1);
    });

    test('deve enviar os dados corretamente para a API', () async {
      // Arrange
      when(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productCreateJson,
        ),
      ).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: productJson,
          statusCode: 201,
        ),
      );

      // Act
      await productService.create(productCreate);

      // Assert
      verify(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productCreateJson,
        ),
      ).called(1);
    });

    test('deve permitir criar produto sem descrição', () async {
      // Arrange
      final productWithoutDescription = ProductCreate(
        name: 'Produto sem descrição',
        minimumQuantity: Decimal.parse('1'),
        costPrice: Decimal.parse('10'),
        price: Decimal.parse('15'),
        categoryId: 1,
        unitOfMeasure: UnitOfMeasure.kg,
      );

      final responseJson = Map<String, dynamic>.from(productJson)
        ..['name'] = 'Produto sem descrição'
        ..['description'] = null
        ..['minimum_quantity'] = '1'
        ..['cost_price'] = '10'
        ..['price'] = '15'
        ..['unit_of_measure'] = 'kg';

      when(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productWithoutDescription.toMap(),
        ),
      ).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: responseJson,
          statusCode: 201,
        ),
      );

      // Act
      final result = await productService.create(productWithoutDescription);

      // Assert
      expect(result.description, isNull);

      verify(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productWithoutDescription.toMap(),
        ),
      ).called(1);
    });

    test('deve propagar erro 400 retornado pela API', () async {
      // Arrange
      final exception = DioException(
        requestOptions: RequestOptions(path: endpoint),
        response: Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          statusCode: 400,
        ),
        type: DioExceptionType.badResponse,
      );

      when(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productCreate.toMap(),
        ),
      ).thenThrow(exception);

      // Act & Assert
      expect(
        () => productService.create(productCreate),
        throwsA(
          isA<DioException>().having(
            (error) => error.response?.statusCode,
            'statusCode',
            400,
          ),
        ),
      );
    });

    test('deve propagar erro 403 retornado pela API', () async {
      // Arrange
      final exception = DioException(
        requestOptions: RequestOptions(path: endpoint),
        response: Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          statusCode: 403,
        ),
        type: DioExceptionType.badResponse,
      );

      when(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productCreate.toMap(),
        ),
      ).thenThrow(exception);

      // Act & Assert
      expect(
        () => productService.create(productCreate),
        throwsA(
          isA<DioException>().having(
            (error) => error.response?.statusCode,
            'statusCode',
            403,
          ),
        ),
      );
    });

    test('deve propagar exceções de conexão', () async {
      // Arrange
      final exception = Exception('Erro de conexão');

      when(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productCreate.toMap(),
        ),
      ).thenThrow(exception);

      // Act & Assert
      expect(
        () => productService.create(productCreate),
        throwsA(same(exception)),
      );
    });

    test('deve falhar quando a resposta da API for inválida', () async {
      // Arrange
      final invalidProduct = <String, dynamic>{'id': 'invalid-id'};

      when(
        () => apiClient.post<Map<String, dynamic>>(
          endpoint,
          data: productCreate.toMap(),
        ),
      ).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: invalidProduct,
          statusCode: 201,
        ),
      );

      // Act & Assert
      expect(
        () => productService.create(productCreate),
        throwsA(isA<SerializationException>()),
      );
    });
  });

  group('ProductService.update()', () {
    const productId = 1;
    const endpoint = '/admin/products/1';

    test('deve atualizar um produto e retornar sua representação', () async {
      // Arrange
      final product = ProductUpdate(
        name: 'Notebook Atualizado',
        description: 'Nova descrição',
        minimumQuantity: Decimal.parse('5'),
        costPrice: Decimal.parse('100'),
        price: Decimal.parse('150'),
      );

      final responseJson = Map<String, dynamic>.from(productJson)
        ..['name'] = 'Notebook Atualizado'
        ..['description'] = 'Nova descrição'
        ..['minimum_quantity'] = '5'
        ..['cost_price'] = '100'
        ..['price'] = '150';

      when(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: product.toMap(),
        ),
      ).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: responseJson,
          statusCode: 200,
        ),
      );

      // Act
      final result = await productService.update(
        productId: productId,
        product: product,
      );

      // Assert
      expect(result, isA<ProductResponse>());
      expect(result.id, productId);
      expect(result.name, 'Notebook Atualizado');
      expect(result.description, 'Nova descrição');
      expect(result.minimumQuantity, Decimal.parse('5'));
      expect(result.costPrice, Decimal.parse('100'));
      expect(result.price, Decimal.parse('150'));

      verify(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: product.toMap(),
        ),
      ).called(1);
    });

    test('deve atualizar somente os campos informados', () async {
      // Arrange
      final product = ProductUpdate(price: Decimal.parse('150'));

      final responseJson = Map<String, dynamic>.from(productJson)
        ..['price'] = '150';

      when(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'price': '150'},
        ),
      ).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: responseJson,
          statusCode: 200,
        ),
      );

      // Act
      final result = await productService.update(
        productId: productId,
        product: product,
      );

      // Assert
      expect(result.price, Decimal.parse('150'));

      verify(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'price': '150'},
        ),
      ).called(1);
    });

    test('deve permitir limpar a descrição', () async {
      // Arrange
      const product = ProductUpdate(description: null);

      final responseJson = Map<String, dynamic>.from(productJson)
        ..['description'] = null;

      when(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'description': null},
        ),
      ).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: responseJson,
          statusCode: 200,
        ),
      );

      // Act
      final result = await productService.update(
        productId: productId,
        product: product,
      );

      // Assert
      expect(result.description, isNull);

      verify(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'description': null},
        ),
      ).called(1);
    });

    test('deve omitir a descrição quando não informada', () async {
      // Arrange
      const product = ProductUpdate.withoutDescription(
        name: 'Notebook Atualizado',
      );

      final responseJson = Map<String, dynamic>.from(productJson)
        ..['name'] = 'Notebook Atualizado';

      when(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'name': 'Notebook Atualizado'},
        ),
      ).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: responseJson,
          statusCode: 200,
        ),
      );

      // Act
      final result = await productService.update(
        productId: productId,
        product: product,
      );

      // Assert
      expect(result.name, 'Notebook Atualizado');
      expect(result.description, productJson['description']);

      verify(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'name': 'Notebook Atualizado'},
        ),
      ).called(1);
    });

    test('deve propagar erro 400 retornado pela API', () async {
      final exception = DioException(
        requestOptions: RequestOptions(path: endpoint),
        response: Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          statusCode: 400,
        ),
        type: DioExceptionType.badResponse,
      );

      when(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'name': 'Notebook'},
        ),
      ).thenThrow(exception);

      expect(
        () => productService.update(
          productId: productId,
          product: const ProductUpdate(name: 'Notebook'),
        ),
        throwsA(
          isA<DioException>().having(
            (error) => error.response?.statusCode,
            'statusCode',
            400,
          ),
        ),
      );
    });

    test('deve propagar erro 403 retornado pela API', () async {
      final exception = DioException(
        requestOptions: RequestOptions(path: endpoint),
        response: Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          statusCode: 403,
        ),
        type: DioExceptionType.badResponse,
      );

      when(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'name': 'Notebook'},
        ),
      ).thenThrow(exception);

      expect(
        () => productService.update(
          productId: productId,
          product: const ProductUpdate(name: 'Notebook'),
        ),
        throwsA(
          isA<DioException>().having(
            (error) => error.response?.statusCode,
            'statusCode',
            403,
          ),
        ),
      );
    });

    test('deve propagar exceções de conexão', () async {
      final exception = Exception('Erro de conexão');

      when(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'name': 'Notebook'},
        ),
      ).thenThrow(exception);

      expect(
        () => productService.update(
          productId: productId,
          product: const ProductUpdate(name: 'Notebook'),
        ),
        throwsA(same(exception)),
      );
    });

    test('deve falhar quando a resposta da API for inválida', () async {
      // Arrange
      final invalidProduct = <String, dynamic>{'id': 'invalid-id'};

      when(
        () => apiClient.patch<Map<String, dynamic>>(
          endpoint,
          data: {'name': 'Notebook'},
        ),
      ).thenAnswer(
        (_) async => Response<Map<String, dynamic>>(
          requestOptions: RequestOptions(path: endpoint),
          data: invalidProduct,
          statusCode: 200,
        ),
      );

      // Act & Assert
      expect(
        () => productService.update(
          productId: productId,
          product: const ProductUpdate(name: 'Notebook'),
        ),
        throwsA(isA<SerializationException>()),
      );
    });

    test(
      'deve enviar payload vazio quando nenhum campo for informado',
      () async {
        // Arrange
        const product = ProductUpdate();

        when(
          () => apiClient.patch<Map<String, dynamic>>(
            endpoint,
            data: <String, dynamic>{},
          ),
        ).thenAnswer(
          (_) async => Response<Map<String, dynamic>>(
            requestOptions: RequestOptions(path: endpoint),
            data: productJson,
            statusCode: 200,
          ),
        );

        // Act
        final result = await productService.update(
          productId: productId,
          product: product,
        );

        // Assert
        expect(result, isA<ProductResponse>());
        expect(result.id, productId);

        verify(
          () => apiClient.patch<Map<String, dynamic>>(
            endpoint,
            data: <String, dynamic>{},
          ),
        ).called(1);
      },
    );
  });
}
