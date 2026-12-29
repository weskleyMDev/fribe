import 'package:decimal/decimal.dart';
import 'package:formz/formz.dart';

/// Product price validation options.
enum ProductPriceValidationError {
  ///
  empty,

  ///
  invalid,

  ///
  tooManyDecimalPlaces,
}

/// Validates a product selling price.
final class ProductPrice
    extends FormzInput<String, ProductPriceValidationError> {
  ///
  const new pure() : super.pure('');

  ///
  const new dirty([super.value = '']) : super.dirty();

  @override
  ProductPriceValidationError? validator(String value) {
    final normalized = value.trim();

    if (normalized.isEmpty) {
      return ProductPriceValidationError.empty;
    }

    final price = Decimal.tryParse(normalized);

    if (price == null || price <= Decimal.zero) {
      return ProductPriceValidationError.invalid;
    }

    if (price.scale > 2) {
      return ProductPriceValidationError.tooManyDecimalPlaces;
    }

    return null;
  }
}
