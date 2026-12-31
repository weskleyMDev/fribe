import 'package:flutter/services.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/cubits/product/form/validators/product_minimum_quantity.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';
import 'package:material_ui/material_ui.dart';

/// A field for entering the minimum quantity of a product.
class ProductMinimumQuantityField extends StatelessWidget {
  ///
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ProductFormCubit, ProductFormState>(
      buildWhen: (previous, current) =>
          previous.minimumQuantity != current.minimumQuantity ||
          previous.isEditing != current.isEditing ||
          previous.isSubmitting != current.isSubmitting,
      builder: (context, state) {
        final cubit = context.read<ProductFormCubit>();
        final unit = state.minimumQuantity.value.unitOfMeasure;

        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            TextFormField(
              key: ValueKey(state.resetKey),
              initialValue: state.minimumQuantity.value.quantity,
              enabled: !state.isSubmitting,
              keyboardType: const TextInputType.numberWithOptions(
                decimal: true,
              ),
              textInputAction: TextInputAction.next,
              inputFormatters: [
                FilteringTextInputFormatter.allow(
                  unit == UnitOfMeasure.un
                      ? RegExp(r'^\d*')
                      : RegExp(r'^\d*[,.]?\d{0,3}'),
                ),
              ],
              decoration: InputDecoration(
                labelText: 'Minimum quantity',
                hintText: unit == UnitOfMeasure.un ? '0' : '0.000',
                suffixText: unit?.value,
                errorText: _errorText(state.minimumQuantity.displayError),
              ),
              onChanged: cubit.onMinimumQuantityChanged,
            ),
          ],
        );
      },
    );
  }

  String? _errorText(ProductMinimumQuantityValidationError? error) {
    return switch (error) {
      ProductMinimumQuantityValidationError.empty =>
        'Enter a minimum quantity.',
      ProductMinimumQuantityValidationError.invalid =>
        'Enter a valid quantity greater than zero.',
      ProductMinimumQuantityValidationError.fractionalUnits =>
        'Products measured in units cannot have fractional quantities.',
      ProductMinimumQuantityValidationError.tooManyDigits =>
        'Maximum of 7 digits before the decimal separator.',
      ProductMinimumQuantityValidationError.tooManyDecimalPlaces =>
        'Use at most 3 decimal places.',
      ProductMinimumQuantityValidationError.unitRequired => null,
      null => null,
    };
  }
}
