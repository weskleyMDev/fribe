import 'package:decimal/decimal.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/cubits/product/form/validators/product_minimum_quantity.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';
import 'package:fribe_app/screens/product/form/widgets/product_category_field.dart';
import 'package:fribe_app/screens/product/form/widgets/product_description_field.dart';
import 'package:fribe_app/screens/product/form/widgets/product_minimum_quantity_field.dart';
import 'package:fribe_app/screens/product/form/widgets/product_name_field.dart';
import 'package:fribe_app/screens/product/form/widgets/product_price_fields.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

/// Screen for creating or editing a product.
class ProductFormScreen extends StatelessWidget {
  /// Creates a product form for creating or editing a product.
  const new({super.key, this.product});

  /// The product being edited, or null when creating a product.
  final ProductResponse? product;

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => product == null
          ? ProductFormCubit.create()
          : ProductFormCubit.edit(product: product!),
      child: ProductFormView(product: product),
    );
  }
}

/// Screen for creating or editing a product.
class ProductFormView extends StatefulWidget {
  /// Creates the view for creating or editing a product.
  const new({super.key, this.product});

  /// The product being edited, or null when creating a product.
  final ProductResponse? product;

  @override
  State<ProductFormView> createState() => _ProductFormViewState();
}

class _ProductFormViewState extends State<ProductFormView> {
  bool get _isEditing => product != null;
  bool _isSubmitting = false;

  ProductResponse? get product => widget.product;

  @override
  Widget build(BuildContext context) {
    return BlocListener<ProductCubit, ProductState>(
      listener: _onProductStateChanged,
      child: BlocBuilder<ProductFormCubit, ProductFormState>(
        builder: (context, formState) {
          final isSubmitting = formState.isSubmitting;
          final isValid = formState.isValid;

          return Scaffold(
            appBar: AppBar(
              title: Text(_isEditing ? 'Update product' : 'Create product'),
            ),
            body: AbsorbPointer(
              absorbing: isSubmitting,
              child: _buildForm(context),
            ),
            bottomNavigationBar: SafeArea(
              minimum: const EdgeInsets.all(16),
              child: FilledButton(
                onPressed: !isValid || isSubmitting
                    ? null
                    : () => _submit(context),
                child: isSubmitting
                    ? const SizedBox(
                        width: 20,
                        height: 20,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : Text(_isEditing ? 'Update product' : 'Create product'),
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildForm(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Expanded(flex: 2, child: ProductNameField()),
              const SizedBox(width: 12),
              Expanded(child: _UnitOfMeasureField(enabled: !_isEditing)),
            ],
          ),
          const SizedBox(height: 16),
          const ProductDescriptionField(),
          const SizedBox(height: 24),
          const ProductPriceFields(),
          const SizedBox(height: 16),
          const ProductMinimumQuantityField(),
          const SizedBox(height: 24),
          const ProductCategoryField(),
        ],
      ),
    );
  }

  Future<void> _submit(BuildContext context) async {
    if (_isSubmitting) return;

    _isSubmitting = true;

    final formCubit = context.read<ProductFormCubit>();

    if (!formCubit.validateForm()) return;

    formCubit.startSubmitting();

    try {
      final form = formCubit.state;
      final productCubit = context.read<ProductCubit>();

      final minimumQuantityText = form.minimumQuantity.value.quantity.trim();

      final minimumQuantity = minimumQuantityText.isEmpty
          ? Decimal.zero
          : Decimal.parse(minimumQuantityText.replaceAll(',', '.'));

      final costPrice = form.costPrice.value.trim().isEmpty
          ? Decimal.zero
          : Decimal.parse(form.costPrice.value.trim().replaceAll(',', '.'));

      final price = Decimal.parse(form.price.value.trim().replaceAll(',', '.'));

      final description = form.description.value.trim();

      if (_isEditing) {
        final originalDescription = product!.description ?? '';

        final descriptionChanged = description != originalDescription.trim();

        final request = descriptionChanged
            ? ProductUpdate(
                name: form.name.value.trim(),
                description: description.isEmpty ? null : description,
                minimumQuantity: minimumQuantity,
                costPrice: costPrice,
                price: price,
              )
            : ProductUpdate.withoutDescription(
                name: form.name.value.trim(),
                minimumQuantity: minimumQuantity,
                costPrice: costPrice,
                price: price,
              );

        await productCubit.updateProduct(
          productId: product!.id,
          product: request,
        );
      } else {
        final unitOfMeasure = form.minimumQuantity.value.unitOfMeasure;

        if (unitOfMeasure == null) {
          throw StateError('Unit of measure must be selected.');
        }
        final request = ProductCreate(
          name: form.name.value.trim(),
          description: description.isEmpty ? null : description,
          minimumQuantity: minimumQuantity,
          costPrice: costPrice,
          price: price,
          categoryId: form.category.value!,
          unitOfMeasure: unitOfMeasure,
        );

        await productCubit.createProduct(request);
      }
    } finally {
      if (!formCubit.isClosed) {
        formCubit.finishSubmitting();
      }
    }
  }

  void _onProductStateChanged(BuildContext context, ProductState state) {
    if (state is ProductCreated) {
      context.read<ProductFormCubit>().reset();

      _showSuccess(context, 'Product created successfully!');

      return;
    }

    if (state is ProductUpdated) {
      _showSuccess(context, 'Product updated successfully!');

      if (context.canPop()) {
        context.pop(state.product);
      }

      return;
    }

    if (state is ProductCreateFailure) {
      _showError(context, state.message);
      return;
    }

    if (state is ProductUpdateFailure) {
      _showError(context, state.message);
    }
  }

  void _showError(BuildContext context, String message) {
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text(message)));
  }

  void _showSuccess(BuildContext context, String message) {
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text(message)));
  }
}

class _UnitOfMeasureField extends StatelessWidget {
  const new({required this.enabled});

  final bool enabled;

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<ProductFormCubit, ProductFormState>(
      buildWhen: (previous, current) =>
          previous.minimumQuantity != current.minimumQuantity ||
          previous.isSubmitting != current.isSubmitting,
      builder: (context, state) {
        return DropdownButtonFormField<UnitOfMeasure>(
          key: ValueKey(state.resetKey),
          initialValue: state.minimumQuantity.value.unitOfMeasure,
          decoration: InputDecoration(
            labelText: 'Unit',
            errorText:
                state.minimumQuantity.displayError ==
                    ProductMinimumQuantityValidationError.unitRequired
                ? 'Select a unit of measure.'
                : null,
          ),
          hint: const Text('Select a unit'),
          items: UnitOfMeasure.values.map((unit) {
            return DropdownMenuItem(value: unit, child: Text(unit.value));
          }).toList(),
          onChanged: enabled
              ? (value) {
                  if (value != null) {
                    context.read<ProductFormCubit>().onUnitOfMeasureChanged(
                      value,
                    );
                  }
                }
              : null,
        );
      },
    );
  }
}
