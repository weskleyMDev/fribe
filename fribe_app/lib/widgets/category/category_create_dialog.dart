import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/category/category_cubit.dart';
import 'package:fribe_app/models/category/category_create.dart';
import 'package:material_ui/material_ui.dart';

/// Dialog used to create a new category.
class CategoryCreateDialog extends StatefulWidget {
  /// Creates a dialog for creating a category.
  const new({super.key});

  @override
  State<CategoryCreateDialog> createState() => _CategoryCreateDialogState();
}

class _CategoryCreateDialogState extends State<CategoryCreateDialog> {
  final _formKey = GlobalKey<FormState>();
  final _nameController = TextEditingController();

  @override
  void dispose() {
    _nameController.dispose();
    super.dispose();
  }

  Future<void> _createCategory() async {
    if (!_formKey.currentState!.validate()) return;

    final category = CategoryCreate(name: _nameController.text.trim());

    await context.read<CategoryCubit>().createCategory(category);
  }

  @override
  Widget build(BuildContext context) {
    return BlocListener<CategoryCubit, CategoryState>(
      listener: (context, state) {
        if (state is CategoryCreated) {
          Navigator.of(context).pop(state.category.id);
        }
        if (state is CategoryCreateFailure) {
          ScaffoldMessenger.of(context)
              .showSnackBar(SnackBar(content: Text(state.message)));
        }
      },
      child: BlocBuilder<CategoryCubit, CategoryState>(
        builder: (context, state) {
          final isCreating = state is CategoryCreating;

          return AlertDialog(
            title: const Text('New category'),
            content: Form(
              key: _formKey,
              child: TextFormField(
                controller: _nameController,
                autofocus: true,
                enabled: !isCreating,
                textCapitalization: TextCapitalization.sentences,
                decoration: const InputDecoration(
                  labelText: 'Category name',
                  hintText: 'Enter category name',
                ),
                validator: (value) {
                  if (value == null || value.trim().isEmpty) {
                    return 'Enter a category name.';
                  }

                  return null;
                },
                onFieldSubmitted: (_) async {
                  if (!isCreating) await _createCategory();
                },
              ),
            ),
            actions: [
              TextButton(
                onPressed: isCreating
                    ? null
                    : () => Navigator.of(context).pop(),
                child: const Text('Cancel'),
              ),
              FilledButton(
                onPressed: isCreating ? null : _createCategory,
                child: isCreating
                    ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : const Text('Create'),
              ),
            ],
          );
        },
      ),
    );
  }
}
