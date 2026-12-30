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
    final normalized = value.quantity.trim().replaceAll(',', '.');

    if (normalized.isEmpty) {
      return ProductMinimumQuantityValidationError.empty;
    }

    if (RegExp('^[.,]').hasMatch(normalized)) {
      return ProductMinimumQuantityValidationError.invalid;
    }

    final quantity = Decimal.tryParse(normalized);

    if (quantity == null || quantity <= Decimal.zero) {
      return ProductMinimumQuantityValidationError.invalid;
    }

    if (value.unitOfMeasure == UnitOfMeasure.un) {
      if (quantity != quantity.round()) {
        return ProductMinimumQuantityValidationError.fractionalUnits;
      }
    }

    final integerPart = normalized.split('.').first;
    final significantIntegerPart = integerPart.replaceFirst(RegExp('^0+'), '');

    if (significantIntegerPart.length > 7) {
      return ProductMinimumQuantityValidationError.tooManyDigits;
    }

    if (integerPart.length > 1 && integerPart.startsWith('0')) {
      return ProductMinimumQuantityValidationError.invalid;
    }

    if (quantity.scale > 3) {
      return ProductMinimumQuantityValidationError.tooManyDecimalPlaces;
    }

    if (quantity.precision > 10) {
      return ProductMinimumQuantityValidationError.tooManyDigits;
    }

    return null;
  }
}
