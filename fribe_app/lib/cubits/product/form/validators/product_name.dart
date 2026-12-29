import 'package:formz/formz.dart';

/// Product name validation options.
enum ProductNameValidationError {
  ///
  empty,

  ///
  tooLong,
}

/// Validates a product name.
final class ProductName extends FormzInput<String, ProductNameValidationError> {
  ///
  const new pure() : super.pure('');

  ///
  const new dirty([super.value = '']) : super.dirty();

  @override
  ProductNameValidationError? validator(String value) {
    final name = value.trim();

    if (name.isEmpty) {
      return ProductNameValidationError.empty;
    }

    if (name.length > 150) {
      return ProductNameValidationError.tooLong;
    }

    return null;
  }
}
