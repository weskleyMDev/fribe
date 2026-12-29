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
  late ProductService productService;
  late ProductRepository productRepository;

  const productId = 1;

  final product = ProductResponse(
    id: productId,
    sku: 'PRD-123',
    name: 'Chicken Breast',
    minimumQuantity: Decimal.parse('5.000'),
    quantity: Decimal.parse('10.000'),
    costPrice: Decimal.parse('12.99'),
    price: Decimal.parse('49.99'),
    categoryId: 1,
    category: 'Poultry',
    unitOfMeasure: UnitOfMeasure.kg,
    createdAt: DateTime.utc(2026, 12, 29),
    updatedAt: DateTime.utc(2026, 12, 29),
  );

  final products = [product];

  setUp(() {
    productService = MockProductService();

    productRepository = ProductRepository(productService: productService);
  });

  group('ProductRepository', () {
    group('getAll', () {
      test('should return products from service', () async {
        when(() => productService.getAll()).thenAnswer((_) async => products);

        final result = await productRepository.getAll();

        expect(result, same(products));

        verify(() => productService.getAll()).called(1);
      });

      test('should forward skip to service', () async {
        when(() => productService.getAll(skip: 10))
            .thenAnswer((_) async => products);

        final result = await productRepository.getAll(skip: 10);

        expect(result, same(products));

        verify(() => productService.getAll(skip: 10)).called(1);
      });
    });

    group('searchByName', () {
      test('should return matching products from service', () async {
        when(() => productService.searchByName(name: 'chicken'))
            .thenAnswer((_) async => products);

        final result = await productRepository.searchByName(name: 'chicken');

        expect(result, same(products));

        verify(() => productService.searchByName(name: 'chicken')).called(1);
      });

      test('should forward search parameters to service', () async {
        when(() => productService.searchByName(name: 'chicken', skip: 10))
            .thenAnswer((_) async => products);

        final result = await productRepository.searchByName(
          name: 'chicken',
          skip: 10,
        );

        expect(result, same(products));

        verify(() => productService.searchByName(name: 'chicken', skip: 10))
            .called(1);
      });
    });

    group('getById', () {
      test('should return product from service', () async {
        when(() => productService.getById(productId))
            .thenAnswer((_) async => product);

        final result = await productRepository.getById(productId);

        expect(result, product);

        verify(() => productService.getById(productId)).called(1);
      });
    });

    group('create', () {
      test('should forward product to service', () async {
        final request = ProductCreate(
          name: 'Chicken Breast',
          minimumQuantity: Decimal.parse('5.000'),
          costPrice: Decimal.parse('12.99'),
          price: Decimal.parse('49.99'),
          categoryId: 1,
          unitOfMeasure: UnitOfMeasure.kg,
        );

        when(() => productService.create(request))
            .thenAnswer((_) async => product);

        final result = await productRepository.create(request);

        expect(result, product);

        verify(() => productService.create(request)).called(1);
      });
    });

    group('update', () {
      test('should forward product ID and update data to service', () async {
        final request = ProductUpdate(price: Decimal.parse('59.99'));

        when(
          () => productService.update(productId: productId, product: request),
        ).thenAnswer((_) async => product);

        final result = await productRepository.update(
          productId: productId,
          product: request,
        );

        expect(result, product);

        verify(
          () => productService.update(productId: productId, product: request),
        ).called(1);
      });
    });
  });
}
