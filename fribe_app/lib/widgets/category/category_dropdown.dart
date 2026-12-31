import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/category/category_cubit.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/models/category/category_response.dart';
import 'package:fribe_app/widgets/category/category_create_dialog.dart';
import 'package:material_ui/material_ui.dart';

/// A dropdown widget for selecting a category.
class CategoryDropdown extends StatelessWidget {
  /// Creates a category dropdown.
  const new({
    super.key,
    required this.onChanged,
    this.selectedCategoryId,
    this.enabled = true,
  });

  /// The ID of the currently selected category, if any.
  final int? selectedCategoryId;

  /// Called when the selected category changes.
  final ValueChanged<int?> onChanged;

  /// Whether the category dropdown and create button are enabled.
  final bool enabled;

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<CategoryCubit, CategoryState>(
      builder: (context, state) {
        final categories = switch (state) {
          CategorySuccess(:final categories) => categories,
          CategoryCreated(:final categories) => categories,
          CategoryCreating(:final categories) => categories,
          CategoryCreateFailure(:final categories) => categories,
          _ => <CategoryResponse>[],
        };

        final isLoading = state is CategoryLoading || state is CategoryCreating;
        final resetKey = context.select<ProductFormCubit, int>(
          (cubit) => cubit.state.resetKey,
        );

        return Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: DropdownButtonFormField<int>(
                key: ValueKey(resetKey),
                initialValue: selectedCategoryId,
                isExpanded: true,
                decoration: const InputDecoration(labelText: 'Category'),
                hint: const Text('Select a category'),
                items: categories.map((category) {
                  return DropdownMenuItem<int>(
                    value: category.id,
                    child: Text(category.name),
                  );
                }).toList(),
                onChanged: !enabled || isLoading || categories.isEmpty
                    ? null
                    : onChanged,
              ),
            ),
            const SizedBox(width: 8),
            IconButton(
              onPressed: !enabled || isLoading
                  ? null
                  : () => _showCreateDialog(context),
              icon: const Icon(Icons.add),
              tooltip: 'Create category',
            ),
          ],
        );
      },
    );
  }

  Future<void> _showCreateDialog(BuildContext context) async {
    final categoryId = await showDialog<int>(
      context: context,
      builder: (_) => const CategoryCreateDialog(),
    );

    if (categoryId != null && context.mounted) {
      onChanged(categoryId);
    }
  }
}
