import 'package:decimal/decimal.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';
import 'package:fribe_app/repositories/interfaces/iproduct_repository.dart';
import 'package:fribe_app/services/product_service.dart';
import 'package:mocktail/mocktail.dart';

class MockProductService extends Mock implements ProductService;

void main() {
  late MockProductService productService;
  late ProductRepository productRepository;

  late ProductResponse product;

  setUp(() {
    productService = MockProductService();

    productRepository = ProductRepository(productService: productService);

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
  });

  group('ProductRepository.getAll()', () {
    test('deve retornar todos os produtos', () async {
      when(() => productService.getAll()).thenAnswer((_) async => [product]);

      final result = await productRepository.getAll();

      expect(result, [product]);

      verify(() => productService.getAll()).called(1);
    });

    test('deve encaminhar o skip personalizado', () async {
      when(() => productService.getAll(skip: 10))
          .thenAnswer((_) async => [product]);

      final result = await productRepository.getAll(skip: 10);

      expect(result, [product]);

      verify(() => productService.getAll(skip: 10)).called(1);
    });

    test('deve retornar lista vazia quando não houver produtos', () async {
      when(() => productService.getAll()).thenAnswer((_) async => []);

      final result = await productRepository.getAll();

      expect(result, isEmpty);
    });

    test('deve propagar exceções do serviço', () async {
      final exception = Exception('Erro ao buscar produtos');

      when(() => productService.getAll()).thenThrow(exception);

      expect(() => productRepository.getAll(), throwsA(same(exception)));
    });
  });

  group('ProductRepository.searchByName()', () {
    test('deve retornar os produtos encontrados', () async {
      when(() => productService.searchByName(name: 'Notebook'))
          .thenAnswer((_) async => [product]);

      final result = await productRepository.searchByName(name: 'Notebook');

      expect(result, [product]);

      verify(() => productService.searchByName(name: 'Notebook')).called(1);
    });

    test('deve encaminhar o skip personalizado', () async {
      when(() => productService.searchByName(name: 'Notebook', skip: 5))
          .thenAnswer((_) async => [product]);

      final result = await productRepository.searchByName(
        name: 'Notebook',
        skip: 5,
      );

      expect(result, [product]);

      verify(() => productService.searchByName(name: 'Notebook', skip: 5))
          .called(1);
    });

    test('deve retornar lista vazia quando não encontrar produtos', () async {
      when(() => productService.searchByName(name: 'Inexistente'))
          .thenAnswer((_) async => []);

      final result = await productRepository.searchByName(name: 'Inexistente');

      expect(result, isEmpty);
    });

    test('deve propagar exceções do serviço', () async {
      final exception = Exception('Erro na pesquisa');

      when(() => productService.searchByName(name: 'Notebook'))
          .thenThrow(exception);

      expect(
        () => productRepository.searchByName(name: 'Notebook'),
        throwsA(same(exception)),
      );
    });
  });

  group('ProductRepository.getById()', () {
    test('deve retornar o produto correspondente ao ID', () async {
      when(() => productService.getById(1)).thenAnswer((_) async => product);

      final result = await productRepository.getById(1);

      expect(result, product);

      verify(() => productService.getById(1)).called(1);
    });

    test('deve encaminhar corretamente o identificador', () async {
      when(() => productService.getById(123)).thenAnswer((_) async => product);

      await productRepository.getById(123);

      verify(() => productService.getById(123)).called(1);
    });

    test('deve propagar exceções do serviço', () async {
      final exception = Exception('Produto não encontrado');

      when(() => productService.getById(1)).thenThrow(exception);

      expect(() => productRepository.getById(1), throwsA(same(exception)));
    });
  });

  group('ProductRepository.create()', () {
    test('deve encaminhar o produto ao serviço', () async {
      final productCreate = ProductCreate(
        name: 'Notebook',
        minimumQuantity: Decimal.parse('1'),
        costPrice: Decimal.parse('100'),
        price: Decimal.parse('150'),
        categoryId: 1,
        unitOfMeasure: UnitOfMeasure.un,
      );

      when(() => productService.create(productCreate))
          .thenAnswer((_) async => product);

      final result = await productRepository.create(productCreate);

      expect(result, product);

      verify(() => productService.create(productCreate)).called(1);
    });

    test('deve propagar exceções do serviço', () async {
      final productCreate = ProductCreate(
        name: 'Notebook',
        minimumQuantity: Decimal.parse('1'),
        costPrice: Decimal.parse('100'),
        price: Decimal.parse('150'),
        categoryId: 1,
        unitOfMeasure: UnitOfMeasure.un,
      );

      final exception = Exception('Erro ao criar produto');

      when(() => productService.create(productCreate)).thenThrow(exception);

      expect(
        () => productRepository.create(productCreate),
        throwsA(same(exception)),
      );
    });
  });

  group('ProductRepository.update()', () {
    test('deve encaminhar os parâmetros ao serviço', () async {
      final productUpdate = ProductUpdate(
        name: 'Notebook atualizado',
        price: Decimal.parse('200'),
      );

      when(() => productService.update(productId: 1, product: productUpdate))
          .thenAnswer((_) async => product);

      final result = await productRepository.update(
        productId: 1,
        product: productUpdate,
      );

      expect(result, product);

      verify(() => productService.update(productId: 1, product: productUpdate))
          .called(1);
    });

    test('deve propagar exceções do serviço', () async {
      const productUpdate = ProductUpdate(name: 'Notebook atualizado');

      final exception = Exception('Erro ao atualizar produto');

      when(() => productService.update(productId: 1, product: productUpdate))
          .thenThrow(exception);

      expect(
        () => productRepository.update(productId: 1, product: productUpdate),
        throwsA(same(exception)),
      );
    });
  });
}
