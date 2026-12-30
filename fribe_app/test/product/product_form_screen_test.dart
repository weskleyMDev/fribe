import 'dart:async';

import 'package:decimal/decimal.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/cubits/category/category_cubit.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/models/category/category_response.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';
import 'package:fribe_app/repositories/interfaces/icategory_repository.dart';
import 'package:fribe_app/repositories/interfaces/iproduct_repository.dart';
import 'package:fribe_app/screens/product/form/product_form_screen.dart';
import 'package:fribe_app/screens/product/form/widgets/product_category_field.dart';
import 'package:fribe_app/screens/product/form/widgets/product_description_field.dart';
import 'package:fribe_app/screens/product/form/widgets/product_minimum_quantity_field.dart';
import 'package:fribe_app/screens/product/form/widgets/product_name_field.dart';
import 'package:fribe_app/screens/product/form/widgets/product_price_fields.dart';
import 'package:fribe_app/widgets/category/category_dropdown.dart';
import 'package:material_ui/material_ui.dart';
import 'package:mocktail/mocktail.dart';

class MockProductRepository extends Mock implements IProductRepository;

class MockCategoryRepository extends Mock implements ICategoryRepository;

void main() {
  late MockProductRepository productRepository;
  late MockCategoryRepository categoryRepository;
  late ProductCubit productCubit;
  late ProductFormCubit productFormCubit;

  final product = ProductResponse(
    id: 1,
    sku: 'PRD-123',
    name: 'Peito de frango',
    description: 'Produto resfriado',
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

  setUp(() {
    productRepository = MockProductRepository();
    categoryRepository = MockCategoryRepository();

    when(() => categoryRepository.getAll())
        .thenAnswer((_) async => [const CategoryResponse(id: 1, name: 'Meat')]);

    productCubit = ProductCubit(productRepository: productRepository);
  });

  tearDown(() async {
    await productCubit.close();
    await productFormCubit.close();
  });

  Widget buildSubject({ProductResponse? product}) {
    productFormCubit = product == null
        ? ProductFormCubit.create()
        : ProductFormCubit.edit(product: product);

    return MultiRepositoryProvider(
      providers: [
        RepositoryProvider<IProductRepository>.value(value: productRepository),
        RepositoryProvider<ICategoryRepository>.value(
          value: categoryRepository,
        ),
      ],
      child: MultiBlocProvider(
        providers: [
          BlocProvider(
            create: (context) {
              final cubit = CategoryCubit(
                categoryRepository: context.read<ICategoryRepository>(),
              );

              unawaited(cubit.getCategories());

              return cubit;
            },
          ),
          BlocProvider.value(value: productCubit),
          BlocProvider.value(value: productFormCubit),
        ],
        child: MaterialApp(home: ProductFormView(product: product)),
      ),
    );
  }

  group('ProductFormScreen', () {
    testWidgets('should display create product form', (tester) async {
      await tester.pumpWidget(buildSubject());

      await tester.pumpAndSettle();

      expect(find.text('Create product'), findsNWidgets(2));

      // Campos do formulário.
      expect(find.byType(ProductNameField), findsOneWidget);
      expect(find.byType(ProductDescriptionField), findsOneWidget);
      expect(find.byType(ProductPriceFields), findsOneWidget);
      expect(find.byType(ProductMinimumQuantityField), findsOneWidget);
      expect(find.byType(ProductCategoryField), findsOneWidget);
    });

    testWidgets('should display update product form', (tester) async {
      await tester.pumpWidget(buildSubject(product: product));

      await tester.pumpAndSettle();

      expect(find.text('Update product'), findsNWidgets(2));

      expect(find.byType(ProductNameField), findsOneWidget);
      expect(find.byType(ProductDescriptionField), findsOneWidget);
      expect(find.byType(ProductPriceFields), findsOneWidget);
      expect(find.byType(ProductMinimumQuantityField), findsOneWidget);
      expect(find.byType(ProductCategoryField), findsOneWidget);
      expect(find.text(product.name), findsOneWidget);
      expect(find.text(product.description!), findsOneWidget);
    });

    testWidgets('should disable category and unit fields when editing', (
      tester,
    ) async {
      await tester.pumpWidget(buildSubject(product: product));

      await tester.pumpAndSettle();

      final unitField = tester.widget<DropdownButtonFormField<UnitOfMeasure>>(
        find.byType(DropdownButtonFormField<UnitOfMeasure>),
      );

      expect(unitField.onChanged, isNull);

      final categoryField = tester.widget<CategoryDropdown>(
        find.byType(CategoryDropdown),
      );

      expect(categoryField.enabled, isFalse);
    });

    testWidgets('should display available categories', (tester) async {
      await tester.pumpWidget(buildSubject());
      await tester.pumpAndSettle();

      final dropdown = find.byType(DropdownButtonFormField<int>);

      expect(dropdown, findsOneWidget);

      await tester.ensureVisible(dropdown);
      await tester.tap(dropdown);
      await tester.pumpAndSettle();

      expect(find.text('Meat'), findsOneWidget);
    });

    testWidgets('should update category when selected', (tester) async {
      await tester.pumpWidget(buildSubject());
      await tester.pumpAndSettle();

      final dropdown = find.byType(DropdownButtonFormField<int>);

      expect(dropdown, findsOneWidget);

      await tester.ensureVisible(dropdown);
      await tester.tap(dropdown);
      await tester.pumpAndSettle();

      // The options should now be available in the dropdown overlay.
      expect(find.text('Meat'), findsOneWidget);

      await tester.tap(find.text('Meat'));
      await tester.pumpAndSettle();

      expect(productFormCubit.state.category.value, 1);
    });

    testWidgets('should open category creation dialog', (tester) async {
      await tester.pumpWidget(buildSubject());
      await tester.pumpAndSettle();

      await tester.tap(find.byTooltip('Create category'));
      await tester.pumpAndSettle();

      expect(find.text('New category'), findsOneWidget);
      expect(find.text('Category name'), findsOneWidget);
    });

    testWidgets('should validate empty category name', (tester) async {
      await tester.pumpWidget(buildSubject());
      await tester.pumpAndSettle();

      await tester.tap(find.byTooltip('Create category'));
      await tester.pumpAndSettle();

      await tester.tap(find.text('Create'));
      await tester.pumpAndSettle();

      expect(find.text('Enter a category name.'), findsOneWidget);
    });

    testWidgets('should disable category controls when editing', (
      tester,
    ) async {
      await tester.pumpWidget(buildSubject(product: product));
      await tester.pumpAndSettle();

      final categoryDropdown = tester.widget<CategoryDropdown>(
        find.byType(CategoryDropdown),
      );

      expect(categoryDropdown.enabled, isFalse);

      final dropdown = tester.widget<DropdownButtonFormField<int>>(
        find.byType(DropdownButtonFormField<int>),
      );

      expect(dropdown.onChanged, isNull);

      final createButton = tester.widget<IconButton>(find.byType(IconButton));

      expect(createButton.onPressed, isNull);
    });
  });
}
