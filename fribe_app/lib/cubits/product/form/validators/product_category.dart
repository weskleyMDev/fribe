import 'package:formz/formz.dart';

/// Product category validation options.
enum ProductCategoryValidationError {
  ///
  empty,
}

/// Validates a product category.
final class ProductCategory
    extends FormzInput<int?, ProductCategoryValidationError> {
  ///
  const new pure() : super.pure(null);

  ///
  const new dirty([super.value]) : super.dirty();

  @override
  ProductCategoryValidationError? validator(int? value) {
    if (value == null || value <= 0) {
      return ProductCategoryValidationError.empty;
    }

    return null;
  }
}
