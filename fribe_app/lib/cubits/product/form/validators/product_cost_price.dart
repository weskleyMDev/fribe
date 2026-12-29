import 'package:decimal/decimal.dart';
import 'package:formz/formz.dart';

/// Product cost price validation options.
enum ProductCostPriceValidationError {
  ///
  empty,

  ///
  invalid,

  ///
  tooManyDecimalPlaces,
}

/// Validates a product cost price.
final class ProductCostPrice
    extends FormzInput<String, ProductCostPriceValidationError> {
  ///
  const new pure() : super.pure('');

  ///
  const new dirty([super.value = '']) : super.dirty();

  @override
  ProductCostPriceValidationError? validator(String value) {
    final normalized = value.trim();

    if (normalized.isEmpty) {
      return ProductCostPriceValidationError.empty;
    }

    final costPrice = Decimal.tryParse(normalized);

    if (costPrice == null || costPrice < Decimal.zero) {
      return ProductCostPriceValidationError.invalid;
    }

    if (costPrice.scale > 2) {
      return ProductCostPriceValidationError.tooManyDecimalPlaces;
    }

    return null;
  }
}
