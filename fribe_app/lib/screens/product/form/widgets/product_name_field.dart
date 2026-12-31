import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/cubits/product/form/validators/product_name.dart';
import 'package:material_ui/material_ui.dart';

/// A form field for entering and validating a product name.
class ProductNameField extends StatelessWidget {
  /// Creates a product name form field.
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ProductFormCubit, ProductFormState>(
      buildWhen: (previous, current) =>
          previous.name != current.name ||
          previous.isSubmitting != current.isSubmitting,
      builder: (context, state) {
        return TextFormField(
          key: ValueKey(state.resetKey),
          initialValue: state.name.value,
          enabled: !state.isSubmitting,
          textCapitalization: TextCapitalization.sentences,
          textInputAction: TextInputAction.next,
          maxLength: 150,
          decoration: InputDecoration(
            labelText: 'Product name',
            hintText: 'Enter product name',
            errorText: _errorText(state.name.displayError),
          ),
          onChanged: context.read<ProductFormCubit>().onNameChanged,
        );
      },
    );
  }

  String? _errorText(ProductNameValidationError? error) {
    return switch (error) {
      ProductNameValidationError.empty => 'Enter a product name.',
      ProductNameValidationError.tooLong =>
        'Product name cannot exceed 150 characters.',
      null => null,
    };
  }
}
