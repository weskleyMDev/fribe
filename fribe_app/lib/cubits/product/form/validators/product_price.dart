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

    // Accept zero and positive numbers without leading zeros.
    if (!RegExp(r'^(?:0|[1-9]\d*)(?:[.,]\d+)?$').hasMatch(normalized)) {
      return ProductPriceValidationError.invalid;
    }

    final parts = normalized.replaceAll(',', '.').split('.');
    final integerPart = parts.first;
    final decimalPart = parts.length > 1 ? parts[1] : '';

    // Pydantic max_digits=10 excludes leading zeros.
    final significantIntegerPart = integerPart.replaceFirst(RegExp('^0+'), '');

    final integerDigits = significantIntegerPart.isEmpty
        ? 1
        : significantIntegerPart.length;

    final totalDigits = integerDigits + decimalPart.length;

    if (totalDigits > 10) {
      return ProductPriceValidationError.invalid;
    }

    if (decimalPart.length > 2) {
      return ProductPriceValidationError.tooManyDecimalPlaces;
    }

    final price = Decimal.tryParse(normalized.replaceAll(',', '.'));

    if (price == null || price < Decimal.zero) {
      return ProductPriceValidationError.invalid;
    }

    return null;
  }
}
