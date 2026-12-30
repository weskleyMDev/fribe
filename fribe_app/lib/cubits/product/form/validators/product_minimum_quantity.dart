import 'package:decimal/decimal.dart';
import 'package:equatable/equatable.dart';
import 'package:formz/formz.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';

/// Product minimum quantity validation options.
enum ProductMinimumQuantityValidationError {
  ///
  empty,

  ///
  invalid,

  ///
  tooManyDecimalPlaces,

  ///
  tooManyDigits,

  ///
  fractionalUnits,
}

/// Represents a minimum quantity and its unit of measure.
final class ProductMinimumQuantityValue extends Equatable {
  ///
  const new({required this.quantity, required this.unitOfMeasure});

  ///
  final String quantity;

  ///
  final UnitOfMeasure unitOfMeasure;

  @override
  List<Object?> get props => [quantity, unitOfMeasure];
}

/// Validates a product minimum quantity.
final class ProductMinimumQuantity
    extends
        FormzInput<
          ProductMinimumQuantityValue,
          ProductMinimumQuantityValidationError
        > {
  ///
  const new pure()
    : super.pure(
        const ProductMinimumQuantityValue(
          quantity: '',
          unitOfMeasure: UnitOfMeasure.un,
        ),
      );

  ///
  const new dirty([
    super.value = const ProductMinimumQuantityValue(
      quantity: '',
      unitOfMeasure: UnitOfMeasure.un,
    ),
  ]) : super.dirty();

  @override
  ProductMinimumQuantityValidationError? validator(
    ProductMinimumQuantityValue value,
  ) {
    final normalized = value.quantity.trim();

    if (normalized.isEmpty) {
      return ProductMinimumQuantityValidationError.empty;
    }

    if (!RegExp(r'^(?:0|[1-9]\d*)(?:[.,]\d{1,3})?$').hasMatch(normalized)) {
      return ProductMinimumQuantityValidationError.invalid;
    }

    final parts = normalized.replaceAll(',', '.').split('.');
    final integerPart = parts.first;
    final decimalPart = parts.length > 1 ? parts[1] : '';

    final significantIntegerPart = integerPart.replaceFirst(RegExp('^0+'), '');

    final integerDigits = significantIntegerPart.isEmpty
        ? 1
        : significantIntegerPart.length;

    if (integerDigits + decimalPart.length > 10) {
      return ProductMinimumQuantityValidationError.tooManyDigits;
    }

    final quantity = Decimal.tryParse(normalized.replaceAll(',', '.'));

    if (quantity == null || quantity < Decimal.zero) {
      return ProductMinimumQuantityValidationError.invalid;
    }

    if (value.unitOfMeasure == UnitOfMeasure.un) {
      if (quantity != quantity.round()) {
        return ProductMinimumQuantityValidationError.fractionalUnits;
      }
    }

    return null;
  }
}
