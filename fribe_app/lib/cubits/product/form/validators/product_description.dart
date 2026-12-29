import 'package:formz/formz.dart';

/// Product description validation options.
enum ProductDescriptionValidationError {
  ///
  tooLong,
}

/// Validates an optional product description.
final class ProductDescription
    extends FormzInput<String, ProductDescriptionValidationError> {
  ///
  const new pure() : super.pure('');

  ///
  const new dirty([super.value = '']) : super.dirty();

  @override
  ProductDescriptionValidationError? validator(String value) {
    if (value.length > 255) {
      return ProductDescriptionValidationError.tooLong;
    }

    return null;
  }
}
