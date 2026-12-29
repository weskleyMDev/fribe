import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/cubits/category/category_cubit.dart';
import 'package:fribe_app/models/category/category_create.dart';
import 'package:fribe_app/models/category/category_response.dart';
import 'package:fribe_app/repositories/interfaces/icategory_repository.dart';
import 'package:mocktail/mocktail.dart';

class MockCategoryRepository extends Mock implements ICategoryRepository;

final class _TestAppException extends AppException {
  const new(super.message);
}

void main() {
  late MockCategoryRepository categoryRepository;
  late CategoryCubit categoryCubit;

  const category = CategoryResponse(id: 1, name: 'Aves');

  const anotherCategory = CategoryResponse(id: 2, name: 'Carnes');

  final categories = [category, anotherCategory];

  setUp(() {
    categoryRepository = MockCategoryRepository();

    categoryCubit = CategoryCubit(categoryRepository: categoryRepository);
  });

  tearDown(() async {
    await categoryCubit.close();
  });

  group('initial state', () {
    test('should emit CategoryInitial initially', () {
      expect(categoryCubit.state, isA<CategoryInitial>());
    });
  });

  group('getCategories', () {
    test('should emit CategoryLoading and CategorySuccess', () async {
      when(() => categoryRepository.getAll())
          .thenAnswer((_) async => categories);

      unawaited(
        expectLater(
          categoryCubit.stream,
          emitsInOrder([
            const CategoryLoading(),
            CategorySuccess(categories: categories),
          ]),
        ),
      );

      await categoryCubit.getCategories();
    });

    test('should emit CategoryFailure when an AppException occurs', () async {
      when(() => categoryRepository.getAll())
          .thenThrow(const _TestAppException('Unable to load categories.'));

      await categoryCubit.getCategories();

      expect(
        categoryCubit.state,
        const CategoryFailure(message: 'Unable to load categories.'),
      );
    });

    test('should emit CategoryFailure on unexpected errors', () async {
      when(() => categoryRepository.getAll())
          .thenThrow(Exception('Unexpected error'));

      await categoryCubit.getCategories();

      expect(
        categoryCubit.state,
        const CategoryFailure(message: 'An unexpected error occurred.'),
      );
    });
  });

  group('createCategory', () {
    const request = CategoryCreate(name: 'Aves');

    test('should emit CategoryCreating and CategoryCreated', () async {
      when(() => categoryRepository.create(request))
          .thenAnswer((_) async => category);

      unawaited(
        expectLater(
          categoryCubit.stream,
          emitsInOrder([
            const CategoryCreating(),
            const CategoryCreated(category: category, categories: [category]),
          ]),
        ),
      );

      await categoryCubit.createCategory(request);

      verify(() => categoryRepository.create(request)).called(1);
    });

    test('should preserve existing categories when creating', () async {
      when(() => categoryRepository.getAll())
          .thenAnswer((_) async => [category]);

      when(() => categoryRepository.create(request))
          .thenAnswer((_) async => anotherCategory);

      await categoryCubit.getCategories();
      await categoryCubit.createCategory(request);

      expect(
        categoryCubit.state,
        const CategoryCreated(
          category: anotherCategory,
          categories: [category, anotherCategory],
        ),
      );
    });

    test('should emit CategoryCreateFailure when creation fails', () async {
      when(() => categoryRepository.create(request))
          .thenThrow(const _TestAppException('Unable to create category.'));

      await categoryCubit.createCategory(request);

      expect(
        categoryCubit.state,
        const CategoryCreateFailure(message: 'Unable to create category.'),
      );
    });

    test('should preserve categories when creation fails', () async {
      when(() => categoryRepository.getAll())
          .thenAnswer((_) async => categories);

      when(() => categoryRepository.create(request))
          .thenThrow(const _TestAppException('Unable to create category.'));

      await categoryCubit.getCategories();
      await categoryCubit.createCategory(request);

      expect(
        categoryCubit.state,
        CategoryCreateFailure(
          message: 'Unable to create category.',
          categories: categories,
        ),
      );
    });

    test('should emit CategoryCreateFailure on unexpected errors', () async {
      when(() => categoryRepository.create(request))
          .thenThrow(Exception('Unexpected error'));

      await categoryCubit.createCategory(request);

      expect(
        categoryCubit.state,
        const CategoryCreateFailure(message: 'An unexpected error occurred.'),
      );
    });
  });
}
