import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/widgets/category/category_dropdown.dart';
import 'package:material_ui/material_ui.dart';

/// A form field for selecting the product category.
class ProductCategoryField extends StatelessWidget {
  ///
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ProductFormCubit, ProductFormState>(
      buildWhen: (previous, current) =>
          previous.category != current.category ||
          previous.isEditing != current.isEditing ||
          previous.isSubmitting != current.isSubmitting,
      builder: (context, state) {
        return CategoryDropdown(
          selectedCategoryId: state.category.value,
          enabled: !state.isEditing && !state.isSubmitting,
          onChanged: context.read<ProductFormCubit>().onCategoryChanged,
        );
      },
    );
  }
}
