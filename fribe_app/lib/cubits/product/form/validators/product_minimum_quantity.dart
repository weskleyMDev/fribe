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

    final quantity = Decimal.tryParse(normalized);

    if (quantity == null || quantity <= Decimal.zero) {
      return ProductMinimumQuantityValidationError.invalid;
    }

    if (value.unitOfMeasure == UnitOfMeasure.un) {
      if (quantity != quantity.round()) {
        return ProductMinimumQuantityValidationError.fractionalUnits;
      }
    }

    if (quantity.scale > 3) {
      return ProductMinimumQuantityValidationError.tooManyDecimalPlaces;
    }

    return null;
  }
}
