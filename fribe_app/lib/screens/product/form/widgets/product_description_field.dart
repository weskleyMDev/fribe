import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/cubits/product/form/validators/product_description.dart';
import 'package:material_ui/material_ui.dart';

/// A form field for entering a product description.
class ProductDescriptionField extends StatelessWidget {
  /// Creates a product description field.
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ProductFormCubit, ProductFormState>(
      buildWhen: (previous, current) =>
          previous.description != current.description ||
          previous.isSubmitting != current.isSubmitting,
      builder: (context, state) {
        return TextFormField(
          key: ValueKey(state.resetKey),
          initialValue: state.description.value,
          enabled: !state.isSubmitting,
          textCapitalization: TextCapitalization.sentences,
          textInputAction: TextInputAction.next,
          minLines: 2,
          maxLines: 3,
          maxLength: 255,
          decoration: InputDecoration(
            labelText: 'Description',
            hintText: 'Enter product description (optional)',
            alignLabelWithHint: true,
            errorText: _errorText(state.description.displayError),
          ),
          onChanged: context.read<ProductFormCubit>().onDescriptionChanged,
        );
      },
    );
  }

  String? _errorText(ProductDescriptionValidationError? error) {
    return switch (error) {
      ProductDescriptionValidationError.tooLong =>
        'Description cannot exceed 255 characters.',
      null => null,
    };
  }
}
