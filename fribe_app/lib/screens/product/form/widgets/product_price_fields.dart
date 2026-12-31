import 'package:flutter/services.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/cubits/product/form/validators/product_cost_price.dart';
import 'package:fribe_app/cubits/product/form/validators/product_price.dart';
import 'package:material_ui/material_ui.dart';

/// Fields for entering a product's sale and cost prices.
class ProductPriceFields extends StatelessWidget {
  /// Creates the product price fields.
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ProductFormCubit, ProductFormState>(
      buildWhen: (previous, current) =>
          previous.price != current.price ||
          previous.costPrice != current.costPrice ||
          previous.isSubmitting != current.isSubmitting,
      builder: (context, state) {
        final cubit = context.read<ProductFormCubit>();

        return Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: TextFormField(
                key: ValueKey(state.resetKey),
                initialValue: state.price.value,
                enabled: !state.isSubmitting,
                keyboardType: const TextInputType.numberWithOptions(
                  decimal: true,
                ),
                textInputAction: TextInputAction.next,
                inputFormatters: [
                  FilteringTextInputFormatter.allow(
                    RegExp(r'^\d*[,.]?\d{0,2}'),
                  ),
                ],
                decoration: InputDecoration(
                  labelText: 'Sale price',
                  hintText: '0.00',
                  prefixText: r'R$ ',
                  errorText: _priceErrorText(state.price.displayError),
                ),
                onChanged: cubit.onPriceChanged,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: TextFormField(
                key: ValueKey(state.resetKey),
                initialValue: state.costPrice.value,
                enabled: !state.isSubmitting,
                keyboardType: const TextInputType.numberWithOptions(
                  decimal: true,
                ),
                textInputAction: TextInputAction.next,
                inputFormatters: [
                  FilteringTextInputFormatter.allow(
                    RegExp(r'^\d*[,.]?\d{0,2}'),
                  ),
                ],
                decoration: InputDecoration(
                  labelText: 'Cost price',
                  hintText: '0.00',
                  prefixText: r'R$ ',
                  errorText: _costPriceErrorText(state.costPrice.displayError),
                ),
                onChanged: cubit.onCostPriceChanged,
              ),
            ),
          ],
        );
      },
    );
  }

  String? _priceErrorText(ProductPriceValidationError? error) {
    return switch (error) {
      ProductPriceValidationError.empty => 'Required field.',
      ProductPriceValidationError.invalid => 'Invalid price.',
      ProductPriceValidationError.tooManyDecimalPlaces =>
        'Use at most 2 decimal places.',
      null => null,
    };
  }

  String? _costPriceErrorText(ProductCostPriceValidationError? error) {
    return switch (error) {
      ProductCostPriceValidationError.empty => 'Required field.',
      ProductCostPriceValidationError.invalid => 'Invalid price.',
      ProductCostPriceValidationError.tooManyDecimalPlaces =>
        'Use at most 2 decimal places.',
      null => null,
    };
  }
}
