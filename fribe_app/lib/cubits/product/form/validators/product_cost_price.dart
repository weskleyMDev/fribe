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

    // Empty value uses the backend default: 0.00.
    if (normalized.isEmpty) {
      return null;
    }

    if (!RegExp(r'^(?:0|[1-9]\d*)(?:[.,]\d+)?$').hasMatch(normalized)) {
      return ProductCostPriceValidationError.invalid;
    }

    final parts = normalized.replaceAll(',', '.').split('.');
    final integerPart = parts.first;
    final decimalPart = parts.length > 1 ? parts[1] : '';

    final significantIntegerPart = integerPart.replaceFirst(RegExp('^0+'), '');

    final integerDigits = significantIntegerPart.isEmpty
        ? 1
        : significantIntegerPart.length;

    if (integerDigits + decimalPart.length > 10) {
      return ProductCostPriceValidationError.invalid;
    }

    if (decimalPart.length > 2) {
      return ProductCostPriceValidationError.tooManyDecimalPlaces;
    }

    final costPrice = Decimal.tryParse(normalized.replaceAll(',', '.'));

    if (costPrice == null || costPrice < Decimal.zero) {
      return ProductCostPriceValidationError.invalid;
    }

    return null;
  }
}
